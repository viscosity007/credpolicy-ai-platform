from algorithms.forward_chaining import run_forward_chaining
from algorithms.backward_chaining import run_backward_chaining
from algorithms.bfs import run_bfs
from algorithms.hill_climbing import run_hill_climbing

LOAN_RULES = [
    {"id": "L1", "if": ["cibil_750_plus", "foir_healthy"], "then": "Prime_Bank_Loan_11pct"},
    {"id": "L2", "if": ["cibil_700_to_749", "foir_healthy"], "then": "Manual_Underwriting_Bank_Loan"},
    {"id": "L3", "if": ["cibil_below_700"], "then": "NBFC_High_APR_Loan_19pct"},
    {"id": "L4", "if": ["has_strong_coapplicant", "foir_healthy"], "then": "Prime_Bank_Loan_11pct"},
    {"id": "L5", "if": ["has_property_collateral", "foir_healthy"], "then": "Secured_Low_Rate_Loan_9pct"},
    {"id": "L6", "if": ["udyam_msme", "Prime_Bank_Loan_11pct"], "then": "CGTMSE_Collateral_Free_MSME_Loan"},
]

LENDER_GRAPH = {
    "Standard_Application": ["NBFC_High_APR_Loan_19pct", "Manual_Underwriting_Bank_Loan", "Secured_Low_Rate_Loan_9pct"],
    "NBFC_High_APR_Loan_19pct": ["Manual_Underwriting_Bank_Loan"],
    "Manual_Underwriting_Bank_Loan": ["Prime_Bank_Loan_11pct"],
    "Prime_Bank_Loan_11pct": ["CGTMSE_Collateral_Free_MSME_Loan", "Secured_Low_Rate_Loan_9pct"],
    "Secured_Low_Rate_Loan_9pct": [],
    "CGTMSE_Collateral_Free_MSME_Loan": [],
}

LOAN_CATALOG = {
    "Prime_Bank_Loan_11pct": {"Lender Tier": "PSU / Tier-1 Bank", "Indicative APR": "10.75% - 11.50%", "Key Benefit": "Instant digital sanction without collateral"},
    "Manual_Underwriting_Bank_Loan": {"Lender Tier": "Scheduled Bank", "Indicative APR": "12.50% - 14.00%", "Key Benefit": "Income-statement review for 700-749 CIBIL"},
    "NBFC_High_APR_Loan_19pct": {"Lender Tier": "NBFC Flexi", "Indicative APR": "18.00% - 21.00%", "Key Benefit": "Flexible credit score threshold for urgent funds"},
    "Secured_Low_Rate_Loan_9pct": {"Lender Tier": "Secured Bank LAP", "Indicative APR": "9.00% - 9.75%", "Key Benefit": "Lowest interest rate backed by property"},
    "CGTMSE_Collateral_Free_MSME_Loan": {"Lender Tier": "MSME Credit Guarantee", "Indicative APR": "10.50% - 11.25%", "Key Benefit": "Government-backed collateral-free business loan"},
}

