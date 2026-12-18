"""Generate the Palmetto Harbor Mutual synthetic claims & policy database.
Fixed seed => identical output every run.  Output: clean parquet tables in OUT/clean_tables + work/showcase.json"""
import sys, os, json, random, math
from datetime import date, timedelta
import numpy as np, pandas as pd
from faker import Faker
sys.path.insert(0, os.path.dirname(__file__))
import ref

SEED = 20261210
rng = np.random.default_rng(SEED); R = random.Random(SEED)
fk = Faker("en_US"); Faker.seed(SEED)
OUT = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/poc/out"
WORK = "/home/claude/poc/work"
os.makedirs(f"{OUT}/_clean", exist_ok=True); os.makedirs(WORK, exist_ok=True)
ASOF = date(2026, 6, 30); START = date(2019, 1, 1)
D = lambda s: date.fromisoformat(s)
T = {}

def money(x): return round(float(x), 2)
def rchoice(opts, p): return opts[int(rng.choice(len(opts), p=np.array(p)/sum(p)))]

# ---------------- reference ----------------
T["fl_county"] = pd.DataFrame([dict(county_fips=c[0], county_name=c[1], county_seat=c[2], region=c[3],
        coastal_flag="Y" if c[4] else "N", hurricane_zone=c[5]) for c in ref.COUNTIES])
cw = np.array([c[6] for c in ref.COUNTIES]); cw = cw / cw.sum()
county_city = {c[0]: c[2] for c in ref.COUNTIES}
zip_base = {c[0]: 32000 + (i * 37) % 2900 for i, c in enumerate(ref.COUNTIES)}
T["product"] = pd.DataFrame([dict(product_code=p[0], product_name=p[1], line_of_business=p[2], line_type=p[3]) for p in ref.PRODUCTS])
T["coverage_type"] = pd.DataFrame([dict(coverage_code=c[0], product_codes=c[1], coverage_name=c[2], coverage_group=c[3]) for c in ref.COVERAGE_TYPES])
T["peril"] = pd.DataFrame([dict(peril_code=p[0], peril_name=p[1], peril_category=p[2], is_cat_peril="Y" if p[3] else "N", applicable_products=p[4]) for p in ref.PERILS])
pf = []
for f in ref.BASE_FORMS:
    pf.append(dict(form_id=f[0], form_number=f[1], form_type="BASE_POLICY_FORM", product_code=f[2], edition_date=f[3],
                   endorsement_code=None, form_name=dict(ref.PRODUCTS_D if hasattr(ref,'PRODUCTS_D') else {}).get(f[2]) or [p[1] for p in ref.PRODUCTS if p[0]==f[2]][0],
                   use_from=f[4], use_to=f[5], pdf_file=f"docs/policy_forms/{f[1].replace(' ','_').replace('(','').replace(')','')}.pdf"))
for e in ref.ENDORSEMENTS:
    pf.append(dict(form_id=e[0], form_number=e[1], form_type="ENDORSEMENT", product_code=e[4], edition_date="20"+e[1][-3:-1]+"-01-01",
                   endorsement_code=e[2], form_name=e[3], use_from=None, use_to=None,
                   pdf_file=f"docs/endorsements/{e[1].replace(' ','_').replace('(','').replace(')','')}.pdf"))
T["policy_form"] = pd.DataFrame(pf)
cat_df = pd.DataFrame([dict(cat_event_id=c[0], event_name=c[1], event_type=c[2], start_date=c[3], end_date=c[4],
        affected_counties=c[5], pcs_style_code=f"PHM-{c[0]}", bulletin_number=ref.CAT_BULLETINS.get(c[0], {}).get("no")) for c in ref.CAT_EVENTS])
T["catastrophe_event"] = cat_df

def phone(): return f"({R.choice(['305','786','954','561','407','321','813','727','941','239','904','850','352','772','863'])}) 555-{R.randint(100,199):04d}"
def email(f, l, i): return f"{f.lower()}.{l.lower()}{i % 997}@example.{R.choice(['com','net','org'])}".replace(" ", "").replace("'", "")

# ---------------- agencies / agents / adjusters ----------------
ag = []
for i in range(1, 121):
    fips = rchoice([c[0] for c in ref.COUNTIES], cw)
    ag.append(dict(agency_id=i, agency_code=f"AGY{i:04d}", agency_name=f"{fk.last_name()} {R.choice(['Insurance Agency','Insurance Group','& Associates Insurance','Risk Partners','Coverage Center'])}",
                   county_fips=fips, city=county_city[fips], phone=phone(), email=f"office{i}@agency-example.com",
                   status=R.choices(["ACTIVE","TERMINATED"],[0.93,0.07])[0], appointed_date=str(date(2008,1,1)+timedelta(days=R.randint(0,4000)))))
T["agency"] = pd.DataFrame(ag)
agt = []
for i in range(1, 601):
    f, l = fk.first_name(), fk.last_name()
    agt.append(dict(agent_id=i, agency_id=R.randint(1,120), first_name=f, last_name=l, license_number=f"FL-{'W'}{R.randint(100000,999999)}",
                    email=email(f,l,i), phone=phone(), status=R.choices(["ACTIVE","INACTIVE"],[0.9,0.1])[0]))
T["agent"] = pd.DataFrame(agt)
adj = []; aid = 0
types = [("MANAGER",6),("SENIOR",28),("SIU",6),("FIELD",100),("DESK",110)]
regions = sorted(set(c[3] for c in ref.COUNTIES))
for t, n in types:
    for _ in range(n):
        aid += 1; f, l = fk.first_name(), fk.last_name()
        adj.append(dict(adjuster_id=aid, first_name=f, last_name=l, adjuster_type=t, authority_limit=ref.ADJ_AUTHORITY[t],
                        region=R.choice(regions), license_number=f"FL-A{R.randint(100000,999999)}", hire_date=str(date(2005,1,1)+timedelta(days=R.randint(0,7000))),
                        supervisor_id=None, email=f"{f[0].lower()}{l.lower()}{aid}@phm-example.com".replace("'",""), status="ACTIVE"))
adj_df = pd.DataFrame(adj)
mgr = adj_df[adj_df.adjuster_type=="MANAGER"].adjuster_id.tolist(); sen = adj_df[adj_df.adjuster_type=="SENIOR"].adjuster_id.tolist()
adj_df["supervisor_id"] = [None if t=="MANAGER" else (R.choice(mgr) if t in ("SENIOR","SIU") else R.choice(sen)) for t in adj_df.adjuster_type]
adj_df["supervisor_id"] = adj_df["supervisor_id"].astype("Int64")
T["adjuster"] = adj_df
ADJ_BY = {t: adj_df[adj_df.adjuster_type==t].adjuster_id.to_numpy() for t, _ in types}
AUTH = dict(zip(adj_df.adjuster_id, adj_df.authority_limit)); SUP = dict(zip(adj_df.adjuster_id, adj_df.supervisor_id))
ATYPE = dict(zip(adj_df.adjuster_id, adj_df.adjuster_type))

# ---------------- accounts & policies ----------------
prod_codes = ["HO3","HO6","PAUTO","CPROP","GL","WC"]; prod_p = [0.40,0.12,0.30,0.07,0.06,0.05]
N_INS = 330; N_ACC = 345
acc_prod = rng.choice(prod_codes, size=N_ACC, p=prod_p)
is_comm = np.isin(acc_prod, ["CPROP","GL","WC"])
# insured ids: first 45000 accounts -> new insured; remaining -> existing insured of same type
acc_ins = np.arange(1, N_ACC + 1); acc_ins[N_INS:] = 0
ins_type = np.where(is_comm[:N_INS], "BUSINESS", "INDIVIDUAL")
pers_ids = np.where(ins_type=="INDIVIDUAL")[0] + 1; bus_ids = np.where(ins_type=="BUSINESS")[0] + 1
for k in range(N_INS, N_ACC):
    acc_ins[k] = rng.choice(bus_ids) if is_comm[k] else rng.choice(pers_ids)
# insured county
ins_cty = rng.choice([c[0] for c in ref.COUNTIES], size=N_INS, p=cw)
ins = []
biz_suffix = ["LLC","Inc.","Holdings LLC","Group Inc.","& Sons LLC","Enterprises","Corp."]
biz_kind = ["Bistro","Marine Supply","Dental Studio","Auto Repair","Hardware","Bakery","Landscaping","Fitness","Pharmacy","Print Shop","Plumbing","Roofing","Daycare","Pet Grooming","Boutique","Brewing","Cafe","Electric","Storage","Logistics"]
for i in range(N_INS):
    fips = ins_cty[i]; f, l = fk.first_name(), fk.last_name()
    rec = dict(insured_id=i+1, insured_type=ins_type[i], first_name=f, last_name=l, business_name=None, ssn=None, fein=None,
               date_of_birth=None, email=email(f,l,i), phone=phone(), mailing_address=fk.street_address(), city=county_city[fips], state="FL",
               zip_code=f"{zip_base[fips] + R.randint(0,40):05d}", county_fips=fips, created_date=None)
    if ins_type[i] == "INDIVIDUAL":
        rec["ssn"] = f"9{R.randint(0,99):02d}-{R.randint(10,99)}-{R.randint(1000,9999)}"
        rec["date_of_birth"] = str(date(1940,1,1) + timedelta(days=R.randint(0, 22500)))
    else:
        rec["business_name"] = f"{l} {R.choice(biz_kind)} {R.choice(biz_suffix)}"; rec["fein"] = f"9{R.randint(0,9)}-{R.randint(1000000,9999999)}"
        rec["email"] = f"info{i}@{l.lower().replace(' ','').replace(chr(39),'')}-biz.example.com"
    ins.append(rec)
