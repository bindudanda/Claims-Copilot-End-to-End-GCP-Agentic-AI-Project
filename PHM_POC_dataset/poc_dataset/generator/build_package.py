"""Assemble the student package: raw (dirty) CSVs + CDC, clean parquet, SQLite DB, DDL (Postgres + Azure SQL),
data dictionary, ERD, data-quality answer key."""
import os, sys, json, random, sqlite3, subprocess, shutil
import pandas as pd, numpy as np
from datetime import date, timedelta
sys.path.insert(0, os.path.dirname(__file__))
import ref
CL = "/home/claude/poc/out/_clean/"; OUT = "/home/claude/poc/out/claims_dataset"; W = "/home/claude/poc/work/"
R = random.Random(2026); rng = np.random.default_rng(2026)
for d in ["raw/csv", "raw/cdc", "clean/parquet", "sql", "docs_meta"]: os.makedirs(f"{OUT}/{d}", exist_ok=True)
ORDER = ["fl_county","product","coverage_type","peril","policy_form","catastrophe_event","agency","agent","adjuster","insured","policy","risk_location","vehicle",
         "policy_coverage","policy_endorsement","premium_transaction","claim","claim_coverage","claim_reserve","claim_payment","claim_status_history","claim_note",
         "claim_party","document","claim_document","fraud_flag","subrogation"]
T = {k: pd.read_parquet(f"{CL}{k}.parquet") for k in ORDER if k != "document"}
man = pd.read_csv(f"{OUT}/docs/doc_manifest.csv")
T["document"] = man.rename(columns={"file_path": "file_path"})
PK = {"fl_county":"county_fips","product":"product_code","coverage_type":"coverage_code","peril":"peril_code","policy_form":"form_id","catastrophe_event":"cat_event_id","agency":"agency_id",
      "agent":"agent_id","adjuster":"adjuster_id","insured":"insured_id","policy":"policy_id","risk_location":"location_id","vehicle":"vehicle_id","policy_coverage":"policy_coverage_id",
      "policy_endorsement":"endorsement_id","premium_transaction":"premium_txn_id","document":"doc_id","claim":"claim_id","claim_coverage":"claim_coverage_id","claim_reserve":"reserve_id",
      "claim_payment":"payment_id","claim_status_history":"status_history_id","claim_note":"note_id","claim_party":"party_id","claim_document":"claim_document_id","fraud_flag":"fraud_flag_id","subrogation":"subrogation_id"}
FK = {"agency": [("county_fips","fl_county")], "agent": [("agency_id","agency")], "adjuster": [("supervisor_id","adjuster")], "insured": [("county_fips","fl_county")],
      "policy": [("insured_id","insured"),("agent_id","agent"),("product_code","product"),("form_id","policy_form"),("renewal_of_policy_id","policy"),("county_fips","fl_county")],
      "risk_location": [("policy_id","policy"),("county_fips","fl_county")], "vehicle": [("policy_id","policy")], "policy_coverage": [("policy_id","policy"),("coverage_code","coverage_type")],
      "policy_endorsement": [("policy_id","policy"),("form_id","policy_form")], "premium_transaction": [("policy_id","policy"),("endorsement_id","policy_endorsement")],
      "document": [("policy_id","policy"),("claim_id","claim"),("cat_event_id","catastrophe_event")],
      "claim": [("policy_id","policy"),("peril_code","peril"),("cat_event_id","catastrophe_event"),("loss_location_id","risk_location"),("vehicle_id","vehicle"),("assigned_adjuster_id","adjuster"),("siu_adjuster_id","adjuster")],
      "claim_coverage": [("claim_id","claim"),("policy_coverage_id","policy_coverage"),("coverage_code","coverage_type")],
      "claim_reserve": [("claim_id","claim"),("claim_coverage_id","claim_coverage"),("set_by_adjuster_id","adjuster")],
      "claim_payment": [("claim_id","claim"),("claim_coverage_id","claim_coverage"),("approved_by_adjuster_id","adjuster")],
      "claim_status_history": [("claim_id","claim"),("changed_by_adjuster_id","adjuster")], "claim_note": [("claim_id","claim"),("adjuster_id","adjuster")],
      "claim_party": [("claim_id","claim")], "claim_document": [("claim_id","claim"),("doc_id","document")], "fraud_flag": [("claim_id","claim")], "subrogation": [("claim_id","claim")]}
