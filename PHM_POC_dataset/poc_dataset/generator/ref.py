"""Reference data and business rules shared by the DB generator, PDF generator and eval builder.
Everything here is fictional. Company: Palmetto Harbor Mutual Insurance Company (PHM)."""

COMPANY = "Palmetto Harbor Mutual Insurance Company"
COMPANY_SHORT = "Palmetto Harbor Mutual"
DISCLAIMER = "FICTIONAL DOCUMENT - SYNTHETIC TRAINING DATA - NOT A REAL INSURANCE CONTRACT"
AS_OF = "2026-06-30"

# fips, county, main city, region, coastal(0/1), hurricane_zone(1 high..3 low), weight
COUNTIES = [
 ("12001","Alachua","Gainesville","North Central",0,3,2.8),("12003","Baker","Macclenny","North",0,3,0.3),
 ("12005","Bay","Panama City","Panhandle",1,1,1.8),("12007","Bradford","Starke","North",0,3,0.3),
 ("12009","Brevard","Melbourne","Space Coast",1,1,6.0),("12011","Broward","Fort Lauderdale","Southeast",1,1,19.0),
 ("12013","Calhoun","Blountstown","Panhandle",0,2,0.15),("12015","Charlotte","Punta Gorda","Southwest",1,1,1.9),
 ("12017","Citrus","Inverness","Nature Coast",1,2,1.5),("12019","Clay","Green Cove Springs","North",0,3,2.2),
 ("12021","Collier","Naples","Southwest",1,1,3.8),("12023","Columbia","Lake City","North",0,3,0.7),
 ("12027","DeSoto","Arcadia","Southwest",0,2,0.35),("12029","Dixie","Cross City","Nature Coast",1,2,0.17),
 ("12031","Duval","Jacksonville","North",1,2,9.9),("12033","Escambia","Pensacola","Panhandle",1,1,3.2),
 ("12035","Flagler","Palm Coast","Northeast",1,2,1.2),("12037","Franklin","Apalachicola","Panhandle",1,1,0.12),
 ("12039","Gadsden","Quincy","Big Bend",0,3,0.45),("12041","Gilchrist","Trenton","North Central",0,3,0.18),
 ("12043","Glades","Moore Haven","South Central",0,2,0.13),("12045","Gulf","Port St. Joe","Panhandle",1,1,0.15),
 ("12047","Hamilton","Jasper","North",0,3,0.14),("12049","Hardee","Wauchula","South Central",0,2,0.25),
 ("12051","Hendry","LaBelle","South Central",0,2,0.4),("12053","Hernando","Brooksville","Nature Coast",1,2,2.0),
 ("12055","Highlands","Sebring","South Central",0,2,1.0),("12057","Hillsborough","Tampa","Tampa Bay",1,1,15.0),
 ("12059","Holmes","Bonifay","Panhandle",0,3,0.2),("12061","Indian River","Vero Beach","Treasure Coast",1,1,1.6),
 ("12063","Jackson","Marianna","Panhandle",0,3,0.47),("12065","Jefferson","Monticello","Big Bend",0,3,0.15),
 ("12067","Lafayette","Mayo","Big Bend",0,3,0.08),("12069","Lake","Clermont","Central",0,2,3.8),
 ("12071","Lee","Fort Myers","Southwest",1,1,7.6),("12073","Leon","Tallahassee","Big Bend",0,3,3.0),
 ("12075","Levy","Bronson","Nature Coast",1,2,0.45),("12077","Liberty","Bristol","Panhandle",0,3,0.08),
 ("12079","Madison","Madison","Big Bend",0,3,0.18),("12081","Manatee","Bradenton","Tampa Bay",1,1,4.0),
 ("12083","Marion","Ocala","North Central",0,2,3.8),("12085","Martin","Stuart","Treasure Coast",1,1,1.6),
 ("12086","Miami-Dade","Miami","Southeast",1,1,27.0),("12087","Monroe","Key West","Keys",1,1,0.8),
 ("12089","Nassau","Fernandina Beach","North",1,2,0.9),("12091","Okaloosa","Fort Walton Beach","Panhandle",1,1,2.1),
 ("12093","Okeechobee","Okeechobee","South Central",0,2,0.4),("12095","Orange","Orlando","Central",0,2,14.0),
 ("12097","Osceola","Kissimmee","Central",0,2,4.0),("12099","Palm Beach","West Palm Beach","Southeast",1,1,15.0),
 ("12101","Pasco","New Port Richey","Tampa Bay",1,1,5.6),("12103","Pinellas","St. Petersburg","Tampa Bay",1,1,9.6),
 ("12105","Polk","Lakeland","Central",0,2,7.5),("12107","Putnam","Palatka","Northeast",0,3,0.7),
 ("12109","St. Johns","St. Augustine","Northeast",1,2,2.9),("12111","St. Lucie","Port St. Lucie","Treasure Coast",1,1,3.4),
 ("12113","Santa Rosa","Milton","Panhandle",1,1,1.9),("12115","Sarasota","Sarasota","Southwest",1,1,4.4),
 ("12117","Seminole","Sanford","Central",0,2,4.7),("12119","Sumter","The Villages","Central",0,3,1.3),
 ("12121","Suwannee","Live Oak","North",0,3,0.45),("12123","Taylor","Perry","Big Bend",1,2,0.22),
 ("12125","Union","Lake Butler","North",0,3,0.16),("12127","Volusia","Daytona Beach","Northeast",1,1,5.5),
 ("12129","Wakulla","Crawfordville","Big Bend",1,2,0.34),("12131","Walton","DeFuniak Springs","Panhandle",1,1,0.8),
 ("12133","Washington","Chipley","Panhandle",0,3,0.25),
]
FIPS = {c[1]: c[0] for c in COUNTIES}

