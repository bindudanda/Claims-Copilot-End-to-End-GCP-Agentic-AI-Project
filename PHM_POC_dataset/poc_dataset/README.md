# Palmetto Harbor Mutual: POC dataset (15 tables)

A small, fictional claims dataset for the Claims Copilot POC: **545 policies, 15,000 claims, 15 tables, 132 PDFs**. Everything is synthetic.
Snapshot date 2026-06-30. Note: about 28 claims per policy, far more than a real insurer has. This is intentional for POC volume.

## Folders
| Folder | Contents | Layer |
|---|---|---|
| `bronze/csv/` | 15 tables as raw extracts with 1,799 planted data problems | Bronze |
| `bronze/cdc_day1_2026-07-01/` | claim_changes.csv: 50 inserts, 60 updates (op, lsn, change_ts) | Bronze |
| `bronze/data_quality_answer_key.csv` | Every planted problem: table, key, column, issue type | (answer key) |
| `gold/csv`, `gold/parquet` | Clean 15 tables (what Silver/Gold should look like) | Gold reference |
| `gold/claims_poc.db` | SQLite with PK/FK, ready for the agent and MCP tools | Gold |
| `sql/schema_postgres.sql` | DDL with primary and foreign keys | - |
| `docs/` | PDFs, `doc_manifest.csv`, **`doc_catalog.csv`** (description, sections, sample questions, chunking strategy per PDF) | Unstructured |
| `rag/chunks.jsonl` | 203 section-based chunks with metadata (reference chunking) | Gold (RAG) |
| `rag/retrieval_test_questions.csv` | Questions with the expected document and section | Evals |
| `guides/` | MEDALLION_GUIDE.md, CHUNKING_GUIDE.md | - |
| `ERD.png` | Table relationships | - |

## Data model
| Group | Table | Rows | Primary key | Foreign keys | What it holds |
|---|---|---:|---|---|---|
| Reference | product | 6 | product_code | - | 6 products: HO3, HO6, PAUTO, CPROP, GL, WC |
| Reference | coverage_type | 40 | coverage_code | - | Coverage codes (Coverage A Dwelling, Collision, ...) |
| Reference | peril | 26 | peril_code | - | Causes of loss (flood, hurricane wind, theft...) |
| Reference | policy_form | 30 | form_id | - | Base forms by edition + endorsements, with PDF path |
| Reference | catastrophe_event | 12 | cat_event_id | - | 12 fictional hurricanes/storms |
| People | insured | 330 | insured_id | - | Policyholders, fake PII (SSN 9xx, DOB, phone 555) |
| People | adjuster | 250 | adjuster_id | supervisor_id→adjuster | Claims staff, type and authority limit |
| Policy | policy | 545 | policy_id | insured_id→insured, product_code→product, form_id→policy_form, renewal_of_policy_id→policy | One row per policy term; deductibles, status, form edition |
| Policy | policy_coverage | 3,456 | policy_coverage_id | policy_id→policy, coverage_code→coverage_type | Limits and deductibles per policy |
| Policy | policy_endorsement | 566 | endorsement_id | policy_id→policy, form_id→policy_form | Endorsements attached (WBU, SNK, HU5...) |
| Claims | claim | 15,000 | claim_id | policy_id→policy, peril_code→peril, cat_event_id→catastrophe_event, assigned_adjuster_id→adjuster, siu_adjuster_id→adjuster | Claim header: dates, peril, status, flags, totals |
| Claims | claim_coverage | 18,152 | claim_coverage_id | claim_id→claim, policy_coverage_id→policy_coverage, coverage_code→coverage_type | Decision, deductible, payable, policy section relied on |
| Claims | claim_reserve | 81,682 | reserve_id | claim_id→claim, claim_coverage_id→claim_coverage, set_by_adjuster_id→adjuster | Reserve change history |
| Claims | claim_payment | 35,132 | payment_id | claim_id→claim, claim_coverage_id→claim_coverage, approved_by_adjuster_id→adjuster | Indemnity and expense payments |
| Claims | claim_note | 43,539 | note_id | claim_id→claim, adjuster_id→adjuster | Adjuster free-text notes (RAG + PII masking) |

Key formula: `claim.total_incurred = total_paid_indemnity + total_paid_expense + outstanding_reserve` (reconciles to claim_payment, voided payments excluded).

## Documents (132 PDFs)
- **DECLARATIONS**: 50
- **ENDORSEMENT**: 20
- **CLAIM_LETTER_DENIAL**: 20
- **SOP**: 12
- **POLICY_FORM**: 10
- **CLAIM_LETTER_ACK**: 10
- **CAT_BULLETIN**: 5
- **SCANNED_DECLARATIONS**: 3
- **SCANNED_LETTER**: 2

See `docs/doc_catalog.csv` for a description of every PDF.