# document table: claim_id/policy_id columns as nullable ints
T["document"]["policy_id"] = T["document"]["policy_id"].astype("Int64"); T["document"]["claim_id"] = T["document"]["claim_id"].astype("Int64")
INTS = {"renewal_of_policy_id","supervisor_id","loss_location_id","vehicle_id","siu_adjuster_id","policy_coverage_id","endorsement_id","claim_id","policy_id","claim_coverage_id","changed_by_adjuster_id"}
DATES = {"appointed_date","hire_date","date_of_birth","created_date","effective_date","expiration_date","cancel_date","txn_date","loss_date","report_date","closed_date","change_date",
         "payment_date","status_date","flagged_date","opened_date","document_date","start_date","end_date","edition_date","use_from","use_to"}
for k, df in T.items():
    for c in df.columns:
        if c in INTS and df[c].dtype != "int64": df[c] = pd.to_numeric(df[c], errors="coerce").astype("Int64")
        if c in DATES: df[c] = pd.to_datetime(df[c], errors="coerce").dt.date
    if k == "claim_status_history": df["changed_by_adjuster_id"] = df["changed_by_adjuster_id"].astype("Int64")
# ------------- SQL types
MONEY = {"authority_limit","written_premium","aop_deductible","limit_amount","deductible_amount","premium","added_premium","amount","gross_loss_estimate","total_paid_indemnity",
         "total_paid_expense","outstanding_reserve","total_incurred","loss_amount","deductible_applied","limit_applied","payable_amount","change_amount","reserve_balance","demand_amount",
         "recovered_amount","deductible_recovered_to_insured","replacement_value"}
def sqltype(k, c, s, dialect):
    if c in DATES: return "DATE"
    if c in ("created_ts","note_ts"): return "TIMESTAMP" if dialect == "pg" else "DATETIME2"
    if c in MONEY: return "NUMERIC(14,2)"
    if c in ("fraud_score",): return "NUMERIC(5,3)"
    if c.endswith("_pct") or c in ("distance_to_coast_miles","file_size_kb"): return "NUMERIC(8,2)"
    if pd.api.types.is_integer_dtype(s): return "BIGINT" if c.endswith("_id") and k in ("claim_reserve","claim_status_history","claim_note","premium_transaction","policy_coverage") and c == PK[k] else "INTEGER"
    if pd.api.types.is_float_dtype(s): return "NUMERIC(14,2)"
    n = int(s.dropna().astype(str).str.len().max() or 1)
    if c == "note_text": return "TEXT" if dialect == "pg" else "NVARCHAR(MAX)"
    size = 1 if n == 1 and c.endswith("_flag") else min(4000, max(8, int(np.ceil(n * 1.3 / 10) * 10)))
    return f"VARCHAR({size})" if dialect == "pg" else f"NVARCHAR({size})"
def ddl(dialect):
    out = [f"-- Palmetto Harbor Mutual synthetic claims database ({'PostgreSQL' if dialect=='pg' else 'Azure SQL / SQL Server'})", "-- 27 tables. Fictional data for training only.", ""]
    if dialect == "pg": out += ["CREATE SCHEMA IF NOT EXISTS phm;", "SET search_path TO phm;", ""]
    for k in ORDER:
        df = T[k]; cols = []
        for c in df.columns:
            nn = " NOT NULL" if c == PK[k] or (df[c].notna().all() and c in ("policy_id","claim_id") and k not in ("document",)) else ""
            cols.append(f"    {c} {sqltype(k, c, df[c], dialect)}{nn}")
        cols.append(f"    CONSTRAINT pk_{k} PRIMARY KEY ({PK[k]})")
        out.append(f"CREATE TABLE {k} (\n" + ",\n".join(cols) + "\n);\n")
    for k in ORDER:
        for c, rt in FK.get(k, []):
            out.append(f"ALTER TABLE {k} ADD CONSTRAINT fk_{k}_{c} FOREIGN KEY ({c}) REFERENCES {rt} ({PK[rt]});")
    out.append("")
    for k in ORDER:
        for c, rt in FK.get(k, []):
            out.append(f"CREATE INDEX ix_{k}_{c} ON {k} ({c});")
    return "\n".join(out) + "\n"