PRODUCTS = [
 # code, name, lob, line_type
 ("HO3","Homeowners HO-3 Special Form","Personal Property","PERSONAL"),
 ("HO6","Condominium Unit-Owners HO-6","Personal Property","PERSONAL"),
 ("PAUTO","Personal Auto","Personal Auto","PERSONAL"),
 ("CPROP","Commercial Property","Commercial Property","COMMERCIAL"),
 ("GL","Commercial General Liability","Commercial Liability","COMMERCIAL"),
 ("WC","Workers Compensation and Employers Liability","Workers Compensation","COMMERCIAL"),
]

# base forms: form_id, form_number, product, edition_date, used for policies effective from/to
BASE_FORMS = [
 ("F01","PHM-HO3 (01 19)","HO3","2019-01-01",None,"2022-12-31"),
 ("F02","PHM-HO3 (01 23)","HO3","2023-01-01","2023-01-01",None),
 ("F03","PHM-HO6 (01 19)","HO6","2019-01-01",None,"2022-12-31"),
 ("F04","PHM-HO6 (01 23)","HO6","2023-01-01","2023-01-01",None),
 ("F05","PHM-PA (01 20)","PAUTO","2020-01-01",None,"2023-12-31"),
 ("F06","PHM-PA (01 24)","PAUTO","2024-01-01","2024-01-01",None),
 ("F07","PHM-CP (01 20)","CPROP","2020-01-01",None,"2022-12-31"),
 ("F08","PHM-CP (01 23)","CPROP","2023-01-01","2023-01-01",None),
 ("F09","PHM-GL (01 19)","GL","2019-01-01",None,None),
 ("F10","PHM-WC (01 19)","WC","2019-01-01",None,None),
]

# Edition-specific facts (single source of truth for PDFs, DB rules and evals)
ED = {
 "F01": dict(mold_limit=5000, hurr_notice="3 years", suit_limit="5 years", seepage="over a period of weeks, months or years", loss_assess=1000),
 "F02": dict(mold_limit=10000, hurr_notice="1 year", suit_limit="2 years", seepage="over a period of 14 days or more", loss_assess=1000),
 "F03": dict(mold_limit=5000, hurr_notice="3 years", suit_limit="5 years", seepage="over a period of weeks, months or years", loss_assess=1000),
 "F04": dict(mold_limit=10000, hurr_notice="1 year", suit_limit="2 years", seepage="over a period of 14 days or more", loss_assess=2000),
 "F05": dict(towing=75, rideshare_excl=True),
 "F06": dict(towing=100, rideshare_excl=True),
 "F07": dict(named_storm_pct=5, bi_wait_hours=72, mold_limit=15000),
 "F08": dict(named_storm_pct=3, bi_wait_hours=48, mold_limit=15000),
 "F09": dict(med_exp=5000),
 "F10": dict(),
}
HURR_NOTICE_DAYS = {"F01": 3*365, "F02": 365, "F03": 3*365, "F04": 365}

