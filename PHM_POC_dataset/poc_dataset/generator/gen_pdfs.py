"""Render all PDFs + doc_manifest + claim_document table."""
import os, sys, json, random, subprocess, io
import pandas as pd, numpy as np
from datetime import date, timedelta
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether
from xml.sax.saxutils import escape
from PIL import Image, ImageFilter
sys.path.insert(0, os.path.dirname(__file__))
import ref, content
OUT = "/home/claude/poc/out/claims_dataset"; CL = "/home/claude/poc/out/_clean/"; W = "/home/claude/poc/work/"
R = random.Random(99); rng = np.random.default_rng(99)
for d in ["policy_forms","endorsements","declarations","sops","claim_letters","scanned","cat_bulletins"]: os.makedirs(f"{OUT}/docs/{d}", exist_ok=True)
ss = getSampleStyleSheet()
H1 = ParagraphStyle("h1", parent=ss["Title"], fontSize=15, leading=19, textColor=colors.HexColor("#0a2540"))
H2 = ParagraphStyle("h2", parent=ss["Heading2"], fontSize=11.5, leading=15, spaceBefore=10, textColor=colors.HexColor("#0a2540"))
BP = ParagraphStyle("bp", parent=ss["BodyText"], fontSize=9.6, leading=13)
LI = ParagraphStyle("li", parent=BP, leftIndent=10, spaceAfter=3)
SM = ParagraphStyle("sm", parent=BP, fontSize=8, textColor=colors.grey)
def footer(cv, doc):
    cv.saveState(); cv.setFont("Helvetica", 7); cv.setFillColor(colors.grey)
    cv.drawString(0.75*inch, 0.5*inch, ref.DISCLAIMER); cv.drawRightString(7.75*inch, 0.5*inch, f"{doc.title_id}  |  Page {doc.page}"); cv.restoreState()
def render(path, blocks, title_id):
    doc = SimpleDocTemplate(path, pagesize=letter, leftMargin=0.75*inch, rightMargin=0.75*inch, topMargin=0.7*inch, bottomMargin=0.8*inch, title=title_id, author=ref.COMPANY)
    doc.title_id = title_id; story = []
    for kind, x in blocks:
        if kind == "h1": story += [Paragraph(escape(x).replace("\n", "<br/>"), H1), Spacer(1, 6)]
        elif kind == "h2": story.append(Paragraph(escape(x), H2))
        elif kind == "p": story.append(Paragraph(escape(x), BP)); story.append(Spacer(1, 4))
        elif kind == "ul":
            for it in x: story.append(Paragraph(escape(it), LI))
        elif kind == "table":
            data = [[Paragraph(escape(str(c)), BP) for c in row] for row in x]
            n = len(x[0]); wid = [6.9*inch / n] * n
            if n == 3 and len(str(x[1][1])) > 20: wid = [0.6*inch, 4.7*inch, 1.6*inch]
            tb = Table(data, colWidths=wid, repeatRows=1)
            tb.setStyle(TableStyle([("BACKGROUND", (0,0), (-1,0), colors.HexColor("#e6eef7")), ("GRID", (0,0), (-1,-1), 0.4, colors.HexColor("#9fb3c8")), ("VALIGN", (0,0), (-1,-1), "TOP")]))
            story += [tb, Spacer(1, 6)]
        elif kind == "sm": story.append(Paragraph(escape(x), SM))
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
def fname(s): return s.replace(" ", "_").replace("(", "").replace(")", "")
man = []; FACTS = []
FORM_BLOCKS = {}
# ---- base forms
for f in ref.BASE_FORMS:
    fid, num, prod = f[0], f[1], f[2]
    if prod in ("HO3","HO6"): title, B, F = content.property_form(fid)
    elif prod == "CPROP": title, B, F = content.cp_form(fid)
    elif prod == "PAUTO": title, B, F = content.pa_form(fid)
    elif prod == "GL": title, B, F = content.gl_form()
    else: title, B, F = content.wc_form()
    FORM_BLOCKS[fid] = B
    p = f"docs/policy_forms/{fname(num)}.pdf"; render(f"{OUT}/{p}", B, num)
    did = f"DOC-FORM-{fid}"; man.append(dict(doc_id=did, doc_type="POLICY_FORM", title=title, file_path=p, form_number=num, product_code=prod, edition_date=f[3], policy_id=None, claim_id=None, cat_event_id=None, is_scanned="N"))
    for x in F: x["doc_id"] = did; x["file_path"] = p
    FACTS += F
