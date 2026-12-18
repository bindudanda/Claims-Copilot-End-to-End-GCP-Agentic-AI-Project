"""Build the 15-table POC package: bronze (raw dirty CSV + 1 CDC day), gold/clean (CSV, parquet, SQLite, DDL), docs + catalog, RAG chunks."""
import os, sys, json, re, random, sqlite3, subprocess, shutil
import pandas as pd, numpy as np
from datetime import date, timedelta
sys.path.insert(0, os.path.dirname(__file__))
import ref, content
CL = "/home/claude/poc/out/_clean/"; SRC = "/home/claude/poc/out/claims_dataset"; O = "/home/claude/poc/poc_dataset"
shutil.rmtree(O, ignore_errors=True)
for d in ["bronze/csv", "bronze/cdc_day1_2026-07-01", "gold/csv", "gold/parquet", "sql", "rag", "guides"]: os.makedirs(f"{O}/{d}", exist_ok=True)
shutil.copytree(f"{SRC}/docs", f"{O}/docs")
R = random.Random(3); rng = np.random.default_rng(3)
ORDER = ["product","coverage_type","peril","policy_form","catastrophe_event","insured","adjuster","policy","policy_coverage","policy_endorsement",
         "claim","claim_coverage","claim_reserve","claim_payment","claim_note"]
T = {k: pd.read_parquet(f"{CL}{k}.parquet") for k in ORDER}
T["policy"] = T["policy"].drop(columns=["agent_id"]); T["claim"] = T["claim"].drop(columns=["vehicle_id","loss_location_id"])
PK = {"product":"product_code","coverage_type":"coverage_code","peril":"peril_code","policy_form":"form_id","catastrophe_event":"cat_event_id","insured":"insured_id","adjuster":"adjuster_id",
      "policy":"policy_id","policy_coverage":"policy_coverage_id","policy_endorsement":"endorsement_id","claim":"claim_id","claim_coverage":"claim_coverage_id","claim_reserve":"reserve_id",
      "claim_payment":"payment_id","claim_note":"note_id"}
FK = {"adjuster":[("supervisor_id","adjuster")],"policy":[("insured_id","insured"),("product_code","product"),("form_id","policy_form"),("renewal_of_policy_id","policy")],
      "policy_coverage":[("policy_id","policy"),("coverage_code","coverage_type")],"policy_endorsement":[("policy_id","policy"),("form_id","policy_form")],
      "claim":[("policy_id","policy"),("peril_code","peril"),("cat_event_id","catastrophe_event"),("assigned_adjuster_id","adjuster"),("siu_adjuster_id","adjuster")],
      "claim_coverage":[("claim_id","claim"),("policy_coverage_id","policy_coverage"),("coverage_code","coverage_type")],
      "claim_reserve":[("claim_id","claim"),("claim_coverage_id","claim_coverage"),("set_by_adjuster_id","adjuster")],
      "claim_payment":[("claim_id","claim"),("claim_coverage_id","claim_coverage"),("approved_by_adjuster_id","adjuster")],"claim_note":[("claim_id","claim"),("adjuster_id","adjuster")]}
DATES = {"hire_date","date_of_birth","created_date","effective_date","expiration_date","cancel_date","loss_date","report_date","closed_date","change_date","payment_date","start_date","end_date","edition_date","use_from","use_to"}
for k, df in T.items():
    for c in df.columns:
        if c in DATES: df[c] = pd.to_datetime(df[c], errors="coerce").dt.date
        if c.endswith("_id") and c != PK[k] and (pd.api.types.is_float_dtype(df[c]) or pd.api.types.is_integer_dtype(df[c])): df[c] = df[c].astype("Int64")
MONEY = {"authority_limit","written_premium","aop_deductible","limit_amount","deductible_amount","premium","added_premium","amount","gross_loss_estimate","total_paid_indemnity","total_paid_expense",
         "outstanding_reserve","total_incurred","loss_amount","deductible_applied","limit_applied","payable_amount","change_amount","reserve_balance"}
