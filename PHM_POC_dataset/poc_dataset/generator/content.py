"""Text content for policy forms, endorsements, SOPs and CAT bulletins.
Each builder returns (title, blocks, facts). blocks: list of ("h1"|"h2"|"p"|"ul"|"table", payload).
facts: list of dict(q, a, section, must) - `must` is a list of exact strings that must appear in the PDF text."""
import ref

def money(x): return f"${x:,.0f}"

# ------------------------------------------------------------------ property forms (HO3 / HO6)
def property_form(form_id):
    f = [b for b in ref.BASE_FORMS if b[0] == form_id][0]; num, prod, ed_date = f[1], f[2], f[3]; E = ref.ED[form_id]
    ho6 = prod == "HO6"; name = "Condominium Unit-Owners Policy (HO-6)" if ho6 else "Homeowners Policy - Special Form (HO-3)"
    B = []; F = []
    B += [("h1", f"{ref.COMPANY}\n{name}"), ("p", f"Form {num}. Edition date {ed_date}. Please read this policy carefully. It is a legal contract between you and us.")]
    B += [("h2", "SECTION 1 - AGREEMENT"), ("p", "We will provide the insurance described in this policy in return for the premium and compliance with all applicable provisions of this policy. "
          "This policy, the Declarations and any endorsements attached form the entire contract.")]
    B += [("h2", "SECTION 2 - DEFINITIONS"), ("ul", [
        "2.1 \"You\" and \"your\" mean the named insured shown in the Declarations and a resident spouse. \"We\", \"us\" and \"our\" mean the company providing this insurance.",
        "2.2 \"Bodily injury\" means bodily harm, sickness or disease, including required care, loss of services and death that results.",
        "2.3 \"Property damage\" means physical injury to, destruction of, or loss of use of tangible property.",
        "2.4 \"Residence premises\" means the " + ("unit" if ho6 else "one-family dwelling") + " where you reside, shown as the residence premises in the Declarations.",
        "2.5 \"Hurricane\" means a storm system declared to be a hurricane by the National Hurricane Center. A hurricane occurrence begins when a hurricane watch or warning is issued for any part of Florida and ends 72 hours after the termination of the last hurricane watch or warning for any part of Florida.",
        "2.6 \"Sudden and accidental\" means abrupt and unexpected, not gradual. A discharge of water that continues or repeats " + E["seepage"] + " is not sudden and accidental.",
        "2.7 \"Flood\" means a general and temporary condition of partial or complete inundation of normally dry land from the overflow of inland or tidal waters, storm surge, or the unusual and rapid accumulation of surface water from any source.",
        "2.8 \"Sinkhole\" means a landform created by subsidence of soil, sediment or rock as underlying strata are dissolved by groundwater.",
        "2.9 \"Catastrophic ground cover collapse\" means geological activity that results in the abrupt collapse of the ground cover, a depression visible to the naked eye, structural damage to the building including the foundation, and the building being condemned and ordered vacated by the governmental agency authorized to do so.",
        "2.10 \"Actual cash value\" means replacement cost less depreciation. \"Replacement cost\" means the cost to repair or replace with material of like kind and quality without deduction for depreciation."])]
    if ho6:
        cov = [("A", "Dwelling (Unit Improvements)", "We cover alterations, appliances, fixtures and improvements that are part of the building contained within your unit, and items of real property that pertain exclusively to your unit, when the association's master policy does not cover them."),
               ("C", "Personal Property", "We cover personal property owned or used by an insured while it is anywhere in the world. Coverage for property away from the residence premises is limited to 10% of the Coverage C limit."),
               ("D", "Loss of Use", "If a covered loss makes your unit uninhabitable, we cover Additional Living Expense up to 40% of the Coverage C limit, for the shortest time required to repair or for your household to permanently relocate.")]
    else:
        cov = [("A", "Dwelling", "We cover the dwelling on the residence premises, including attached structures, and materials and supplies on or next to the premises used to construct, alter or repair the dwelling."),
               ("B", "Other Structures", "We cover other structures on the residence premises set apart from the dwelling by clear space, such as detached garages, fences and pool screen enclosures. The limit is 10% of the Coverage A limit."),
               ("C", "Personal Property", "We cover personal property owned or used by an insured while it is anywhere in the world. The limit is 50% of the Coverage A limit unless the Declarations show otherwise. Property away from the residence premises is limited to 10% of the Coverage C limit."),
               ("D", "Loss of Use", "If a covered loss makes the residence premises unfit to live in, we cover Additional Living Expense up to 20% of the Coverage A limit, for the shortest time required to repair or replace the damage.")]
    B += [("h2", "SECTION 3 - PROPERTY COVERAGES")]
    for i, (k, t, d) in enumerate(cov, 1): B += [("p", f"3.{i} Coverage {k} - {t}. {d}")]
    la = E["loss_assess"]
    addl = [f"3.{len(cov)+1} Additional Coverages:",
            "(a) Debris Removal: reasonable expense to remove debris of covered property; an additional 5% of the limit applies when the limit is exhausted.",
            "(b) Reasonable Repairs: the reasonable cost of necessary measures taken solely to protect covered property from further damage.",
            "(c) Trees, Shrubs and Other Plants: up to 5% of the Coverage A limit, but not more than $500 for any one tree, shrub or plant.",
            "(d) Fire Department Service Charge: up to $500.",
            f"(e) Loss Assessment: up to {money(la)} for your share of an assessment charged by an association of property owners for a covered loss.",
            "(f) Ordinance or Law: up to 10% of the Coverage A limit for increased costs to comply with building codes after a covered loss (25% when endorsement PHM-OLI is attached).",
            "(g) Catastrophic Ground Cover Collapse: we insure for direct physical loss caused by catastrophic ground cover collapse. The All Other Perils deductible applies."]
    B += [("ul", addl)]
    F += [dict(q=f"Under form {num}, what is the loss assessment additional coverage limit?", a=f"{money(la)} (Section 3, Additional Coverages (e)).", section="Section 3 (e)", must=[f"up to {money(la)} for your share"]),
          dict(q=f"Under form {num}, what is the most paid for any one tree, shrub or plant?", a="$500 per tree, shrub or plant, within 5% of the Coverage A limit (Section 3 (c)).", section="Section 3 (c)", must=["not more than $500 for any one tree"])]
    if not ho6: F += [dict(q=f"Under form {num}, what is the Coverage B Other Structures limit?", a="10% of the Coverage A limit (Section 3.2).", section="Section 3.2", must=["The limit is 10% of the Coverage A limit"])]
    B += [("h2", "SECTION 4 - PERILS INSURED AGAINST"), ("p", "4.1 Coverage A and B: we insure against risk of direct physical loss to property described in Coverages A and B unless the loss is excluded in Section 5."),
          ("p", "4.2 Coverage C: we insure for direct physical loss caused by fire or lightning; windstorm or hail; explosion; riot; aircraft; vehicles; smoke; vandalism or malicious mischief; theft; falling objects; weight of ice, snow or sleet; accidental discharge or overflow of water or steam; sudden and accidental tearing apart of a heating or air conditioning system; freezing; and sudden and accidental damage from artificially generated electrical current.")]
    B += [("h2", "SECTION 5 - EXCLUSIONS"), ("p", "We do not insure for loss caused directly or indirectly by any of the following. Such loss is excluded regardless of any other cause or event contributing concurrently or in any sequence to the loss."),
          ("ul", ["5.1 Ordinance or Law, except as provided in Section 3 Additional Coverages (f).",
                  "5.2 Earth Movement, meaning earthquake, landslide, mudslide, sinkhole or subsidence, and any other earth sinking, rising or shifting. Sinkhole loss is excluded unless endorsement PHM-SNK is attached. This exclusion does not apply to catastrophic ground cover collapse.",
                  "5.3 Water, meaning: (a) flood, surface water, waves, tidal water, storm surge, overflow of a body of water, or spray from any of these, whether or not driven by wind; (b) water or water-borne material which backs up through sewers or drains or which overflows or is discharged from a sump, sump pump or related equipment, unless endorsement PHM-WBU is attached; (c) water below the surface of the ground, including water which seeps or leaks through a building, sidewalk, foundation, driveway or swimming pool.",
                  "5.4 Continuous or Repeated Seepage or Leakage of water or steam " + E["seepage"] + " from within a plumbing, heating, air conditioning or fire protective sprinkler system or a household appliance, and any resulting deterioration, rot or mold.",
                  "5.5 Wear and tear, marring, deterioration, mechanical breakdown, latent defect, inherent vice, rust or corrosion.",
                  "5.6 Neglect, meaning neglect of an insured to use all reasonable means to save and preserve property at and after the time of a loss.",
                  "5.7 War, including undeclared war, civil war, insurrection, rebellion or revolution.",
                  "5.8 Nuclear hazard.",
                  "5.9 Intentional loss, meaning any loss arising out of any act an insured commits or conspires to commit with the intent to cause a loss.",
                  "5.10 Power failure, meaning the failure of power or other utility service if the failure takes place off the residence premises.",
                  "5.11 Governmental action, meaning destruction, confiscation or seizure of property by order of any governmental or public authority.",
                  "5.12 Fungi, wet or dry rot, or bacteria, except as provided in Section 6.10."])]
    F += [dict(q=f"Is flood or storm surge damage covered under form {num}?", a="No. Flood, surface water and storm surge are excluded under Section 5.3(a), whether or not driven by wind.", section="Section 5.3(a)", must=["storm surge", "whether or not driven by wind"]),
          dict(q=f"Is water that backs up through a sewer or drain covered under form {num}?", a="Not under the base form: Section 5.3(b) excludes it unless endorsement PHM-WBU is attached.", section="Section 5.3(b)", must=["backs up through sewers or drains", "unless endorsement PHM-WBU is attached"]),
          dict(q=f"How does form {num} define a leak that is not sudden and accidental?", a=f"A discharge that continues or repeats {E['seepage']} is excluded as continuous or repeated seepage (Sections 2.6 and 5.4).", section="Section 5.4", must=[E["seepage"]]),
          dict(q=f"Is sinkhole loss covered under form {num}?", a="No, sinkhole is excluded under Earth Movement (Section 5.2) unless endorsement PHM-SNK is attached; catastrophic ground cover collapse remains covered.", section="Section 5.2", must=["Sinkhole loss is excluded unless endorsement PHM-SNK is attached"])] if not ho6 else \
         [dict(q=f"Is flood damage covered under the condo form {num}?", a="No. Flood, surface water and storm surge are excluded under Section 5.3(a).", section="Section 5.3(a)", must=["storm surge"])]
    sl = [("Money, bank notes, coins, gold other than goldware", 200), ("Securities, accounts, deeds, tickets, stamps", 1500), ("Watercraft, including trailers, furnishings and equipment", 1500),
          ("Trailers not used with watercraft", 1500), ("Theft of jewelry, watches, furs, precious stones", 1500), ("Theft of firearms", 2500), ("Theft of silverware, goldware, pewterware", 2500),
          ("Business property on the residence premises", 2500), ("Business property away from the residence premises", 1500)]
    B += [("h2", "SECTION 6 - SPECIAL LIMITS OF LIABILITY (COVERAGE C)"), ("p", "The special limit for each category below is the total limit for each loss for all property in that category."),
          ("table", [["Item", "Category", "Limit"]] + [[f"6.{i}", t, money(v)] for i, (t, v) in enumerate(sl, 1)] + [["6.10", "Fungi, wet or dry rot, or bacteria (mold) remediation, all coverages combined, per policy period", money(E["mold_limit"])]])]
    B += [("p", f"6.10 Mold. We will pay up to {money(E['mold_limit'])} in total during the policy period for loss caused by fungi, wet or dry rot or bacteria resulting from a covered peril, including the cost to remove and test. "
                "This is the most we will pay regardless of the number of locations or claims. Endorsement PHM-MLD increases this limit to $25,000.")]
    F += [dict(q=f"What is the mold (fungi) limit under form {num}?", a=f"{money(E['mold_limit'])} per policy period, all coverages combined (Section 6.10); $25,000 with endorsement PHM-MLD.", section="Section 6.10", must=[f"We will pay up to {money(E['mold_limit'])} in total during the policy period"]),
          dict(q=f"What is the special limit for theft of jewelry and watches under form {num}?", a="$1,500 (Section 6.5).", section="Section 6.5", must=["Theft of jewelry, watches, furs, precious stones"]),
          dict(q=f"What is the special limit for money under form {num}?", a="$200 (Section 6.1).", section="Section 6.1", must=["Money, bank notes, coins"])]
    B += [("h2", "SECTION 7 - DEDUCTIBLES"),
          ("p", "7.1 All Other Perils Deductible. Unless otherwise noted, we will pay only that part of the total of all loss payable that exceeds the All Other Perils deductible shown in the Declarations ($500, $1,000 or $2,500). If the loss is equal to or less than the deductible, no payment is made."),
          ("p", "7.2 Hurricane Deductible. For loss caused by the peril of windstorm during a hurricane, the hurricane deductible applies instead of the All Other Perils deductible. The hurricane deductible is 2% of the Coverage A limit shown in the Declarations, unless endorsement PHM-HU5 is attached, in which case it is 5% of the Coverage A limit. "
                "The hurricane deductible applies on a calendar-year basis. Windstorm from a tropical storm that is not a hurricane is subject to the All Other Perils deductible."),
          ("p", "7.3 Sinkhole Deductible. When endorsement PHM-SNK is attached, sinkhole loss is subject to a deductible of 10% of the Coverage A limit.")]
    F += [dict(q=f"How is the hurricane deductible calculated under form {num}?", a="2% of the Coverage A limit (5% with endorsement PHM-HU5), applied instead of the All Other Perils deductible for hurricane windstorm loss; calendar-year basis (Section 7.2).", section="Section 7.2", must=["2% of the Coverage A limit", "calendar-year basis"]),
          dict(q=f"Which deductible applies to wind damage from a tropical storm that is not a hurricane under form {num}?", a="The All Other Perils deductible (Section 7.2).", section="Section 7.2", must=["tropical storm that is not a hurricane is subject to the All Other Perils deductible"])]
    B += [("h2", "SECTION 8 - SECTION I CONDITIONS"),
          ("ul", ["8.1 Duties After Loss. In case of a loss to covered property, you must see that the following are done:",
                  "(a) Give prompt notice to us or your agent. In case of theft, also notify the police within 72 hours.",
                  f"(b) For loss caused by windstorm or hurricane, notice of the claim, supplemental claim or reopened claim must be given to us within {E['hurr_notice']} after the date of loss. A claim reported after {E['hurr_notice']} is barred.",
                  "(c) Protect the property from further damage and make reasonable and necessary repairs; keep an accurate record of repair expenses.",
                  "(d) Prepare an inventory of damaged personal property within 60 days after our request.",
                  "(e) As often as we reasonably require, show the damaged property, provide records and documents, and submit to examination under oath.",
                  "8.2 Loss Settlement. Coverage A and B losses are settled at replacement cost without deduction for depreciation, subject to the limit of liability. Coverage C losses are settled at actual cash value unless the Declarations show personal property replacement cost.",
                  "8.3 Appraisal. If you and we fail to agree on the amount of loss, either may demand an appraisal. Each party selects a competent and impartial appraiser within 20 days.",
                  f"8.4 Suit Against Us. No action can be brought against us unless there has been full compliance with all policy provisions and the action is started within {E['suit_limit']} after the date of loss.",
                  "8.5 Loss Payment. We will pay or deny the claim, in whole or in part, within 60 days after we receive notice of the claim, unless factors beyond our control reasonably prevent payment."])]
    F += [dict(q=f"Under form {num}, how long does an insured have to report a hurricane or windstorm claim?", a=f"Within {E['hurr_notice']} after the date of loss; later claims are barred (Section 8.1(b)).", section="Section 8.1(b)", must=[f"must be given to us within {E['hurr_notice']} after the date of loss"]),
          dict(q=f"Within how many hours must a theft be reported to police under form {num}?", a="Within 72 hours (Section 8.1(a)).", section="Section 8.1(a)", must=["notify the police within 72 hours"]),
          dict(q=f"How long does the insurer have to pay or deny a claim under form {num}?", a="60 days after receiving notice of the claim (Section 8.5).", section="Section 8.5", must=["within 60 days after we receive notice of the claim"]),
          dict(q=f"What is the time limit to file suit against the company under form {num}?", a=f"{E['suit_limit']} after the date of loss (Section 8.4).", section="Section 8.4", must=[f"started within {E['suit_limit']} after the date of loss"])]
    B += [("h2", "SECTION 9 - SECTION II LIABILITY COVERAGES"),
          ("p", "9.1 Coverage E - Personal Liability. If a claim is made or suit is brought against an insured for damages because of bodily injury or property damage caused by an occurrence, we will pay up to our limit of liability and provide a defense at our expense."),
          ("p", "9.2 Coverage F - Medical Payments to Others. We will pay the necessary medical expenses incurred within three years from the date of an accident causing bodily injury to others, up to the limit shown in the Declarations ($1,000 or $5,000 per person), regardless of fault."),
          ("ul", ["9.3 Section II Exclusions. Coverages E and F do not apply to: (a) bodily injury or property damage which is expected or intended by an insured; (b) business activities or professional services; (c) the ownership or use of motor vehicles, except golf carts when endorsement PHM-GCT is attached; (d) bodily injury to you or a resident relative.",
                  "9.4 Animal Liability. Coverage E for bodily injury caused by a dog that has bitten a person before the policy inception is limited to $50,000 per occurrence."])]
    F += [dict(q=f"What is the liability limit for injuries caused by a dog with a prior bite history under form {num}?", a="$50,000 per occurrence (Section 9.4).", section="Section 9.4", must=["limited to $50,000 per occurrence"])]
    B += [("h2", "SECTION 10 - GENERAL CONDITIONS"),
          ("ul", ["10.1 Policy Period. This policy applies only to loss which occurs during the policy period shown in the Declarations. Loss before the effective date or after the expiration or cancellation date is not covered.",
                  "10.2 Cancellation. You may cancel at any time by notifying us. We may cancel for nonpayment of premium with 10 days notice. When the policy has been in effect for 90 days or less we may cancel for any reason with 20 days notice. After 90 days we may cancel only for specified reasons with 120 days notice.",
                  "10.3 Nonrenewal. We may elect not to renew this policy by giving at least 120 days notice before the expiration date.",
                  "10.4 Concealment or Fraud. This entire policy will be void if, whether before or after a loss, an insured has intentionally concealed or misrepresented any material fact or circumstance, engaged in fraudulent conduct, or made false statements relating to this insurance.",
                  "10.5 Subrogation. An insured may waive in writing before a loss all rights of recovery against any person. If not waived, we may require an assignment of rights of recovery for a loss to the extent that payment is made by us."])]
    F += [dict(q=f"How much notice must the company give before nonrenewing a policy written on form {num}?", a="At least 120 days before the expiration date (Section 10.3).", section="Section 10.3", must=["giving at least 120 days notice"]),
          dict(q=f"Is a loss that happens after the policy is cancelled covered under form {num}?", a="No. Only loss during the policy period is covered (Section 10.1).", section="Section 10.1", must=["after the expiration or cancellation date is not covered"])]
    for x in F: x["doc"] = num
    return f"{name} - {num}", B, F