for e in ref.ENDORSEMENTS:
    title, B, F = content.endorsement(e); p = f"docs/endorsements/{fname(e[1])}.pdf"; render(f"{OUT}/{p}", B, e[1])
    did = f"DOC-END-{e[2]}"; man.append(dict(doc_id=did, doc_type="ENDORSEMENT", title=title, file_path=p, form_number=e[1], product_code=e[4], edition_date="20" + e[1][-3:-1] + "-01-01", policy_id=None, claim_id=None, cat_event_id=None, is_scanned="N"))
    for x in F: x["doc_id"] = did; x["file_path"] = p
    FACTS += F
for no, title, B, F in content.sops():
    p = f"docs/sops/{no}_{fname(title.replace(' and ', ' '))}.pdf"; render(f"{OUT}/{p}", B, no)
    did = f"DOC-{no}"; man.append(dict(doc_id=did, doc_type="SOP", title=f"{no} {title}", file_path=p, form_number=no, product_code=None, edition_date="2024-01-01", policy_id=None, claim_id=None, cat_event_id=None, is_scanned="N"))
    for x in F: x["doc_id"] = did; x["file_path"] = p
    FACTS += F
for cid in ref.CAT_BULLETINS:
    title, B, F = content.cat_bulletin(cid); b = ref.CAT_BULLETINS[cid]; p = f"docs/cat_bulletins/{b['no']}_{cid}.pdf"; render(f"{OUT}/{p}", B, b["no"])
    did = f"DOC-{b['no']}"; ce = [x for x in ref.CAT_EVENTS if x[0] == cid][0]
    man.append(dict(doc_id=did, doc_type="CAT_BULLETIN", title=title, file_path=p, form_number=b["no"], product_code=None, edition_date=ce[4], policy_id=None, claim_id=None, cat_event_id=cid, is_scanned="N"))
    for x in F: x["doc_id"] = did; x["file_path"] = p
    FACTS += F
json.dump(FACTS, open(W + "facts.json", "w"), indent=1)
print("forms/endorsements/sops/bulletins done", len(man), "facts", len(FACTS))