def st(c, s):
    if c in DATES: return "DATE"
    if c in ("created_ts","note_ts"): return "TIMESTAMP"
    if c in MONEY: return "NUMERIC(14,2)"
    if c == "fraud_score": return "NUMERIC(5,3)"
    if c.endswith("_pct"): return "NUMERIC(6,2)"
    if pd.api.types.is_integer_dtype(s): return "INTEGER"
    if pd.api.types.is_float_dtype(s): return "NUMERIC(14,2)"
    if c == "note_text": return "TEXT"
    n = int(s.dropna().astype(str).str.len().max() or 1); return f"VARCHAR({max(10, int(np.ceil(n*1.3/10)*10))})"
ddl = ["-- Palmetto Harbor Mutual POC (15 tables). PostgreSQL. Fictional data.", "CREATE SCHEMA IF NOT EXISTS phm_poc;", "SET search_path TO phm_poc;", ""]
for k in ORDER:
    cols = [f"    {c} {st(c, T[k][c])}{' NOT NULL' if c == PK[k] else ''}" for c in T[k].columns] + [f"    CONSTRAINT pk_{k} PRIMARY KEY ({PK[k]})"]
    ddl.append(f"CREATE TABLE {k} (\n" + ",\n".join(cols) + "\n);\n")
for k in ORDER:
    for c, rt in FK.get(k, []): ddl.append(f"ALTER TABLE {k} ADD CONSTRAINT fk_{k}_{c} FOREIGN KEY ({c}) REFERENCES {rt} ({PK[rt]});")
open(f"{O}/sql/schema_postgres.sql", "w").write("\n".join(ddl) + "\n")
# gold
for k in ORDER: T[k].to_parquet(f"{O}/gold/parquet/{k}.parquet", index=False); T[k].to_csv(f"{O}/gold/csv/{k}.csv", index=False)
con = sqlite3.connect(f"{O}/gold/claims_poc.db")
for k in ORDER:
    cols = [f"{c} {st(c, T[k][c]).replace('DATE','TEXT').replace('TIMESTAMP','TEXT')}" + (" PRIMARY KEY" if c == PK[k] else "") for c in T[k].columns]
    cols += [f"FOREIGN KEY ({c}) REFERENCES {rt}({PK[rt]})" for c, rt in FK.get(k, [])]
    con.execute(f"CREATE TABLE {k} ({', '.join(cols)})")
    df = T[k].copy()
    for c in df.columns:
        if c in DATES: df[c] = df[c].astype(str).replace({"None": None, "NaT": None})
    df = df.astype(object).where(df.notna(), None)
    con.executemany(f"INSERT INTO {k} VALUES ({','.join('?'*len(df.columns))})", df.itertuples(index=False, name=None))
for k in ORDER:
    for c, rt in FK.get(k, []): con.execute(f"CREATE INDEX ix_{k}_{c} ON {k}({c})")
con.commit(); fk = con.execute("PRAGMA foreign_key_check").fetchall(); con.close(); print("sqlite FK violations", len(fk))
# bronze (dirty)
DQ = []
raw = {k: T[k].copy() for k in ORDER}
for k in raw:
    for c in raw[k].columns:
        if c in DATES: raw[k][c] = raw[k][c].astype(str).replace({"None": "", "NaT": ""})