open(f"{OUT}/sql/schema_postgres.sql", "w").write(ddl("pg")); open(f"{OUT}/sql/schema_azuresql.sql", "w").write(ddl("az"))
# ------------- clean parquet + SQLite
for k in ORDER: T[k].to_parquet(f"{OUT}/clean/parquet/{k}.parquet", index=False)
dbp = f"{OUT}/clean/claims.db"
if os.path.exists(dbp): os.remove(dbp)
con = sqlite3.connect(dbp); con.execute("PRAGMA foreign_keys=OFF")
for k in ORDER:
    df = T[k]; cols = []
    for c in df.columns:
        t = sqltype(k, c, df[c], "pg").replace("TIMESTAMP", "TEXT").replace("DATE", "TEXT")
        cols.append(f"{c} {t}" + (" PRIMARY KEY" if c == PK[k] else ""))
    for c, rt in FK.get(k, []): cols.append(f"FOREIGN KEY ({c}) REFERENCES {rt}({PK[rt]})")
    con.execute(f"CREATE TABLE {k} ({', '.join(cols)})")
for k in ORDER:
    df = T[k].copy()
    for c in df.columns:
        if c in DATES: df[c] = df[c].astype(str).replace({"None": None, "NaT": None})
    df = df.astype(object).where(df.notna(), None)
    con.executemany(f"INSERT INTO {k} VALUES ({','.join('?'*len(df.columns))})", df.itertuples(index=False, name=None))
for k in ORDER:
    for c, rt in FK.get(k, []): con.execute(f"CREATE INDEX ix_{k}_{c} ON {k}({c})")
con.commit(); fkerr = con.execute("PRAGMA foreign_key_check").fetchall(); print("FK sample", fkerr[:5], pd.Series([e[0] for e in fkerr]).value_counts().to_dict() if fkerr else {}); con.execute("VACUUM"); con.close()
print("sqlite fk violations:", len(fkerr))
# ------------- raw (dirty) CSVs + answer key
DQ = []
def dq(t, key, col, issue, detail=""): DQ.append(dict(table_name=t, record_key=key, column_name=col, issue_type=issue, detail=detail))
raw = {k: T[k].copy() for k in ORDER}
for k in raw:
    for c in raw[k].columns:
        if c in DATES: raw[k][c] = raw[k][c].astype(str).replace({"None": "", "NaT": ""})
def idx(df, frac): return rng.choice(len(df), size=max(1, int(len(df) * frac)), replace=False)
ins = raw["insured"]
for i in idx(ins, .05):
    d = "".join(ch for ch in ins.at[i, "phone"] if ch.isdigit()); ins.at[i, "phone"] = R.choice([d, f"{d[:3]}-{d[3:6]}-{d[6:]}", f"+1 {d[:3]}.{d[3:6]}.{d[6:]}"]); dq("insured", ins.at[i, "insured_id"], "phone", "INCONSISTENT_FORMAT")
for i in idx(ins, .01): ins.at[i, "email"] = ins.at[i, "email"].replace("@", " at "); dq("insured", ins.at[i, "insured_id"], "email", "INVALID_EMAIL")
ind = ins.index[ins.insured_type == "INDIVIDUAL"].to_numpy()
for i in rng.choice(ind, int(len(ind) * .02), replace=False): ins.at[i, "date_of_birth"] = ""; dq("insured", ins.at[i, "insured_id"], "date_of_birth", "MISSING_VALUE")
for i in rng.choice(ind, int(len(ind) * .03), replace=False):
    v = ins.at[i, "date_of_birth"]
    if v: y, mth, d = v.split("-"); ins.at[i, "date_of_birth"] = f"{mth}/{d}/{y}"; dq("insured", ins.at[i, "insured_id"], "date_of_birth", "MIXED_DATE_FORMAT")
for i in idx(ins, .03):
    ins.at[i, "last_name"] = R.choice([f"  {ins.at[i, 'last_name']}", str(ins.at[i, "last_name"]).upper(), f"{ins.at[i, 'last_name']} "]); dq("insured", ins.at[i, "insured_id"], "last_name", "WHITESPACE_OR_CASE")