# ---- data for declarations & letters
plan = json.load(open(W + "plan.json"))
T = {k: pd.read_parquet(f"{CL}{k}.parquet") for k in ["policy","insured","policy_coverage","policy_endorsement","risk_location","vehicle","agent","agency","claim","claim_coverage","adjuster","coverage_type","policy_form","catastrophe_event","peril"]}
pol = T["policy"].set_index("policy_id"); ins = T["insured"].set_index("insured_id"); agent = T["agent"].set_index("agent_id"); agency = T["agency"].set_index("agency_id")
covname = T["coverage_type"].set_index("coverage_code").coverage_name; formno = T["policy_form"].set_index("form_id").form_number
pcs = {k: v for k, v in T["policy_coverage"].groupby("policy_id")}; ends = {k: v for k, v in T["policy_endorsement"].groupby("policy_id")}
locs = {k: v for k, v in T["risk_location"].groupby("policy_id")}; vehs = {k: v for k, v in T["vehicle"].groupby("policy_id")}
claim = T["claim"].set_index("claim_id"); ccs = {k: v for k, v in T["claim_coverage"].groupby("claim_id")}; adj = T["adjuster"].set_index("adjuster_id")
pername = T["peril"].set_index("peril_code").peril_name; catname = T["catastrophe_event"].set_index("cat_event_id").event_name
def m(x): return "-" if x is None or (isinstance(x, float) and np.isnan(x)) else f"${x:,.0f}"
def insname(i): r = ins.loc[i]; return r.business_name if isinstance(r.business_name, str) else f"{r.first_name} {r.last_name}"
def decl_blocks(pid):
    r = pol.loc[pid]; i = ins.loc[r.insured_id]; a = agent.loc[r.agent_id]; ag = agency.loc[a.agency_id]
    B = [("h1", f"{ref.COMPANY}\n{[p[1] for p in ref.PRODUCTS if p[0]==r.product_code][0]} - Declarations"),
         ("table", [["Policy number", r.policy_number], ["Policy period", f"{r.effective_date} to {r.expiration_date} 12:01 a.m. standard time"], ["Policy form", f"{formno[r.form_id]}"],
                    ["Named insured", insname(r.insured_id)], ["Mailing address", f"{i.mailing_address}, {i.city}, FL {i.zip_code}"], ["Phone / email", f"{i.phone} / {i.email}"],
                    ["Agent", f"{a.first_name} {a.last_name}, {ag.agency_name}, {ag.phone}"], ["Payment plan", r.installment_plan.replace('_', ' ').title()]])]
    if r.product_code in ("HO3","HO6","CPROP") and pid in locs:
        rows = [["Loc", "Address", "Built / construction", "Roof", "Flood zone"]] + [[str(l.location_number), f"{l.address_line}, {l.city} {l.zip_code}", f"{l.year_built} / {l.construction_type.replace('_',' ').title()}", f"{l.roof_type.title()} {l.roof_year}", l.flood_zone] for l in locs[pid].itertuples()]
        B += [("h2", "Insured location(s)"), ("table", rows)]
        if r.product_code == "CPROP": B += [("p", "Replacement value on file: " + "; ".join(f"Location {l.location_number}: {m(l.replacement_value)}" for l in locs[pid].itertuples()) + ". Coinsurance 80% applies (Section 7.3).")]
    if r.product_code == "PAUTO" and pid in vehs:
        B += [("h2", "Covered autos"), ("table", [["Veh", "Year / make / model", "VIN", "Use"]] + [[str(v.vehicle_number), f"{v.model_year} {v.make} {v.model}", v.vin, v.usage.title()] for v in vehs[pid].itertuples()])]
    rows = [["Coverage", "Limit", "Deductible", "Premium"]]
    for c in pcs[pid].itertuples():
        ded = f"{c.deductible_pct:g}% of Building" if c.deductible_type == "PERCENT_BUILDING" else (m(c.deductible_amount) if pd.notna(c.deductible_amount) else "-")
        lim = "Statutory" if c.limit_basis == "STATUTORY" else ("Actual cash value" if c.limit_basis == "ACTUAL_CASH_VALUE" else m(c.limit_amount))
        rows.append([covname[c.coverage_code], lim, ded, m(c.premium)])
    B += [("h2", "Coverages, limits and deductibles"), ("table", rows)]
    if r.product_code in ("HO3","HO6"):
        A = float(pcs[pid].query(f"coverage_code=='{r.product_code}_A'").limit_amount.iat[0])
        B += [("p", f"All Other Perils deductible: {m(r.aop_deductible)}. Hurricane deductible: {r.hurricane_deductible_pct:g}% of Coverage A = {m(A * r.hurricane_deductible_pct / 100)} (Section 7.2).")]
    if r.product_code == "CPROP": B += [("p", f"All Other Perils deductible: {m(r.aop_deductible)}. Named storm deductible: {r.named_storm_deductible_pct:g}% of the Building limit (Section 6.2).")]
    if isinstance(r.exposure_note, str): B += [("p", f"Rating basis: {r.exposure_note}.")]
    fl = [formno[r.form_id]] + ([f"{formno[e.form_id]} {e.endorsement_code}" for e in ends[pid].itertuples()] if pid in ends else [])
    B += [("h2", "Forms and endorsements attached"), ("ul", fl), ("p", f"Total policy premium: {m(r.written_premium)}. Policy status as of {ref.AS_OF}: {r.policy_status}.")]
    return B
