# Privault

A private, local-first household assistant. It is built as a set of specialist agents (finance, tax, private documents, passports, and more), starting with finance.

## Language

### Finance
**Document**:
Any file the user uploads to Privault, of any kind. A Statement is one type of Document.
_Avoid_: File, attachment

**Account**:
One bank or credit card account held by the household, identified by its bank and the last four digits of its number. A joint account is one Account, whoever uploads its Statements.
_Avoid_: Card, bank, user account

**Statement**:
One bank PDF covering one Account for one statement period (a start and end date, usually about a month), listing that period's Transactions. It is named by the month its period ends in. No two Statements for the same Account may have overlapping periods.
_Avoid_: Bank statement PDF, report

**Statement check**:
Asking whether a Statement is already stored by sending an image of it. A Statement counts as stored when one exists for the same Account with an overlapping period. If none exists, the user is asked to upload the PDF.
_Avoid_: Image upload, image ingestion

**Transaction**:
One dated line item on a Statement, with an amount and direction of money in or out. It belongs to exactly one Statement.
_Avoid_: Entry, row, expense

**Balances**:
The opening and closing balance printed on a Statement.
_Avoid_: Running balance

**Ingestion**:
Turning one uploaded Statement into stored Transactions and Balances. It is all-or-nothing: if any part fails to parse, or the Transactions don't reconcile with the opening and closing Balances, nothing from that Statement is stored. A Statement that passes and isn't a duplicate is stored only after the user confirms it.
_Avoid_: Import, upload processing

**Transaction schema**:
The strict, fixed definition of what may be extracted from a Statement. Nothing outside it is stored as Transactions or Balances.
_Avoid_: Data model, parsing format

**Evidence**:
What an answer is based on: the SQL that ran and the matching Transactions behind the result. Every answer that comes from a retrieval includes its Evidence, presented to the user as its sources.

**Query example**:
A stored pair of a natural-language question and the correct SQL for it, retrieved to help the Finance Agent write SQL for a new question.
_Avoid_: Chunk, embedding, few-shot

### Conversation
**Session**:
One continuous conversation with Privault. The agent remembers earlier questions only within the same Session, and nothing from it is kept after it ends.
_Avoid_: Chat history, memory, thread

### Agents

**Agent**:
A specialist that answers questions within one area of the household's life.
_Avoid_: Bot, assistant

**Router**:
Chooses which Agent handles a user's question. Not built in part 1.
_Avoid_: Dispatcher, classifier

**Orchestrator**:
Coordinates several Agents to answer one question. Not built in part 1.
_Avoid_: Supervisor, manager agent

**Finance Agent**:
The first Agent, covering bank statements, transactions and spending questions. It is part 1 of Privault.
_Avoid_: Expense tracker Agent, Expense Agent

**Tax Specialist Agent**:
A planned future Agent for tax questions. It is a sibling of the Finance Agent, not part of it.
_Avoid_: Tax bot