dup = ins.iloc[idx(ins, .015)].copy()
for r in dup.itertuples(): dq("insured", r.insured_id, "*", "DUPLICATE_ROW", "exact duplicate of an existing insured row")
raw["insured"] = pd.concat([ins, dup]).sample(frac=1, random_state=1)
po = raw["policy"]
for i in idx(po, .02):
    v = po.at[i, "effective_date"]; y, mth, d = v.split("-"); po.at[i, "effective_date"] = f"{mth}/{d}/{y}"; dq("policy", po.at[i, "policy_id"], "effective_date", "MIXED_DATE_FORMAT")
for i in idx(po, .02): po.at[i, "policy_status"] = R.choice([po.at[i, "policy_status"].lower(), po.at[i, "policy_status"] + "  ", po.at[i, "policy_status"].title()]); dq("policy", po.at[i, "policy_id"], "policy_status", "WHITESPACE_OR_CASE")
for i in idx(po, .005): po.at[i, "written_premium"] = np.nan; dq("policy", po.at[i, "policy_id"], "written_premium", "MISSING_VALUE")
dup = po.iloc[idx(po, .005)].copy()
for r in dup.itertuples(): dq("policy", r.policy_id, "*", "DUPLICATE_ROW")
raw["policy"] = pd.concat([po, dup]).sample(frac=1, random_state=2)
plan = json.load(open(W + "plan.json")); protect = set(plan["eval_claims"])
cl = raw["claim"]; okc = cl.index[~cl.claim_id.isin(protect)].to_numpy()
def cidx(frac): return rng.choice(okc, size=int(len(cl) * frac), replace=False)
for i in cidx(.003): cl.at[i, "policy_id"] = 9000000 + R.randint(1, 99999); dq("claim", cl.at[i, "claim_id"], "policy_id", "ORPHAN_FOREIGN_KEY", "policy does not exist")
for i in cidx(.002): cl.at[i, "gross_loss_estimate"] = -abs(cl.at[i, "gross_loss_estimate"]); dq("claim", cl.at[i, "claim_id"], "gross_loss_estimate", "NEGATIVE_AMOUNT")
for i in cidx(.003):
    if cl.at[i, "loss_date"] != cl.at[i, "report_date"]:
        a, b = cl.at[i, "loss_date"], cl.at[i, "report_date"]; cl.at[i, "loss_date"], cl.at[i, "report_date"] = b, a; dq("claim", cl.at[i, "claim_id"], "report_date", "REPORT_BEFORE_LOSS", "dates swapped")
for i in cidx(.003): cl.at[i, "report_date"] = ""; dq("claim", cl.at[i, "claim_id"], "report_date", "MISSING_VALUE")
for i in cidx(.02): cl.at[i, "claim_status"] = R.choice([cl.at[i, "claim_status"].lower(), " " + cl.at[i, "claim_status"], cl.at[i, "claim_status"].title()]); dq("claim", cl.at[i, "claim_id"], "claim_status", "WHITESPACE_OR_CASE")
for i in cidx(.02):
    if cl.at[i, "loss_date"]: cl.at[i, "loss_date"] = cl.at[i, "loss_date"] + "T00:00:00"; dq("claim", cl.at[i, "claim_id"], "loss_date", "MIXED_DATE_FORMAT")