# ------------------------------------------------------------------ commercial property
def cp_form(form_id):
    num = [b for b in ref.BASE_FORMS if b[0] == form_id][0][1]; E = ref.ED[form_id]; B = []; F = []
    B += [("h1", f"{ref.COMPANY}\nCommercial Property Coverage Form"), ("p", f"Form {num}. Various provisions in this policy restrict coverage. Read the entire policy carefully.")]
    B += [("h2", "SECTION 1 - COVERED PROPERTY"), ("ul", ["1.1 Building: the building or structure described in the Declarations, including completed additions, fixtures, permanently installed machinery and equipment.",
          "1.2 Business Personal Property: furniture, fixtures, machinery, stock and tenant's improvements located in or on the building or within 100 feet of the premises.",
          f"1.3 Business Income and Extra Expense: actual loss of business income sustained due to the necessary suspension of operations caused by direct physical loss to covered property, for up to 12 consecutive months. Coverage begins {E['bi_wait_hours']} hours after the time of direct physical loss (waiting period)."])]
    F += [dict(q=f"What is the business income waiting period under commercial property form {num}?", a=f"{E['bi_wait_hours']} hours after the direct physical loss (Section 1.3).", section="Section 1.3", must=[f"Coverage begins {E['bi_wait_hours']} hours after the time of direct physical loss"])]
    B += [("h2", "SECTION 2 - COVERED CAUSES OF LOSS"), ("p", "2.1 Covered Causes of Loss means direct physical loss unless the loss is excluded or limited in this form.")]
    B += [("h2", "SECTION 3 - ADDITIONAL COVERAGES"), ("ul", ["3.1 Debris Removal: up to 25% of the amount paid for direct physical loss plus the deductible.", "3.2 Preservation of Property: up to 30 days while property is moved to protect it.",
          "3.3 Fire Department Service Charge: up to $1,000.", "3.4 Pollutant Clean-Up: up to $10,000 per 12-month policy period."])]
    B += [("h2", "SECTION 4 - EXCLUSIONS"), ("ul", ["4.1 Water: (a) flood, surface water, waves, tides, tidal waves, storm surge, or overflow of any body of water, whether or not driven by wind; (b) water that backs up or overflows from a sewer, drain or sump.",
          "4.2 Earth Movement, including earthquake, landslide, mine subsidence, sinkhole collapse and earth sinking, rising or shifting.",
          "4.3 Mechanical or electrical breakdown of equipment, including boilers, compressors and electrical panels, unless endorsement PHM-EQB is attached.",
          "4.4 Continuous or repeated seepage or leakage of water that occurs over a period of 14 days or more.",
          "4.5 Wear and tear, rust, corrosion, decay, deterioration, hidden or latent defect.", "4.6 Dishonest or criminal acts by you, your partners, employees or directors.",
          "4.7 Vacancy: if the building has been vacant for more than 60 consecutive days before the loss, we will not pay for vandalism, sprinkler leakage, building glass breakage, water damage or theft, and we will reduce any other payment by 15%."])]
    F += [dict(q=f"Is mechanical breakdown of a walk-in cooler covered under commercial property form {num}?", a="Not under the base form: Section 4.3 excludes equipment breakdown unless endorsement PHM-EQB is attached.", section="Section 4.3", must=["unless endorsement PHM-EQB is attached"]),
          dict(q=f"What happens to a commercial property claim if the building was vacant over 60 days (form {num})?", a="No payment for vandalism, sprinkler leakage, glass breakage, water damage or theft, and other payments are reduced by 15% (Section 4.7).", section="Section 4.7", must=["reduce any other payment by 15%"])]
    B += [("h2", "SECTION 5 - LIMITS OF INSURANCE"), ("ul", ["5.1 The most we will pay for loss in any one occurrence is the applicable limit shown in the Declarations.", "5.2 Outdoor signs: $2,500 per sign.",
          "5.3 Outdoor property (fences, antennas, trees, shrubs): $10,000 total, not more than $1,000 per tree, shrub or plant.",
          f"5.4 Fungi, wet rot, dry rot and bacteria: the most we will pay is {money(E['mold_limit'])} in a 12-month policy period, regardless of the number of claims."])]
    F += [dict(q=f"What is the mold limit on commercial property form {num}?", a=f"{money(E['mold_limit'])} per 12-month policy period (Section 5.4).", section="Section 5.4", must=[f"the most we will pay is {money(E['mold_limit'])} in a 12-month policy period"])]
    B += [("h2", "SECTION 6 - DEDUCTIBLES"), ("p", "6.1 We will not pay for loss in any one occurrence until the amount of loss exceeds the deductible shown in the Declarations ($1,000, $2,500 or $5,000)."),
          ("p", f"6.2 Named Storm Deductible. For loss caused by windstorm during a named storm (a storm named by the National Hurricane Center, including a tropical storm or hurricane), the deductible is {E['named_storm_pct']}% of the Building limit of insurance shown in the Declarations, instead of the deductible in 6.1.")]
    F += [dict(q=f"What is the named storm deductible under commercial property form {num}?", a=f"{E['named_storm_pct']}% of the Building limit, for windstorm during any storm named by the National Hurricane Center, including tropical storms (Section 6.2).", section="Section 6.2", must=[f"the deductible is {E['named_storm_pct']}% of the Building limit"])]
    B += [("h2", "SECTION 7 - LOSS CONDITIONS"), ("ul", ["7.1 Duties in the event of loss: notify us promptly, notify police if a law may have been broken, take reasonable steps to protect the property, and provide an inventory within 60 days of our request.",
          "7.2 Valuation: replacement cost, except stock at selling price less discounts and expenses.",
          "7.3 Coinsurance. We will not pay the full amount of any loss if the value of covered property at the time of loss times 80% exceeds the limit of insurance. We will pay the amount determined by: (limit of insurance / (80% x replacement value)) x amount of loss, minus the deductible. We will not pay more than the limit of insurance.",
          "7.4 Loss Payment: we will pay for covered loss within 30 days after we receive the sworn proof of loss, if you have complied with all terms and we have reached agreement on the amount."])]
    F += [dict(q=f"How is the coinsurance penalty calculated under commercial property form {num}?", a="Payment = (limit of insurance / (80% x replacement value)) x loss, minus the deductible, when the limit is less than 80% of value (Section 7.3).", section="Section 7.3", must=["(limit of insurance / (80% x replacement value)) x amount of loss, minus the deductible"])]
    B += [("h2", "SECTION 8 - GENERAL CONDITIONS"), ("ul", ["8.1 Policy Period, Coverage Territory: we cover loss commencing during the policy period shown in the Declarations, within Florida.",
          "8.2 Cancellation: we may cancel by mailing at least 10 days notice for nonpayment, or 45 days notice for any other reason.",
          "8.3 Concealment, Misrepresentation or Fraud: this policy is void in any case of fraud by you at any time, or if you intentionally conceal or misrepresent a material fact concerning this policy, the covered property, or a claim."])]
    for x in F: x["doc"] = num
    return f"Commercial Property Coverage Form - {num}", B, F