ins_df = pd.DataFrame(ins)

# account start dates weighted to recent years (growth)
days_span = (ASOF - START).days
u = rng.random(N_ACC) ** 0.75
acc_start = [START + timedelta(days=int(x * days_span)) for x in u]
term_m = {"HO3":12,"HO6":12,"PAUTO":6,"CPROP":12,"GL":12,"WC":12}
renew_p = {"HO3":0.42,"HO6":0.4,"PAUTO":0.36,"CPROP":0.42,"GL":0.4,"WC":0.42}
def add_months(d, m):
    y, mo = d.year + (d.month - 1 + m) // 12, (d.month - 1 + m) % 12 + 1
    return date(y, mo, min(d.day, 28))
agents_active = T["agent"].agent_id.to_numpy()
pol = []; pid = 0
for a in range(N_ACC):
    p = acc_prod[a]; eff = acc_start[a]; prev = None; agent = int(rng.choice(agents_active)); serial = None
    while True:
        pid += 1
        exp = add_months(eff, term_m[p])
        serial = serial or pid
        pol.append(dict(policy_id=pid, policy_number=f"PHM-{p}-{serial:07d}-{len([1 for _ in [0]])}", insured_id=int(acc_ins[a]), agent_id=agent,
                        product_code=p, effective_date=eff, expiration_date=exp, term_months=term_m[p], renewal_of_policy_id=prev, acc_ix=a))
        if exp > ASOF or R.random() > renew_p[p]: break
        prev = pid; eff = exp
pol_df = pd.DataFrame(pol)
# term sequence number in policy_number
pol_df["seq_ix"] = pol_df.groupby("acc_ix").cumcount() + 1
pol_df["policy_number"] = [f"PHM-{p}-{s:07d}-{q:02d}" for p, s, q in zip(pol_df.product_code, pol_df.groupby("acc_ix").policy_id.transform("min"), pol_df.seq_ix)]
last = ~pol_df.duplicated("acc_ix", keep="last")
status, cdate, creason = [], [], []
for is_last, e, x in zip(last, pol_df.effective_date, pol_df.expiration_date):
    if not is_last: status.append("EXPIRED"); cdate.append(None); creason.append(None); continue
    if R.random() < 0.05:
        cd = e + timedelta(days=R.randint(20, max(21, (min(x, ASOF) - e).days - 1)))
        if cd <= ASOF:
            status.append("CANCELLED"); cdate.append(cd); creason.append(R.choices(["NONPAYMENT","INSURED_REQUEST","UNDERWRITING"],[0.55,0.35,0.10])[0]); continue
    if x > ASOF: status.append("ACTIVE")
    else: status.append(R.choices(["EXPIRED","NONRENEWED"],[0.8,0.2])[0])
    cdate.append(None); creason.append(None)
pol_df["policy_status"] = status; pol_df["cancel_date"] = cdate; pol_df["cancel_reason"] = creason
pol_df["form_id"] = [ref.edition_for(p, str(e)) for p, e in zip(pol_df.product_code, pol_df.effective_date)]
ins_cty_map = dict(zip(ins_df.insured_id, ins_df.county_fips))
pol_df["county_fips"] = pol_df.insured_id.map(ins_cty_map)
first_eff = pol_df.groupby("insured_id").effective_date.min()
ins_df["created_date"] = ins_df.insured_id.map(first_eff).apply(lambda d: str(d - timedelta(days=R.randint(1, 30))))
T["insured"] = ins_df
NP = len(pol_df); print("policies", NP)

# deductibles / limits per account (renewals keep limits, slight inflation)
acc_rows = {}
aop = np.zeros(NP); hpct = np.zeros(NP); nspct = np.zeros(NP)
cov_rows = []; loc_rows = []; veh_rows = []; end_rows = []
cov_id = 0; loc_id = 0; veh_id = 0; end_id = 0
endo_by_code = {e[2]: e for e in ref.ENDORSEMENTS}
def pick_endos(p, eff):
    out = []
    pr = {"HO3": [("WBU",.35),("HU5",.08),("SNK",.12),("RSP",.20),("OLI",.25),("SPP",.10),("IDF",.30),("MLD",.07),("GCT",.04)],
          "HO6": [("WBU",.30),("OLI",.15),("SPP",.08),("IDF",.30),("MLD",.06),("LAS",.40),("UOR",.10),("GCT",.03)],
          "PAUTO": [("RNT",.35),("RSA",.30),("UMS",.12)], "CPROP": [("EQB",.45),("BIX",.15),("SPL",.20)],
          "GL": [("AIV",.25),("LIQ",.10)], "WC": [("WOS",.30)]}[p]
    for code, q in pr:
        if code == "RSP" and eff < date(2021, 1, 1): continue
        if R.random() < q: out.append(code)
    return out