def pick(df, frac): return rng.choice(df.index.to_numpy(), size=max(2, int(len(df) * frac)), replace=False)
i_ = raw["insured"]
for i in pick(i_, .05): d = "".join(ch for ch in i_.at[i, "phone"] if ch.isdigit()); i_.at[i, "phone"] = f"{d[:3]}-{d[3:6]}-{d[6:]}"; DQ.append(("insured", i_.at[i, "insured_id"], "phone", "INCONSISTENT_FORMAT"))
for i in pick(i_, .03): i_.at[i, "last_name"] = f"  {str(i_.at[i, 'last_name']).upper()}"; DQ.append(("insured", i_.at[i, "insured_id"], "last_name", "WHITESPACE_OR_CASE"))
dup = i_.loc[pick(i_, .02)]; DQ += [("insured", x, "*", "DUPLICATE_ROW") for x in dup.insured_id]; raw["insured"] = pd.concat([i_, dup])
p_ = raw["policy"]
for i in pick(p_, .03): y, m, d = p_.at[i, "effective_date"].split("-"); p_.at[i, "effective_date"] = f"{m}/{d}/{y}"; DQ.append(("policy", p_.at[i, "policy_id"], "effective_date", "MIXED_DATE_FORMAT"))
for i in pick(p_, .03): p_.at[i, "policy_status"] = p_.at[i, "policy_status"].lower() + " "; DQ.append(("policy", p_.at[i, "policy_id"], "policy_status", "WHITESPACE_OR_CASE"))
c_ = raw["claim"]
for i in pick(c_, .003): c_.at[i, "policy_id"] = 9000000 + int(i); DQ.append(("claim", c_.at[i, "claim_id"], "policy_id", "ORPHAN_FOREIGN_KEY"))
for i in pick(c_, .003): c_.at[i, "gross_loss_estimate"] = -abs(c_.at[i, "gross_loss_estimate"]); DQ.append(("claim", c_.at[i, "claim_id"], "gross_loss_estimate", "NEGATIVE_AMOUNT"))
for i in pick(c_, .02): c_.at[i, "claim_status"] = " " + c_.at[i, "claim_status"].lower(); DQ.append(("claim", c_.at[i, "claim_id"], "claim_status", "WHITESPACE_OR_CASE"))
for i in pick(c_, .02): c_.at[i, "loss_date"] = c_.at[i, "loss_date"] + "T00:00:00"; DQ.append(("claim", c_.at[i, "claim_id"], "loss_date", "MIXED_DATE_FORMAT"))
for i in pick(c_, .003): c_.at[i, "peril_code"] = "WATER"; DQ.append(("claim", c_.at[i, "claim_id"], "peril_code", "INVALID_CODE"))
dup = c_.loc[pick(c_, .005)]; DQ += [("claim", x, "*", "DUPLICATE_ROW") for x in dup.claim_id]; raw["claim"] = pd.concat([c_, dup])
y_ = raw["claim_payment"]; y_["amount"] = y_["amount"].astype(object)
for i in pick(y_, .01): y_.at[i, "amount"] = f"${float(y_.at[i, 'amount']):,.2f}"; DQ.append(("claim_payment", y_.at[i, "payment_id"], "amount", "AMOUNT_AS_TEXT"))
dup = y_.loc[pick(y_, .004)]; DQ += [("claim_payment", x, "*", "DUPLICATE_ROW") for x in dup.payment_id]; raw["claim_payment"] = pd.concat([y_, dup])
n_ = raw["claim_note"]; ssn = T["insured"].set_index("insured_id").ssn; cins = T["claim"].set_index("claim_id").policy_id.map(T["policy"].set_index("policy_id").insured_id)
for i in pick(n_, .01):
    s = ssn.get(cins.get(n_.at[i, "claim_id"])); s = s if isinstance(s, str) else "912-34-5678"
    n_.at[i, "note_text"] += f" Verified caller with SSN {s}."; DQ.append(("claim_note", n_.at[i, "note_id"], "note_text", "PII_IN_FREE_TEXT"))
