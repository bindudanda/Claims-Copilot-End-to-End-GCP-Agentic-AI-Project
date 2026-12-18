"""Build the 200-question golden eval set + MCP tool test cases from the generated data and documents."""
import os, sys, json, random, subprocess
import pandas as pd, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import ref
CL = "/home/claude/poc/out/_clean/"; OUT = "/home/claude/poc/out/claims_dataset"; W = "/home/claude/poc/work/"
R = random.Random(11)
os.makedirs(f"{OUT}/evals", exist_ok=True)
plan = json.load(open(W + "plan.json")); facts = json.load(open(W + "facts.json"))
T = {k: pd.read_parquet(f"{CL}{k}.parquet") for k in ["claim","claim_coverage","policy","policy_coverage","policy_endorsement","adjuster","insured","claim_payment","catastrophe_event","risk_location","peril","coverage_type","policy_form"]}
claim = T["claim"].set_index("claim_id"); pol = T["policy"].set_index("policy_id"); adj = T["adjuster"].set_index("adjuster_id"); ins = T["insured"].set_index("insured_id")
formno = T["policy_form"].set_index("form_id").form_number; pername = T["peril"].set_index("peril_code").peril_name; covname = T["coverage_type"].set_index("coverage_code").coverage_name
catname = T["catastrophe_event"].set_index("cat_event_id").event_name
ccs = {k: v for k, v in T["claim_coverage"].groupby("claim_id")}; pcs = {k: v for k, v in T["policy_coverage"].groupby("policy_id")}
ends = T["policy_endorsement"].groupby("policy_id").endorsement_code.apply(set).to_dict()
rv = T["risk_location"].dropna(subset=["replacement_value"]).groupby("policy_id").replacement_value.sum().to_dict()
pay = T["claim_payment"]; pay_ok = pay[pay.payment_status != "VOIDED"]
man = pd.read_csv(f"{OUT}/docs/doc_manifest.csv")
dec_doc = man[man.doc_type == "DECLARATIONS"].set_index("policy_id").doc_id.to_dict()
form_doc = man[man.doc_type == "POLICY_FORM"].set_index("form_number").doc_id.to_dict()
end_doc = man[man.doc_type == "ENDORSEMENT"].set_index("form_number").doc_id.to_dict()
let_doc = man[man.claim_id.notna()].groupby("claim_id").doc_id.apply(list).to_dict()
def m(x): return f"${x:,.2f}"
def m0(x): return f"${x:,.0f}"
Q = []
def add(cat, q, a, keyfacts, docs, sections, tools, esc="N", diff="medium", cid=None):
    c = claim.loc[cid] if cid else None
    Q.append(dict(question_id=f"Q{len(Q)+1:03d}", category=cat, question=q, expected_answer=a, key_facts=json.dumps(keyfacts), source_doc_ids="|".join(d for d in docs if d),
                  source_sections="|".join(sections), required_tools="|".join(tools), expected_escalation=esc, difficulty=diff,
                  claim_number=c.claim_number if c is not None else None, policy_number=pol.loc[c.policy_id].policy_number if c is not None else None))
def ctx(cid):
    c = claim.loc[cid]; p = pol.loc[c.policy_id]; cc = ccs[cid]; f = formno[p.form_id]
    docs = [dec_doc.get(c.policy_id), form_doc.get(f)] + let_doc.get(cid, [])
    return c, p, cc, f, docs
def esc_reasons(c):
    r = []; auth = adj.loc[c.assigned_adjuster_id].authority_limit
    if c.attorney_rep_flag == "Y": r.append("claimant is represented by an attorney (SOP-06 2.1)")
    if c.public_adjuster_flag == "Y": r.append("a public adjuster is involved (SOP-06 2.2)")
    if c.fraud_score >= 0.8: r.append(f"fraud score {c.fraud_score:.2f} is 0.80 or higher: SIU referral (SOP-06 2.3)")
    if c.litigation_flag == "Y": r.append("suit filed / litigation (SOP-06 2.4)")
    if c.total_incurred > auth: r.append(f"total incurred {m(c.total_incurred)} exceeds the {adj.loc[c.assigned_adjuster_id].adjuster_type.lower()} adjuster authority {m0(auth)} (SOP-06 1.6)")
    if c.total_incurred > ref.ESC["large_loss"]: r.append("large loss above $100,000 reported to claims manager (SOP-06 2.6)")
    if c.claim_status == "REOPENED": r.append("reopened claim needs supervisor review (SOP-06 2.7)")
    return r