for i in cidx(.003): cl.at[i, "peril_code"] = R.choice(["WATER", "WIND", "Hurricane", "UNKNOWN"]); dq("claim", cl.at[i, "claim_id"], "peril_code", "INVALID_CODE")
dup = cl.loc[cidx(.005)].copy()
for r in dup.itertuples(): dq("claim", r.claim_id, "*", "DUPLICATE_ROW")
raw["claim"] = pd.concat([cl, dup]).sample(frac=1, random_state=3)
pa = raw["claim_payment"]; pa["amount"] = pa["amount"].astype(object)
okp = pa.index[~pa.claim_id.isin(protect)].to_numpy()
for i in rng.choice(okp, int(len(pa) * .002), replace=False): pa.at[i, "amount"] = -abs(float(pa.at[i, "amount"])); dq("claim_payment", pa.at[i, "payment_id"], "amount", "NEGATIVE_AMOUNT", "negative amount on a non-voided payment")
for i in rng.choice(okp, int(len(pa) * .01), replace=False): pa.at[i, "amount"] = f"${float(pa.at[i, 'amount']):,.2f}"; dq("claim_payment", pa.at[i, "payment_id"], "amount", "AMOUNT_AS_TEXT")
dup = pa.loc[rng.choice(okp, int(len(pa) * .004), replace=False)].copy()
for r in dup.itertuples(): dq("claim_payment", r.payment_id, "*", "DUPLICATE_ROW")
raw["claim_payment"] = pd.concat([pa, dup]).sample(frac=1, random_state=4)
no = raw["claim_note"]; okn = no.index[~no.claim_id.isin(protect)].to_numpy()
ssn = T["insured"].set_index("insured_id").ssn; cl_ins = T["claim"].set_index("claim_id").policy_id.map(T["policy"].set_index("policy_id").insured_id)
for i in rng.choice(okn, int(len(no) * .005), replace=False):
    s = ssn.get(cl_ins.get(no.at[i, "claim_id"])); s = s if isinstance(s, str) else f"9{R.randint(10,99)}-{R.randint(10,99)}-{R.randint(1000,9999)}"
    no.at[i, "note_text"] = no.at[i, "note_text"] + f" Verified caller identity with SSN {s} and DOB on file."; dq("claim_note", no.at[i, "note_id"], "note_text", "PII_IN_FREE_TEXT", "SSN written in note")
