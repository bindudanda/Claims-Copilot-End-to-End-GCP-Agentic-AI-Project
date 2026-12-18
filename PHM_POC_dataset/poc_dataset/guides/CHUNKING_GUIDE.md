# Chunking guide: how we chunk each document type

**Rule:** chunk by the document's own structure (sections), not by fixed character counts. Policy answers must cite a section, so the section is the natural unit.

| Doc type | Chunk unit | Typical size | Metadata to store |
|---|---|---|---|
| Policy form | One numbered SECTION; if > ~350 words, split at numbered sub-clauses (5.1, 5.2...) and repeat the section title as context | 50-450 tokens | doc_id, form_number, product_code, edition_date, section_title, sub_clause |
| Endorsement | Whole endorsement (short) | 50-250 tokens | + endorsement code, base form(s) it modifies |
| SOP | One numbered heading | 60-200 tokens | doc_id (SOP-06...), heading |
| CAT bulletin | Whole bulletin | ~200 tokens | cat_event_id, effective window |
| Declarations | **Do not embed** (PII + structured). Read from `policy`/`policy_coverage` via MCP instead | - | - |
| Claim letters | One letter = one chunk | 150-300 tokens | claim_number, policy_number, letter type, section cited |
| Scanned PDFs | OCR first (Document Intelligence layout), then chunk like the digital type | - | + `ocr_confidence` |
| claim_note (table) | One note = one chunk, after SSN masking | 20-60 tokens | claim_id, note_type, note_ts |

## Context header
Every chunk text starts with `[Document title] [Section title]` so the embedding knows where it came from, e.g.
`[Palmetto Harbor Mutual - Homeowners Policy - Special Form (HO-3)] [SECTION 5 - EXCLUSIONS]`

## Why edition and product metadata matter
The same question has different answers by edition: mold limit $5,000 (2019) vs $10,000 (2023); hurricane notice 3 years vs 1 year. The retriever must **filter by the policy's form_number** (from the claim's policy) before ranking.

## Reference output
`rag/chunks.jsonl` has 203 chunks built with these rules. Compare your chunker's output with it, then test retrieval with `rag/retrieval_test_questions.csv` (expected document + section for each question).