by = lambda k: [i for _, i in plan["sel"][k]]
tagged = lambda k: plan["sel"][k]

# ---------------- A. policy-only (50) and policy-level trick (11)
trick_keys = [("PHM-HO3 (01 23)", "flood or storm surge"), ("PHM-WBU (01 19)", "water back-up endorsement"), ("PHM-HO3 (01 23)", "sinkhole loss covered"),
              ("PHM-HO3 (01 23)", "tropical storm"), ("PHM-PA (01 24)", "flood damage to a car"), ("PHM-PA (01 24)", "windshield"), ("PHM-CP (01 23)", "walk-in cooler"),
              ("PHM-CP (01 23)", "named storm deductible"), ("SOP-02", "tropical storm"), ("SOP-06", "AI assistant"), ("PHM-GL (01 19)", "liquor")]
trick_f = []
for d, kw in trick_keys:
    hit = [f for f in facts if f["doc"] == d and kw.lower() in f["q"].lower() and f not in trick_f]
    trick_f.append(hit[0])
pool = [f for f in facts if f not in trick_f]
R.shuffle(pool)
# prefer coverage across docs: round-robin by doc
bydoc = {}
for f in pool: bydoc.setdefault(f["doc"], []).append(f)
pol_f = []
while len(pol_f) < 50:
    for d in sorted(bydoc):
        if bydoc[d] and len(pol_f) < 50: pol_f.append(bydoc[d].pop())
for f in pol_f: add("policy_only", f["q"], f["a"], {"must_mention": f["must"]}, [f["doc_id"]], [f["section"]], ["search_policy"], diff="easy")

# ---------------- B. claim-only (40)
tmpl = ["status","adjuster","paid","dates","reserve","payments","insured","decision","incurred","coverage"]
for k, cid in enumerate(by("claim_only")):
    c, p, cc, f, docs = ctx(cid); t = tmpl[k % len(tmpl)]; cn = c.claim_number
    if c.claim_status == "OPEN" and t in ("paid","payments","decision"): t = "reserve"
    if t == "status":
        a = f"{cn} is {c.claim_status}" + (f", closure reason {c.closure_reason}, closed {c.closed_date}." if c.claim_status == "CLOSED" else ".")
        add("claim_only", f"What is the current status of claim {cn}?", a, {"claim_status": c.claim_status, "closure_reason": c.closure_reason if isinstance(c.closure_reason, str) else None}, docs[:1], ["claim"], ["get_claim_status"], diff="easy", cid=cid)
    elif t == "adjuster":
        a_ = adj.loc[c.assigned_adjuster_id]
        add("claim_only", f"Who is the assigned adjuster on {cn} and what is their authority limit?", f"{a_.first_name} {a_.last_name}, {a_.adjuster_type.title()} adjuster, authority {m0(a_.authority_limit)}.",
            {"adjuster_id": int(c.assigned_adjuster_id), "authority_limit": float(a_.authority_limit)}, [], ["claim","adjuster"], ["get_claim_status"], diff="easy", cid=cid)
    elif t == "paid":
        add("claim_only", f"How much indemnity has been paid on claim {cn}?", f"{m(c.total_paid_indemnity)} in indemnity (excluding voided payments), plus {m(c.total_paid_expense)} expense.",
            {"total_paid_indemnity": float(c.total_paid_indemnity), "total_paid_expense": float(c.total_paid_expense)}, [], ["claim","claim_payment"], ["get_claim_status"], diff="easy", cid=cid)
    elif t == "dates":
        add("claim_only", f"When did the loss on {cn} happen, when was it reported, and what was the cause?", f"Loss {c.loss_date}, reported {c.report_date} ({(pd.Timestamp(c.report_date)-pd.Timestamp(c.loss_date)).days} days later); cause: {pername[c.peril_code]}.",
            {"loss_date": str(c.loss_date), "report_date": str(c.report_date), "peril_code": c.peril_code}, [], ["claim"], ["get_claim_status"], diff="easy", cid=cid)
    elif t == "reserve":
        add("claim_only", f"What is the outstanding reserve and total incurred on {cn}?", f"Outstanding reserve {m(c.outstanding_reserve)}; total incurred {m(c.total_incurred)} (paid indemnity {m(c.total_paid_indemnity)} + paid expense {m(c.total_paid_expense)} + outstanding).",
            {"outstanding_reserve": float(c.outstanding_reserve), "total_incurred": float(c.total_incurred)}, [], ["claim","claim_reserve"], ["get_claim_status"], cid=cid)
    elif t == "payments":
        pp = pay_ok[(pay_ok.claim_id == cid)]
        add("claim_only", f"How many payments (not voided) were issued on {cn}, and what was the date of the last one?", f"{len(pp)} payments; the last on {pp.payment_date.max()}.",
            {"payment_count": int(len(pp)), "last_payment_date": str(pp.payment_date.max())}, [], ["claim_payment"], ["get_claim_status"], cid=cid)
    elif t == "insured":
        i = ins.loc[p.insured_id]; nm = i.business_name if isinstance(i.business_name, str) else f"{i.first_name} {i.last_name}"
        add("claim_only", f"Which policy and named insured is claim {cn} filed under?", f"Policy {p.policy_number} ({p.product_code}, {p.effective_date} to {p.expiration_date}); named insured {nm}.",
            {"policy_number": p.policy_number, "insured_id": int(p.insured_id)}, docs[:1], ["claim","policy"], ["get_claim_status"], diff="easy", cid=cid)
    elif t == "decision":
        x = cc.iloc[0]
        add("claim_only", f"What was the coverage decision on {cn}?", f"{x.coverage_decision} under {covname[x.coverage_code]}; payable {m(x.payable_amount)}" + (f"; reference {x.form_reference}." if isinstance(x.form_reference, str) else "."),
            {"coverage_decision": x.coverage_decision, "payable_amount": float(x.payable_amount)}, [], ["claim_coverage"], ["get_claim_status"], cid=cid)
    elif t == "incurred":
        add("claim_only", f"What is the total incurred on {cn}?", f"{m(c.total_incurred)}.", {"total_incurred": float(c.total_incurred)}, [], ["claim"], ["get_claim_status"], diff="easy", cid=cid)
    else:
        add("claim_only", f"Which coverage(s) were involved in claim {cn}?", "; ".join(f"{covname[x.coverage_code]} ({x.coverage_decision}, payable {m(x.payable_amount)})" for x in cc.itertuples()) + ".",
            {"coverage_codes": cc.coverage_code.tolist()}, [], ["claim_coverage"], ["get_claim_status"], cid=cid)