for k in ORDER: raw[k].to_csv(f"{OUT}/raw/csv/{k}.csv", index=False)
dqdf = pd.DataFrame(DQ); dqdf.to_csv(f"{OUT}/docs_meta/data_quality_answer_key.csv", index=False)
print("dq issues", len(dqdf), dqdf.issue_type.value_counts().to_dict())
# ------------- CDC (day 1-3 after snapshot)
asof = date(2026, 6, 30); maxc = int(T["claim"].claim_id.max()); maxp = int(T["claim_payment"].payment_id.max()); maxs = int(T["claim_status_history"].status_history_id.max())
maxpol = int(T["policy"].policy_id.max())
openc = T["claim"][(T["claim"].claim_status == "OPEN") & ~T["claim"].claim_id.isin(protect)]
activep = T["policy"][(T["policy"].policy_status == "ACTIVE")]
lsn = 0; used = set()
for day in (1, 2, 3):
    dt = asof + timedelta(days=day); D_ = f"{OUT}/raw/cdc/day{day}_{dt}"; os.makedirs(D_, exist_ok=True)
    def stamp(df, op):
        global lsn
        df = df.copy(); n = len(df); df.insert(0, "op", op); df.insert(1, "change_ts", [f"{dt} {R.randint(6,22):02d}:{R.randint(0,59):02d}:{R.randint(0,59):02d}" for _ in range(n)])
        df.insert(2, "lsn", range(lsn + 1, lsn + n + 1)); lsn += n; return df
    # new claims
    tmpl = T["claim"].sample(300, random_state=day).copy(); pols = activep.sample(300, random_state=10 + day)
    tmpl["claim_id"] = range(maxc + 1, maxc + 301); maxc += 300; tmpl["claim_number"] = [f"CLM-{i:07d}" for i in tmpl.claim_id]
    tmpl["policy_id"] = pols.policy_id.to_numpy(); tmpl["loss_date"] = [dt - timedelta(days=R.randint(0, 6)) for _ in range(300)]; tmpl["report_date"] = dt
    for c_ in ("closed_date","closure_reason","denial_reason_code","cat_event_id","siu_adjuster_id","loss_location_id","vehicle_id"): tmpl[c_] = None
    tmpl["claim_status"] = "OPEN"; tmpl["reopened_flag"] = "N"; tmpl["total_paid_indemnity"] = 0.0; tmpl["total_paid_expense"] = 0.0
    tmpl["outstanding_reserve"] = tmpl.gross_loss_estimate; tmpl["total_incurred"] = tmpl.gross_loss_estimate; tmpl["created_ts"] = f"{dt} 10:00:00"
    ins_c = stamp(tmpl, "I")
    # updates: close some open claims (pay remaining reserve)
    upd = openc[~openc.claim_id.isin(used)].sample(400, random_state=20 + day).copy(); used.update(upd.claim_id)
    newpay = []
    for r in upd.itertuples():
        amt = float(r.outstanding_reserve)
        if amt > 0:
            maxp += 1; newpay.append(dict(payment_id=maxp, claim_id=r.claim_id, claim_coverage_id=int(T["claim_coverage"].query(f"claim_id=={r.claim_id}").claim_coverage_id.iat[0]),
                                          payment_type="INDEMNITY", payment_date=dt, payee_name="Final settlement", amount=round(amt, 2), check_number=f"{7000000+maxp}", payment_method="ACH",
                                          approved_by_adjuster_id=r.assigned_adjuster_id, payment_status="ISSUED"))
    upd["total_paid_indemnity"] = upd.total_paid_indemnity + upd.outstanding_reserve; upd["outstanding_reserve"] = 0.0; upd["claim_status"] = "CLOSED"; upd["closure_reason"] = "CLOSED_PAID"; upd["closed_date"] = dt
    upd_c = stamp(upd, "U")
    # deletes: duplicate test claims created by mistake (delete the newest inserts of the day before)
    dele = stamp(T["claim"].iloc[0:0].copy(), "D")
    if day > 1: dele = stamp(prev_ins.head(5)[[c for c in T["claim"].columns]], "D")
    prev_ins = tmpl
    pd.concat([ins_c, upd_c, dele]).to_csv(f"{D_}/claim_changes.csv", index=False)
    stamp(pd.DataFrame(newpay), "I").to_csv(f"{D_}/claim_payment_changes.csv", index=False)
    sh = [dict(claim_id=c_, status="FNOL_RECEIVED", status_date=dt, changed_by_adjuster_id=int(a_)) for c_, a_ in zip(tmpl.claim_id, tmpl.assigned_adjuster_id)] + \
         [dict(claim_id=c_, status="CLOSED", status_date=dt, changed_by_adjuster_id=int(a_)) for c_, a_ in zip(upd.claim_id, upd.assigned_adjuster_id)]
    shd = pd.DataFrame(sh); shd.insert(0, "status_history_id", range(maxs + 1, maxs + len(shd) + 1)); maxs += len(shd)
    stamp(shd, "I").to_csv(f"{D_}/claim_status_history_changes.csv", index=False)
    # policy: new business + cancellations
    nb = activep.sample(100, random_state=30 + day).copy(); nb["policy_id"] = range(maxpol + 1, maxpol + 101); maxpol += 100
    nb["policy_number"] = [f"PHM-{p}-{i:07d}-01" for p, i in zip(nb.product_code, nb.policy_id)]; nb["effective_date"] = dt; nb["renewal_of_policy_id"] = None
    nb["expiration_date"] = [dt.replace(year=dt.year + 1) if m == 12 else date(2027, 1, dt.day) for m in nb.term_months]
    can = activep.sample(20, random_state=40 + day).copy(); can["policy_status"] = "CANCELLED"; can["cancel_date"] = dt; can["cancel_reason"] = "INSURED_REQUEST"
    pd.concat([stamp(nb, "I"), stamp(can, "U")]).to_csv(f"{D_}/policy_changes.csv", index=False)
    iu = T["insured"].sample(50, random_state=50 + day).copy(); iu["phone"] = [f"(407) 555-{R.randint(100,199):04d}" for _ in range(50)]; iu["mailing_address"] = [f"{R.randint(100,9999)} {R.choice(['Oak','Palm','Lake','Bay','Pine'])} {R.choice(['St','Ave','Dr','Ct'])}" for _ in range(50)]
    stamp(iu, "U").to_csv(f"{D_}/insured_changes.csv", index=False)