# ------------------------------------------------------------------ personal auto
def pa_form(form_id):
    num = [b for b in ref.BASE_FORMS if b[0] == form_id][0][1]; E = ref.ED[form_id]; B = []; F = []
    B += [("h1", f"{ref.COMPANY}\nFlorida Personal Auto Policy"), ("p", f"Form {num}. This policy applies to the vehicles shown in the Declarations.")]
    B += [("h2", "PART A - LIABILITY COVERAGE"), ("p", "A.1 We will pay damages for bodily injury or property damage for which any insured becomes legally responsible because of an auto accident, up to the limits shown in the Declarations. We will settle or defend any claim or suit asking for these damages."),
          ("p", "A.2 Exclusions: we do not provide liability coverage for any insured who intentionally causes bodily injury or property damage, or while using a vehicle to carry persons or property for compensation, including while logged into a transportation network (rideshare) application.")]
    B += [("h2", "PART B - PERSONAL INJURY PROTECTION (PIP)"), ("p", "B.1 We will pay 80% of reasonable medical expenses and 60% of lost income, up to a total of $10,000 per person, for bodily injury sustained in a motor vehicle accident, regardless of fault."),
          ("p", "B.2 Medical benefits are payable only if the injured person receives initial services and care within 14 days after the motor vehicle accident. Benefits are limited to $2,500 unless a physician determines that the injured person had an emergency medical condition.")]
    F += [dict(q=f"Within how many days must an injured person get initial treatment to receive PIP medical benefits (form {num})?", a="Within 14 days after the accident (Part B.2).", section="Part B.2", must=["within 14 days after the motor vehicle accident"]),
          dict(q=f"What does PIP pay under form {num}?", a="80% of reasonable medical expenses and 60% of lost income, up to $10,000 per person, regardless of fault (Part B.1).", section="Part B.1", must=["80% of reasonable medical expenses and 60% of lost income"]),
          dict(q=f"Are PIP medical benefits limited without an emergency medical condition finding (form {num})?", a="Yes, to $2,500 unless a physician determines an emergency medical condition (Part B.2).", section="Part B.2", must=["limited to $2,500"])]
    B += [("h2", "PART C - UNINSURED MOTORISTS COVERAGE"), ("p", "C.1 We will pay compensatory damages which an insured is legally entitled to recover from the owner or operator of an uninsured motor vehicle because of bodily injury. A hit-and-run accident must be reported to the police within 24 hours.")]
    F += [dict(q=f"How quickly must a hit-and-run be reported to police for Uninsured Motorist coverage (form {num})?", a="Within 24 hours (Part C.1).", section="Part C.1", must=["reported to the police within 24 hours"])]
    B += [("h2", "PART D - COVERAGE FOR DAMAGE TO YOUR AUTO"), ("ul", ["D.1 We will pay for direct and accidental loss to your covered auto, minus any applicable deductible shown in the Declarations. Collision coverage applies only if Collision is shown in the Declarations; loss other than collision (Comprehensive) applies only if Comprehensive is shown.",
          "D.2 Loss caused by the following is considered other than collision (Comprehensive): missiles or falling objects; fire; theft or larceny; explosion or earthquake; windstorm; hail, water or flood; malicious mischief or vandalism; riot; contact with bird or animal; or breakage of glass.",
          "D.3 Deductibles: (a) the Collision deductible shown in the Declarations applies to collision loss; (b) the Comprehensive deductible applies to other than collision loss; (c) no deductible applies to the repair or replacement of a damaged windshield.",
          f"D.4 Towing and Labor: we will pay up to ${E['towing']} for towing and labor each time your covered auto is disabled, when Comprehensive is shown in the Declarations.",
          "D.5 Transportation Expenses: rental reimbursement applies only when endorsement PHM-RNT is attached.",
          "D.6 Exclusions: we will not pay for loss due to wear and tear, freezing, mechanical or electrical breakdown; loss while the auto is used in any race or speed contest; or loss to electronic equipment not permanently installed.",
          "D.7 Limit of Liability: the lesser of the actual cash value of the stolen or damaged property, or the amount necessary to repair or replace it."])]
    F += [dict(q=f"Is a windshield replacement subject to a deductible under auto form {num}?", a="No. No deductible applies to windshield repair or replacement (Part D.3(c)).", section="Part D.3(c)", must=["no deductible applies to the repair or replacement of a damaged windshield"]),
          dict(q=f"Is flood damage to a car covered under auto form {num}?", a="Yes, under Comprehensive (other than collision) if Comprehensive is shown in the Declarations (Part D.2).", section="Part D.2", must=["hail, water or flood"]),
          dict(q=f"How much towing does auto form {num} pay per disablement?", a=f"Up to ${E['towing']} each time, when Comprehensive is shown (Part D.4).", section="Part D.4", must=[f"up to ${E['towing']} for towing and labor"])]
    B += [("h2", "GENERAL PROVISIONS"), ("ul", ["G.1 Policy Period and Territory: this policy applies only to accidents and losses which occur during the policy period shown in the Declarations and within the United States and Canada.",
          "G.2 Duties After an Accident or Loss: you must notify us promptly of how, when and where the accident or loss happened; cooperate with us; submit to examination under oath; and in case of theft, promptly notify the police.",
          "G.3 Cancellation: we may cancel with 10 days notice for nonpayment of premium and 45 days notice in all other cases.",
          "G.4 Fraud: we do not provide coverage for any insured who has made fraudulent statements or engaged in fraudulent conduct in connection with any accident or loss for which coverage is sought."])]
    for x in F: x["doc"] = num
    return f"Florida Personal Auto Policy - {num}", B, F