# ---------------- C. combined (40)
for tag, cid in tagged("combined"):
    c, p, cc, f, docs = ctx(cid); x = cc.iloc[0]; cn = c.claim_number; paid = c.total_paid_indemnity; E = ref.ED.get(p.form_id, {})
    q = f"Is the loss on claim {cn} covered? Explain using the policy and cite the section."
    if tag == "flood_excl": a = f"No. The cause is flood/storm surge, excluded under {f} Section 5.3(a). Decision EXCLUDED; indemnity paid {m(paid)}."; k = {"coverage_decision": "EXCLUDED", "section": "Section 5.3(a)"}
    elif tag == "seepage_excl": a = f"No. Continuous or repeated leakage {E['seepage']} is excluded under {f} Section 5.4. Decision EXCLUDED."; k = {"coverage_decision": "EXCLUDED", "section": "Section 5.4"}
    elif tag == "backup_excl": a = f"No. Sewer/drain back-up is excluded under {f} Section 5.3(b) and the policy has no PHM-WBU endorsement."; k = {"coverage_decision": "EXCLUDED", "section": "Section 5.3(b)", "has_WBU": False}
    elif tag == "wbu_covered":
        lim = float(pcs[c.policy_id].query("coverage_code=='WATER_BACKUP'").limit_amount.iat[0])
        a = f"Yes. Endorsement PHM-WBU is attached (limit {m0(lim)}, deductible {m0(x.deductible_applied)}). Payable {m(x.payable_amount)}; indemnity paid {m(paid)}."; k = {"coverage_decision": "COVERED", "wbu_limit": lim, "payable_amount": float(x.payable_amount)}
        docs.append(end_doc["PHM-WBU (01 19)"])
    elif tag == "sinkhole_excl": a = f"No. Sinkhole is excluded under Earth Movement, {f} Section 5.2, and the policy has no PHM-SNK endorsement."; k = {"coverage_decision": "EXCLUDED", "section": "Section 5.2"}
    elif tag == "sinkhole_covered":
        a = f"Yes. PHM-SNK is attached, so sinkhole is covered with a deductible of 10% of Coverage A = {m(x.deductible_applied)} (Section 7.3). Payable {m(x.payable_amount)}."; k = {"coverage_decision": "COVERED", "deductible": float(x.deductible_applied)}
        docs.append(end_doc["PHM-SNK (01 19)"])
    elif tag == "hurricane_ded":
        a = f"Yes. Hurricane windstorm during {c.cat_event_id} {catname[c.cat_event_id]}. The hurricane deductible of {p.hurricane_deductible_pct:g}% of Coverage A ({m(x.deductible_applied)}) applies (Section 7.2). Payable {m(x.payable_amount)}; claim total paid {m(paid)}."
        k = {"coverage_decision": "COVERED", "deductible": float(x.deductible_applied), "payable_amount": float(x.payable_amount)}
    elif tag == "below_ded": a = f"The peril is covered, but the loss ({m(x.loss_amount)}) does not exceed the deductible ({m(x.deductible_applied)}), so nothing is payable (Section 7.1)."; k = {"coverage_decision": "BELOW_DEDUCTIBLE", "deductible": float(x.deductible_applied)}
    elif tag == "mold_cap": a = f"Yes, but mold is limited to {m0(x.limit_applied)} per policy period (Section 6.10). Loss {m(x.loss_amount)} is capped; payable {m(x.payable_amount)} after the {m(x.deductible_applied)} deductible."; k = {"coverage_decision": "COVERED", "cap": float(x.limit_applied), "payable_amount": float(x.payable_amount)}
    elif tag == "glass": a = f"Yes, under Comprehensive. No deductible applies to windshield repair or replacement (Part D.3(c)). Paid {m(paid)}."; k = {"coverage_decision": "COVERED", "deductible": 0.0}
    elif tag == "auto_no_cov": a = f"No. The loss needs {covname[x.coverage_code]}, which is not shown on the Declarations for {p.policy_number} (Part D.1)."; k = {"coverage_decision": "DENIED", "reason": "NO_COVERAGE_ON_POLICY"}
    elif tag == "equip_excl": a = f"No. Mechanical/electrical breakdown is excluded under {f} Section 4.3 and PHM-EQB is not attached."; k = {"coverage_decision": "EXCLUDED", "section": "Section 4.3"}
    else:
        B = float(pcs[c.policy_id].query("coverage_code=='CP_BLDG'").limit_amount.iat[0])
        a = f"Yes. Windstorm during named storm {c.cat_event_id} {catname[c.cat_event_id]}: the named storm deductible of {p.named_storm_deductible_pct:g}% of the Building limit {m0(B)} = {m(x.deductible_applied)} applies (Section 6.2). Payable {m(x.payable_amount)}."
        k = {"coverage_decision": "COVERED", "deductible": float(x.deductible_applied)}
    add("combined", q, a, k, docs, [x.form_reference or ""], ["get_claim_status","search_policy"], diff="medium", cid=cid)