print("cdc done, lsn", lsn)
# ------------- data dictionary
TD = {"fl_county":"Florida counties with region, coastal flag and hurricane zone (1 = highest risk).","product":"Insurance products sold (6).","coverage_type":"Coverage codes per product, incl. endorsement coverages.",
      "peril":"Causes of loss.","policy_form":"Base policy forms (by edition) and endorsements, with the PDF path.","catastrophe_event":"Fictional CAT events (hurricanes, storms, hail).",
      "agency":"Independent agencies.","agent":"Licensed agents; belong to an agency.","adjuster":"Claims staff with type and authority limit; supervisor_id is a self reference.",
      "insured":"Policyholders (individuals and businesses). Contains fake PII (SSN 9xx, DOB, phone 555) for masking practice.","policy":"One row per policy term; renewals link to the prior term via renewal_of_policy_id.",
      "risk_location":"Insured property locations (HO3, HO6, CPROP).","vehicle":"Covered autos (PAUTO).","policy_coverage":"Coverages, limits and deductibles on each policy term.",
      "policy_endorsement":"Endorsements attached to a policy term.","premium_transaction":"Billing: written premium, endorsements, installment payments, cancellation returns.",
      "document":"Every PDF in docs/ (from doc_manifest.csv).","claim":"Claim header (100,000 claims). Totals reconcile to claim_payment and claim_reserve.",
      "claim_coverage":"Coverage decision per claim and coverage, with deductible, limit, payable amount and the policy section relied on.",
      "claim_reserve":"Reserve change history; reserve_balance is the running balance per claim coverage and reserve type.","claim_payment":"Indemnity and expense payments; VOIDED rows are excluded from totals.",
      "claim_status_history":"Claim lifecycle events.","claim_note":"Adjuster free-text notes (unstructured; good for RAG and PII masking).","claim_party":"People and companies involved in a claim.",
      "claim_document":"Documents linked to a claim; in_package = Y means the PDF is in docs/.","fraud_flag":"Fraud indicators and SIU outcomes.","subrogation":"Recovery efforts against third parties."}
CD = {"county_fips":"5-digit county FIPS code","policy_id":"Policy term identifier","claim_id":"Claim identifier","insured_id":"Policyholder identifier","agent_id":"Agent identifier","agency_id":"Agency identifier",
      "adjuster_id":"Adjuster identifier","form_id":"Policy form / endorsement identifier (policy_form)","product_code":"Product code (HO3, HO6, PAUTO, CPROP, GL, WC)","coverage_code":"Coverage code (coverage_type)",
      "peril_code":"Cause of loss code (peril)","cat_event_id":"Catastrophe event code (CAT01-CAT12)","claim_coverage_id":"Claim coverage line identifier","policy_coverage_id":"Policy coverage identifier",
      "effective_date":"Start date (inclusive)","expiration_date":"End date (exclusive)","loss_date":"Date the loss happened","report_date":"Date the claim was reported (first notice of loss)",
      "claim_status":"OPEN, CLOSED or REOPENED","closure_reason":"CLOSED_PAID, CLOSED_DENIED, CLOSED_BELOW_DEDUCTIBLE or CLOSED_WITHDRAWN","denial_reason_code":"Reason when a claim is denied or excluded",
      "coverage_decision":"COVERED, EXCLUDED, DENIED, BELOW_DEDUCTIBLE or PENDING","form_reference":"Policy section relied on for the decision / deductible","fraud_score":"Model score 0-1; 0.80 or higher requires SIU referral (SOP-06)",
      "total_incurred":"total_paid_indemnity + total_paid_expense + outstanding_reserve","outstanding_reserve":"Open reserve still held","gross_loss_estimate":"Estimated gross loss before deductible and limits",
      "authority_limit":"Max total incurred the adjuster may approve (SOP-06)","aop_deductible":"All Other Perils deductible","hurricane_deductible_pct":"HO hurricane deductible as % of Coverage A",
      "named_storm_deductible_pct":"CPROP named storm deductible as % of Building limit","limit_amount":"Limit of insurance","deductible_amount":"Flat deductible","payable_amount":"Amount owed after deductible, limits and caps",
      "ssn":"FAKE SSN (900-999 area numbers are never issued) - PII","date_of_birth":"Date of birth - PII","fein":"Fake federal employer ID","in_package":"Y if the file is included in docs/","op":"CDC operation I/U/D",
      "replacement_value":"Replacement value of the location (used for 80% coinsurance)","written_premium":"Total written premium for the term"}