# endorsements: form_id, form_number, code, name, product(s), coverage_code added (or None), short effect
ENDORSEMENTS = [
 ("E01","PHM-WBU (01 19)","WBU","Water Back-Up and Sump Discharge or Overflow","HO3|HO6","WATER_BACKUP"),
 ("E02","PHM-HU5 (01 19)","HU5","Hurricane Deductible - 5 Percent Option","HO3",None),
 ("E03","PHM-SNK (01 19)","SNK","Sinkhole Loss Coverage","HO3",None),
 ("E04","PHM-RSP (01 21)","RSP","Roof Surfacing Payment Schedule","HO3",None),
 ("E05","PHM-OLI (01 19)","OLI","Ordinance or Law - Increased Amount (25 Percent)","HO3|HO6",None),
 ("E06","PHM-SPP (01 19)","SPP","Scheduled Personal Property","HO3|HO6","SCHED_PP"),
 ("E07","PHM-IDF (01 19)","IDF","Identity Fraud Expense","HO3|HO6","ID_FRAUD"),
 ("E08","PHM-MLD (01 19)","MLD","Fungi, Wet or Dry Rot - Increased Limit","HO3|HO6","MOLD_INC"),
 ("E09","PHM-LAS (01 19)","LAS","Loss Assessment - Increased Limit","HO6","LOSS_ASSESS_INC"),
 ("E10","PHM-UOR (01 19)","UOR","Unit-Owners Rental to Others","HO6",None),
 ("E11","PHM-GCT (01 19)","GCT","Golf Cart Physical Damage and Liability","HO3|HO6",None),
 ("E12","PHM-RNT (01 20)","RNT","Transportation Expenses / Rental Reimbursement","PAUTO","RENTAL"),
 ("E13","PHM-RSA (01 20)","RSA","Roadside Assistance","PAUTO","ROADSIDE"),
 ("E14","PHM-UMS (01 20)","UMS","Uninsured Motorist - Stacked","PAUTO",None),
 ("E15","PHM-EQB (01 20)","EQB","Equipment Breakdown","CPROP","EQUIP_BRK"),
 ("E16","PHM-BIX (01 20)","BIX","Business Income - Extended Period of Indemnity","CPROP",None),
 ("E17","PHM-SPL (01 20)","SPL","Spoilage Coverage","CPROP","SPOILAGE"),
 ("E18","PHM-AIV (01 19)","AIV","Additional Insured - Vendors","GL",None),
 ("E19","PHM-LIQ (01 19)","LIQ","Liquor Liability","GL",None),
 ("E20","PHM-WOS (01 19)","WOS","Waiver of Our Right to Recover From Others","WC",None),
]
ENDO_FACTS = {
 "WBU": dict(limit_options=[5000,10000,25000], deductible=1000),
 "HU5": dict(pct=5),
 "SNK": dict(ded_pct=10),
 "RSP": dict(age=15),
 "OLI": dict(pct=25),
 "IDF": dict(limit=25000),
 "MLD": dict(limit=25000),
 "LAS": dict(limit_options=[10000,25000,50000]),
 "RNT": dict(per_day=40, max_days=30),
 "RSA": dict(per_call=150, calls=4),
 "EQB": dict(deductible=2500),
 "BIX": dict(extra_days=90),
 "SPL": dict(limit=25000, deductible=500),
 "LIQ": dict(limit=1000000),
}