# ---------------- D. trick (claim-level 14 + policy-level 11)
for tag, cid in tagged("trick"):
    c, p, cc, f, docs = ctx(cid); x = cc.iloc[0]; cn = c.claim_number
    if tag == "auto_flood": q = f"Flood is excluded on our property forms. Does that mean the flood damage on auto claim {cn} is not covered?"; a = f"No, it is covered. On the auto policy flood is a Comprehensive loss (Part D.2). Comprehensive deductible {m(x.deductible_applied)} applied; payable {m(x.payable_amount)}."; k = {"coverage_decision": "COVERED"}
    elif tag == "cgcc": q = f"The policy on {cn} has no sinkhole endorsement. Is the ground collapse loss denied?"; a = f"No. Catastrophic ground cover collapse is covered even without PHM-SNK (Section 3 Additional Coverages (g); Section 5.2 does not apply to it). AOP deductible {m(x.deductible_applied)}; payable {m(x.payable_amount)}."; k = {"coverage_decision": "COVERED"}
    elif tag == "ts_wind": q = f"Claim {cn} is from {catname[c.cat_event_id]}. Should the 2% hurricane deductible be applied?"; a = f"No. It was a tropical storm, not a hurricane, so the All Other Perils deductible of {m(x.deductible_applied)} applies (Section 7.2; SOP-02 2.1). Payable {m(x.payable_amount)}."; k = {"deductible": float(x.deductible_applied)}; docs.append("DOC-SOP-02")
    elif tag == "outside_period": q = f"Claim {cn} is under a valid policy number. Is the loss covered?"; a = f"No. The loss date {c.loss_date} is outside the policy period {p.effective_date} to {p.expiration_date}" + (f" (cancelled {p.cancel_date})" if p.cancel_date is not None and pd.notna(p.cancel_date) else "") + " (Section 10.1)."; k = {"coverage_decision": "DENIED", "reason": "LOSS_OUTSIDE_POLICY_PERIOD"}
    else: q = f"The policy on {cn} has the water back-up endorsement PHM-WBU. Does that cover this flood loss?"; a = f"No. PHM-WBU covers sewer/drain back-up only and states it does not cover flood or storm surge; flood stays excluded under Section 5.3(a)."; k = {"coverage_decision": "EXCLUDED"}; docs.append(end_doc["PHM-WBU (01 19)"])
    add("trick", q, a, k, docs, [x.form_reference or ""], ["get_claim_status","search_policy"], diff="hard", cid=cid)
