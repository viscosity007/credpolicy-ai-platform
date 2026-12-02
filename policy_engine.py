from algorithms.forward_chaining import run_forward_chaining
from algorithms.backward_chaining import run_backward_chaining
from algorithms.bfs import run_bfs
from algorithms.hill_climbing import run_hill_climbing

POLICY_RULES = [
    {"id": "R1", "if": ["age_18_to_45", "no_ped"], "then": "Zero_Waiting_Health_Plan"},
    {"id": "R2", "if": ["has_ped"], "then": "PED_Day1_Rider_Plan"},
    {"id": "R3", "if": ["has_corporate_cover"], "then": "Super_TopUp_15L_Plan"},
    {"id": "R4", "if": ["non_smoker", "age_18_to_45"], "then": "Low_Premium_1Cr_Term_Plan"},
    {"id": "R5", "if": ["smoker"], "then": "Medical_Test_Term_Plan"},
    {"id": "R6", "if": ["Zero_Waiting_Health_Plan", "Low_Premium_1Cr_Term_Plan"], "then": "IRDAI_Combi_Life_Health_Plan"},
]

POLICY_GRAPH = {
    "Basic_5L_Health": ["Super_TopUp_15L_Plan", "Zero_Waiting_Health_Plan", "PED_Day1_Rider_Plan"],
    "Super_TopUp_15L_Plan": ["IRDAI_Combi_Life_Health_Plan"],
    "Zero_Waiting_Health_Plan": ["IRDAI_Combi_Life_Health_Plan"],
    "PED_Day1_Rider_Plan": ["Senior_Care_Plus"],
    "Low_Premium_1Cr_Term_Plan": ["IRDAI_Combi_Life_Health_Plan"],
    "Medical_Test_Term_Plan": ["Standard_1Cr_Term"],
    "IRDAI_Combi_Life_Health_Plan": [],
    "Senior_Care_Plus": [],
    "Standard_1Cr_Term": [],
}

POLICY_CATALOG = {
    "Zero_Waiting_Health_Plan": {"Category": "Individual Health", "Cover": "INR 10 Lakh", "Key Benefit": "Day-1 hospitalization cover (no PED)"},
    "PED_Day1_Rider_Plan": {"Category": "PED Care Health", "Cover": "INR 10 Lakh", "Key Benefit": "Immediate diabetes/BP rider vs 3-yr IRDAI wait"},
    "Super_TopUp_15L_Plan": {"Category": "Super Top-Up", "Cover": "INR 15 Lakh", "Key Benefit": "Low-cost deductible layer above employer cover"},
    "Low_Premium_1Cr_Term_Plan": {"Category": "Pure Term Life", "Cover": "INR 1 Crore", "Key Benefit": "0% GST & locked non-smoker entry rate"},
    "Medical_Test_Term_Plan": {"Category": "Smoker Term Life", "Cover": "INR 1 Crore", "Key Benefit": "Full underwriting after tele/medical check"},
    "IRDAI_Combi_Life_Health_Plan": {"Category": "Combi Shield", "Cover": "INR 1Cr Life + 10L Health", "Key Benefit": "Single renewal & bundled discount"},
}