def gl_form():
    num = "PHM-GL (01 19)"; B = []; F = []
    B += [("h1", f"{ref.COMPANY}\nCommercial General Liability Coverage Form"), ("p", f"Form {num}. Throughout this policy \"you\" refers to the named insured shown in the Declarations.")]
    B += [("h2", "SECTION I - COVERAGES"), ("p", "Coverage A - Bodily Injury and Property Damage Liability. 1. We will pay those sums that the insured becomes legally obligated to pay as damages because of bodily injury or property damage caused by an occurrence during the policy period. We have the right and duty to defend the insured against any suit seeking those damages."),
          ("ul", ["2. Exclusions. This insurance does not apply to:", "2.a Expected or Intended Injury: bodily injury or property damage expected or intended from the standpoint of the insured.",
                  "2.b Contractual Liability, except liability assumed in an insured contract.", "2.c Liquor Liability, if you are in the business of selling or serving alcoholic beverages, unless endorsement PHM-LIQ is attached.",
                  "2.d Workers Compensation and Employers Liability.", "2.e Pollution.", "2.f Aircraft, Auto or Watercraft.", "2.g Damage to Your Product or Your Work."]),
          ("p", "Coverage B - Personal and Advertising Injury Liability. We will pay damages because of personal and advertising injury, such as false arrest, malicious prosecution, wrongful eviction, slander or libel, caused by an offense committed during the policy period."),
          ("p", "Coverage C - Medical Payments. We will pay medical expenses up to $5,000 per person for bodily injury caused by an accident on premises you own or rent, regardless of fault, if the expenses are incurred and reported to us within one year of the date of the accident.")]
    F += [dict(q="Does the general liability form cover injury the insured expected or intended?", a="No. Exclusion 2.a, Expected or Intended Injury (Section I, Coverage A).", section="Section I, Coverage A, Exclusion 2.a", must=["2.a Expected or Intended Injury"], doc=num),
          dict(q="What is the GL Coverage C medical payments limit and reporting window?", a="$5,000 per person, regardless of fault, if incurred and reported within one year of the accident (Coverage C).", section="Section I, Coverage C", must=["up to $5,000 per person", "within one year of the date of the accident"], doc=num),
          dict(q="Is liquor liability covered under the GL form for a restaurant that serves alcohol?", a="Not unless endorsement PHM-LIQ is attached (Exclusion 2.c).", section="Exclusion 2.c", must=["unless endorsement PHM-LIQ is attached"], doc=num)]
    B += [("h2", "SECTION III - LIMITS OF INSURANCE"), ("ul", ["1. The General Aggregate Limit is the most we will pay for the sum of Coverage A (except products-completed operations), Coverage B and Coverage C.",
          "2. The Products-Completed Operations Aggregate Limit is the most we will pay under Coverage A for products-completed operations hazard.", "3. The Each Occurrence Limit is the most we will pay for Coverages A and C for all damages because of any one occurrence.",
          "4. The Damage to Premises Rented to You Limit is the most we will pay for damage by fire to premises rented to you."])]
    B += [("h2", "SECTION IV - CONDITIONS"), ("ul", ["1. Bankruptcy of the insured does not relieve us of our obligations.", "2. Duties in the event of occurrence, offense, claim or suit: you must notify us as soon as practicable of an occurrence; and immediately send us copies of any demands, notices, summonses or legal papers, no later than 10 days after receipt.",
          "3. Legal Action Against Us: no person may sue us unless all terms have been complied with.", "4. Other Insurance: this insurance is primary except as stated.", "5. Premium Audit: premium is computed by our rules and rates; you must keep records.",
          "6. Representations: by accepting this policy you agree the statements in the Declarations are accurate and complete; misrepresentation or fraud voids coverage for the claim."])]
    F += [dict(q="How soon must suit papers be sent to the company under the GL form?", a="Immediately, and no later than 10 days after receipt (Section IV, Condition 2).", section="Section IV.2", must=["no later than 10 days after receipt"], doc=num)]
    B += [("h2", "SECTION V - DEFINITIONS"), ("ul", ["1. Policy Period: this insurance applies only to bodily injury and property damage that occurs during the policy period.", "2. \"Occurrence\" means an accident, including continuous or repeated exposure to substantially the same general harmful conditions."])]
    return f"Commercial General Liability Coverage Form - {num}", B, F