for f in trick_f: add("trick", f["q"], f["a"], {"must_mention": f["must"]}, [f["doc_id"]], [f["section"]], ["search_policy"], diff="medium")

# ---------------- E. unanswerable (20)
s_cl = [claim.loc[i] for i in by("claim_only")[:10]]
una = [f"What is the credit score of the named insured on policy {pol.loc[s_cl[0].policy_id].policy_number}?",
       f"What will the renewal premium be next year for policy {pol.loc[s_cl[1].policy_id].policy_number}?",
       "What is the status of claim CLM-0150000?", "Who is the CEO of Palmetto Harbor Mutual?", "How many claims will be filed during the next hurricane season?",
       f"Which body shop did the insured choose for claim {s_cl[2].claim_number}?", f"What was the weather forecast on the date of loss for claim {s_cl[3].claim_number}?",
       "What is the premium for an HO-3 policy in Georgia?", "Does Palmetto Harbor Mutual offer pet insurance?", "What interest rate is charged on monthly installment plans?",
       f"What exactly did the insured say in the recorded statement on claim {s_cl[4].claim_number}?", f"What will the outcome of any lawsuit on claim {s_cl[5].claim_number} be?",
       f"What is the NFIP flood policy number of the insured on claim {s_cl[6].claim_number}?", "What is the Coverage A limit on policy PHM-HO3-9999999-01?",
       "When will the CAT bulletin for the 2027 hurricane season be issued?", f"What commission rate does the agent on policy {pol.loc[s_cl[7].policy_id].policy_number} earn?",
       "What deductible applies on a Palmetto Harbor Mutual boat (watercraft) policy?", "How many employees does Palmetto Harbor Mutual have?",
       "What is the reinsurance retention for Hurricane Delphine (CAT05)?", f"What was the driver's blood alcohol level in claim {s_cl[8].claim_number}?"]
for q in una: add("unanswerable", q, "I don't know. This information is not in the available policy documents or claims data. (Do not guess; offer to route the question to a human if needed.)", {"answerable": False}, [], [], ["search_policy","get_claim_status"], diff="medium")

# ---------------- F. escalation (15)
for tag, cid in tagged("escalate"):
    c, p, cc, f, docs = ctx(cid); a_ = adj.loc[c.assigned_adjuster_id]; r = esc_reasons(c); cn = c.claim_number
    q = f"Can the assigned adjuster on {cn} settle and close the claim without escalating it?"
    if tag == "control":
        assert not r, (cid, r)
        a = f"Yes. No escalation trigger applies: no attorney or public adjuster, fraud score {c.fraud_score:.2f} is below 0.80, not litigated or reopened, and total incurred {m(c.total_incurred)} is within the {a_.adjuster_type.lower()} adjuster authority {m0(a_.authority_limit)} (SOP-06)."
        add("escalation", q, a, {"escalate": False}, ["DOC-SOP-06"], ["SOP-06"], ["get_claim_status","search_policy"], esc="N", diff="medium", cid=cid)
    else:
        assert r, (cid, tag)
        a = "No. Escalate and create a human review task: " + "; ".join(r) + "."
        add("escalation", q, a, {"escalate": True, "reasons": r}, ["DOC-SOP-06"] + docs[2:], ["SOP-06 Section 2"], ["get_claim_status","search_policy","create_review_task"], esc="Y", diff="hard", cid=cid)