for k in ORDER: raw[k].to_csv(f"{O}/bronze/csv/{k}.csv", index=False)
dq = pd.DataFrame(DQ, columns=["table_name","record_key","column_name","issue_type"]); dq.to_csv(f"{O}/bronze/data_quality_answer_key.csv", index=False)
# CDC day 1: 50 new claims, 60 claims closed
dt = date(2026, 7, 1); cl = T["claim"]; mx = int(cl.claim_id.max())
new = cl.sample(50, random_state=1).copy(); new["claim_id"] = range(mx + 1, mx + 51); new["claim_number"] = [f"CLM-{i:07d}" for i in new.claim_id]
new["loss_date"] = dt - timedelta(days=2); new["report_date"] = dt; new["claim_status"] = "OPEN"
for c in ("closure_reason","denial_reason_code","closed_date","cat_event_id","siu_adjuster_id"): new[c] = None
new["total_paid_indemnity"] = 0.0; new["total_paid_expense"] = 0.0; new["outstanding_reserve"] = new.gross_loss_estimate; new["total_incurred"] = new.gross_loss_estimate
upd = cl[cl.claim_status == "OPEN"].sample(60, random_state=2).copy(); upd["total_paid_indemnity"] += upd.outstanding_reserve; upd["outstanding_reserve"] = 0.0
upd["claim_status"] = "CLOSED"; upd["closure_reason"] = "CLOSED_PAID"; upd["closed_date"] = dt
cdc = pd.concat([new.assign(op="I"), upd.assign(op="U")]); cdc.insert(0, "change_ts", f"{dt} 12:00:00"); cdc.insert(0, "lsn", range(1, len(cdc) + 1)); cdc.insert(0, "op", cdc.pop("op"))
cdc.to_csv(f"{O}/bronze/cdc_day1_2026-07-01/claim_changes.csv", index=False)
print("bronze dq", len(dq), dq.issue_type.value_counts().to_dict())
# ---------------- docs catalog + chunks
man = pd.read_csv(f"{O}/docs/doc_manifest.csv")
fact = json.load(open("/home/claude/poc/work/facts.json"))
facts_by = {}
for f in fact: facts_by.setdefault(f["doc_id"], []).append(f["q"])
DESC = {"POLICY_FORM": "Base policy contract. Defines coverages, perils, exclusions, special limits, deductibles, conditions. Numbered sections match claim_coverage.form_reference.",
        "ENDORSEMENT": "Amendment that adds, removes or changes coverage in the base form. Must be read together with the base form it modifies.",
        "SOP": "Internal claims-handling procedure: timelines, authority limits, escalation and investigation rules.",
        "CAT_BULLETIN": "Temporary handling rules for one catastrophe event (authority, contact time, ALE advance).",
        "DECLARATIONS": "Policy summary page for one policy term: insured, period, form edition, coverages, limits, deductibles, endorsements, premium. Contains fake PII.",
        "CLAIM_LETTER_DENIAL": "Denial letter for one claim: reason, policy section, quoted policy language.",
        "CLAIM_LETTER_ACK": "Acknowledgment letter for a new claim: assigned adjuster and service timelines.",
        "SCANNED_DECLARATIONS": "Image-only scan of a declarations page. Needs OCR before chunking.", "SCANNED_LETTER": "Image-only scan of a denial letter. Needs OCR before chunking."}
STRAT = {"POLICY_FORM": "One chunk per numbered section; long sections split at numbered sub-clauses (5.1, 5.2...) with the section heading repeated as context.",
         "ENDORSEMENT": "One chunk per endorsement (they are short); metadata links to the base form(s) it modifies.", "SOP": "One chunk per numbered heading (1., 2., 3.).",
         "CAT_BULLETIN": "One chunk for the whole bulletin.", "DECLARATIONS": "Do not embed PII. Prefer structured lookup from the policy tables; if embedded, one chunk per page with PII masked.",
         "CLAIM_LETTER_DENIAL": "One chunk per letter; metadata claim_number, policy_number, section.", "CLAIM_LETTER_ACK": "One chunk per letter.",
         "SCANNED_DECLARATIONS": "OCR first (Document Intelligence layout), then treat as DECLARATIONS.", "SCANNED_LETTER": "OCR first, then treat as a letter."}
def secs(blocks):
    return [x for k, x in blocks if k == "h2"]
blk = {}
for f in ref.BASE_FORMS:
    fid, num, prod = f[0], f[1], f[2]
    if prod in ("HO3","HO6"): blk[f"DOC-FORM-{fid}"] = content.property_form(fid)
    elif prod == "CPROP": blk[f"DOC-FORM-{fid}"] = content.cp_form(fid)
    elif prod == "PAUTO": blk[f"DOC-FORM-{fid}"] = content.pa_form(fid)
    elif prod == "GL": blk[f"DOC-FORM-{fid}"] = content.gl_form()
    else: blk[f"DOC-FORM-{fid}"] = content.wc_form()