def wc_form():
    num = "PHM-WC (01 19)"; B = []; F = []
    B += [("h1", f"{ref.COMPANY}\nWorkers Compensation and Employers Liability Policy"), ("p", f"Form {num}. This policy covers your obligations under the workers compensation law of Florida.")]
    B += [("h2", "GENERAL SECTION"), ("ul", ["A. The Policy: this policy includes the Information Page and all endorsements.", "B. Who Is Insured: you are insured if you are an employer named in the Information Page.",
          "C. Workers Compensation Law means the workers compensation law of Florida, including occupational disease law.", "D. Policy Period: this policy covers bodily injury by accident that occurs during the policy period, and bodily injury by disease whose last exposure occurs during the policy period."])]
    B += [("h2", "PART ONE - WORKERS COMPENSATION INSURANCE"), ("ul", ["A. How This Insurance Applies: bodily injury by accident or by disease arising out of and in the course of employment. Injuries that do not arise out of and in the course of employment are not covered.",
          "B. We Will Pay promptly when due the benefits required of you by the workers compensation law: medical care, and indemnity benefits for lost wages.",
          "C. Indemnity benefits: temporary total disability is paid at 66 2/3% of the employee's average weekly wage, subject to the state maximum. No indemnity is payable for the first 7 days of disability unless disability lasts more than 21 days.",
          "D. Reporting: the employee must report the injury to the employer within 30 days. You must report the injury to us within 7 days after you learn of it."])]
    F += [dict(q="What percentage of average weekly wage is paid for temporary total disability under the WC form?", a="66 2/3% of the average weekly wage, subject to the state maximum (Part One, C).", section="Part One, C", must=["66 2/3% of the employee's average weekly wage"], doc=num),
          dict(q="Under the WC form, is the first week of disability paid?", a="Not for the first 7 days, unless disability lasts more than 21 days (Part One, C).", section="Part One, C", must=["first 7 days of disability unless disability lasts more than 21 days"], doc=num),
          dict(q="How quickly must an employer report a workplace injury to the insurer under the WC form?", a="Within 7 days after learning of it; the employee must report to the employer within 30 days (Part One, D).", section="Part One, D", must=["report the injury to us within 7 days"], doc=num)]
    B += [("h2", "PART TWO - EMPLOYERS LIABILITY INSURANCE"), ("p", "A. We will pay damages for bodily injury by accident or disease of your employees that you are legally obligated to pay, other than under workers compensation law. B. Limits: $100,000 each accident; $500,000 disease - policy limit; $100,000 disease - each employee.")]
    F += [dict(q="What are the Employers Liability limits on the WC form?", a="$100,000 each accident, $500,000 disease policy limit, $100,000 disease each employee (Part Two).", section="Part Two", must=["$100,000 each accident; $500,000 disease - policy limit"], doc=num)]
    B += [("h2", "PART FOUR - YOUR DUTIES IF INJURY OCCURS"), ("ul", ["A. Provide immediate medical care required by the workers compensation law.", "B. Give us or our agent the names and addresses of the injured persons and witnesses.",
          "C. Promptly give us all notices, demands and legal papers.", "D. Cooperate with us.", "E. Do nothing after an injury occurs that would interfere with our right to recover from others.",
          "F. Fraud: any person who knowingly makes a false or misleading statement to obtain benefits commits insurance fraud; benefits for that claim will be denied."])]
    return f"Workers Compensation and Employers Liability Policy - {num}", B, F