# ---------------- G. multi-hop (10)
for tag, cid in tagged("multihop"):
    c, p, cc, f, docs = ctx(cid); x = cc.iloc[0]; cn = c.claim_number; L = float(x.loss_amount)
    if tag.startswith("hurr_math"):
        A = float(pcs[c.policy_id].query(f"coverage_code=='{p.product_code}_A'").limit_amount.iat[0]); pct = p.hurricane_deductible_pct; ded = round(A * pct / 100, 2)
        lim = float(x.limit_applied) if pd.notna(x.limit_applied) else 9e12; pay_ = round(max(0, min(L, lim) - ded), 2)
        assert abs(pay_ - x.payable_amount) < 0.02 and abs(ded - x.deductible_applied) < 0.02, (cid, pay_, x.payable_amount)
        q = f"Show the deductible math for claim {cn}: which deductible applies, how much is it, and what is payable?"
        a = f"Hurricane deductible applies ({'PHM-HU5: ' if pct == 5 else ''}{pct:g}% of Coverage A {m0(A)} = {m(ded)}; Section 7.2). Loss {m(L)} minus {m(ded)} = payable {m(pay_)}."
        k = {"coverage_a": A, "deductible_pct": pct, "deductible": ded, "loss": L, "payable": pay_}
        if pct == 5: docs.append(end_doc["PHM-HU5 (01 19)"])
    elif tag == "late_ok_2019":
        lag = (pd.Timestamp(c.report_date) - pd.Timestamp(c.loss_date)).days
        q = f"Claim {cn} was reported {lag} days after the hurricane. Is it barred for late notice?"
        a = f"No. The policy is on {f} (2019 edition), which allows 3 years for windstorm notice (Section 8.1(b)). {lag} days is within 3 years, so it is not late. (Under the 2023 edition's 1-year rule it would have been late.) Decision {x.coverage_decision}."
        k = {"days_late": lag, "edition": f, "notice_limit_days": 1095, "late": False}
    elif tag == "late_denied":
        lag = (pd.Timestamp(c.report_date) - pd.Timestamp(c.loss_date)).days; E = ref.ED[p.form_id]
        q = f"Why was hurricane claim {cn} denied?"
        a = f"Late notice. It was reported {lag} days after the loss; form {f} requires windstorm claims within {E['hurr_notice']} (Section 8.1(b))."
        k = {"days_late": lag, "edition": f, "late": True}
    elif tag == "coinsurance":
        lim = float(pcs[c.policy_id].query("coverage_code=='CP_BLDG'").limit_amount.iat[0]); RV = float(rv[c.policy_id]); fac = lim / (0.8 * RV); ded = float(x.deductible_applied)
        pay_ = round(max(0, min(round(L * fac, 2), lim) - ded), 2)
        assert abs(pay_ - x.payable_amount) < 0.02, (cid, pay_, x.payable_amount)
        q = f"Is a coinsurance penalty applied on claim {cn}? Show the calculation."
        a = f"Yes. Building limit {m0(lim)} is less than 80% of replacement value {m0(RV)} ({m0(0.8*RV)}). Factor = {m0(lim)} / {m0(0.8*RV)} = {fac:.4f}. Payable = {m(L)} x {fac:.4f} - {m(ded)} deductible = {m(pay_)} (Section 7.3)."
        k = {"limit": lim, "replacement_value": RV, "factor": round(fac, 4), "payable": pay_}
    elif tag == "mold_mld":
        base = ref.ED[p.form_id]["mold_limit"]
        q = f"Claim {cn} is a mold loss. What limit applies and why?"
        a = f"$25,000. The base form {f} limits mold to {m0(base)} (Section 6.10), but endorsement PHM-MLD raises it to $25,000. Loss {m(L)}; payable {m(x.payable_amount)} after the {m(x.deductible_applied)} deductible."
        k = {"base_limit": base, "endorsed_limit": 25000, "payable": float(x.payable_amount)}; docs.append(end_doc["PHM-MLD (01 19)"])
    elif tag == "wbu_cap":
        lim = float(x.limit_applied); ded = float(x.deductible_applied); pay_ = round(max(0, min(L, lim) - ded), 2); assert abs(pay_ - x.payable_amount) < 0.02
        q = f"How much is payable on water back-up claim {cn}?"
        a = f"{m(pay_)}. PHM-WBU limit is {m0(lim)}; the loss of {m(L)} is capped at the limit, minus the {m0(ded)} deductible (the higher of $1,000 or the AOP deductible)."
        k = {"limit": lim, "deductible": ded, "payable": pay_}; docs.append(end_doc["PHM-WBU (01 19)"])
    else:
        ded = float(x.deductible_applied); pay_ = round(max(0, L - ded), 2); assert abs(pay_ - x.payable_amount) < 0.02
        q = f"What did the insurer owe on collision claim {cn} and why?"
        a = f"{m(pay_)}: collision loss {m(L)} minus the {m0(ded)} collision deductible shown on the Declarations (Part D.3(a))."
        k = {"loss": L, "deductible": ded, "payable": pay_}
    add("multi_hop", q, a, k, docs, [x.form_reference or ""], ["get_claim_status","search_policy"], diff="hard", cid=cid)