acc_cfg = {}
for i, r in enumerate(pol_df.itertuples(index=False)):
    p = r.product_code; a = r.acc_ix; cfg = acc_cfg.get(a)
    infl = 1.0
    if cfg is None:
        cfg = {}
        if p == "HO3":
            A = round(float(np.clip(rng.lognormal(math.log(320000), 0.45), 100000, 1600000)), -3)
            cfg = dict(A=A, E=R.choice([100000,300000,300000,500000]), F=R.choice([1000,5000]), aop=R.choices([500,1000,2500],[.2,.5,.3])[0])
            loc = dict(year_built=R.randint(1955, 2024), construction=R.choices(["MASONRY","FRAME","MASONRY_VENEER","SUPERIOR"],[.6,.2,.15,.05])[0],
                       roof=R.choices(["SHINGLE","TILE","METAL","FLAT"],[.55,.3,.1,.05])[0], sqft=R.randint(1100, 4800))
            cfg["loc"] = loc
        elif p == "HO6":
            cfg = dict(A=round(R.uniform(25000, 150000), -3), C=round(R.uniform(25000, 100000), -3), E=R.choice([100000,300000]), F=R.choice([1000,5000]),
                       aop=R.choices([500,1000],[.5,.5])[0], loc=dict(year_built=R.randint(1965, 2023), construction="MASONRY", roof="FLAT", sqft=R.randint(650, 2400)))
        elif p == "PAUTO":
            bi = R.choices([(10000,20000),(25000,50000),(50000,100000),(100000,300000)],[.25,.3,.25,.2])[0]
            cfg = dict(bi=bi, pd_=R.choice([10000,25000,50000,100000]), um=R.random()<.6, coll=R.random()<.8, comp=R.random()<.85,
                       cded=R.choice([500,1000]), kded=R.choice([250,500,1000]), med=R.choice([0,0,1000,5000]), nveh=R.choices([1,2,3],[.55,.35,.10])[0])
        elif p == "CPROP":
            B = round(float(np.clip(rng.lognormal(math.log(1500000), 0.7), 400000, 9000000)), -4)
            cfg = dict(B=B, BPP=round(B * R.uniform(0.15, 0.5), -4), BI=round(B * R.uniform(0.08, 0.25), -4), aop=R.choice([1000,2500,5000]),
                       nloc=R.choices([1,2,3],[.75,.18,.07])[0], ins_to_value=R.choices([1.0,0.9,0.75,0.65],[.6,.2,.12,.08])[0])
        elif p == "GL":
            o = R.choices([500000,1000000,2000000],[.15,.7,.15])[0]; cfg = dict(occ=o, drp=R.choice([100000,300000]),
                       cls=R.choice(["Restaurants","Retail stores","Contractors - plumbing","Contractors - roofing","Offices","Manufacturing - light","Apartments"]),
                       sales=round(R.uniform(250000, 12000000), -3))
        else:
            cfg = dict(payroll=round(R.uniform(150000, 6000000), -3), cls=R.choice(["8810 Clerical","5183 Plumbing","5551 Roofing","9082 Restaurant","8017 Retail","7380 Drivers","5645 Carpentry","8832 Physician office"]))
        cfg["endos"] = pick_endos(p, r.effective_date); cfg["k"] = 0
        acc_cfg[a] = cfg
    else:
        cfg["k"] += 1; infl = 1.04 ** cfg["k"]
    pid = r.policy_id; prem = 0.0
    def addcov(code, limit, basis, ded=None, dtype="NONE", dpct=None, premium=0.0):
        global cov_id
        cov_id += 1
        cov_rows.append(dict(policy_coverage_id=cov_id, policy_id=pid, coverage_code=code, limit_amount=limit, limit_basis=basis,
                             deductible_amount=ded, deductible_type=dtype, deductible_pct=dpct, premium=money(premium)))
        return premium
    endos = cfg["endos"]
    if p in ("HO3","HO6"):
        loc_id += 1; L = cfg["loc"]
        dist = round(R.uniform(0.2, 25) if ref.COUNTIES[[c[0] for c in ref.COUNTIES].index(r.county_fips)][4] else R.uniform(20, 90), 1)
        loc_rows.append(dict(location_id=loc_id, policy_id=pid, location_number=1, address_line=ins_df.mailing_address.iat[r.insured_id-1] + (f" Unit {R.randint(101,1820)}" if p=="HO6" else ""),
                             city=county_city[r.county_fips], state="FL", zip_code=ins_df.zip_code.iat[r.insured_id-1], county_fips=r.county_fips,
                             occupancy="CONDO_UNIT" if p=="HO6" else "OWNER_OCCUPIED", year_built=L["year_built"], construction_type=L["construction"], roof_type=L["roof"],
                             roof_year=max(L["year_built"], r.effective_date.year - R.randint(0, 24)), square_feet=L["sqft"],
                             protection_class=R.randint(1, 9), flood_zone=R.choices(["X","AE","VE","A"],[.7,.2,.04,.06])[0], distance_to_coast_miles=dist, replacement_value=None))
        ed = ref.ED[r.form_id]
        aop[i] = cfg["aop"]; hpct[i] = 5 if "HU5" in endos else 2
        if p == "HO3":
            A = round(cfg["A"] * infl, -3)
            prem += addcov("HO3_A", A, "PER_OCCURRENCE", cfg["aop"], "FLAT", None, A * 0.0065)
            prem += addcov("HO3_B", round(A*.1), "PER_OCCURRENCE", cfg["aop"], "FLAT", None, A*0.0004)
            prem += addcov("HO3_C", round(A*.5), "PER_OCCURRENCE", cfg["aop"], "FLAT", None, A*0.0012)
            prem += addcov("HO3_D", round(A*.2), "PER_OCCURRENCE", None, "NONE", None, A*0.0002)
            prem += addcov("HO3_E", cfg["E"], "PER_OCCURRENCE", None, "NONE", None, 25 + cfg["E"]/10000)
            prem += addcov("HO3_F", cfg["F"], "PER_PERSON", None, "NONE", None, 10 + cfg["F"]/500)
        else:
            A = round(cfg["A"] * infl, -3); C = round(cfg["C"] * infl, -3)
            prem += addcov("HO6_A", A, "PER_OCCURRENCE", cfg["aop"], "FLAT", None, A*0.006)
            prem += addcov("HO6_C", C, "PER_OCCURRENCE", cfg["aop"], "FLAT", None, C*0.004)
            prem += addcov("HO6_D", round(C*.4), "PER_OCCURRENCE", None, "NONE", None, C*0.0003)
            prem += addcov("HO6_E", cfg["E"], "PER_OCCURRENCE", None, "NONE", None, 25 + cfg["E"]/10000)
            prem += addcov("HO6_F", cfg["F"], "PER_PERSON", None, "NONE", None, 10 + cfg["F"]/500)
            prem += addcov("HO6_LA", ed["loss_assess"], "PER_OCCURRENCE", 250, "FLAT", None, 15)
        for e in endos:
            if e == "WBU": prem += addcov("WATER_BACKUP", R.choice(ref.ENDO_FACTS["WBU"]["limit_options"]), "PER_OCCURRENCE", 1000, "FLAT", None, 95)
            if e == "SPP": prem += addcov("SCHED_PP", round(R.uniform(5000, 60000), -2), "PER_POLICY", 0, "FLAT", None, 120)
            if e == "IDF": prem += addcov("ID_FRAUD", 25000, "PER_POLICY", 250, "FLAT", None, 30)
            if e == "MLD": prem += addcov("MOLD_INC", 25000, "AGGREGATE", None, "NONE", None, 85)
            if e == "LAS": prem += addcov("LOSS_ASSESS_INC", R.choice(ref.ENDO_FACTS["LAS"]["limit_options"]), "PER_OCCURRENCE", 250, "FLAT", None, 40)
    elif p == "PAUTO":
        aop[i] = 0
        for vn in range(cfg["nveh"]):
            veh_id += 1; yr = R.randint(2006, min(2026, r.effective_date.year + 1))
            mk, md = R.choice([("Toyota","Camry"),("Toyota","RAV4"),("Honda","Civic"),("Honda","CR-V"),("Ford","F-150"),("Ford","Escape"),("Chevrolet","Silverado"),
                               ("Nissan","Altima"),("Hyundai","Elantra"),("Jeep","Wrangler"),("Tesla","Model 3"),("Kia","Sorento"),("Subaru","Outback"),("BMW","X3")])
            veh_rows.append(dict(vehicle_id=veh_id, policy_id=pid, vehicle_number=vn+1, vin=f"{R.choice('1245JK')}{''.join(R.choice('ABCDEFGHJKLMNPRSTUVWXYZ0123456789') for _ in range(16))}",
                                 model_year=yr, make=mk, model=md, usage=R.choices(["COMMUTE","PLEASURE","BUSINESS"],[.6,.3,.1])[0],
                                 garaging_zip=ins_df.zip_code.iat[r.insured_id-1], annual_miles=R.randint(4000, 22000)))
        nv = cfg["nveh"]; bi = cfg["bi"]
        prem += addcov("PA_BI", bi[0], "PER_PERSON", None, "NONE", None, nv * (180 + bi[0]/800))
        prem += addcov("PA_PD", cfg["pd_"], "PER_OCCURRENCE", None, "NONE", None, nv * (120 + cfg["pd_"]/1000))
        prem += addcov("PA_PIP", 10000, "PER_PERSON", 0, "FLAT", None, nv * 210)
        if cfg["um"]: prem += addcov("PA_UM", bi[0], "PER_PERSON", None, "NONE", None, nv * 140)
        if cfg["coll"]: prem += addcov("PA_COLL", None, "ACTUAL_CASH_VALUE", cfg["cded"], "FLAT", None, nv * (420 - cfg["cded"]/10))
        if cfg["comp"]: prem += addcov("PA_COMP", None, "ACTUAL_CASH_VALUE", cfg["kded"], "FLAT", None, nv * (160 - cfg["kded"]/20))
        if cfg["med"]: prem += addcov("PA_MED", cfg["med"], "PER_PERSON", None, "NONE", None, nv * 35)
        for e in endos:
            if e == "RNT": prem += addcov("RENTAL", 1200, "PER_OCCURRENCE", None, "NONE", None, nv * 28)
            if e == "RSA": prem += addcov("ROADSIDE", 600, "PER_POLICY", None, "NONE", None, nv * 18)
        if not cfg["um"] and "UMS" in endos: endos.remove("UMS")
    elif p == "CPROP":
        Bt = round(cfg["B"] * infl, -4); nl = cfg["nloc"]; nspct[i] = ref.ED[r.form_id]["named_storm_pct"]; aop[i] = cfg["aop"]
        for ln in range(nl):
            loc_id += 1; share = 1/nl
            loc_rows.append(dict(location_id=loc_id, policy_id=pid, location_number=ln+1, address_line=fk.street_address(), city=county_city[r.county_fips], state="FL",
                                 zip_code=f"{zip_base[r.county_fips]+R.randint(0,40):05d}", county_fips=r.county_fips, occupancy=R.choice(["RETAIL","OFFICE","RESTAURANT","WAREHOUSE","LIGHT_MFG"]),
                                 year_built=R.randint(1960, 2022), construction_type=R.choice(["JOISTED_MASONRY","NONCOMBUSTIBLE","MASONRY_NONCOMBUSTIBLE","FIRE_RESISTIVE"]), roof_type=R.choice(["FLAT","METAL","TILE"]),
                                 roof_year=R.randint(2000, 2025), square_feet=R.randint(2500, 60000), protection_class=R.randint(1, 8),
                                 flood_zone=R.choices(["X","AE","VE"],[.75,.2,.05])[0], distance_to_coast_miles=round(R.uniform(0.3, 60), 1),
                                 replacement_value=round(Bt * share / cfg["ins_to_value"], -3)))
        prem += addcov("CP_BLDG", Bt, "PER_OCCURRENCE", cfg["aop"], "FLAT", None, Bt * 0.006)
        prem += addcov("CP_BPP", round(cfg["BPP"] * infl, -4), "PER_OCCURRENCE", cfg["aop"], "FLAT", None, cfg["BPP"] * 0.004)
        prem += addcov("CP_BI", round(cfg["BI"] * infl, -4), "PER_OCCURRENCE", None, "NONE", None, cfg["BI"] * 0.002)
        prem += addcov("CP_NAMED_STORM", Bt, "PER_OCCURRENCE", None, "PERCENT_BUILDING", nspct[i], Bt * 0.002)
        for e in endos:
            if e == "EQB": prem += addcov("EQUIP_BRK", round(Bt * 0.5, -4), "PER_OCCURRENCE", 2500, "FLAT", None, 350)
            if e == "SPL": prem += addcov("SPOILAGE", 25000, "PER_OCCURRENCE", 500, "FLAT", None, 180)
    elif p == "GL":
        o = cfg["occ"]
        prem += addcov("GL_OCC", o, "PER_OCCURRENCE", None, "NONE", None, cfg["sales"] * 0.004)
        prem += addcov("GL_AGG", 2*o, "AGGREGATE", None, "NONE", None, 0)
        prem += addcov("GL_PCO", 2*o, "AGGREGATE", None, "NONE", None, cfg["sales"] * 0.001)
        prem += addcov("GL_PAI", o, "PER_PERSON", None, "NONE", None, 150)
        prem += addcov("GL_MED", 5000, "PER_PERSON", None, "NONE", None, 75)
        prem += addcov("GL_DRP", cfg["drp"], "PER_OCCURRENCE", None, "NONE", None, 90)
    else:
        prem += addcov("WC_P1", None, "STATUTORY", None, "NONE", None, cfg["payroll"] * R.uniform(0.004, 0.06))
        prem += addcov("WC_EL", 100000, "PER_ACCIDENT", None, "NONE", None, 250)
    for e in endos:
        end_id += 1; fe = endo_by_code[e]
        end_rows.append(dict(endorsement_id=end_id, policy_id=pid, form_id=fe[0], endorsement_code=e, effective_date=r.effective_date,
                             added_premium=money({"WBU":95,"HU5":-180,"SNK":260,"RSP":-90,"OLI":60,"SPP":120,"IDF":30,"MLD":85,"LAS":40,"UOR":75,"GCT":65,"RNT":28,"RSA":18,"UMS":110,"EQB":350,"BIX":220,"SPL":180,"AIV":150,"LIQ":900,"WOS":250}[e])))
    pol_df.at[i, "written_premium"] = money(max(prem, 150) * R.uniform(0.92, 1.08))
    pol_df.at[i, "exposure_note"] = (f"Class: {cfg['cls']}; annual sales ${cfg['sales']:,.0f}" if p == "GL" else f"Class: {cfg['cls']}; annual payroll ${cfg['payroll']:,.0f}" if p == "WC" else None)