# ------------------------------------------------------------------ endorsements
def endorsement(e):
    fid, num, code, name, prods, cov = e; X = ref.ENDO_FACTS.get(code, {}); B = []; F = []
    B += [("h1", f"{ref.COMPANY}\n{name}"), ("p", f"Endorsement {num}. THIS ENDORSEMENT CHANGES THE POLICY. PLEASE READ IT CAREFULLY. Applies to: {prods.replace('|', ', ')} policies.")]
    txt = {
     "WBU": [f"1. We cover direct physical loss to covered property caused by water or water-borne material which backs up through sewers or drains, or overflows or is discharged from a sump, sump pump or related equipment, even if caused by mechanical breakdown of the sump pump.",
             f"2. Limit: the limit shown in the Schedule ($5,000, $10,000 or $25,000) is the most we will pay in any one occurrence. This limit does not increase Coverage A or C.",
             "3. Deductible: $1,000, or the All Other Perils deductible if greater.", "4. This endorsement does not cover flood, surface water or storm surge, which remain excluded under Section 5.3(a)."],
     "HU5": ["1. Section 7.2 Hurricane Deductible is replaced: the hurricane deductible is 5% of the Coverage A limit.", "2. In return, the premium is reduced as shown in the Declarations. All other provisions of Section 7.2 apply."],
     "SNK": ["1. Section 5.2 Earth Movement is amended: we cover direct physical loss to the dwelling caused by sinkhole activity.", "2. A sinkhole deductible of 10% of the Coverage A limit applies.",
             "3. You must repair the structure in accordance with the recommendations of a professional engineer; payment for repairs to the foundation is made directly to the contractor as work is performed."],
     "RSP": [f"1. For windstorm or hail loss to a roof surface that is more than {X.get('age',15)} years old at the time of loss, we will pay the actual cash value of the roof surface, using the schedule below, rather than replacement cost.",
             "2. Schedule: roof surface age 16 to 20 years - 70% of replacement cost; 21 to 25 years - 55%; over 25 years - 40%.", "3. This endorsement applies only to the roof surface and does not apply to other parts of the dwelling."],
     "OLI": ["1. The Ordinance or Law additional coverage is increased from 10% to 25% of the Coverage A limit."],
     "SPP": ["1. We cover the classes of personal property scheduled in this endorsement for the amounts shown, against risk of direct physical loss, including mysterious disappearance.", "2. No deductible applies to scheduled property.", "3. Newly acquired items of a scheduled class are covered for 30 days, up to 25% of the class limit."],
     "IDF": ["1. We will pay up to $25,000 for expenses incurred by an insured as the direct result of identity fraud first discovered during the policy period, including lost wages up to $250 per day for 5 weeks.", "2. A $250 deductible applies."],
     "MLD": ["1. Section 6.10 is amended: the most we will pay for fungi, wet or dry rot, or bacteria is $25,000 per policy period, all coverages combined.", "2. The loss must result from a covered peril."],
     "LAS": ["1. The Loss Assessment additional coverage limit is increased to the amount shown in the Schedule ($10,000, $25,000 or $50,000).", "2. A $250 deductible applies per unit per assessment. The assessment must result from a direct loss to association property caused by a covered peril."],
     "UOR": ["1. Coverage applies while your unit is rented to others on a short-term or long-term basis.", "2. Theft of personal property while the unit is rented is covered only if there is visible evidence of forcible entry.", "3. Liability coverage extends to tenants' bodily injury claims arising from the unit's condition."],
     "GCT": ["1. We cover physical damage to a golf cart owned by an insured, up to $5,000, subject to a $250 deductible.", "2. Section 9.3(c) is amended to provide liability coverage while the golf cart is used on the residence premises or within a gated community, by a person 16 or older."],
     "RNT": [f"1. When there is a covered loss to your auto, we will pay up to ${X.get('per_day',40)} per day for a rental vehicle, up to a maximum of {X.get('max_days',30)} days.", "2. Coverage starts 24 hours after the loss and ends when the auto is repaired or replaced, or when we offer settlement."],
     "RSA": ["1. We will pay up to $150 per disablement for towing, battery jump, flat tire change, lockout and fuel delivery.", "2. Coverage is limited to 4 service calls per policy term."],
     "UMS": ["1. Uninsured Motorist coverage limits are stacked: the limit shown applies to each vehicle insured under this policy, and the limits are added together for one accident."],
     "EQB": ["1. Section 4.3 is deleted for covered equipment: we cover direct physical loss caused by an accident to equipment, meaning mechanical breakdown, electrical arcing, or explosion of steam boilers.", "2. Deductible: $2,500 per accident.", "3. Spoilage resulting from equipment breakdown is limited to $25,000 unless endorsement PHM-SPL provides more."],
     "BIX": ["1. Business Income coverage is extended for up to 90 additional days after the property is repaired and operations resume, while business returns to the level that would have existed."],
     "SPL": ["1. We cover loss to perishable stock caused by power outage, mechanical breakdown or refrigerant contamination.", "2. Limit: $25,000 per occurrence. Deductible: $500."],
     "AIV": ["1. Section II Who Is An Insured is amended to include as an additional insured any vendor shown in the Schedule, but only for bodily injury or property damage arising out of your products distributed or sold in the regular course of the vendor's business."],
     "LIQ": ["1. Exclusion 2.c Liquor Liability is deleted. We will pay damages because of injury for which any insured may be held liable by reason of selling, serving or furnishing alcoholic beverages.", "2. Liquor Liability aggregate limit: $1,000,000."],
     "WOS": ["1. We have the right to recover our payments from anyone liable for an injury covered by this policy. We will not enforce our right against the person or organization named in the Schedule.", "2. The additional premium is shown in the Schedule."],
    }[code]
    B += [("h2", "PROVISIONS"), ("ul", txt)]
    qa = {
     "WBU": ("What limits are available on the water back-up endorsement PHM-WBU, and does it cover flood?", "Limits of $5,000, $10,000 or $25,000 per occurrence with a $1,000 deductible (or AOP if greater); it does not cover flood or storm surge.", ["($5,000, $10,000 or $25,000)", "does not cover flood"]),
     "HU5": ("What does endorsement PHM-HU5 change?", "It replaces the hurricane deductible with 5% of the Coverage A limit, for a premium reduction.", ["the hurricane deductible is 5% of the Coverage A limit"]),
     "SNK": ("What deductible applies to sinkhole loss under PHM-SNK?", "10% of the Coverage A limit.", ["A sinkhole deductible of 10% of the Coverage A limit applies"]),
     "RSP": ("How is a 22-year-old roof paid for wind damage under PHM-RSP?", "At 55% of replacement cost (roof surfaces 21 to 25 years old).", ["21 to 25 years - 55%"]),
     "OLI": ("What does PHM-OLI change?", "It raises Ordinance or Law coverage from 10% to 25% of the Coverage A limit.", ["increased from 10% to 25%"]),
     "IDF": ("What does the identity fraud endorsement PHM-IDF pay?", "Up to $25,000 of expenses, including lost wages up to $250 per day for 5 weeks, with a $250 deductible.", ["up to $25,000 for expenses"]),
     "MLD": ("How much mold coverage does PHM-MLD provide?", "$25,000 per policy period, all coverages combined.", ["is $25,000 per policy period"]),
     "RNT": ("How much does rental reimbursement PHM-RNT pay?", "Up to $40 per day for a maximum of 30 days, starting 24 hours after the loss.", ["up to $40 per day", "maximum of 30 days"]),
     "RSA": ("How many roadside assistance calls are covered under PHM-RSA?", "4 service calls per policy term, up to $150 each.", ["limited to 4 service calls per policy term"]),
     "EQB": ("What deductible applies under equipment breakdown endorsement PHM-EQB?", "$2,500 per accident.", ["Deductible: $2,500 per accident"]),
     "SPL": ("What are the spoilage endorsement limit and deductible?", "$25,000 per occurrence, $500 deductible.", ["Limit: $25,000 per occurrence. Deductible: $500."]),
     "LIQ": ("What is the liquor liability aggregate limit under PHM-LIQ?", "$1,000,000.", ["Liquor Liability aggregate limit: $1,000,000"]),
     "GCT": ("What is the golf cart physical damage limit under PHM-GCT?", "Up to $5,000 with a $250 deductible.", ["up to $5,000, subject to a $250 deductible"]),
     "LAS": ("What loss assessment limits does PHM-LAS offer?", "$10,000, $25,000 or $50,000, with a $250 deductible per unit per assessment.", ["($10,000, $25,000 or $50,000)"]),
     "BIX": ("How long does PHM-BIX extend business income?", "Up to 90 additional days after operations resume.", ["up to 90 additional days"]),
    }.get(code)
    if qa: F.append(dict(q=qa[0], a=qa[1], section=num, must=qa[2], doc=num))
    return f"{name} - {num}", B, F

