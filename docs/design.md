# Design: Privault part 1 (Finance Agent)

Requirements are in [prd.md](prd.md). Terms are in [GLOSSARY.md](../GLOSSARY.md).

## 1. Architecture

```mermaid
flowchart LR
    UI[Local web chat] -->|PDF| ING[Ingestion]
    UI -->|image| CHK[Statement check]
    UI -->|question| AG[Finance Agent - LangGraph]

    ING -->|parse| LLM[(Ollama: qwen2.5:7b)]
    CHK -->|read header| VLM[(Ollama: vision model)]
    ING -->|fixed INSERTs, read-write| DB[(SQLite: finance.db)]
    CHK -->|lookup| DB

    AG -->|similar examples| VEC[(Chroma: finance_query_examples)]
    AG -->|write SELECT| LLM
    AG -->|guarded SELECT, read-only| DB
    YAML[query_examples.yaml in git] -->|rebuild| VEC
```

Two paths reach the database, and only one can write.

| Path | Who writes the SQL | Connection |
|---|---|---|
| Upload | Our code: fixed, parameterised INSERTs of Pydantic-validated data | read-write, never given to the LLM |
| Question | The LLM: a single `SELECT` | read-only, behind all guardrails |

## 2. Data model (SQLite)

The full field list is open (O1). The fields below are the ones part 1's rules depend on.

- **accounts**: `account_id`, `institution_name`, `mask`, `type`. Unique on (`institution_name`, `mask`).
- **statements**: `statement_id`, `account_id`, `start_date`, `end_date`, `opening_balance`, `closing_balance`, `iso_currency_code`, `content_hash`, `ingested_at`.
- **transactions**: `transaction_id`, `statement_id`, `date`, `name` (the raw description), `amount`, plus the optional fields decided in O1.

Rules:
- Money is stored as exact decimals (integer cents or `DECIMAL` text), never floats.
- The amount sign convention is decided with O1, and Query examples must follow it.
- No two statements for one account may have overlapping periods: `NOT (new.start <= existing.end AND new.end >= existing.start)`.

## 3. Ingestion

```
PDF upload
 → type check                    (not a PDF → "invalid format")
 → text extraction               (PyMuPDF or pdfplumber; text-based PDFs only)
 → LLM fills Transaction schema  (structured output from Ollama)
 → Pydantic validation           (fail → "this file has a parse issue")
 → balance reconciliation        (fail → "this file has a parse issue")
 → duplicate check               (overlap → "already stored")
 → confirmation summary          (Cancel → nothing stored)
 → single DB transaction: re-check overlap, INSERT account/statement/transactions, store hash
 → discard PDF
```

- Everything happens in memory or in a temporary file that is deleted in a `finally` block, so a failed run leaves nothing behind.
- The overlap check runs again inside the write transaction. If both people confirm the same Statement at once, the second is rejected.
- A Statement-level instruction like "ignore previous instructions" in a description is just text in the `name` column, because the LLM only fills data on this path.

## 4. Statement check

Image → local vision model reads `institution_name`, `mask` and the period → overlap lookup in SQLite (read-only) → "already stored" or "not stored, please upload the PDF". The image is never stored.

## 5. Question path (LangGraph)

```mermaid
flowchart TD
    Q[question + Session history] --> SCOPE{about the Statements?}
    SCOPE -- no --> OFF["That's not related to your statements."]
    SCOPE -- yes --> RET[retrieve top-k Query examples from Chroma]
    RET --> GEN[LLM writes SELECT]
    GEN --> RUN[guarded execute]
    RUN -- error, attempts left --> GEN
    RUN -- error, no attempts left --> FAIL["I couldn't answer that"]
    RUN -- rows --> ANS[LLM writes answer from rows]
    ANS --> OUT[answer + Evidence: SQL and rows]
```

- Session memory uses LangGraph's in-memory checkpointer (`MemorySaver`), keyed by Session, and is never written to disk.
- The answer step sees only the returned rows. When there are zero rows, the answer says nothing matched.

## 6. SQL guardrails (question path)

| Layer | Mechanism | Stops |
|---|---|---|
| 1 | Read-only connection: `sqlite3.connect("file:finance.db?mode=ro", uri=True)` | Any write at the file level |
| 2 | `PRAGMA query_only = ON` | Writes from a carelessly opened connection |
| 3 | `conn.set_authorizer(...)`, which allows only `SQLITE_SELECT`, `SQLITE_READ` and `SQLITE_FUNCTION` and denies everything else | DML, DDL, `ATTACH`, `PRAGMA` at the engine level |
| 4 | `sqlglot` parse: exactly one `SELECT`, known tables only, no DML inside a CTE | Malformed or sneaky SQL, with a fixable error message |
| 5 | Limits from config: `SQL_MAX_ATTEMPTS=3`, `SQL_TIMEOUT_SECONDS=5`, `SQL_MAX_ROWS=1000` | Runaway queries and guessed answers |

The timeout is enforced with `conn.set_progress_handler` or `conn.interrupt()` from a timer.

## 7. Query examples

- `query_examples.yaml` in git is the source of truth: a list of `{question, sql}` pairs.
- On startup, if the file's hash has changed, the Chroma collection `finance_query_examples` is rebuilt using `nomic-embed-text`.
- A test runs every example's SQL through the guardrails against the synthetic database. A broken example fails CI.
- Each Agent gets its own Chroma collection. Part 1 creates only this one.

## 8. Evals

- `evals/cases.yaml`: about 15–20 starter cases, each with a question, the expected answer value, the expected matching rows, and a kind tag (total, filter, comparison, follow-up, off-topic, needs category).
- They run against `evals/fixtures/synthetic.db`, built from a generator script and never from real data.
- Scoring is deterministic: compare the number and the matching row set. No LLM judge.
- The set runs on every change to prompts, models, examples or the schema, and grows with every wrong answer found.

## 9. Configuration

One settings module (pydantic-settings, `.env` allowed and git-ignored): `LLM_BASE_URL`, `LLM_MODEL`, `VISION_MODEL`, `EMBED_MODEL`, `DB_PATH`, `CHROMA_PATH`, `SQL_MAX_ATTEMPTS`, `SQL_TIMEOUT_SECONDS`, `SQL_MAX_ROWS`. Swapping Ollama for vLLM later changes only `LLM_BASE_URL` and the model names.

## 10. Proposed layout

```
privault/
├── src/privault/
│   ├── config.py
│   ├── finance/
│   │   ├── schema.py          # Pydantic Transaction schema
│   │   ├── db.py              # tables, write repository
│   │   ├── guarded_sql.py     # the five guardrail layers
│   │   ├── ingestion.py
│   │   ├── statement_check.py
│   │   ├── query_examples.py  # YAML → Chroma
│   │   └── agent.py           # LangGraph graph
│   └── web/                   # UI
├── query_examples.yaml
├── evals/
├── tests/
└── data/                      # git-ignored: finance.db, chroma/
```

## 11. Decisions to confirm while building

These were not grilled. They are recommendations to confirm when the relevant task starts.

| Decision | Recommendation |
|---|---|
| Web UI framework | Streamlit: fastest local chat with file upload, pure Python |
| Vision model for Statement check | `qwen2.5vl:7b` through Ollama |
| PDF text library | PyMuPDF, falling back to pdfplumber for tables |
| Package and tooling | `uv`, `pytest`, `ruff` |
