# Medallion guide: Bronze → Silver → Gold

## Bronze: land the data as-is
- Copy `bronze/csv/*.csv` and `bronze/cdc_day1_*/claim_changes.csv` into the lakehouse Files area (e.g. `Files/bronze/claims/2026-06-30/`).
- Load each file into a Bronze Delta table with **all columns as string**, plus `_source_file`, `_ingest_ts`. Never change data here.
- PDFs: land `docs/` in `Files/bronze/docs/` with `doc_manifest.csv`.

## Silver: clean, conform, protect
| Table | Silver rules |
|---|---|
| insured | Trim + proper-case names; standardise phone to `(NNN) NNN-NNNN`; drop exact duplicates; **mask SSN** (keep last 4) and DOB in a PII-restricted column |
| policy | Parse `effective_date` (ISO and MM/DD/YYYY); trim + upper-case `policy_status`; cast money to decimal(14,2) |
| claim | Parse `loss_date` (strip `T00:00:00`); trim + upper-case `claim_status`; reject negative `gross_loss_estimate`; validate `peril_code` against `peril`; **quarantine orphans** (policy_id not in policy); drop duplicates on `claim_id` |
| claim_payment | Convert `"$1,234.56"` text to decimal; drop duplicate `payment_id`; exclude `VOIDED` from totals |
| claim_note | Regex-mask SSNs (`\d{3}-\d{2}-\d{4}` → `***-**-1234`) before anything is embedded |
| all | Enforce types; add `_is_valid` and `_dq_issue`; send bad rows to a `quarantine` table instead of deleting |
| CDC | Apply `claim_changes.csv` ordered by `lsn`: I → insert, U → MERGE update on `claim_id`, D → delete (SCD1 for the POC) |

**Check yourself:** compare your quarantine/fix log with `bronze/data_quality_answer_key.csv` (precision and recall per issue type).

## Gold: ready for AI and BI
- **Relational Gold** = the clean 15 tables (compare with `gold/parquet`) with PK/FK. Serve to the MCP `claims-db` server (SQLite/Postgres/Azure SQL).
- **Agent views:** `v_claim_summary` (claim + policy + insured name + adjuster + decision + totals), `v_policy_coverage` (limits/deductibles/endorsements per policy).
- **Knowledge Gold:** chunks + embeddings from the PDFs (see CHUNKING_GUIDE.md) and from claim_note (masked), indexed in the vector DB.
- **Quality gates:** row counts, PK uniqueness, FK integrity, `total_incurred` reconciliation, zero unmasked SSNs.
