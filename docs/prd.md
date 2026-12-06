# PRD: Privault part 1 (Finance Agent)

Terms in **bold** are defined in [GLOSSARY.md](../GLOSSARY.md).

## 1. Summary

Privault is a private, local-first household assistant built by and for two people. Over time it will have several **Agents** (finance, tax, private documents, passports). Part 1 delivers the **Finance Agent**: upload monthly bank or credit card **Statements** as PDFs, then ask questions about them in plain language in a local web chat. Every answer shows its **Evidence**.

The project has two goals: ship a tool the household uses, and learn the full stack of a local LLM application end to end.

## 2. Users

- Two household members, sharing one install and one pool of data.
- No sign-in in part 1.

## 3. Goals

1. Answer questions about stored Transactions correctly, with the SQL and matching Transactions shown as Evidence.
2. Get Statements into the system safely: nothing partial, nothing duplicated, nothing saved without confirmation.
3. Keep all data and inference on the local machine, with no exceptions ([ADR 0001](adr/0001-local-only-inference.md)).
4. Make correctness measurable from day one with an eval set.

## 4. Non-goals for part 1

- Router, Orchestrator, and any Agent other than the Finance Agent
- Authorization, accounts or per-person privacy
- Editing or deleting data from the UI or through chat
- Keeping the original PDFs, or viewing previously uploaded documents
- Scanned or image statements as an ingestion source
- CSV, OFX or QFX statements
- Memory across Sessions
- Financial advice or answers from the model's general knowledge
- Corrected copies of a Statement (open item)

## 5. User flows

### 5.1 Upload a Statement

1. The user uploads a file in the web chat.
2. If the file is not a PDF, the reply is **"invalid format"**.
3. **Ingestion** parses it into the **Transaction schema**.
4. If parsing fails, or the Transactions don't reconcile with the opening and closing **Balances**, the reply is **"this file has a parse issue"**. Nothing is stored.
5. If a Statement for the same **Account** with an overlapping period already exists, the reply is **"<Month Year> for account ending <mask> is already stored"**. Nothing is stored.
6. Otherwise the user sees a summary (bank, account mask, period, Transaction count, reconciliation result) and chooses **Save** or **Cancel**.
7. Save stores the Statement atomically. Cancel stores nothing.

### 5.2 Statement check

1. The user sends an image (PNG or JPG) of a Statement.
2. Privault reads the bank, account mask and period from the image.
3. It replies either **"already stored"** or **"<Month Year> for account ending <mask> is not stored, please upload the PDF"**.
4. The image itself is never ingested or stored.

### 5.3 Ask a question

1. The user asks, for example, "How much did I spend on restaurants in November?"
2. The Finance Agent answers from stored Transactions only, with its Evidence (the SQL and the matching Transactions) presented as sources.
3. If nothing matches, it says so plainly, for example "No restaurant Transactions found in November 2026", rather than answering "$0".
4. Follow-ups such as "and in October?" work within the same **Session**.
5. Anything not about the user's Statements gets **"That's not related to your statements."**
6. If the agent can't produce a valid query within the retry limit, it says **"I couldn't answer that"** and never guesses.

## 6. Functional requirements

| ID | Requirement |
|---|---|
| F1 | Accept PDF uploads. Reject other file types with "invalid format". Accept PNG and JPG only for Statement check. |
| F2 | Ingestion is all-or-nothing and must reconcile: opening balance + money in − money out = closing balance. |
| F3 | Reject any Statement whose Account and period overlap a stored Statement. Check before confirmation and again at write time. |
| F4 | Require user confirmation before writing a Statement. |
| F5 | Discard the PDF after ingestion and keep only its content hash. |
| F6 | Data is written only by fixed application code. The LLM never writes SQL that can change data. |
| F7 | LLM-generated SQL is a single `SELECT`, enforced by five guardrail layers (see design). |
| F8 | Every answer that comes from a retrieval includes its Evidence. |
| F9 | Questions unrelated to the Statements get a fixed reply. No general-knowledge answers. |
| F10 | Conversation memory lasts for one Session only and is never written to disk. |
| F11 | Statement check identifies a Statement from an image and reports whether it is stored. |

## 7. Constraints

- All inference runs locally through Ollama. No cloud calls of any kind.
- Real statements and databases are never committed. Tests use synthetic fixtures only.
- Runs on the household Mac (Apple M5 Pro, 24 GB).

## 8. Success metrics

- The eval set passes in full, apart from cases tagged "needs category" until that open item is resolved.
- Zero data-changing SQL can pass the guardrails, proven by attack tests.
- A Statement from the first bank ingests and reconciles without manual fixes.

## 9. Open items

| # | Item | Notes |
|---|---|---|
| O1 | Exact Transaction schema fields and Plaid alignment | A Plaid-style shape is the target. A Statement fills only some fields. |
| O2 | Who fills the category | Needed for questions like "restaurants in November". Depends on O1. |
| O3 | Corrected copies of a Statement | Currently rejected as duplicates. |
| O4 | Which bank, and checking or credit card first | One bank first. |
