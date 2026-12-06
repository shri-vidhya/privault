# All data and inference stay local

Privault handles a household's bank statements and, later, tax papers and passports, so no Document content or Transaction data ever leaves the machine. We run a local LLM only and have no cloud fallback, even when a messy Statement PDF parses poorly. A failed parse is reported as a failed ingestion status and is never retried against a hosted model.

## Considered Options

- **Cloud LLM fallback for hard parses**: better parsing quality, rejected because a single silent upload breaks the privacy promise the product is named for ("priv" in Privault).

## Consequences

Parsing quality is bounded by what a local model can do, so some Statements will fail to ingest until the parser improves.