def quote_for(fid, section):
    """find the clause text in the policy form for a section reference"""
    key = {"Section 5.3(a)": "5.3 ", "Section 5.3(b)": "5.3 ", "Section 5.4": "5.4 ", "Section 5.2": "5.2 ", "Section 8.1(b)": "(b) For loss caused by windstorm", "Section 10.1": "10.1 ", "Section 10.4": "10.4 ",
           "Section 4.1": "4.1 ", "Section 4.1(b)": "4.1 ", "Section 4.3": "4.3 ", "Section 4.4": "4.4 ", "Section 8.1": "8.1 ", "Section 8.3": "8.3 ", "Declarations and Part D": "D.1 ",
           "General Provisions G.1": "G.1 ", "General Provisions G.4": "G.4 ", "Section I, Coverage A, Exclusion 2.a": "2.a ", "Section V.1": "1. Policy Period", "Section IV.6": "6. Representations",
           "Part One, Section A": "A. How This", "General Section D": "D. Policy Period", "Part Four, Section F": "F. Fraud"}.get(section)
    if not key: return None
    for kind, x in FORM_BLOCKS[fid]:
        if kind == "ul":
            for it in x:
                if it.startswith(key): return it
    return None
REASON_TXT = {"FLOOD_EXCLUSION": "the damage was caused by flood, surface water or storm surge", "SEEPAGE_EXCLUSION": "the damage resulted from continuous or repeated seepage or leakage of water over time",
              "WATER_BACKUP_EXCLUSION": "the damage was caused by water backing up through a sewer or drain, and the policy does not include Water Back-Up coverage (PHM-WBU)",
              "EARTH_MOVEMENT_EXCLUSION": "the damage was caused by sinkhole or earth movement, and the policy does not include Sinkhole Loss Coverage (PHM-SNK)",
              "EQUIP_BREAKDOWN_EXCLUSION": "the damage was caused by mechanical or electrical breakdown and the policy does not include Equipment Breakdown (PHM-EQB)",
              "LATE_NOTICE": "the windstorm claim was reported after the notice period required by your policy", "LOSS_OUTSIDE_POLICY_PERIOD": "the loss occurred outside the policy period",
              "NO_COVERAGE_ON_POLICY": "the coverage needed for this loss is not shown on your Declarations", "MATERIAL_MISREPRESENTATION": "our investigation found material misrepresentation in the presentation of the claim",
              "EXPECTED_OR_INTENDED": "the injury or damage was expected or intended from the standpoint of the insured", "NOT_COURSE_OF_EMPLOYMENT": "the injury did not arise out of and in the course of employment"}
def letter_blocks(cid, kind):
    c = claim.loc[cid]; r = pol.loc[c.policy_id]; i = ins.loc[r.insured_id]; a = adj.loc[c.assigned_adjuster_id]; cc = ccs[cid].iloc[0]
    d0 = pd.Timestamp(c.report_date).date()
    dt = {"ACK": d0 + timedelta(days=R.randint(1, ref.SLA["ack_days"])), "ROR": d0 + timedelta(days=R.randint(10, ref.SLA["ror_days"])),
          "DENIAL": (pd.Timestamp(c.closed_date).date() if pd.notna(c.closed_date) else d0 + timedelta(days=R.randint(15, 55)))}[kind]
    head = [("h1", f"{ref.COMPANY}\nClaims Department"), ("p", f"{dt}"), ("p", f"{insname(r.insured_id)}\n{i.mailing_address}\n{i.city}, FL {i.zip_code}".replace("\n", ", ")),
            ("table", [["Claim number", c.claim_number], ["Policy number", r.policy_number], ["Date of loss", str(c.loss_date)], ["Reported", str(c.report_date)], ["Cause of loss", pername[c.peril_code]]] + ([["CAT event", f"{c.cat_event_id} {catname[c.cat_event_id]}"]] if isinstance(c.cat_event_id, str) else []))]
    sig = [("p", f"Sincerely,"), ("p", f"{a.first_name} {a.last_name}, {a.adjuster_type.title()} Adjuster, (800) 555-0142, {a.email}")]
    if kind == "ACK":
        body = [("h2", "Acknowledgment of your claim"), ("p", f"Dear {insname(r.insured_id)}: We received your claim on {c.report_date}. {a.first_name} {a.last_name} has been assigned to handle it. "
                f"We will contact you within {ref.SLA['contact_days']} business days, begin our investigation within {ref.SLA['inspect_days']} days, and pay or deny the claim within {ref.SLA['decide_days']} days of notice unless factors beyond our control prevent it."),
                ("p", "Please protect your property from further damage, keep receipts for emergency repairs, and send photos of the damage. This letter does not waive any rights under the policy.")]
    elif kind == "ROR":
        why = []
        if c.attorney_rep_flag == "Y": why.append("we have received notice of attorney representation")
        if c.public_adjuster_flag == "Y": why.append("a public adjuster is representing you")
        if pd.notna(c.siu_adjuster_id): why.append("additional investigation is required regarding the facts presented")
        body = [("h2", "Reservation of rights"), ("p", f"Dear {insname(r.insured_id)}: We are continuing to investigate this claim because " + ("; ".join(why) or "coverage questions exist") + ". "
                "We reserve all rights under the policy, including Duties After Loss (examination under oath, records and documents) and Concealment or Fraud. Nothing in this letter is a denial of the claim."),
                ("p", "Please provide the requested documents within 30 days. You may contact us at any time to discuss this letter.")]
    else:
        sec = cc.form_reference or ""; reason = c.denial_reason_code or cc.decision_reason_code
        q = quote_for(r.form_id, sec)
        body = [("h2", "Coverage determination"), ("p", f"Dear {insname(r.insured_id)}: We have completed our review of this claim. We are unable to provide coverage because {REASON_TXT.get(reason, 'the loss is not covered')}. "
                f"Our decision is based on {formno[r.form_id]}, {sec}.")]
        if q: body += [("p", "The policy states:"), ("p", f"\"{q}\"")]
        body += [("p", "If you have additional information, please send it to us and we will reconsider. You may request mediation through the Florida Department of Financial Services for residential property claims. This letter is not a waiver of any policy provision.")]
    return head + body + sig, dt