# coverage_type: code, product, name, group, default_limit, default_deductible (None = from declarations)
COVERAGE_TYPES = [
 ("HO3_A","HO3","Coverage A - Dwelling","PROPERTY"),("HO3_B","HO3","Coverage B - Other Structures","PROPERTY"),
 ("HO3_C","HO3","Coverage C - Personal Property","PROPERTY"),("HO3_D","HO3","Coverage D - Loss of Use","PROPERTY"),
 ("HO3_E","HO3","Coverage E - Personal Liability","LIABILITY"),("HO3_F","HO3","Coverage F - Medical Payments to Others","MEDICAL"),
 ("HO6_A","HO6","Coverage A - Dwelling (Unit Improvements)","PROPERTY"),("HO6_C","HO6","Coverage C - Personal Property","PROPERTY"),
 ("HO6_D","HO6","Coverage D - Loss of Use","PROPERTY"),("HO6_E","HO6","Coverage E - Personal Liability","LIABILITY"),
 ("HO6_F","HO6","Coverage F - Medical Payments to Others","MEDICAL"),("HO6_LA","HO6","Loss Assessment","PROPERTY"),
 ("PA_BI","PAUTO","Bodily Injury Liability","LIABILITY"),("PA_PD","PAUTO","Property Damage Liability","LIABILITY"),
 ("PA_PIP","PAUTO","Personal Injury Protection","MEDICAL"),("PA_UM","PAUTO","Uninsured Motorist","LIABILITY"),
 ("PA_COLL","PAUTO","Collision","PHYSICAL_DAMAGE"),("PA_COMP","PAUTO","Comprehensive (Other Than Collision)","PHYSICAL_DAMAGE"),
 ("PA_MED","PAUTO","Medical Payments","MEDICAL"),
 ("CP_BLDG","CPROP","Building","PROPERTY"),("CP_BPP","CPROP","Business Personal Property","PROPERTY"),
 ("CP_BI","CPROP","Business Income and Extra Expense","TIME_ELEMENT"),
 ("GL_OCC","GL","Coverage A - Bodily Injury and Property Damage (Each Occurrence)","LIABILITY"),
 ("GL_AGG","GL","General Aggregate","LIABILITY"),("GL_PCO","GL","Products-Completed Operations Aggregate","LIABILITY"),
 ("GL_PAI","GL","Coverage B - Personal and Advertising Injury","LIABILITY"),("GL_MED","GL","Coverage C - Medical Expense","MEDICAL"),
 ("GL_DRP","GL","Damage to Premises Rented to You","LIABILITY"),
 ("WC_P1","WC","Part One - Workers Compensation (Statutory)","WORKERS_COMP"),("WC_EL","WC","Part Two - Employers Liability","LIABILITY"),
 ("WATER_BACKUP","HO3|HO6","Water Back-Up and Sump Overflow (PHM-WBU)","PROPERTY"),
 ("SCHED_PP","HO3|HO6","Scheduled Personal Property (PHM-SPP)","PROPERTY"),
 ("ID_FRAUD","HO3|HO6","Identity Fraud Expense (PHM-IDF)","PROPERTY"),
 ("MOLD_INC","HO3|HO6","Fungi, Wet or Dry Rot - Increased Limit (PHM-MLD)","PROPERTY"),
 ("LOSS_ASSESS_INC","HO6","Loss Assessment - Increased Limit (PHM-LAS)","PROPERTY"),
 ("RENTAL","PAUTO","Rental Reimbursement (PHM-RNT)","PHYSICAL_DAMAGE"),
 ("ROADSIDE","PAUTO","Roadside Assistance (PHM-RSA)","PHYSICAL_DAMAGE"),
 ("EQUIP_BRK","CPROP","Equipment Breakdown (PHM-EQB)","PROPERTY"),
 ("SPOILAGE","CPROP","Spoilage (PHM-SPL)","PROPERTY"),
 ("CP_NAMED_STORM","CPROP","Named Storm (subject to named storm deductible)","PROPERTY"),
]