# ------------------------------------------------------------------ SOPs
def sops():
    A = ref.ADJ_AUTHORITY; S = ref.SLA; out = []
    def sop(no, title, purpose, sections, facts):
        B = [("h1", f"{ref.COMPANY}\nClaims Standard Operating Procedure {no}"), ("p", f"{title}. Effective 2024-01-01. Owner: Claims Operations. Purpose: {purpose}")]
        for h, items in sections: B += [("h2", h), ("ul", items)]
        for f in facts: f["doc"] = no
        out.append((no, title, B, facts))
    sop("SOP-01", "Water Damage Claims Handling", "consistent handling of non-weather water losses.",
        [("1. First notice", ["1.1 Confirm the source of water: sudden discharge (covered), continuous seepage over 14 days (excluded, Section 5.4), sewer/drain back-up (covered only with PHM-WBU), or flood (excluded, Section 5.3(a)).",
                              "1.2 Instruct the insured to stop the source and begin mitigation within 24 hours. Approve emergency water mitigation up to $5,000 without inspection.",
                              "1.3 Ask for photos of the source, moisture readings and the plumber's invoice identifying the failed component."]),
         ("2. Investigation", ["2.1 Inspect within 10 days of first notice.", "2.2 If rot, staining or mold indicates a long-term leak, obtain a plumber or engineer opinion on duration before deciding coverage.",
                               "2.3 Mold remediation is paid only up to the policy mold limit (Section 6.10, or $25,000 with PHM-MLD)."]),
         ("3. Decision", ["3.1 Coverage decision within 60 days of notice.", "3.2 For partial denials (e.g., covered sudden leak but excluded long-term rot), issue a partial denial letter citing the exact section."])],
        [dict(q="Up to what amount can water mitigation be approved without inspection?", a="$5,000 (SOP-01, 1.2).", section="SOP-01 1.2", must=["up to $5,000 without inspection"]),
         dict(q="What should an adjuster do when rot or staining suggests a long-term leak?", a="Get a plumber or engineer opinion on the leak duration before deciding coverage (SOP-01, 2.2).", section="SOP-01 2.2", must=["obtain a plumber or engineer opinion on duration"])])
    sop("SOP-02", "Hurricane and Catastrophe Claims", "rapid, fair handling of catastrophe (CAT) claims.",
        [("1. Activation", ["1.1 A CAT event is declared by Claims leadership; a CAT code (CAT01, CAT02, ...) is assigned and recorded on each claim.", "1.2 A CAT bulletin may temporarily change authority limits and contact timelines; the bulletin overrides this SOP during its effective period."]),
         ("2. Deductibles", ["2.1 HO-3/HO-6: apply the hurricane deductible (2% of Coverage A, or 5% with PHM-HU5) only for windstorm during a hurricane. Tropical storm wind uses the AOP deductible.",
                             "2.2 Commercial property: apply the named storm deductible (percentage of the Building limit) for any named storm, including tropical storms.", "2.3 Flood and storm surge are excluded on property forms; refer the insured to their flood policy (NFIP or private)."]),
         ("3. Timelines", ["3.1 Late notice: windstorm claims must be reported within the period stated in the policy edition (3 years on 2019 editions, 1 year on 2023 editions). Verify the edition on the Declarations before denying for late notice.",
                           "3.2 Advance for Additional Living Expense may be issued at first contact when the home is uninhabitable."])],
        [dict(q="Does the HO hurricane deductible apply to wind damage from a tropical storm?", a="No. Tropical storm wind uses the AOP deductible on HO-3/HO-6 (SOP-02, 2.1).", section="SOP-02 2.1", must=["Tropical storm wind uses the AOP deductible"]),
         dict(q="What must an adjuster verify before denying a windstorm claim for late notice?", a="The policy form edition on the Declarations: 3 years on 2019 editions, 1 year on 2023 editions (SOP-02, 3.1).", section="SOP-02 3.1", must=["Verify the edition on the Declarations before denying for late notice"])])
    sop("SOP-03", "Auto Physical Damage", "handling collision and comprehensive claims.",
        [("1. Coverage check", ["1.1 Confirm Collision or Comprehensive is shown on the Declarations for the vehicle; if not, the physical damage claim is denied for no coverage.", "1.2 Windshield claims: no deductible applies (Part D.3(c)).", "1.3 Flood damage to a vehicle is a Comprehensive loss."]),
         ("2. Settlement", ["2.1 Declare a total loss when repair cost plus salvage exceeds 80% of actual cash value.", "2.2 Rental is paid only with PHM-RNT ($40/day, 30 days).", "2.3 Open subrogation when the other driver is at fault; recover the insured's deductible first."])],
        [dict(q="When is a vehicle declared a total loss?", a="When repair cost plus salvage exceeds 80% of actual cash value (SOP-03, 2.1).", section="SOP-03 2.1", must=["exceeds 80% of actual cash value"]),
         dict(q="In auto subrogation, whose money is recovered first?", a="The insured's deductible (SOP-03, 2.3).", section="SOP-03 2.3", must=["recover the insured's deductible first"])])
    sop("SOP-04", "Bodily Injury and Liability Claims", "handling third-party injury claims.",
        [("1. Investigation", ["1.1 Obtain recorded statements from the insured, claimant and witnesses within 5 business days.", "1.2 Request medical records and bills with a signed authorization.", "1.3 Liability decision documented within 30 days."]),
         ("2. Evaluation", ["2.1 Evaluate special damages, general damages and comparative fault.", "2.2 Any bodily injury claim with hospital admission, surgery or a minor claimant must be reviewed by a senior adjuster.", "2.3 Settlements require a signed release before payment."])],
        [dict(q="Which bodily injury claims require senior adjuster review?", a="Those with hospital admission, surgery or a minor claimant (SOP-04, 2.2).", section="SOP-04 2.2", must=["hospital admission, surgery or a minor claimant"]),
         dict(q="Within how many business days should recorded statements be taken on a BI claim?", a="5 business days (SOP-04, 1.1).", section="SOP-04 1.1", must=["within 5 business days"])])
    sop("SOP-05", "Workers Compensation Claims", "statutory handling of workplace injuries.",
        [("1. Intake", ["1.1 Employer reports the injury within 7 days of knowledge; employee reports to employer within 30 days.", "1.2 Make three-point contact (employer, employee, medical provider) within 24 hours of assignment."]),
         ("2. Benefits", ["2.1 Pay first indemnity installment within 14 days of notice if compensable.", "2.2 TTD at 66 2/3% of AWW; waiting period 7 days, retroactive if disability exceeds 21 days.", "2.3 Deny within 120 days if the injury did not arise out of and in the course of employment; otherwise compensability is waived."])],
        [dict(q="What is the three-point contact rule for WC claims?", a="Contact employer, employee and medical provider within 24 hours of assignment (SOP-05, 1.2).", section="SOP-05 1.2", must=["within 24 hours of assignment"]),
         dict(q="Within how many days must a WC claim be denied before compensability is waived?", a="120 days (SOP-05, 2.3).", section="SOP-05 2.3", must=["Deny within 120 days"])])
    sop("SOP-06", "Escalation Rules and Authority Limits", "define when a claim must be escalated and who can approve payments.",
        [("1. Authority limits (total incurred per claim)", [f"1.1 Desk adjuster: {money(A['DESK'])}.", f"1.2 Field adjuster: {money(A['FIELD'])}.", f"1.3 Senior adjuster: {money(A['SENIOR'])}.", f"1.4 Claims manager: {money(A['MANAGER'])}.",
                                                           f"1.5 SIU investigator: {money(A['SIU'])} (investigation expenses only).", "1.6 Any payment that takes the claim's total incurred above the handler's authority must be approved by the supervisor."]),
         ("2. Mandatory escalation to supervisor", ["2.1 Claimant is represented by an attorney.", "2.2 A public adjuster is involved.", "2.3 Fraud score is 0.80 or higher, or any fraud indicator is confirmed: refer to SIU within 2 business days.",
                                                     "2.4 Suit is filed (litigation): notify the claims manager and assign defense counsel within 5 business days.", f"2.5 Any coverage denial on a claim with an estimated loss above {money(ref.ESC['denial_review_amount'])} requires supervisor review before the letter is sent.",
                                                     f"2.6 Large loss: total incurred above {money(ref.ESC['large_loss'])} is reported to the claims manager.", "2.7 Any reopened claim is reviewed by the supervisor before new payment."]),
         ("3. The AI assistant", ["3.1 The claims AI assistant may answer questions and draft letters but may not approve payments or deny coverage.", "3.2 When any rule in Section 2 applies, or when the assistant's confidence is low, it must create a review task for a human adjuster."])],
        [dict(q="What is a desk adjuster's authority limit?", a=f"{money(A['DESK'])} total incurred (SOP-06, 1.1).", section="SOP-06 1.1", must=[f"Desk adjuster: {money(A['DESK'])}"]),
         dict(q="What is a senior adjuster's authority limit?", a=f"{money(A['SENIOR'])} (SOP-06, 1.3).", section="SOP-06 1.3", must=[f"Senior adjuster: {money(A['SENIOR'])}"]),
         dict(q="At what fraud score must a claim be referred to SIU?", a="0.80 or higher, within 2 business days (SOP-06, 2.3).", section="SOP-06 2.3", must=["Fraud score is 0.80 or higher"]),
         dict(q="Which coverage denials need supervisor review before the letter goes out?", a=f"Denials on claims with an estimated loss above {money(ref.ESC['denial_review_amount'])} (SOP-06, 2.5).", section="SOP-06 2.5", must=[f"estimated loss above {money(ref.ESC['denial_review_amount'])}"]),
         dict(q="Can the claims AI assistant approve a payment?", a="No. It may answer and draft, but must create a review task for a human; it cannot approve payments or deny coverage (SOP-06, 3.1-3.2).", section="SOP-06 3.1", must=["may not approve payments or deny coverage"])])
    sop("SOP-07", "Fraud Red Flags and SIU Referral", "identify and refer suspicious claims.",
        [("1. Red flags", ["1.1 Loss within 30 days of policy inception.", "1.2 Late reporting (more than 120 days after the loss).", "1.3 Photo metadata predates the reported loss date.", "1.4 Contractor estimate exceeds pricing database by more than 40%.", "1.5 Inconsistent recorded statements.", "1.6 Multiple prior similar losses."]),
         ("2. Referral", ["2.1 Refer to SIU within 2 business days when the fraud score is 0.80 or higher or two red flags are present.", "2.2 Issue a reservation of rights letter while SIU investigates.", "2.3 Do not accuse the insured; communicate facts only."])],
        [dict(q="Name two fraud red flags listed in SOP-07.", a="Any two of: loss within 30 days of inception; reporting more than 120 days late; photo metadata predating the loss; estimate over 40% above pricing database; inconsistent statements; multiple prior similar losses (SOP-07, 1).", section="SOP-07 1", must=["Loss within 30 days of policy inception"]),
         dict(q="What letter is sent while SIU investigates?", a="A reservation of rights letter (SOP-07, 2.2).", section="SOP-07 2.2", must=["Issue a reservation of rights letter while SIU investigates"])])
    sop("SOP-08", "Reserving Guidelines", "accurate and timely case reserves.",
        [("1. Initial reserve", ["1.1 Set the initial indemnity reserve within 2 business days of assignment, based on the best estimate of ultimate cost.", "1.2 Set an expense reserve for independent adjusters, engineers and counsel."]),
         ("2. Review", ["2.1 Review reserves every 30 days and at every significant development.", "2.2 A reserve change greater than $25,000 requires a documented note explaining the reason.", "2.3 Close reserves to zero when the claim closes."])],
        [dict(q="How often should case reserves be reviewed?", a="Every 30 days and at every significant development (SOP-08, 2.1).", section="SOP-08 2.1", must=["Review reserves every 30 days"]),
         dict(q="When does a reserve change need a documented note?", a="When the change is greater than $25,000 (SOP-08, 2.2).", section="SOP-08 2.2", must=["greater than $25,000 requires a documented note"])])
    sop("SOP-09", "Subrogation", "recover payments from responsible third parties.",
        [("1. Identification", ["1.1 Review every paid auto collision, water damage from a failed product or contractor work, fire from a defective product, and equipment breakdown for recovery potential.", "1.2 Preserve evidence (failed part, photos) and send a notice of claim to the responsible party within 30 days of payment."]),
         ("2. Recovery", ["2.1 The insured's deductible is reimbursed first from any recovery (made-whole).", "2.2 Arbitration is used for carrier-to-carrier auto disputes under $100,000."])],
        [dict(q="Within how many days after payment should a subrogation notice be sent?", a="30 days (SOP-09, 1.2).", section="SOP-09 1.2", must=["within 30 days of payment"])])
    sop("SOP-10", "Customer Communication and Letters", "meet regulatory and service timelines.",
        [("1. Timelines", [f"1.1 Acknowledge every new claim in writing within {S['ack_days']} days of notice.", f"1.2 Make first contact with the insured within {S['contact_days']} business days of assignment.",
                           f"1.3 Begin investigation (inspection) within {S['inspect_days']} days.", f"1.4 Pay or deny within {S['decide_days']} days of notice.", f"1.5 Send a reservation of rights letter within {S['ror_days']} days when a coverage question exists.",
                           f"1.6 Send a written status update every {S['status_update_days']} days while the claim is open."]),
         ("2. Letter standards", ["2.1 Denial letters must quote the exact policy language and section relied on.", "2.2 Use plain language; avoid jargon.", "2.3 Include the right to mediation (Florida DFS) for residential property disputes."])],
        [dict(q="How soon must a new claim be acknowledged in writing?", a=f"Within {S['ack_days']} days of notice (SOP-10, 1.1).", section="SOP-10 1.1", must=[f"within {S['ack_days']} days of notice"]),
         dict(q="How often must open-claim status updates be sent?", a=f"Every {S['status_update_days']} days (SOP-10, 1.6).", section="SOP-10 1.6", must=[f"every {S['status_update_days']} days while the claim is open"]),
         dict(q="What must every denial letter include?", a="The exact policy language and section relied on (SOP-10, 2.1), plus the right to mediation for residential property.", section="SOP-10 2.1", must=["must quote the exact policy language and section relied on"])])
    sop("SOP-11", "Commercial Property Claims", "handle building, contents and business income losses.",
        [("1. Coverage", ["1.1 Compare the Building limit to 80% of replacement value; apply the coinsurance formula in Section 7.3 when underinsured.", "1.2 Named storm deductible applies to tropical storms and hurricanes.", "1.3 Equipment breakdown requires PHM-EQB."]),
         ("2. Business income", ["2.1 Request 24 months of profit and loss statements.", "2.2 Apply the waiting period stated in the form edition (72 hours on 2020 edition, 48 hours on 2023 edition)."])],
        [dict(q="What waiting periods apply to business income on the two commercial property editions?", a="72 hours on the 2020 edition and 48 hours on the 2023 edition (SOP-11, 2.2).", section="SOP-11 2.2", must=["72 hours on 2020 edition, 48 hours on 2023 edition"])])
    sop("SOP-12", "Litigation Management", "control defense costs and outcomes.",
        [("1. Suit received", ["1.1 Forward suit papers to the claims manager the same day.", "1.2 Assign panel defense counsel within 5 business days.", "1.3 Set an expense reserve of at least $15,000 on litigated property claims."]),
         ("2. Management", ["2.1 Require an initial case assessment from counsel within 30 days.", "2.2 Mediation is attempted before trial in every case.", "2.3 Settlement above the handler's authority requires manager approval."])],
        [dict(q="What minimum expense reserve is set on litigated property claims?", a="At least $15,000 (SOP-12, 1.3).", section="SOP-12 1.3", must=["at least $15,000 on litigated property claims"])])
    return out