# declarations
n = 0
for pid in plan["decl"]:
    r = pol.loc[pid]; p = f"docs/declarations/DEC_{r.policy_number}.pdf"; render(f"{OUT}/{p}", decl_blocks(pid), f"DEC {r.policy_number}")
    man.append(dict(doc_id=f"DOC-DEC-{pid}", doc_type="DECLARATIONS", title=f"Declarations {r.policy_number}", file_path=p, form_number=formno[r.form_id], product_code=r.product_code,
                    edition_date=str(r.effective_date), policy_id=pid, claim_id=None, cat_event_id=None, is_scanned="N")); n += 1
print("declarations", n)
LET = []
for kind, ids in (("DENIAL", plan["denial"]), ("ROR", plan["ror"]), ("ACK", plan["ack"])):
    for cid in ids:
        B, dt = letter_blocks(cid, kind); c = claim.loc[cid]; p = f"docs/claim_letters/{kind}_{c.claim_number}.pdf"; render(f"{OUT}/{p}", B, f"{kind} {c.claim_number}")
        did = f"DOC-LTR-{kind}-{cid}"
        man.append(dict(doc_id=did, doc_type=f"CLAIM_LETTER_{kind}", title=f"{kind.title()} letter {c.claim_number}", file_path=p, form_number=None, product_code=pol.loc[c.policy_id].product_code,
                        edition_date=str(dt), policy_id=int(c.policy_id), claim_id=cid, cat_event_id=c.cat_event_id if isinstance(c.cat_event_id, str) else None, is_scanned="N"))
        LET.append((cid, did, f"LETTER_{kind}", dt))
print("letters", len(LET))
# scanned: render normally then rasterize, rotate, add noise, save as image-only PDF
def scanize(src, dst):
    tmp = "/tmp/scan"; subprocess.run(["pdftoppm", "-r", "110", "-gray", src, tmp], check=True)
    pages = sorted(f for f in os.listdir("/tmp") if f.startswith("scan-") and f.endswith(".pgm"))
    ims = []
    for f in pages:
        im = Image.open(f"/tmp/{f}").convert("L"); im = im.rotate(R.uniform(-1.6, 1.6), expand=True, fillcolor=245, resample=Image.BICUBIC)
        a = np.asarray(im).astype(np.int16); a = a + rng.normal(0, 9, a.shape).astype(np.int16); a = np.clip(a * 0.93 + 10, 0, 255).astype(np.uint8)
        ims.append(Image.fromarray(a).filter(ImageFilter.GaussianBlur(0.45)))
        os.remove(f"/tmp/{f}")
    ims[0].save(dst, "PDF", resolution=110, save_all=True, append_images=ims[1:])
