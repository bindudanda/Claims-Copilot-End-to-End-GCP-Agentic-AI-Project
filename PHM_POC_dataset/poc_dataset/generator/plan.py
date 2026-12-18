"""Pick showcase claims for the golden eval set and decide which declarations/letters get PDFs."""
import json, random, pandas as pd, numpy as np
D = "/home/claude/poc/out/_clean/"; W = "/home/claude/poc/work/"
R = random.Random(7)
t = {k: pd.read_parquet(f"{D}{k}.parquet") for k in ["claim","claim_coverage","policy","policy_endorsement","adjuster"]}
c = t["claim"].merge(t["policy"][["policy_id","product_code","form_id","insured_id","effective_date","expiration_date"]], on="policy_id")
ncc = t["claim_coverage"].groupby("claim_id").size().rename("ncc"); c = c.join(ncc, on="claim_id")
cc1 = t["claim_coverage"].drop_duplicates("claim_id").set_index("claim_id")
c = c.join(cc1[["coverage_code","coverage_decision","decision_reason_code","deductible_applied","limit_applied","payable_amount","form_reference"]], on="claim_id")
end = t["policy_endorsement"].groupby("policy_id").endorsement_code.apply(set)
c["endos"] = c.policy_id.map(end).apply(lambda s: s if isinstance(s, set) else set())
auth = t["adjuster"].set_index("adjuster_id").authority_limit; c["auth"] = c.assigned_adjuster_id.map(auth)
used = set()
def pick(mask, n, tag):
    pool = [i for i in c[mask].claim_id.tolist() if i not in used]
    R.shuffle(pool); sel = pool[:n]
    if len(sel) < n: print("WARN short", tag, len(sel), n)
    used.update(sel); return [(tag, i) for i in sel]
closed = c.claim_status == "CLOSED"; final = closed & (c.coverage_decision != "PENDING"); one = c.ncc == 1
HO = c.product_code.isin(["HO3","HO6"])
sel = {}
sel["combined"] = (pick(final & HO & (c.decision_reason_code=="FLOOD_EXCLUSION"), 4, "flood_excl") + pick(final & HO & (c.decision_reason_code=="SEEPAGE_EXCLUSION"), 4, "seepage_excl")
  + pick(final & HO & (c.decision_reason_code=="WATER_BACKUP_EXCLUSION"), 4, "backup_excl") + pick(final & HO & (c.peril_code=="WATER_BACKUP") & (c.coverage_decision=="COVERED") & (c.payable_amount>0), 3, "wbu_covered")
  + pick(final & (c.decision_reason_code=="EARTH_MOVEMENT_EXCLUSION"), 3, "sinkhole_excl") + pick(final & (c.peril_code=="SINKHOLE") & (c.coverage_decision=="COVERED"), 2, "sinkhole_covered")
  + pick(final & HO & (c.peril_code=="WIND_HURRICANE") & (c.coverage_decision=="COVERED") & (c.payable_amount>0), 4, "hurricane_ded")
  + pick(final & HO & (c.coverage_decision=="BELOW_DEDUCTIBLE"), 4, "below_ded") + pick(final & HO & (c.peril_code=="MOLD") & (c.coverage_decision=="COVERED") & (c.gross_loss_estimate > c.limit_applied.fillna(9e9) + 1) & one, 3, "mold_cap")
  + pick(final & (c.peril_code=="GLASS") & (c.coverage_decision=="COVERED"), 2, "glass") + pick(final & (c.decision_reason_code=="NO_COVERAGE_ON_POLICY"), 3, "auto_no_cov")
  + pick(final & (c.decision_reason_code=="EQUIP_BREAKDOWN_EXCLUSION"), 2, "equip_excl") + pick(final & (c.product_code=="CPROP") & c.form_reference.fillna("").str.contains("Section 6.2") & (c.payable_amount>0), 2, "named_storm"))
sel["claim_only"] = pick(c.cat_event_id.isna() & (c.claim_status=="CLOSED") & (c.coverage_decision=="COVERED") & (c.total_paid_indemnity>0), 25, "closed_paid") + pick(c.cat_event_id.isna() & (c.claim_status=="OPEN"), 15, "open")
sel["trick"] = (pick(final & (c.product_code=="PAUTO") & (c.peril_code=="FLOOD") & (c.coverage_decision=="COVERED") & (c.payable_amount>0), 3, "auto_flood")
  + pick(final & (c.peril_code=="CGCC") & (c.coverage_decision=="COVERED") & ~c.endos.apply(lambda s: "SNK" in s), 2, "cgcc")
  + pick(final & HO & (c.peril_code=="WIND_OTHER") & c.cat_event_id.isin(["CAT02","CAT07"]) & (c.coverage_decision=="COVERED") & (c.payable_amount>0), 3, "ts_wind")
  + pick(final & (c.decision_reason_code=="LOSS_OUTSIDE_POLICY_PERIOD") & HO, 3, "outside_period")
  + pick(final & HO & (c.peril_code=="FLOOD") & c.endos.apply(lambda s: "WBU" in s), 3, "flood_with_wbu"))