# perils: code, name, category, is_cat_peril, products allowed
PERILS = [
 ("WIND_HURRICANE","Hurricane windstorm","WEATHER",1,"HO3|HO6|CPROP|PAUTO"),
 ("WIND_OTHER","Windstorm other than hurricane","WEATHER",0,"HO3|HO6|CPROP"),
 ("HAIL","Hail","WEATHER",1,"HO3|HO6|CPROP|PAUTO"),
 ("WATER_SUDDEN","Sudden and accidental discharge of water","WATER",0,"HO3|HO6|CPROP"),
 ("WATER_GRADUAL","Continuous or repeated seepage or leakage","WATER",0,"HO3|HO6|CPROP"),
 ("WATER_BACKUP","Water back-up through sewer or drain / sump overflow","WATER",0,"HO3|HO6|CPROP"),
 ("FLOOD","Flood / surface water / storm surge","WATER",1,"HO3|HO6|CPROP|PAUTO"),
 ("FIRE","Fire","FIRE",0,"HO3|HO6|CPROP|PAUTO"),
 ("LIGHTNING","Lightning","WEATHER",0,"HO3|HO6|CPROP"),
 ("SMOKE","Smoke","FIRE",0,"HO3|HO6|CPROP"),
 ("THEFT","Theft","CRIME",0,"HO3|HO6|CPROP|PAUTO"),
 ("VANDALISM","Vandalism or malicious mischief","CRIME",0,"HO3|HO6|CPROP|PAUTO"),
 ("MOLD","Mold, fungi, wet or dry rot","WATER",0,"HO3|HO6|CPROP"),
 ("SINKHOLE","Sinkhole loss","EARTH",0,"HO3"),
 ("CGCC","Catastrophic ground cover collapse","EARTH",0,"HO3"),
 ("TREE_FALL","Falling objects / tree fall","WEATHER",0,"HO3|HO6|CPROP"),
 ("COLLISION","Collision with vehicle or object","AUTO",0,"PAUTO"),
 ("GLASS","Windshield / glass breakage","AUTO",0,"PAUTO"),
 ("ANIMAL","Contact with bird or animal","AUTO",0,"PAUTO"),
 ("AUTO_BI","Auto accident bodily injury","INJURY",0,"PAUTO"),
 ("SLIP_FALL","Slip, trip and fall on premises","INJURY",0,"HO3|HO6|GL"),
 ("DOG_BITE","Dog bite","INJURY",0,"HO3|HO6"),
 ("PRODUCT_LIAB","Products / completed operations","LIABILITY",0,"GL"),
 ("WORKPLACE_INJURY","Workplace accident","INJURY",0,"WC"),
 ("OCC_DISEASE","Occupational disease","INJURY",0,"WC"),
 ("EQUIP_BREAKDOWN","Mechanical / electrical equipment breakdown","PROPERTY",0,"CPROP"),
]

# CAT events (all fictional)
CAT_EVENTS = [
 ("CAT01","Hurricane Aurelia","HURRICANE","2019-09-02","2019-09-06","Palm Beach|Martin|St. Lucie|Brevard|Indian River"),
 ("CAT02","Tropical Storm Bastian","TROPICAL_STORM","2020-06-07","2020-06-09","Escambia|Santa Rosa|Okaloosa"),
 ("CAT03","Hurricane Corinne","HURRICANE","2020-10-09","2020-10-12","Bay|Gulf|Franklin|Walton"),
 ("CAT04","Central Florida Hailstorm","HAIL","2021-03-17","2021-03-18","Orange|Seminole|Osceola|Lake"),
 ("CAT05","Hurricane Delphine","HURRICANE","2022-09-27","2022-10-01","Lee|Charlotte|Collier|Sarasota|DeSoto"),
 ("CAT06","Hurricane Emeric","HURRICANE","2022-11-09","2022-11-11","Volusia|Flagler|St. Johns|Brevard"),
 ("CAT07","Tropical Storm Galen","TROPICAL_STORM","2023-06-14","2023-06-16","Miami-Dade|Broward|Monroe"),
 ("CAT08","Hurricane Helia","HURRICANE","2023-08-29","2023-08-31","Taylor|Dixie|Levy|Citrus|Hernando|Wakulla"),
 ("CAT09","Hurricane Ignatius","HURRICANE","2024-09-25","2024-09-28","Pinellas|Hillsborough|Pasco|Manatee"),
 ("CAT10","Hurricane Keturah","HURRICANE","2024-10-08","2024-10-11","Sarasota|Manatee|Hillsborough|Polk|Osceola|Orange"),
 ("CAT11","North Florida Tornado Outbreak","SEVERE_STORM","2025-04-12","2025-04-13","Leon|Gadsden|Jackson"),
 ("CAT12","Hurricane Marisol","HURRICANE","2025-09-18","2025-09-21","Monroe|Miami-Dade|Collier"),
]
# CAT bulletins (special handling) for these events
CAT_BULLETINS = {
 "CAT05": dict(no="CB-2022-03", field_authority=75000, desk_authority=40000, ale_advance=2500, contact_days=3),
 "CAT09": dict(no="CB-2024-02", field_authority=75000, desk_authority=40000, ale_advance=3000, contact_days=3),
 "CAT10": dict(no="CB-2024-03", field_authority=100000, desk_authority=50000, ale_advance=3000, contact_days=2),
 "CAT12": dict(no="CB-2025-01", field_authority=75000, desk_authority=40000, ale_advance=2500, contact_days=3),
 "CAT08": dict(no="CB-2023-02", field_authority=60000, desk_authority=35000, ale_advance=2000, contact_days=4),
}