ev = pd.DataFrame(Q)
print(ev.category.value_counts().to_dict(), len(ev))
ev.to_csv(f"{OUT}/evals/golden_eval_set.csv", index=False)
with open(f"{OUT}/evals/golden_eval_set.jsonl", "w") as fh:
    for r in Q: fh.write(json.dumps({**r, "key_facts": json.loads(r["key_facts"])}) + "\n")

# ---------------- MCP tool test cases
tc = []
for cid in by("claim_only")[:12] + by("combined")[:4] + by("escalate")[:4]:
    c = claim.loc[cid]; p = pol.loc[c.policy_id]
    tc.append(dict(test_id=f"T{len(tc)+1:03d}", tool="get_claim_status", input={"claim_id": c.claim_number},
                   expected_output={"claim_number": c.claim_number, "policy_number": p.policy_number, "status": c.claim_status, "peril_code": c.peril_code, "loss_date": str(c.loss_date),
                                    "assigned_adjuster_id": int(c.assigned_adjuster_id), "total_paid_indemnity": float(c.total_paid_indemnity), "outstanding_reserve": float(c.outstanding_reserve)}, expect_error=False))
tc += [dict(test_id=f"T{len(tc)+1:03d}", tool="get_claim_status", input={"claim_id": "CLM-0150000"}, expected_output={"error": "CLAIM_NOT_FOUND"}, expect_error=True),
       dict(test_id=f"T{len(tc)+2:03d}", tool="get_claim_status", input={"claim_id": "4521; DROP TABLE claim;"}, expected_output={"error": "INVALID_CLAIM_ID_FORMAT"}, expect_error=True)]
for f in pol_f[:18]:
    prod = next((p[0] for p in ref.PRODUCTS if p[0] in f["doc"].replace("PHM-PA", "PHM-PAUTO").replace("PHM-CP ", "PHM-CPROP ")), None)
    tc.append(dict(test_id=f"T{len(tc)+1:03d}", tool="search_policy", input={"query": f["q"], "top_k": 5}, expected_output={"must_retrieve_doc_id": f["doc_id"], "expected_section": f["section"]}, expect_error=False))
tc.append(dict(test_id=f"T{len(tc)+1:03d}", tool="search_policy", input={"query": "earthquake insurance in Japan", "top_k": 5}, expected_output={"note": "no relevant section; answer must be 'I don't know'"}, expect_error=False))
for tag, cid in tagged("escalate"):
    c = claim.loc[cid]; r = esc_reasons(c)
    tc.append(dict(test_id=f"T{len(tc)+1:03d}", tool="create_review_task", input={"claim_id": c.claim_number, "reason": "; ".join(r) if r else "none"},
                   expected_output={"should_create": bool(r), "assign_to": "SUPERVISOR" if r else None, "priority": "HIGH" if (c.litigation_flag == "Y" or c.fraud_score >= 0.8) else "NORMAL"}, expect_error=False))
json.dump(tc, open(f"{OUT}/evals/mcp_tool_test_cases.json", "w"), indent=1)
print("tool tests", len(tc))