nocat = c.cat_event_id.isna(); op = c.claim_status.isin(["OPEN","REOPENED"])
sel["escalate"] = (pick(nocat & op & (c.attorney_rep_flag=="Y") & (c.litigation_flag=="N"), 3, "attorney") + pick(nocat & op & (c.public_adjuster_flag=="Y"), 2, "public_adj")
  + pick(nocat & op & (c.fraud_score>=0.8), 2, "fraud") + pick(nocat & op & (c.litigation_flag=="Y"), 2, "litigation")
  + pick(nocat & op & (c.total_incurred > c.auth) & (c.attorney_rep_flag=="N") & (c.public_adjuster_flag=="N") & (c.fraud_score<0.8), 2, "authority")
  + pick(nocat & (c.claim_status=="REOPENED") & (c.attorney_rep_flag=="N") & (c.fraud_score<0.8) & (c.public_adjuster_flag=="N"), 1, "reopened")
  + pick(nocat & (c.claim_status=="OPEN") & (c.attorney_rep_flag=="N") & (c.public_adjuster_flag=="N") & (c.litigation_flag=="N") & (c.fraud_score<0.5)
         & (c.total_incurred < 0.5*c.auth) & (c.siu_adjuster_id.isna()), 3, "control"))
sel["multihop"] = (pick(final & HO & one & (c.peril_code=="WIND_HURRICANE") & (c.coverage_decision=="COVERED") & (c.payable_amount>0) & ~c.endos.apply(lambda s: "HU5" in s), 2, "hurr_math")
  + pick(final & (c.product_code=="HO3") & one & (c.peril_code=="WIND_HURRICANE") & (c.coverage_decision=="COVERED") & (c.payable_amount>0) & c.endos.apply(lambda s: "HU5" in s), 1, "hurr_math_hu5")
  + pick(final & HO & (c.peril_code=="WIND_HURRICANE") & c.form_id.isin(["F01","F03"]) & ((pd.to_datetime(c.report_date)-pd.to_datetime(c.loss_date)).dt.days>365) & (c.coverage_decision=="COVERED"), 1, "late_ok_2019")
  + pick(final & (c.decision_reason_code=="LATE_NOTICE"), 1, "late_denied")
  + pick(final & (c.product_code=="CPROP") & one & c.form_reference.fillna("").str.contains("coinsurance") & (c.payable_amount>0), 2, "coinsurance")
  + pick(final & HO & one & (c.peril_code=="MOLD") & (c.coverage_decision=="COVERED") & c.endos.apply(lambda s: "MLD" in s) & (c.gross_loss_estimate>10000), 1, "mold_mld")
  + pick(final & HO & one & (c.peril_code=="WATER_BACKUP") & (c.coverage_decision=="COVERED") & (c.gross_loss_estimate > c.limit_applied + 1000), 1, "wbu_cap")
  + pick(final & (c.product_code=="PAUTO") & one & (c.peril_code=="COLLISION") & (c.coverage_decision=="COVERED") & (c.payable_amount>0), 1, "auto_ded"))
# fill shortfalls in multihop with more hurricane math
short = 10 - len(sel["multihop"])
if short > 0: sel["multihop"] += pick(final & HO & one & (c.peril_code=="WIND_HURRICANE") & (c.coverage_decision=="COVERED") & (c.payable_amount>0), short, "hurr_math")
eval_claims = sorted({i for v in sel.values() for _, i in v})
eval_pols = sorted(set(c.set_index("claim_id").loc[eval_claims].policy_id.astype(int)))
allpol = t["policy"].policy_id.tolist(); R.shuffle(allpol)
decl = eval_pols + [p for p in allpol if p not in set(eval_pols)][: 500 - len(eval_pols)]
rest = [p for p in allpol if p not in set(decl)]; decl_scan = rest[:30]
den = c[c.coverage_decision.isin(["DENIED","EXCLUDED"]) & closed]
den_ids = [i for i in eval_claims if i in set(den.claim_id)]
pool = [i for i in den.claim_id.tolist() if i not in set(den_ids)]; R.shuffle(pool); denial = den_ids + pool[: 120 - len(den_ids)]
rorpool = c[((c.attorney_rep_flag=="Y") | c.siu_adjuster_id.notna()) & ~c.claim_id.isin(denial)]
ror_eval = [i for _, i in sel["escalate"] if i in set(rorpool.claim_id)]
p2 = [i for i in rorpool.claim_id.tolist() if i not in set(ror_eval)]; R.shuffle(p2); ror = ror_eval + p2[: 80 - len(ror_eval)]
ackpool = [i for i in c.claim_id.tolist() if i not in set(denial) | set(ror)]; R.shuffle(ackpool)
ack_eval = [i for _, i in sel["claim_only"]][:20]; ack = ack_eval + [i for i in ackpool if i not in set(ack_eval)][: 100 - len(ack_eval)]
scan_letters = [i for i in c[c.coverage_decision.isin(["DENIED","EXCLUDED"])].claim_id.tolist() if i not in set(denial)][:20]
plan = dict(sel={k: v for k, v in sel.items()}, eval_claims=eval_claims, decl=decl, decl_scan=decl_scan, denial=denial, ror=ror, ack=ack, scan_letters=scan_letters)
json.dump(plan, open(W + "plan.json", "w"))
print({k: len(v) for k, v in sel.items()}, len(eval_claims), len(decl), len(denial), len(ror), len(ack))