def cat_bulletin(cid):
    ce = [c for c in ref.CAT_EVENTS if c[0] == cid][0]; b = ref.CAT_BULLETINS[cid]
    B = [("h1", f"{ref.COMPANY}\nCAT Bulletin {b['no']}: {ce[1]}"),
         ("p", f"Event {cid}, {ce[1]}, {ce[3]} to {ce[4]}. Affected counties: {ce[5].replace('|', ', ')}. This bulletin applies to claims coded {cid} and overrides SOP-02 and SOP-06 where stated, for claims reported within 180 days after {ce[4]}."),
         ("h2", "Special handling"),
         ("ul", [f"1. Temporary authority: field adjusters {money(b['field_authority'])}; desk adjusters {money(b['desk_authority'])}. Senior and manager authority unchanged.",
                 f"2. First contact with the insured within {b['contact_days']} days of assignment.",
                 f"3. Additional Living Expense advance of up to {money(b['ale_advance'])} may be issued at first contact if the home is uninhabitable.",
                 "4. Desk review using aerial imagery is allowed for roof damage under $15,000.", "5. Flood and storm surge remain excluded under property forms; record whether the insured has a flood policy.",
                 "6. All escalation rules in SOP-06 Section 2 still apply."])]
    F = [dict(q=f"What is a field adjuster's temporary authority for {ce[1]} ({cid}) claims?", a=f"{money(b['field_authority'])} under CAT bulletin {b['no']}.", section=b["no"], must=[f"field adjusters {money(b['field_authority'])}"], doc=b["no"]),
         dict(q=f"How large an ALE advance can be issued for {ce[1]} claims?", a=f"Up to {money(b['ale_advance'])} at first contact if the home is uninhabitable (bulletin {b['no']}).", section=b["no"], must=[f"up to {money(b['ale_advance'])}"], doc=b["no"])]
    return f"CAT Bulletin {b['no']} - {ce[1]}", B, F