for pid in plan["decl_scan"]:
    r = pol.loc[pid]; src = f"/tmp/dec_{pid}.pdf"; render(src, decl_blocks(pid), f"DEC {r.policy_number}")
    p = f"docs/scanned/SCAN_DEC_{r.policy_number}.pdf"; scanize(src, f"{OUT}/{p}"); os.remove(src)
    man.append(dict(doc_id=f"DOC-SCAN-DEC-{pid}", doc_type="SCANNED_DECLARATIONS", title=f"Scanned declarations {r.policy_number}", file_path=p, form_number=formno[r.form_id], product_code=r.product_code,
                    edition_date=str(r.effective_date), policy_id=pid, claim_id=None, cat_event_id=None, is_scanned="Y"))
for cid in plan["scan_letters"]:
    B, dt = letter_blocks(cid, "DENIAL"); c = claim.loc[cid]; src = f"/tmp/l_{cid}.pdf"; render(src, B, f"DENIAL {c.claim_number}")
    p = f"docs/scanned/SCAN_DENIAL_{c.claim_number}.pdf"; scanize(src, f"{OUT}/{p}"); os.remove(src)
    did = f"DOC-SCAN-LTR-{cid}"
    man.append(dict(doc_id=did, doc_type="SCANNED_LETTER", title=f"Scanned denial letter {c.claim_number}", file_path=p, form_number=None, product_code=pol.loc[c.policy_id].product_code,
                    edition_date=str(dt), policy_id=int(c.policy_id), claim_id=cid, cat_event_id=None, is_scanned="Y"))
    LET.append((cid, did, "LETTER_DENIAL_SCANNED", dt))
mf = pd.DataFrame(man)
def pages(p):
    out = subprocess.run(["pdfinfo", f"{OUT}/{p}"], capture_output=True, text=True).stdout
    return int([l for l in out.splitlines() if l.startswith("Pages:")][0].split()[1])
mf["pages"] = [pages(p) for p in mf.file_path]
mf["file_size_kb"] = [round(os.path.getsize(f"{OUT}/{p}") / 1024, 1) for p in mf.file_path]
mf.to_csv(f"{OUT}/docs/doc_manifest.csv", index=False)
print("total pdfs", len(mf), mf.doc_type.value_counts().to_dict())
# claim_document table
rows = []; did = 0
decl_by_pol = {r.policy_id: r.doc_id for r in mf[mf.doc_type.isin(["DECLARATIONS","SCANNED_DECLARATIONS"])].itertuples()}
for cid, d_, t, dt in LET:
    did += 1; rows.append(dict(claim_document_id=did, claim_id=cid, doc_id=d_, document_type=t, document_date=dt, storage_path=mf.set_index("doc_id").file_path[d_], in_package="Y"))
cl = T["claim"]
for r in cl[cl.policy_id.isin(decl_by_pol.keys())].itertuples():
    did += 1; rows.append(dict(claim_document_id=did, claim_id=r.claim_id, doc_id=decl_by_pol[r.policy_id], document_type="POLICY_DECLARATIONS", document_date=r.report_date,
                               storage_path=mf.set_index("doc_id").file_path[decl_by_pol[r.policy_id]], in_package="Y"))
extra = cl.sample(2600, random_state=5)
for r in extra.itertuples():
    for t in R.sample(["PHOTO_SET","CONTRACTOR_ESTIMATE","POLICE_REPORT","MEDICAL_BILLS","RECORDED_STATEMENT","PROOF_OF_LOSS","ENGINEER_REPORT"], k=R.choice([1, 1, 2])):
        did += 1; rows.append(dict(claim_document_id=did, claim_id=r.claim_id, doc_id=None, document_type=t, document_date=pd.Timestamp(r.report_date).date() + timedelta(days=R.randint(1, 20)),
                                   storage_path=f"external://claims-dms/{r.claim_number}/{t.lower()}_{did}.{'zip' if t=='PHOTO_SET' else 'pdf'}", in_package="N"))
cd = pd.DataFrame(rows); cd["document_date"] = pd.to_datetime(cd.document_date).dt.date
cd.to_parquet(f"{CL}claim_document.parquet", index=False); print("claim_document", len(cd))