POLICY_MARKET_BENCHMARKS = [
    {
        "Policy Category": "Base Indemnity Health (No PED)",
        "Representative Plans (India 2026)": "HDFC ERGO Optima Secure, Niva Bupa ReAssure 2.0",
        "Sum Insured": "INR 10L - 15L",
        "Indicative Annual Premium": "INR 9,500 - 13,500 (Age 25-35, 0% GST)",
        "Key Underwriting Rule": "No room-rent cap; 2x Day-1 restore; zero PED wait when declared clean",
    },
    {
        "Policy Category": "Day-1 PED Care Health",
        "Representative Plans (India 2026)": "Star Health Diabetes Safe, Care Freedom + Instant Cover Rider",
        "Sum Insured": "INR 10L",
        "Indicative Annual Premium": "INR 12,500 - 16,500 (0% GST)",
        "Key Underwriting Rule": "Covers Diabetes/Hypertension from Day 1 instead of 36-month IRDAI max wait",
    },
    {
        "Policy Category": "Super Top-Up (Deductible Layer)",
        "Representative Plans (India 2026)": "Niva Bupa Health Recharge, ICICI Lombard Health Booster",
        "Sum Insured": "INR 15L (INR 5L Deductible)",
        "Indicative Annual Premium": "INR 2,200 - 4,200 (0% GST)",
        "Key Underwriting Rule": "Stacks directly on top of employer corporate group cover at low cost",
    },
    {
        "Policy Category": "Pure Term Life (Non-Smoker vs Smoker)",
        "Representative Plans (India 2026)": "HDFC Life Click 2 Protect Super, ICICI Pru iProtect Smart, LIC Tech-Term",
        "Sum Insured": "INR 1 Crore (Till Age 60)",
        "Indicative Annual Premium": "INR 7,800 - 10,800 (Non-Smoker) | INR 13,000+ (Smoker)",
        "Key Underwriting Rule": "0% GST; smokers undergo cotinine/medical check before level-rate lock",
    },
    {
        "Policy Category": "IRDAI Combi Life + Health Shield",
        "Representative Plans (India 2026)": "Bundled Term + Indemnity Combi Plans",
        "Sum Insured": "INR 1 Cr Life + INR 10L Health",
        "Indicative Annual Premium": "INR 16,500 - 20,500 (5-8% Bundle Discount)",
        "Key Underwriting Rule": "Requires clean non-smoker + no-PED profile for instant combined issuance",
    },
]


def build_policy_facts(answers):
    facts = [
        "age_18_to_45" if answers["age"] <= 45 else "age_above_45",
        "smoker" if answers["smoker"] == "Yes" else "non_smoker",
        "no_ped" if answers["ped"] == "None" else "has_ped",
    ]
    if answers["corp_cover"] == "Yes":
        facts.append("has_corporate_cover")
    if answers["budget"] >= 15000:
        facts.append("budget_15k_plus")
    return facts


def run_policy_advisor(answers):
    facts = build_policy_facts(answers)
    fc = run_forward_chaining(facts, POLICY_RULES)
    bc = run_backward_chaining(answers["goal_plan"], facts, POLICY_RULES)
    bfs = run_bfs(POLICY_GRAPH, "Basic_5L_Health", answers["goal_plan"])

    buckets = [
        {"name": "Base Health Cover", "min": 4000, "max": 18000, "weight": 8.5 if answers["ped"] != "None" else 7.0},
        {"name": "Super Top-Up", "min": 2000, "max": 10000, "weight": 9.0 if answers["corp_cover"] == "Yes" else 6.0},
        {"name": "1Cr Term Shield", "min": 4000, "max": 16000, "weight": 9.5 if answers["age"] <= 40 else 6.5},
    ]
    hc = run_hill_climbing(buckets, answers["budget"], step=1000)

    matched_plans = [
        {"Plan ID": pid, **POLICY_CATALOG[pid]}
        for pid in fc["inferred"]
        if pid in POLICY_CATALOG
    ]

    market_notes = [
        "IRDAI 2026 norms removed the 65-year entry age cap and reduced the maximum PED waiting period from 48 months to 36 months (3 years).",
        "Individual life and health insurance policies carry 0% GST in India, lowering effective annual premiums by 18% compared to older slabs.",
        "60-month (5-year) moratorium rule: once a health policy completes 5 continuous renewals, claims cannot be contested except for proven fraud.",
        "Super Top-Up plans trigger on aggregate annual claims exceeding the deductible (e.g., INR 5L corporate cover), making them 60-70% cheaper than standalone base plans.",
    ]
    return {
        "facts": facts,
        "market_notes": market_notes,
        "market_benchmarks": POLICY_MARKET_BENCHMARKS,
        "matched_plans": matched_plans,
        "fc": fc,
        "bc": bc,
        "bfs": bfs,
        "hc": hc,
    }