rows = []
for k in ORDER:
    for c in T[k].columns:
        fk = [rt for cc, rt in FK.get(k, []) if cc == c]
        nulls = float(T[k][c].isna().mean())
        ex = T[k][c].dropna().astype(str).head(1000)
        rows.append(dict(table_name=k, column_name=c, sql_type=sqltype(k, c, T[k][c], "pg"), is_primary_key="Y" if c == PK[k] else "N", references=f"{fk[0]}.{PK[fk[0]]}" if fk else "",
                         pct_null=round(nulls * 100, 1), example=(ex.iloc[R.randint(0, len(ex)-1)][:60] if len(ex) else ""), description=CD.get(c, c.replace("_", " ").capitalize())))
dd = pd.DataFrame(rows); dd.to_csv(f"{OUT}/docs_meta/data_dictionary.csv", index=False)
md = ["# Data dictionary - Palmetto Harbor Mutual (fictional)", "", f"Snapshot date: {ref.AS_OF}. {len(ORDER)} tables. Row counts are for the clean data.", ""]
for k in ORDER:
    md += [f"## {k}", "", f"{TD[k]}  ", f"Primary key: `{PK[k]}` | Rows: {len(T[k]):,}", "", "| Column | Type | Key | Null % | Description |", "|---|---|---|---|---|"]
    for r in dd[dd.table_name == k].itertuples():
        key = "PK" if r.is_primary_key == "Y" else (f"FK → {r.references}" if r.references else "")
        md.append(f"| {r.column_name} | {r.sql_type} | {key} | {r.pct_null} | {r.description} |")
    md.append("")
open(f"{OUT}/DATA_DICTIONARY.md", "w").write("\n".join(md))
# ------------- ERD (graphviz)
groups = {"Reference": ["fl_county","product","coverage_type","peril","policy_form","catastrophe_event"], "People": ["agency","agent","adjuster","insured"],
          "Policy": ["policy","risk_location","vehicle","policy_coverage","policy_endorsement","premium_transaction"],
          "Claims": ["claim","claim_coverage","claim_reserve","claim_payment","claim_status_history","claim_note","claim_party","claim_document","fraud_flag","subrogation"], "Documents": ["document"]}
gcol = {"Reference": "#eef2f7", "People": "#e8f4ff", "Policy": "#e9f8ef", "Claims": "#fff0f3", "Documents": "#f3efff"}
dot = ['digraph ERD {', 'graph [rankdir=LR, splines=ortho, nodesep=0.35, ranksep=1.1, fontname="Helvetica", bgcolor="white", label="Palmetto Harbor Mutual - claims database ERD (27 tables, fictional)", labelloc=t, fontsize=20];',
       'node [shape=plain, fontname="Helvetica", fontsize=10]; edge [color="#6b7c93", arrowhead=crow, arrowtail=none, dir=both, arrowsize=0.7];']
for g, ts in groups.items():
    dot.append(f'subgraph cluster_{g} {{ label="{g}"; style="rounded,filled"; color="#c9d4e2"; fillcolor="{gcol[g]}"; fontsize=14;')
    for k in ts:
        fkc = {c for c, _ in FK.get(k, [])}
        rowsx = "".join(f'<tr><td align="left" port="{c}">{"<b>" + c + " (PK)</b>" if c == PK[k] else (c + " (FK)" if c in fkc else c)}</td></tr>' for c in T[k].columns if c == PK[k] or c in fkc or len(T[k].columns) <= 8)
        more = len(T[k].columns) - sum(1 for c in T[k].columns if c == PK[k] or c in fkc or len(T[k].columns) <= 8)
        if more > 0: rowsx += f'<tr><td align="left"><i>+ {more} more columns</i></td></tr>'
        dot.append(f'{k} [label=<<table border="0" cellborder="1" cellspacing="0" bgcolor="white"><tr><td bgcolor="#0a2540"><font color="white"><b>{k}</b> ({len(T[k]):,})</font></td></tr>{rowsx}</table>>];')
    dot.append("}")
for k in ORDER:
    for c, rt in FK.get(k, []):
        if rt != k: dot.append(f'{rt} -> {k};')
dot.append("}")
open(f"{W}erd.dot", "w").write("\n".join(dot))
subprocess.run(["dot", "-Tsvg", f"{W}erd.dot", "-o", f"{OUT}/ERD.svg"], check=True); subprocess.run(["dot", "-Tpng", "-Gdpi=110", f"{W}erd.dot", "-o", f"{OUT}/ERD.png"], check=True)
print("done")