pol_df["aop_deductible"] = aop; pol_df["hurricane_deductible_pct"] = np.where(pol_df.product_code.isin(["HO3","HO6"]), hpct, np.nan)
pol_df["named_storm_deductible_pct"] = np.where(pol_df.product_code=="CPROP", nspct, np.nan)
pol_df["installment_plan"] = rng.choice(["ANNUAL","SEMI_ANNUAL","QUARTERLY","MONTHLY"], size=NP, p=[.4,.25,.2,.15])
pc_df = pd.DataFrame(cov_rows); loc_df = pd.DataFrame(loc_rows); veh_df = pd.DataFrame(veh_rows); end_df = pd.DataFrame(end_rows)
print("coverages", len(pc_df), "locations", len(loc_df), "vehicles", len(veh_df), "endorsements", len(end_df))

# premium transactions
pt = []; tid = 0
nmap = {"ANNUAL":1,"SEMI_ANNUAL":2,"QUARTERLY":4,"MONTHLY":12}
end_by_pol = end_df.groupby("policy_id")
end_lists = {k: v for k, v in end_by_pol}
for r in pol_df.itertuples(index=False):
    tid += 1
    pt.append(dict(premium_txn_id=tid, policy_id=r.policy_id, txn_type="NEW_BUSINESS" if pd.isna(r.renewal_of_policy_id) else "RENEWAL", txn_date=r.effective_date,
                   amount=r.written_premium, endorsement_id=None, description="Written premium"))
    if r.policy_id in end_lists:
        for e in end_lists[r.policy_id].itertuples(index=False):
            tid += 1; pt.append(dict(premium_txn_id=tid, policy_id=r.policy_id, txn_type="ENDORSEMENT", txn_date=r.effective_date, amount=e.added_premium,
                                     endorsement_id=e.endorsement_id, description=f"Endorsement {e.endorsement_code} premium"))
    n = nmap[r.installment_plan] if r.term_months == 12 else max(1, nmap[r.installment_plan] // 2)
    end_d = r.cancel_date if r.cancel_date else min(r.expiration_date, ASOF)
    for k in range(n):
        d = r.effective_date + timedelta(days=int(k * (r.term_months * 30.4) / n))
        if d > end_d or d > ASOF: break
        tid += 1; pt.append(dict(premium_txn_id=tid, policy_id=r.policy_id, txn_type="PAYMENT", txn_date=d, amount=money(-r.written_premium / n),
                                 endorsement_id=None, description=f"Installment {k+1} of {n}"))
    if r.policy_status == "CANCELLED":
        frac = max(0, (r.expiration_date - r.cancel_date).days / (r.expiration_date - r.effective_date).days)
        tid += 1; pt.append(dict(premium_txn_id=tid, policy_id=r.policy_id, txn_type="CANCELLATION_RETURN", txn_date=r.cancel_date,
                                 amount=money(-r.written_premium * frac), endorsement_id=None, description=f"Pro-rata return premium ({r.cancel_reason})"))
pt_df = pd.DataFrame(pt); print("premium txns", len(pt_df))

# ---------------- claims ----------------
P = pol_df.set_index("policy_id")
pc_by_pol = {k: v for k, v in pc_df.groupby("policy_id")}
endo_set = {k: set(v.endorsement_code) for k, v in end_df.groupby("policy_id")}
loc_by_pol = loc_df.groupby("policy_id").location_id.apply(list).to_dict()
veh_by_pol = veh_df.groupby("policy_id").vehicle_id.apply(list).to_dict()
rv_by_pol = loc_df.dropna(subset=["replacement_value"]).groupby("policy_id").replacement_value.sum().to_dict()
loss_med = {"WIND_HURRICANE":28000,"WIND_OTHER":6500,"HAIL":12000,"WATER_SUDDEN":9500,"WATER_GRADUAL":7000,"WATER_BACKUP":6000,"FLOOD":35000,
            "FIRE":42000,"LIGHTNING":3200,"SMOKE":4200,"THEFT":3600,"VANDALISM":2200,"MOLD":8500,"SINKHOLE":65000,"CGCC":90000,"TREE_FALL":7200,
            "COLLISION":6200,"GLASS":650,"ANIMAL":3600,"AUTO_BI":24000,"SLIP_FALL":15000,"DOG_BITE":12000,"PRODUCT_LIAB":60000,
            "WORKPLACE_INJURY":11000,"OCC_DISEASE":30000,"EQUIP_BREAKDOWN":15000}
loss_sig = {"FIRE":1.2,"AUTO_BI":1.3,"SLIP_FALL":1.25,"PRODUCT_LIAB":1.4,"WORKPLACE_INJURY":1.3,"OCC_DISEASE":1.1,"SINKHOLE":0.6,"CGCC":0.5}
mix = {"HO3": {"WATER_SUDDEN":.22,"WIND_OTHER":.10,"HAIL":.04,"WATER_GRADUAL":.07,"WATER_BACKUP":.06,"FIRE":.04,"LIGHTNING":.05,"SMOKE":.02,"THEFT":.08,
               "VANDALISM":.03,"MOLD":.04,"SINKHOLE":.025,"CGCC":.008,"TREE_FALL":.06,"SLIP_FALL":.05,"DOG_BITE":.03,"FLOOD":.02},
       "HO6": {"WATER_SUDDEN":.35,"WATER_GRADUAL":.08,"WATER_BACKUP":.07,"FIRE":.04,"SMOKE":.03,"THEFT":.12,"VANDALISM":.04,"MOLD":.06,"WIND_OTHER":.05,
               "SLIP_FALL":.06,"DOG_BITE":.04,"LIGHTNING":.03,"TREE_FALL":.02,"FLOOD":.01},
       "PAUTO": {"COLLISION":.48,"GLASS":.14,"ANIMAL":.06,"THEFT":.06,"VANDALISM":.05,"HAIL":.03,"FIRE":.01,"AUTO_BI":.15,"FLOOD":.02},
       "CPROP": {"WATER_SUDDEN":.18,"FIRE":.10,"THEFT":.12,"VANDALISM":.10,"WIND_OTHER":.12,"EQUIP_BREAKDOWN":.12,"WATER_GRADUAL":.06,"WATER_BACKUP":.05,
                 "MOLD":.03,"LIGHTNING":.04,"SMOKE":.03,"FLOOD":.02,"HAIL":.03},
       "GL": {"SLIP_FALL":.7,"PRODUCT_LIAB":.3}, "WC": {"WORKPLACE_INJURY":.88,"OCC_DISEASE":.12}}
claims = []
# CAT claims
cat_frac = {"CAT05":.62,"CAT09":.55,"CAT10":.5,"CAT01":.45,"CAT12":.5,"CAT03":.5,"CAT06":.35,"CAT08":.4,"CAT04":.3,"CAT02":.15,"CAT07":.2,"CAT11":.25}
pol_eff = pol_df.effective_date.to_numpy(); pol_exp = pol_df.expiration_date.to_numpy()
pol_end = np.array([c if c is not None else x for c, x in zip(pol_df.cancel_date, pol_df.expiration_date)])
for ce in ref.CAT_EVENTS:
    cid, name, et, s, e, cts = ce; s, e = D(s), D(e)
    fips = [ref.FIPS[c] for c in cts.split("|")]
    active = (pol_eff <= s) & (pol_end > s) & np.isin(pol_df.county_fips.to_numpy(), fips)
    for prods, frac in ((["HO3","HO6","CPROP"], cat_frac[cid]), (["PAUTO"], 0.08)):
        idx = np.where(active & np.isin(pol_df.product_code.to_numpy(), prods))[0]
        sel = rng.choice(idx, size=int(len(idx) * frac), replace=False) if len(idx) else []
        for j in sel:
            p = pol_df.product_code.iat[j]
            if et == "HURRICANE":
                per = rchoice(["WIND_HURRICANE","FLOOD","TREE_FALL","WATER_SUDDEN","MOLD"], [.72,.12,.08,.03,.05]) if p != "PAUTO" else rchoice(["FLOOD","WIND_HURRICANE"],[.7,.3])
            elif et == "TROPICAL_STORM":
                per = rchoice(["WIND_OTHER","FLOOD","TREE_FALL"], [.55,.3,.15]) if p != "PAUTO" else "FLOOD"
            elif et == "HAIL": per = "HAIL"
            else: per = rchoice(["WIND_OTHER","TREE_FALL"], [.7,.3]) if p != "PAUTO" else "HAIL"
            ld = s + timedelta(days=R.randint(0, (e - s).days))
            x = R.random()
            lag = R.expovariate(1/8) if x < .70 else (R.expovariate(1/60) if x < .95 else R.uniform(300, 1000))
            claims.append(dict(pi=j, peril=per, loss_date=ld, lag=int(lag), cat=cid))
n_cat = len(claims); print("cat claims", n_cat)
N_CLAIMS = 15000
freq = {"HO3":.09,"HO6":.07,"PAUTO":.12,"CPROP":.15,"GL":.06,"WC":.25}
expo = np.array([max(1, (min(en, ASOF - timedelta(days=5)) - ef).days) for ef, en in zip(pol_eff, pol_end)], dtype=float)
w = expo * pol_df.product_code.map(freq).to_numpy(); w = w / w.sum()
picks = rng.choice(NP, size=N_CLAIMS - n_cat, p=w)
for j in picks:
    p = pol_df.product_code.iat[j]; ef = pol_eff[j]; en = min(pol_end[j], ASOF - timedelta(days=1))
    per = rchoice(list(mix[p].keys()), list(mix[p].values()))
    if R.random() < 0.015:  # loss outside policy period
        ld = pol_exp[j] + timedelta(days=R.randint(1, 60)) if R.random() < .7 else ef - timedelta(days=R.randint(1, 30))
        if ld > ASOF - timedelta(days=2): ld = ef - timedelta(days=R.randint(1, 30))
    else:
        ld = ef + timedelta(days=R.randint(0, max(0, (en - ef).days - 1)))
    lag = int(R.expovariate(1/4)) if p not in ("GL","WC") else int(R.expovariate(1/12))
    claims.append(dict(pi=j, peril=per, loss_date=ld, lag=lag, cat=None))
for c in claims:
    c["report_date"] = min(c["loss_date"] + timedelta(days=c["lag"]), ASOF)
claims.sort(key=lambda c: (c["report_date"], c["loss_date"], c["pi"]))
cat_type = dict(zip(cat_df.cat_event_id, cat_df.event_type))
print("total claims", len(claims))

# claim processing
CL, CC, RES, PAY, SH, NOTE, PARTY, FR, SUB = [], [], [], [], [], [], [], [], []
ccid = rid = payid = shid = nid = ptyid = frid = subid = 0
peril_name = {p[0]: p[1].lower() for p in ref.PERILS}
prim = {"HO3": {"liab": ("HO3_E","HO3_F"), "prop": "HO3_A", "sec": ["HO3_C","HO3_D"]},
        "HO6": {"liab": ("HO6_E","HO6_F"), "prop": "HO6_A", "sec": ["HO6_C","HO6_D"]}}
def cov_for(p, per, covs):
    codes = set(covs.coverage_code)
    if p in ("HO3","HO6"):
        if per in ("SLIP_FALL","DOG_BITE"): return [prim[p]["liab"][0] if R.random() < .65 else prim[p]["liab"][1]]
        if per == "THEFT": return [f"{p}_C"]
        out = [prim[p]["prop"]]
        if R.random() < .35: out.append(R.choice(prim[p]["sec"]))
        return out
    if p == "PAUTO":
        if per == "COLLISION": return ["PA_COLL"] + (["PA_PD"] if R.random() < .3 else [])
        if per == "AUTO_BI": return [R.choices(["PA_PIP","PA_BI","PA_UM"],[.55,.35,.10])[0]]
        return ["PA_COMP"]
    if p == "CPROP":
        if per == "EQUIP_BREAKDOWN": return ["CP_BPP"]
        if per == "THEFT": return ["CP_BPP"]
        out = ["CP_BLDG"]
        if R.random() < .4: out.append("CP_BPP")
        if R.random() < .15: out.append("CP_BI")
        return out
    if p == "GL": return ["GL_OCC"] if per == "PRODUCT_LIAB" or R.random() < .8 else ["GL_MED"]
    return ["WC_P1"]
FIRST_NOTE = ["Insured called to report", "FNOL received via agent portal:", "FNOL received online:", "Claimant reported by phone:", "Agent emailed loss notice:"]
desc_t = {"WIND_HURRICANE":"Hurricane winds removed roof shingles; water intrusion into {room}.","WIND_OTHER":"Strong winds damaged {part}.",
          "HAIL":"Hail damaged {part}.","WATER_SUDDEN":"{src} failed suddenly; water damage to {room}.","WATER_GRADUAL":"Long-term leak from {src} discovered behind {room} wall; rot and staining.",
          "WATER_BACKUP":"Sewer/drain backed up into {room}.","FLOOD":"Rising flood water entered the {room}.","FIRE":"Fire started in the {room}.","LIGHTNING":"Lightning strike damaged electrical system and appliances.",
          "SMOKE":"Smoke damage from {smk}.","THEFT":"Items stolen: {items}.","VANDALISM":"Vandalism to {part}.","MOLD":"Mold growth found in {room}.","SINKHOLE":"Cracks in foundation and walls; sinkhole activity suspected.",
          "CGCC":"Abrupt collapse of ground cover; structure condemned.","TREE_FALL":"Tree fell onto {part}.","COLLISION":"Vehicle collided with {obj}.","GLASS":"Windshield cracked by road debris.",
          "ANIMAL":"Vehicle struck a {animal}.","AUTO_BI":"Auto accident; occupant injured ({inj}).","SLIP_FALL":"Visitor slipped and fell at {place}; {inj}.","DOG_BITE":"Insured's dog bit a visitor; {inj}.",
          "PRODUCT_LIAB":"Customer alleges injury from insured's product/work; {inj}.","WORKPLACE_INJURY":"Employee injured at work ({inj}).","OCC_DISEASE":"Employee reports occupational illness ({ill}).",
          "EQUIP_BREAKDOWN":"{equip} suffered electrical/mechanical breakdown."}
fill = dict(room=["kitchen","master bathroom","living room","hallway","garage","bedroom","laundry room","ceiling"], part=["roof","fence","pool screen enclosure","carport","exterior siding","windows","storefront"],
            src=["water heater","supply line to dishwasher","washing machine hose","A/C condensate line","toilet supply line"], smk=["a kitchen fire","a neighboring unit fire","a fireplace backdraft","an electrical fire in the garage"], items=["jewelry and laptop","bicycles and tools","TV and electronics","inventory and cash register"],
            obj=["another vehicle","a guardrail","a parked car","a light pole"], animal=["deer","wild hog","dog"], inj=["back strain","broken wrist","laceration","knee injury","concussion","neck strain"],
            place=["front steps","the store aisle","the pool deck","the parking lot"], ill=["repetitive strain","respiratory illness","hearing loss"], equip=["Walk-in cooler compressor","Main electrical panel","HVAC chiller","Commercial oven"])
def describe(per): return desc_t[per].format(**{k: R.choice(v) for k, v in fill.items()})
showcase = {}
for k, c in enumerate(claims):
    claim_id = k + 1; j = c["pi"]; r = P.iloc[j]; pid = int(pol_df.policy_id.iat[j]); p = r.product_code; per = c["peril"]
    ld, rd = c["loss_date"], c["report_date"]; covs = pc_by_pol[pid]; endos = endo_set.get(pid, set()); fam = ref.sec_family(p); S = ref.SECTIONS[fam]
    form_no = T["policy_form"].set_index("form_id").form_number[r.form_id] if False else None
    cat = c["cat"]; et = cat_type.get(cat)
    L = float(rng.lognormal(math.log(loss_med[per]), loss_sig.get(per, 0.9))) * (3 if p == "CPROP" else 1)
    L = round(min(L, 2500000), 2)
    # flags
    attorney = R.random() < (0.12 if cat else (0.09 if per in ("AUTO_BI","SLIP_FALL","PRODUCT_LIAB","DOG_BITE","WORKPLACE_INJURY") else 0.035))
    pub_adj = (p in ("HO3","HO6","CPROP")) and R.random() < (0.10 if cat else 0.03)
    litigation = attorney and R.random() < 0.45
    fs = float(rng.beta(1.3, 14))
    if c["lag"] > 120: fs += 0.15
    if (ld - r.effective_date).days < 30: fs += 0.12
    if L > 100000: fs += 0.05
    if R.random() < 0.012: fs = R.uniform(0.80, 0.97)
    fs = round(min(fs, 0.99), 3)
    # decision
    reason = None; decision = "COVERED"; ded = 0.0; ded_ref = None; cap_note = None
    end_dt = r.cancel_date if r.cancel_date else r.expiration_date
    cov_codes = cov_for(p, per, covs)
    have = set(covs.coverage_code)
    siu = fs >= ref.ESC["fraud_score"] or R.random() < 0.012
    fraud_outcome = None
    if siu:
        fraud_outcome = R.choices(["CONFIRMED_FRAUD","NO_FRAUD_FOUND","PENDING"],[.12,.7,.18])[0]
    if not (r.effective_date <= ld < end_dt): decision, reason = "DENIED", "LOSS_OUTSIDE_POLICY_PERIOD"
    elif any(cc not in have for cc in cov_codes): decision, reason = "DENIED", "NO_COVERAGE_ON_POLICY"
    elif fraud_outcome == "CONFIRMED_FRAUD": decision, reason = "DENIED", "MATERIAL_MISREPRESENTATION"
    elif p in ("HO3","HO6","CPROP") and per == "FLOOD": decision, reason = "EXCLUDED", "FLOOD_EXCLUSION"
    elif p in ("HO3","HO6","CPROP") and per == "WATER_GRADUAL": decision, reason = "EXCLUDED", "SEEPAGE_EXCLUSION"
    elif p in ("HO3","HO6") and per == "WATER_BACKUP" and "WBU" not in endos: decision, reason = "EXCLUDED", "WATER_BACKUP_EXCLUSION"
    elif p == "CPROP" and per == "WATER_BACKUP": decision, reason = "EXCLUDED", "WATER_BACKUP_EXCLUSION"
    elif p == "HO3" and per == "SINKHOLE" and "SNK" not in endos: decision, reason = "EXCLUDED", "EARTH_MOVEMENT_EXCLUSION"
    elif p == "CPROP" and per == "EQUIP_BREAKDOWN" and "EQB" not in endos: decision, reason = "EXCLUDED", "EQUIP_BREAKDOWN_EXCLUSION"
    elif p in ("HO3","HO6") and per == "WIND_HURRICANE" and (rd - ld).days > ref.HURR_NOTICE_DAYS[r.form_id]: decision, reason = "DENIED", "LATE_NOTICE"
    elif p == "GL" and R.random() < 0.04: decision, reason = "DENIED", "EXPECTED_OR_INTENDED"
    elif p == "WC" and R.random() < 0.05: decision, reason = "DENIED", "NOT_COURSE_OF_EMPLOYMENT"
    if p == "CPROP" and per == "EQUIP_BREAKDOWN" and decision == "COVERED": cov_codes = ["EQUIP_BRK"]
    if p in ("HO3","HO6") and per == "WATER_BACKUP" and decision == "COVERED": cov_codes = ["WATER_BACKUP"]
    # deductible
    if decision == "COVERED":
        if p in ("HO3","HO6") and cov_codes[0] in (f"{p}_A", f"{p}_C", f"{p}_B", "WATER_BACKUP"):
            Acov = float(covs[covs.coverage_code == f"{p}_A"].limit_amount.iat[0])
            if per == "WIND_HURRICANE" and et == "HURRICANE":
                ded = round(Acov * r.hurricane_deductible_pct / 100, 2); ded_ref = S["HURRICANE_DED"]
            elif per == "SINKHOLE": ded = round(Acov * 0.10, 2); ded_ref = S["SINKHOLE_DED"]
            elif per == "WATER_BACKUP": ded = max(1000.0, r.aop_deductible); ded_ref = "PHM-WBU Schedule"
            else: ded = float(r.aop_deductible); ded_ref = S["AOP_DED"]
        elif p == "CPROP":
            if cov_codes[0] == "EQUIP_BRK": ded = 2500.0; ded_ref = "PHM-EQB Schedule"
            elif per in ("WIND_HURRICANE","WIND_OTHER") and et in ("HURRICANE","TROPICAL_STORM"):
                B = float(covs[covs.coverage_code == "CP_BLDG"].limit_amount.iat[0]); ded = round(B * r.named_storm_deductible_pct / 100, 2); ded_ref = S["NAMED_STORM_DED"]
            else: ded = float(r.aop_deductible); ded_ref = S["AOP_DED"]
        elif p == "PAUTO":
            if per == "GLASS": ded = 0.0; ded_ref = S["GLASS_DED"]
            elif cov_codes[0] in ("PA_COLL","PA_COMP"):
                ded = float(covs[covs.coverage_code == cov_codes[0]].deductible_amount.iat[0]); ded_ref = S["PD_DED"]
        if ded > 0 and L <= ded: decision, reason = "BELOW_DEDUCTIBLE", "BELOW_DEDUCTIBLE"
    # cap
    cap = None
    if decision == "COVERED":
        if per == "MOLD" and p in ("HO3","HO6"):
            cap = 25000.0 if "MLD" in endos else float(ref.ED[r.form_id]["mold_limit"]); cap_note = S["MOLD_LIMIT"]
        elif per == "MOLD" and p == "CPROP": cap = 15000.0; cap_note = S["MOLD_LIMIT"]
        elif per == "WATER_BACKUP" and p in ("HO3","HO6"): cap = float(covs[covs.coverage_code == "WATER_BACKUP"].limit_amount.iat[0]); cap_note = "PHM-WBU limit"
    # payable split across coverages
    shares = [1.0] if len(cov_codes) == 1 else [0.7, 0.3]
    payable_total = 0.0; cc_rows = []
    for ci, (code, sh) in enumerate(zip(cov_codes, shares)):
        crow = covs[covs.coverage_code == code]
        pcid = int(crow.policy_coverage_id.iat[0]) if len(crow) else None
        lim = float(crow.limit_amount.iat[0]) if len(crow) and pd.notna(crow.limit_amount.iat[0]) else None
        loss_i = round(L * sh, 2)
        d_i = ded if ci == 0 else 0.0
        if decision == "COVERED":
            gross = loss_i
            if cap is not None: gross = min(gross, cap * sh)
            coins = None
            if p == "CPROP" and code == "CP_BLDG" and lim is not None and lim < 0.8 * rv_by_pol[pid]:
                coins = lim / (0.8 * rv_by_pol[pid]); gross = round(gross * coins, 2)
            if lim is not None: gross = min(gross, lim)
            pay_i = round(max(0.0, gross - d_i), 2)
        else: pay_i = 0.0; coins = None
        payable_total += pay_i
        ref_s = S.get(reason, "") if decision not in ("COVERED",) else (cap_note or ded_ref or "")
        if decision == "COVERED" and coins is not None: ref_s = f"{S['COINSURANCE']} (coinsurance factor {coins:.4f}); {ded_ref}"
        if decision != "COVERED": coins = None
        ccid += 1
        cc_rows.append(dict(claim_coverage_id=ccid, claim_id=claim_id, policy_coverage_id=pcid, coverage_code=code, coverage_decision=decision,
                            decision_reason_code=reason, form_reference=(f"{ref_s}" if ref_s else None), loss_amount=loss_i,
                            deductible_applied=money(d_i) if decision in ("COVERED","BELOW_DEDUCTIBLE") else 0.0, limit_applied=(cap * sh if cap is not None else lim),
                            payable_amount=money(pay_i)))
    # status / timeline
    age = (ASOF - rd).days
    p_open = 0.85 if age < 60 else (0.30 if age < 365 else 0.05)
    if litigation: p_open = min(0.9, p_open + 0.35)
    is_open = R.random() < p_open
    t_close = rd + timedelta(days=int(min(age, max(3, R.expovariate(1/45) + (60 if litigation else 0)))))
    if decision in ("DENIED","EXCLUDED") and not litigation: t_close = rd + timedelta(days=min(age, R.randint(10, 58)))
    reopened = (not is_open) and R.random() < 0.04 and (ASOF - t_close).days > 30
    if decision != "COVERED" and not is_open:
        closure = {"BELOW_DEDUCTIBLE":"CLOSED_BELOW_DEDUCTIBLE"}.get(decision, "CLOSED_DENIED")
    else: closure = "CLOSED_PAID" if not is_open else None
    if not is_open and decision == "COVERED" and R.random() < 0.02: closure = "CLOSED_WITHDRAWN"; payable_total = 0.0
    paid_frac = 1.0 if not is_open else (R.uniform(0, 0.6) if age > 20 else 0.0)
    if closure == "CLOSED_WITHDRAWN": paid_frac = 0.0
    if reopened: paid_frac = 1.0
    # pending decision for very new claims
    if is_open and age < 21:
        for x in cc_rows: x["coverage_decision"] = "PENDING"; x["decision_reason_code"] = None; x["payable_amount"] = 0.0; x["form_reference"] = None
    # adjuster assignment on initial estimate
    est = L * R.uniform(0.6, 1.4)
    atype = "DESK" if est <= 25000 else ("FIELD" if est <= 50000 else ("SENIOR" if est <= 250000 else "MANAGER"))
    if p in ("HO3","HO6","CPROP") and atype == "DESK" and R.random() < .4: atype = "FIELD"
    adjuster = int(rng.choice(ADJ_BY[atype]))
    siu_adj = int(rng.choice(ADJ_BY["SIU"])) if siu else None
    # reserves
    exp_ratio = R.uniform(0.03, 0.12) if decision == "COVERED" else R.uniform(0.01, 0.04)
    exp_total = round(L * exp_ratio, 2) if (decision == "COVERED" or R.random() < .5) else 0.0
    exp_paid = round(exp_total * (1.0 if not is_open else paid_frac), 2)
    ind_paid_total = 0.0; out_res = 0.0
    for x in cc_rows:
        pay_i = x["payable_amount"] if closure != "CLOSED_WITHDRAWN" else 0.0
        init = round(max(500.0, x["loss_amount"] * R.uniform(0.6, 1.4)), 2)
        bal = 0.0
        rid += 1; RES.append(dict(reserve_id=rid, claim_id=claim_id, claim_coverage_id=x["claim_coverage_id"], reserve_type="INDEMNITY", change_date=rd + timedelta(days=R.randint(0, 2)),
                                  change_amount=init, reserve_balance=init, set_by_adjuster_id=adjuster, reason="Initial reserve")); bal = init
        paid_i = round(pay_i * paid_frac, 2) if x["coverage_decision"] != "PENDING" else 0.0
        target = (pay_i - paid_i) if is_open else 0.0
        if is_open and x["coverage_decision"] == "PENDING": target = init
        if is_open and x["coverage_decision"] in ("DENIED","EXCLUDED","BELOW_DEDUCTIBLE"): target = 0.0
        for adjn in range(R.choice([0, 1, 1, 2])):
            mid = round((bal + target) / 2 + R.uniform(-0.1, 0.1) * bal, 2) if not is_open else round(bal * R.uniform(0.8, 1.3), 2)
            rid += 1; RES.append(dict(reserve_id=rid, claim_id=claim_id, claim_coverage_id=x["claim_coverage_id"], reserve_type="INDEMNITY",
                                      change_date=rd + timedelta(days=min(age, R.randint(5, 40))), change_amount=money(mid - bal), reserve_balance=mid, set_by_adjuster_id=adjuster, reason="Reserve adjustment after review"))
            bal = mid
        # payments reduce reserve: record final balance = target
        if abs(bal - (target + 0)) > 0.004:
            last_d = (t_close if not is_open else rd + timedelta(days=min(age, R.randint(10, 50))))
            rid += 1; RES.append(dict(reserve_id=rid, claim_id=claim_id, claim_coverage_id=x["claim_coverage_id"], reserve_type="INDEMNITY",
                                      change_date=last_d, change_amount=money(target - bal - (paid_i if False else 0)), reserve_balance=money(target), set_by_adjuster_id=adjuster,
                                      reason="Closing reserve" if not is_open else "Reserve set to remaining estimate"))
        out_res += target
        # payments
        if paid_i > 0:
            n = 1 if paid_i < 5000 else R.choice([1, 2, 2, 3])
            parts = np.round(np.diff(np.concatenate([[0], np.sort(rng.random(n - 1)), [1]])) * paid_i, 2); parts[-1] = round(paid_i - parts[:-1].sum(), 2)
            cum = 0.0
            for pi_, amt in enumerate(parts):
                pdte = rd + timedelta(days=min(age, max(3, int((((t_close if not is_open else ASOF) - rd).days) * (pi_ + 1) / (n + 0.3)))))
                cum += amt
                appr = adjuster if cum <= AUTH[adjuster] else (int(SUP[adjuster]) if pd.notna(SUP[adjuster]) else adjuster)
                if cum > AUTH.get(appr, 0) and ATYPE.get(appr) != "MANAGER": appr = int(rng.choice(ADJ_BY["MANAGER"]))
                payid += 1; PAY.append(dict(payment_id=payid, claim_id=claim_id, claim_coverage_id=x["claim_coverage_id"], payment_type="INDEMNITY", payment_date=pdte,
                                            payee_name=None, amount=money(amt), check_number=f"{7000000+payid}", payment_method=R.choice(["CHECK","ACH","ACH","ACH"]),
                                            approved_by_adjuster_id=appr, payment_status="CLEARED" if (ASOF - pdte).days > 10 else "ISSUED"))
                if R.random() < 0.01:  # voided + reissued
                    PAY[-1]["payment_status"] = "VOIDED"
                    payid += 1; PAY.append({**PAY[-1], "payment_id": payid, "check_number": f"{7000000+payid}", "payment_status": "CLEARED", "payment_date": min(ASOF, pdte + timedelta(days=5))})
        ind_paid_total += paid_i
    if exp_total > 0:
        rid += 1; RES.append(dict(reserve_id=rid, claim_id=claim_id, claim_coverage_id=cc_rows[0]["claim_coverage_id"], reserve_type="EXPENSE", change_date=rd + timedelta(days=1),
                                  change_amount=exp_total, reserve_balance=exp_total, set_by_adjuster_id=adjuster, reason="Initial expense reserve"))
        if exp_paid > 0:
            payid += 1; PAY.append(dict(payment_id=payid, claim_id=claim_id, claim_coverage_id=cc_rows[0]["claim_coverage_id"], payment_type="EXPENSE",
                                        payment_date=min(ASOF, (t_close if not is_open else rd + timedelta(days=min(age, 25)))), payee_name=R.choice(["Gulf Coast Independent Adjusters","Coastal Engineering Group","Sunrise Water Restoration","Statewide Defense Counsel LLP","Precision Appraisal Services"]),
                                        amount=exp_paid, check_number=f"{7000000+payid}", payment_method="ACH", approved_by_adjuster_id=adjuster, payment_status="CLEARED"))
        rem = round(exp_total - exp_paid, 2)
        rid += 1; RES.append(dict(reserve_id=rid, claim_id=claim_id, claim_coverage_id=cc_rows[0]["claim_coverage_id"], reserve_type="EXPENSE",
                                  change_date=min(ASOF, (t_close if not is_open else rd + timedelta(days=min(age, 25)))), change_amount=money(-exp_paid if is_open else -exp_total),
                                  reserve_balance=rem if is_open else 0.0, set_by_adjuster_id=adjuster, reason="Expense paid" if is_open else "Closing expense reserve"))
        if is_open: out_res += rem
    status = "OPEN" if is_open else ("REOPENED" if reopened else "CLOSED")
    if reopened: closure = None
    closed_date = t_close if not is_open else None
    CC.extend(cc_rows)
    loc = (loc_by_pol.get(pid) or [None])[0] if p in ("HO3","HO6","CPROP") else None
    veh = R.choice(veh_by_pol[pid]) if p == "PAUTO" else None
    claim = dict(claim_id=claim_id, claim_number=f"CLM-{claim_id:07d}", policy_id=pid, loss_date=ld, report_date=rd, peril_code=per, cat_event_id=cat,
                 loss_location_id=loc, vehicle_id=veh, loss_description=describe(per), claim_status=status, closure_reason=closure,
                 denial_reason_code=reason if decision in ("DENIED","EXCLUDED") else None, closed_date=closed_date if status == "CLOSED" else None, reopened_flag="Y" if reopened else "N",
                 assigned_adjuster_id=adjuster, siu_adjuster_id=siu_adj, attorney_rep_flag="Y" if attorney else "N", public_adjuster_flag="Y" if pub_adj else "N",
                 litigation_flag="Y" if litigation else "N", fraud_score=fs, gross_loss_estimate=money(L),
                 total_paid_indemnity=money(ind_paid_total), total_paid_expense=money(exp_paid), outstanding_reserve=money(out_res),
                 total_incurred=money(ind_paid_total + exp_paid + out_res), created_ts=f"{rd} {R.randint(7,19):02d}:{R.randint(0,59):02d}:00")
    CL.append(claim)
    # status history
    seq = [("FNOL_RECEIVED", rd), ("ASSIGNED", rd + timedelta(days=R.randint(0, 1))), ("CONTACT_MADE", rd + timedelta(days=R.randint(1, 3)))]
    if p in ("HO3","HO6","CPROP") and age > 5: seq.append(("INSPECTION_COMPLETED", rd + timedelta(days=min(age, R.randint(3, 12)))))
    if attorney or siu: seq.append(("RESERVATION_OF_RIGHTS", rd + timedelta(days=min(age, R.randint(10, 28)))))
    if siu: seq.append(("SIU_REFERRAL", rd + timedelta(days=min(age, R.randint(5, 20)))))
    if cc_rows[0]["coverage_decision"] != "PENDING": seq.append(("COVERAGE_DECISION", rd + timedelta(days=min(age, R.randint(8, 45)))))
    if litigation: seq.append(("IN_LITIGATION", rd + timedelta(days=min(age, R.randint(30, 200)))))
    if not is_open: seq.append(("CLOSED", t_close))
    if reopened: seq.append(("REOPENED", min(ASOF, t_close + timedelta(days=R.randint(30, 300)))))
    seq.sort(key=lambda x: x[1])
    for stt, dt in seq:
        shid += 1; SH.append(dict(status_history_id=shid, claim_id=claim_id, status=stt, status_date=min(dt, ASOF), changed_by_adjuster_id=adjuster if stt != "SIU_REFERRAL" else siu_adj))
    # parties
    insname = (ins_df.business_name.iat[r.insured_id-1] or f"{ins_df.first_name.iat[r.insured_id-1]} {ins_df.last_name.iat[r.insured_id-1]}")
    def party(role, name, comp=None):
        global ptyid
        ptyid += 1; PARTY.append(dict(party_id=ptyid, claim_id=claim_id, party_role=role, party_name=name, company_name=comp, phone=phone(), email=None if R.random() < .4 else f"party{ptyid}@example.com"))
    liab = per in ("SLIP_FALL","DOG_BITE","PRODUCT_LIAB","AUTO_BI","WORKPLACE_INJURY","OCC_DISEASE")
    party("INSURED", insname)
    if liab: party("CLAIMANT" if p != "WC" else "INJURED_WORKER", fk.name())
    if p in ("HO3","HO6","CPROP") and R.random() < .45: party("CONTRACTOR", fk.name(), R.choice(["Sunrise Water Restoration","Bay Area Roofing","Coastal Builders","Statewide Mitigation","Palm Restoration"]))
    if p == "PAUTO" and R.random() < .3: party("WITNESS", fk.name())
    if attorney: party("ATTORNEY", f"{fk.name()}, Esq.", f"{fk.last_name()} & {fk.last_name()} P.A.")
    if pub_adj: party("PUBLIC_ADJUSTER", fk.name(), R.choice(["Florida Claim Advocates","Premier Public Adjusters","Gulf Public Adjusting"]))
    if (p == "WC" or (p == "PAUTO" and per == "AUTO_BI")) and R.random() < .5: party("MEDICAL_PROVIDER", R.choice(["Orlando Health Clinic","Bayfront Urgent Care","Coastal Orthopedics","Sunshine Physical Therapy"]))
    # fraud
    if siu or R.random() < 0.02:
        codes = []
        if c["lag"] > 120: codes.append(("LATE_REPORTING","Loss reported more than 120 days after date of loss"))
        if (ld - r.effective_date).days < 30: codes.append(("POLICY_INCEPTION_PROXIMITY","Loss within 30 days of policy inception"))
        if L > 100000: codes.append(("LARGE_LOSS_ANOMALY","Loss amount unusual for risk profile"))
        codes += R.sample([("INFLATED_ESTIMATE","Contractor estimate exceeds pricing database by >40%"),("INCONSISTENT_STATEMENT","Recorded statement inconsistent with FNOL"),
                           ("PHOTO_METADATA_MISMATCH","Photo metadata predates reported loss date"),("PRIOR_LOSS_HISTORY","Multiple prior similar losses")], k=1)
        for code, d_ in codes[:2]:
            frid += 1; FR.append(dict(fraud_flag_id=frid, claim_id=claim_id, flag_code=code, flag_description=d_, flagged_date=rd + timedelta(days=min(age, R.randint(1, 20))),
                                      siu_referral="Y" if siu else "N", outcome=fraud_outcome if siu else "NOT_REFERRED"))
    # subrogation
    if decision == "COVERED" and not is_open and ((per == "COLLISION" and R.random() < .3) or (per in ("WATER_SUDDEN","FIRE") and R.random() < .08) or (per == "EQUIP_BREAKDOWN" and R.random() < .15)):
        dem = round(ind_paid_total + (ded if per != "GLASS" else 0), 2)
        st = R.choices(["RECOVERED","PARTIAL_RECOVERY","OPEN","CLOSED_NO_RECOVERY"],[.4,.25,.2,.15])[0]
        rec = dem if st == "RECOVERED" else (round(dem * R.uniform(.3, .8), 2) if st == "PARTIAL_RECOVERY" else 0.0)
        subid += 1; SUB.append(dict(subrogation_id=subid, claim_id=claim_id, target_party=R.choice(["At-fault driver's carrier","Appliance manufacturer","Plumbing contractor","Equipment vendor"]),
                                    opened_date=t_close, demand_amount=dem, recovered_amount=rec, deductible_recovered_to_insured=money(min(rec, ded)), status=st))
    # notes
    adjname = f"{adj_df.first_name.iat[adjuster-1]} {adj_df.last_name.iat[adjuster-1]}"
    fnol = f"{R.choice(FIRST_NOTE)} {claim['loss_description']} Loss date {ld}. Policy {r.policy_number} ({p}) in force {r.effective_date} to {r.expiration_date}."
    if cat: fnol += f" CAT event {cat} applies; follow CAT handling bulletin if issued."
    nid += 1; NOTE.append(dict(note_id=nid, claim_id=claim_id, adjuster_id=adjuster, note_ts=f"{rd} 09:{R.randint(10,59)}:00", note_type="FNOL", note_text=fnol))
    if cc_rows[0]["coverage_decision"] not in ("PENDING",):
        dsc = cc_rows[0]["coverage_decision"]
        if dsc == "COVERED":
            t = f"Coverage confirmed under {cc_rows[0]['coverage_code']}. Estimate ${L:,.2f}; deductible ${ded:,.2f} applied ({ded_ref or 'n/a'})."
            if cap is not None: t += f" Payment capped at ${cap:,.0f} per {cap_note}."
        elif dsc == "BELOW_DEDUCTIBLE": t = f"Covered peril but loss ${L:,.2f} does not exceed deductible ${ded:,.2f} ({ded_ref}). No payment owed; letter sent."
        else: t = f"Coverage {dsc.lower()}: {reason} per {S.get(reason, 'policy terms')}. Denial letter to issue within SLA."
        nid += 1; NOTE.append(dict(note_id=nid, claim_id=claim_id, adjuster_id=adjuster, note_ts=f"{min(ASOF, rd + timedelta(days=min(age, R.randint(5, 40))))} 14:{R.randint(10,59)}:00", note_type="COVERAGE", note_text=t))
    if R.random() < 0.15 or attorney or siu or ind_paid_total + exp_paid + out_res > AUTH[adjuster]:
        why = []
        if attorney: why.append("attorney representation")
        if pub_adj: why.append("public adjuster involved")
        if siu: why.append(f"fraud score {fs:.2f}, referred to SIU")
        if ind_paid_total + exp_paid + out_res > AUTH[adjuster]: why.append(f"incurred exceeds {ATYPE[adjuster].lower()} authority ${AUTH[adjuster]:,.0f}")
        t = ("Supervisor review: " + "; ".join(why) + ".") if why else f"Status update: claimant contacted; next review in 30 days. Handling adjuster {adjname}."
        nid += 1; NOTE.append(dict(note_id=nid, claim_id=claim_id, adjuster_id=adjuster, note_ts=f"{min(ASOF, rd + timedelta(days=min(age, R.randint(10, 60))))} 11:{R.randint(10,59)}:00",
                                   note_type="SUPERVISOR" if why else "STATUS", note_text=t))
    if not is_open and decision == "COVERED" and closure == "CLOSED_PAID":
        nid += 1; NOTE.append(dict(note_id=nid, claim_id=claim_id, adjuster_id=adjuster, note_ts=f"{t_close} 16:{R.randint(10,59)}:00", note_type="CLOSING",
                                   note_text=f"Final payment issued; total indemnity ${ind_paid_total:,.2f}. Closing claim."))
    if k % 20000 == 0: print("claims processed", k)

claim_df = pd.DataFrame(CL)
print("claims", len(claim_df), "cc", len(CC), "res", len(RES), "pay", len(PAY), "sh", len(SH), "notes", len(NOTE), "party", len(PARTY), "fraud", len(FR), "subro", len(SUB))
T.update(policy=pol_df.drop(columns=["acc_ix","seq_ix"]), policy_coverage=pc_df, risk_location=loc_df, vehicle=veh_df, policy_endorsement=end_df,
         premium_transaction=pt_df, claim=claim_df, claim_coverage=pd.DataFrame(CC), claim_reserve=pd.DataFrame(RES), claim_payment=pd.DataFrame(PAY),
         claim_status_history=pd.DataFrame(SH), claim_note=pd.DataFrame(NOTE), claim_party=pd.DataFrame(PARTY), fraud_flag=pd.DataFrame(FR), subrogation=pd.DataFrame(SUB))
# ---- post-processing: monotonic reserve dates and authority-consistent approvals
res = T["claim_reserve"].sort_values("reserve_id").reset_index(drop=True)
cld = claim_df.set_index("claim_id").closed_date
res["change_date"] = pd.to_datetime(res.change_date)
cd_ = pd.to_datetime(res.claim_id.map(cld))
res["change_date"] = res.change_date.where(cd_.isna() | (res.change_date <= cd_), cd_)
res["change_date"] = res.groupby(["claim_coverage_id","reserve_type"]).change_date.cummax().clip(upper=pd.Timestamp(ASOF)).dt.date
T["claim_reserve"] = res
pay = T["claim_payment"].copy(); pay["_d"] = pd.to_datetime(pay.payment_date)
pay = pay.sort_values(["claim_id","_d","payment_id"])
assigned = claim_df.set_index("claim_id").assigned_adjuster_id
mgrs = ADJ_BY["MANAGER"]; appr = []; cum = {}
for r in pay.itertuples():
    if r.payment_type != "INDEMNITY": appr.append(r.approved_by_adjuster_id); continue
    c0 = cum.get(r.claim_id, 0.0) + (r.amount if r.payment_status != "VOIDED" else 0.0)
    if r.payment_status != "VOIDED": cum[r.claim_id] = c0
    a0 = int(assigned[r.claim_id]); sup = SUP[a0]
    if c0 <= AUTH[a0]: appr.append(a0)
    elif pd.notna(sup) and AUTH[int(sup)] >= c0: appr.append(int(sup))
    else: appr.append(int(mgrs[r.claim_id % len(mgrs)]))
pay["approved_by_adjuster_id"] = appr
T["claim_payment"] = pay.drop(columns="_d").sort_values("payment_id").reset_index(drop=True)
# payee names on indemnity payments = insured
ins_name = {i: (b or f"{f} {l}") for i, b, f, l in zip(ins_df.insured_id, ins_df.business_name, ins_df.first_name, ins_df.last_name)}
cl_ins = claim_df.policy_id.map(pol_df.set_index("policy_id").insured_id)
cl_payee = dict(zip(claim_df.claim_id, cl_ins.map(ins_name)))
pay = T["claim_payment"]; m = pay.payee_name.isna(); pay.loc[m, "payee_name"] = pay.loc[m, "claim_id"].map(cl_payee)
for k, df in T.items():
    df.to_parquet(f"{OUT}/_clean/{k}.parquet", index=False)
print({k: len(v) for k, v in T.items()})
