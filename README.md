# Privault

Privacy-first personal finance chatbot. Upload bank statements, ask questions in
natural language. All data and inference stay local.

## Architecture

| Diagram | Scope |
|---|---|
| ![System overview](docs/architecture/system-overview.png) | Full target system: Router, Orchestrator, specialist agents, common components |
| ![Finance agent](docs/architecture/finance-agent.png) | First build: Finance Agent with `upload_doc` and `retrieve_evidence` tools |

## Workstreams

| Area | Owner | Output |
|---|---|---|
| Statement ingestion (bank statement to structured data) | TBD | Pydantic models + JSON |
| Natural-language to SQL | TBD | Question to safe, read-only SQL over transactions |

The Pydantic transaction schema is the contract between the two.

## Data safety

Never commit real statements or databases. `data/` and common statement file types
are git-ignored. Use synthetic fixtures for tests.