for e in ref.ENDORSEMENTS: blk[f"DOC-END-{e[2]}"] = content.endorsement(e)
for no, title, B, F in content.sops(): blk[f"DOC-{no}"] = (title, B, F)
for cid in ref.CAT_BULLETINS: blk[f"DOC-{ref.CAT_BULLETINS[cid]['no']}"] = content.cat_bulletin(cid)
cat = []
for r in man.itertuples():
    b = blk.get(r.doc_id)
    cat.append(dict(doc_id=r.doc_id, file_path=r.file_path, doc_type=r.doc_type, title=r.title, form_number=r.form_number, product_code=r.product_code, edition_date=r.edition_date,
                    policy_id=r.policy_id, claim_id=r.claim_id, pages=r.pages, is_scanned=r.is_scanned, description=DESC[r.doc_type],
                    sections=" | ".join(secs(b[1])) if b else "", sample_questions=" | ".join(facts_by.get(r.doc_id, [])[:3]), chunking_strategy=STRAT[r.doc_type]))
pd.DataFrame(cat).to_csv(f"{O}/docs/doc_catalog.csv", index=False)
# chunks
def words(s): return len(s.split())
chunks = []
for did, (title, B, F) in blk.items():
    m = man.set_index("doc_id").loc[did]; head = B[0][1].replace("\n", " - "); cur = None; parts = []
    def flush():
        if cur is None: return
        body = "\n".join(parts); sid = re.match(r"(SECTION [\w.]+|PART [A-Z]+|GENERAL SECTION|GENERAL PROVISIONS|PROVISIONS|[0-9]+\.|Special handling)", cur)
        units = [body] if words(body) <= 350 else parts
        for j, u in enumerate(units):
            sub = re.match(r"^\(?([0-9]+\.[0-9]+|[A-Z]\.[0-9]+|[0-9]+\.[a-z]|[A-Z]\.|[0-9]+\.)", u)
            chunks.append(dict(chunk_id=f"{did}::{len(chunks)+1:04d}", doc_id=did, doc_type=m.doc_type, form_number=m.form_number, product_code=m.product_code, edition_date=m.edition_date,
                               section_title=cur, sub_clause=(sub.group(1) if (sub and len(units) > 1) else None),
                               text=f"[{head}] [{cur}]\n{u}", token_estimate=int(words(u) * 1.35), file_path=m.file_path))
    for k, x in B[1:]:
        if k == "h2": flush(); cur = x; parts = []
        elif k == "p":
            if cur is None: cur = "Introduction"
            parts.append(x)
        elif k == "ul": parts.extend(x)
        elif k == "table": parts.append("; ".join(" / ".join(map(str, row)) for row in x))
    flush()
for r in man[man.doc_type.isin(["CLAIM_LETTER_DENIAL","CLAIM_LETTER_ACK"])].itertuples():
    t = " ".join(subprocess.run(["pdftotext", f"{O}/{r.file_path}", "-"], capture_output=True, text=True).stdout.split())
    t = t.replace(ref.DISCLAIMER, "").strip()
    chunks.append(dict(chunk_id=f"{r.doc_id}::0001", doc_id=r.doc_id, doc_type=r.doc_type, form_number=None, product_code=r.product_code, edition_date=r.edition_date, section_title="Letter",
                       sub_clause=None, text=t, token_estimate=int(words(t) * 1.35), file_path=r.file_path, claim_id=int(r.claim_id)))
with open(f"{O}/rag/chunks.jsonl", "w") as fh:
    for c in chunks: fh.write(json.dumps({k: (None if (isinstance(v, float) and np.isnan(v)) else v) for k, v in c.items()}) + "\n")
cdf = pd.DataFrame(chunks); print("chunks", len(cdf), cdf.groupby("doc_type").size().to_dict(), "max tokens", cdf.token_estimate.max())
# mini eval (doc facts) for retrieval testing
ev = [dict(question=f["q"], expected_answer=f["a"], source_doc_id=f["doc_id"], source_section=f["section"]) for f in fact]
pd.DataFrame(ev).to_csv(f"{O}/rag/retrieval_test_questions.csv", index=False)
json.dump({k: len(v) for k, v in T.items()}, open(f"{O}/gold/row_counts.json", "w"), indent=1)
print({k: len(v) for k, v in T.items()})