LOAN_MARKET_BENCHMARKS = [
    {
        "Loan Product Tier": "Tier-1 Bank Prime Unsecured Loan",
        "Representative Lenders (India 2026)": "SBI Xpress Credit, HDFC Bank, ICICI Bank",
        "Indicative APR": "10.75% - 11.75% p.a.",
        "CIBIL & FOIR Cutoff": "CIBIL 750+ (or 760+ Co-Applicant) & FOIR <= 50%",
        "Ticket Size & Terms": "Up to INR 35L - 40L | 12-60 months | 0.5% - 1.5% processing fee",
    },
    {
        "Loan Product Tier": "Manual-Underwriting Bank Loan",
        "Representative Lenders (India 2026)": "Axis Bank, Kotak Mahindra Bank, IndusInd Bank",
        "Indicative APR": "12.50% - 14.50% p.a.",
        "CIBIL & FOIR Cutoff": "CIBIL 700 - 749 & FOIR <= 50%",
        "Ticket Size & Terms": "Up to INR 20L | Assessed via 6-month salary/bank cash-flow",
    },
    {
        "Loan Product Tier": "NBFC Flexi / Sub-700 Credit Loan",
        "Representative Lenders (India 2026)": "Bajaj Finserv, Tata Capital, Aditya Birla Finance",
        "Indicative APR": "18.00% - 22.00% p.a.",
        "CIBIL & FOIR Cutoff": "CIBIL 620 - 699 (Thin-file eligible)",
        "Ticket Size & Terms": "INR 50K - 15L | 24-hr disbursal | Higher APR & 2-3% fee",
    },
    {
        "Loan Product Tier": "Secured Loan Against Property (LAP)",
        "Representative Lenders (India 2026)": "SBI, Bank of Baroda, LIC Housing Finance",
        "Indicative APR": "9.00% - 9.85% p.a.",
        "CIBIL & FOIR Cutoff": "Residential/Commercial Property Collateral & FOIR <= 50%",
        "Ticket Size & Terms": "Up to 65-70% of property market value | Up to 15-yr tenure",
    },
    {
        "Loan Product Tier": "CGTMSE Collateral-Free MSME Loan",
        "Representative Lenders (India 2026)": "SIDBI, State Bank of India, Canara Bank",
        "Indicative APR": "10.25% - 11.50% p.a.",
        "CIBIL & FOIR Cutoff": "Active Udyam MSME Registration + Prime Eligibility",
        "Ticket Size & Terms": "Up to INR 5 Crore covered under Govt. Credit Guarantee Trust",
    },
]


def build_loan_facts(answers):
    facts = []
    cibil = answers["cibil"]
    if cibil >= 750:
        facts.append("cibil_750_plus")
    elif cibil >= 700:
        facts.append("cibil_700_to_749")
    else:
        facts.append("cibil_below_700")

    foir = (answers["existing_emi"] / max(answers["income"], 1)) * 100
    if foir <= 50:
        facts.append("foir_healthy")
    else:
        facts.append("foir_exceeded")

    if answers["security"] == "Strong Co-Applicant (CIBIL 760+)":
        facts.append("has_strong_coapplicant")
    elif answers["security"] == "Property Collateral":
        facts.append("has_property_collateral")

    if answers["employment"] == "Udyam Registered MSME":
        facts.append("udyam_msme")
    return facts


def run_loan_advisor(answers):
    facts = build_loan_facts(answers)
    fc = run_forward_chaining(facts, LOAN_RULES)
    bc = run_backward_chaining(answers["goal_loan"], facts, LOAN_RULES)
    bfs = run_bfs(LENDER_GRAPH, "Standard_Application", answers["goal_loan"])

    safe_emi_cap = max(3000, (int(answers["income"] * 0.50 - answers["existing_emi"]) // 1000) * 1000)
    buckets = [
        {"name": "Primary Loan EMI", "min": 2000, "max": int(safe_emi_cap * 0.8), "weight": 9.0},
        {"name": "Principal Prepay", "min": 1000, "max": int(safe_emi_cap * 0.5), "weight": 8.0},
        {"name": "Emergency Buffer", "min": 1000, "max": int(safe_emi_cap * 0.4), "weight": 6.5},
    ]
    hc = run_hill_climbing(buckets, safe_emi_cap, step=1000)

    matched_plans = [
        {"Offer ID": oid, **LOAN_CATALOG[oid]}
        for oid in fc["inferred"]
        if oid in LOAN_CATALOG
    ]

    market_notes = [
        "RBI 2026 credit bureau norms mandate weekly reporting (9th, 16th, 23rd, and month-end) plus instant SMS/email alerts on every hard credit enquiry.",
        "Tier-1 PSU & private banks enforce a 750+ CIBIL threshold for instant straight-through prime rates (10.75%-11.75%); 700-749 routes to manual income underwriting.",
        "Fixed Obligation to Income Ratio (FOIR): lenders cap total monthly EMIs (existing + new) at 50% of net monthly take-home income.",
        "Zero foreclosure/prepayment penalty applies on floating-rate individual loans under RBI Fair Practices guidelines.",
    ]
    return {
        "facts": facts,
        "safe_emi_cap": safe_emi_cap,
        "market_notes": market_notes,
        "market_benchmarks": LOAN_MARKET_BENCHMARKS,
        "matched_plans": matched_plans,
        "fc": fc,
        "bc": bc,
        "bfs": bfs,
        "hc": hc,
    }