ADJ_AUTHORITY = {"DESK": 25000, "FIELD": 50000, "SENIOR": 250000, "MANAGER": 3000000, "SIU": 25000}

# Escalation rules (SOP-06). Used by DB generator flags and evals.
ESC = dict(attorney=True, public_adjuster=True, fraud_score=0.80, litigation=True, denial_review_amount=50000,
           large_loss=100000, reopen=True)

# SLA (SOP-10)
SLA = dict(ack_days=7, contact_days=3, inspect_days=10, decide_days=60, ror_days=30, status_update_days=30)

def edition_for(product, eff_date):
    """return base form_id for a product + effective date string YYYY-MM-DD"""
    if product == "HO3": return "F02" if eff_date >= "2023-01-01" else "F01"
    if product == "HO6": return "F04" if eff_date >= "2023-01-01" else "F03"
    if product == "PAUTO": return "F06" if eff_date >= "2024-01-01" else "F05"
    if product == "CPROP": return "F08" if eff_date >= "2023-01-01" else "F07"
    if product == "GL": return "F09"
    return "F10"

# Section references used by claim decisions; PDF forms are numbered to match exactly.
SECTIONS = {
 "HO": {"FLOOD_EXCLUSION":"Section 5.3(a)","WATER_BACKUP_EXCLUSION":"Section 5.3(b)","SEEPAGE_EXCLUSION":"Section 5.4",
        "EARTH_MOVEMENT_EXCLUSION":"Section 5.2","LATE_NOTICE":"Section 8.1(b)","LOSS_OUTSIDE_POLICY_PERIOD":"Section 10.1",
        "MATERIAL_MISREPRESENTATION":"Section 10.4","MOLD_LIMIT":"Section 6.10","HURRICANE_DED":"Section 7.2",
        "AOP_DED":"Section 7.1","SINKHOLE_DED":"Section 7.3","BELOW_DEDUCTIBLE":"Section 7.1","LIAB":"Section 9.1","MEDPAY":"Section 9.2",
        "INTENTIONAL":"Section 9.3(a)"},
 "CPROP": {"FLOOD_EXCLUSION":"Section 4.1","EARTH_MOVEMENT_EXCLUSION":"Section 4.2","EQUIP_BREAKDOWN_EXCLUSION":"Section 4.3",
        "SEEPAGE_EXCLUSION":"Section 4.4","WATER_BACKUP_EXCLUSION":"Section 4.1(b)","MOLD_LIMIT":"Section 5.4","NAMED_STORM_DED":"Section 6.2","AOP_DED":"Section 6.1",
        "BELOW_DEDUCTIBLE":"Section 6.1","LOSS_OUTSIDE_POLICY_PERIOD":"Section 8.1","MATERIAL_MISREPRESENTATION":"Section 8.3","COINSURANCE":"Section 7.3"},
 "PAUTO": {"NO_COVERAGE_ON_POLICY":"Declarations and Part D","LOSS_OUTSIDE_POLICY_PERIOD":"General Provisions G.1",
        "MATERIAL_MISREPRESENTATION":"General Provisions G.4","GLASS_DED":"Part D.3(c)","PD_DED":"Part D.3","BELOW_DEDUCTIBLE":"Part D.3",
        "PIP":"Part B","BI":"Part A","UM":"Part C"},
 "GL": {"EXPECTED_OR_INTENDED":"Section I, Coverage A, Exclusion 2.a","LOSS_OUTSIDE_POLICY_PERIOD":"Section V.1",
        "MATERIAL_MISREPRESENTATION":"Section IV.6","OCC":"Section I, Coverage A","MED":"Section I, Coverage C"},
 "WC": {"NOT_COURSE_OF_EMPLOYMENT":"Part One, Section A","LOSS_OUTSIDE_POLICY_PERIOD":"General Section D",
        "MATERIAL_MISREPRESENTATION":"Part Four, Section F","P1":"Part One, Section B"},
}
def sec_family(product):
    return "HO" if product in ("HO3","HO6") else product
