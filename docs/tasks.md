# Tasks: Privault part 1 (Finance Agent)

Each task ends with a check that proves it is done. See [prd.md](prd.md) and [design.md](design.md).

## T0. Project scaffold
- `uv` project, `src/privault/`, `pytest`, `ruff`, settings module (design §9).
- **Verify:** `uv run pytest` passes on an empty suite, and `uv run ruff check` is clean.

## T1. Starter eval set (first task)
- Write a synthetic data generator for the first bank's layout: a few Accounts and about 6 months of Transactions, with no real data.
- Build `evals/fixtures/synthetic.db` and `evals/cases.yaml` with 15–20 cases written by the household, tagged by kind.
- Write an eval runner with deterministic scoring.
- **Verify:** the runner executes, reports per-case pass or fail, and every case currently fails because there is no agent yet.

## T2. Database and write repository
- Tables per design §2, with exact-decimal money.
- A write repository using parameterised INSERTs only, with the overlap check inside the transaction.
- **Verify:** tests show an overlapping insert is rejected, a mid-month cycle change is accepted, and a failure mid-insert leaves nothing behind.

## T3. Guarded SQL tool
- Implement the five layers in design §6.
- **Verify:** attack tests show `DELETE`, `UPDATE`, `INSERT`, `DROP`, `ATTACH`, `PRAGMA`, `WITH … DELETE` and multiple statements are all refused. A slow query hits the timeout. Results are capped at the row limit.

## T4. Query examples
- Write `query_examples.yaml` with about 10 seed examples covering totals, date ranges, comparisons and the sign convention.
- Rebuild the Chroma collection from the YAML when it changes.
- **Verify:** a test runs every example through T3 against the synthetic DB, and retrieval returns the expected example for a paraphrased question.

## T5. Finance Agent question path (LangGraph)
- Graph per design §5: scope check, retrieve, generate, guarded run with retries, answer with Evidence, `MemorySaver` Sessions.
- **Verify:** the T1 eval set passes, apart from "needs category" cases. The off-topic case returns the fixed reply. A follow-up case works within one Session.

## T6. Ingestion
- PDF type check, text extraction, LLM to schema, Pydantic validation, reconciliation, duplicate check, confirmation summary, atomic write, PDF discarded and hash kept.
- **Verify:** a synthetic PDF ingests and reconciles. A tampered-balance PDF gives "parse issue". The same period twice gives "already stored". A non-PDF gives "invalid format". No file remains on disk afterwards.

## T7. Statement check
- Vision model reads the bank, mask and period from an image, followed by an overlap lookup.
- **Verify:** an image of a stored synthetic Statement gives "already stored", and one that isn't stored gives "please upload the PDF".

## T8. Web UI
- Local chat with upload, a Save/Cancel confirmation, Evidence shown as sources, and no edit or delete controls.
- **Verify:** an end-to-end manual run of upload → confirm → ask → see sources → follow-up, on synthetic data.

## T9. Docs refresh
- Update `finance-agent.png`: remove the arrow from `upload_doc` to the Vector DB, and relabel the Vector DB as "Query examples".
- Update the README to point at the PRD, design, glossary and ADRs.
- **Verify:** the diagrams match design §1.

## Blocked on open items
- Category-based questions (O2, which depends on O1)
- Corrected copies (O3)
