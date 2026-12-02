import time
import matplotlib.pyplot as plt
import streamlit as st
from modules.policy_engine import POLICY_GRAPH, run_policy_advisor
from modules.loan_engine import LENDER_GRAPH, run_loan_advisor
from utils.visualizer import draw_graph_step, draw_hill_climbing_step

st.set_page_config(page_title="CredPolicy AI Platform", layout="wide")

st.markdown(
    """
    <style>
    .stApp {
        background-color: #F4F7FB;
    }
    .context-banner {
        background: linear-gradient(135deg, #FFFFFF 0%, #ECFEFF 100%);
        border-left: 5px solid #0F766E;
        border-top: 1px solid #CBD5E1;
        border-right: 1px solid #CBD5E1;
        border-bottom: 1px solid #CBD5E1;
        border-radius: 10px;
        padding: 14px 18px;
        margin-bottom: 14px;
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
    }
    .context-banner h4 {
        margin: 0 0 6px 0;
        color: #0F172A;
        font-size: 1.02rem;
    }
    .context-banner p {
        margin: 0;
        color: #334155;
        font-size: 0.91rem;
        line-height: 1.48;
    }
    .panel-header {
        background-color: #0F172A;
        color: #F8FAFC;
        padding: 7px 12px;
        border-radius: 7px;
        font-weight: 600;
        font-size: 0.88rem;
        margin-bottom: 8px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

ALGO_CONTEXT = {
    "Forward Chaining": {
        "title": "Forward Chaining (Data-Driven Eligibility Deduction)",
        "summary": (
            "Starts with the verified facts extracted from your answers (such as age bracket, health/smoking status, or CIBIL & FOIR) "
            "and fires matching underwriting rules one by one in sequence. Follow the numbered arrows (#1, #2, ...) from left to right "
            "as each rule fires on line 08 and unlocks new qualifying policies or loan offers."
        ),
    },
    "Backward Chaining": {
        "title": "Backward Chaining (Goal-Driven Requirement Verification)",
        "summary": (
            "Starts from your chosen target plan/loan at the top and works backward down the dependency tree to check whether every "
            "required condition holds. Amber highlights the sub-goal currently checked on line 01/10, Green marks conditions proved true "
            "(line 04/11), and Red pinpoints the exact missing requirement blocking approval (line 12)."
        ),
    },
    "BFS": {
        "title": "Breadth-First Search — BFS (Shortest Upgrade & Lender Path)",
        "summary": (
            "Explores compatible policy upgrades or credit-tier transitions layer by layer using a FIFO queue (line 05 & line 12) "
            "to guarantee the minimum number of steps from a baseline product to your target goal. Watch the Amber cursor advance "
            "along the Emerald candidate path until the goal node is reached on line 08."
        ),
    },
    "Hill Climbing": {
        "title": "Hill Climbing (Iterative Budget & EMI Utility Optimization)",
        "summary": (
            "Begins with an even split of your annual insurance budget or safe monthly EMI cap (line 02), then repeatedly shifts "
            "INR 1,000 increments from lower-priority buckets (Amber) to higher-utility protection/repayment buckets (Teal) on line 14 "
            "until no further move increases the overall utility score (line 13)."
        ),
    },
}


def render_highlighted_code(code_str, active_line):
    lines = code_str.splitlines()
    rendered = []
    for idx, line in enumerate(lines, start=1):
        prefix = "👉 " if idx == active_line else "   "
        rendered.append(f"{prefix}{idx:02d} | {line}")
    st.code("\n".join(rendered), language="python")


def compute_results():
    if "answers" not in st.session_state:
        return None
    if st.session_state.track == "Insurance Policy Advisor":
        return run_policy_advisor(st.session_state.answers)
    return run_loan_advisor(st.session_state.answers)


st.title("CredPolicy AI Platform — Policy & Loan Decision Engine")
st.caption("Guided Insurance & Loan Advisor powered by Forward Chaining, Backward Chaining, BFS, and Hill Climbing.")

if "stage" not in st.session_state:
    st.session_state.stage = 1
if "track" not in st.session_state:
    st.session_state.track = "Insurance Policy Advisor"
if "step_idx" not in st.session_state:
    st.session_state.step_idx = 0

cols_nav = st.columns(4)
labels = ["1. Welcome", "2. Answer Questions", "3. Market Research", "4. Conclusions & Algo Trace"]
for i, lbl in enumerate(labels, start=1):
    if cols_nav[i - 1].button(lbl, use_container_width=True, type="primary" if st.session_state.stage == i else "secondary"):
        st.session_state.stage = i
        st.session_state.step_idx = 0

st.divider()

# ---------------- STAGE 1: WELCOME ----------------
if st.session_state.stage == 1:
    st.subheader("Welcome! What would you like help choosing today?")
    st.write("Answer a few quick questions—just like a PolicyBazaar advisor—to check eligibility, uncover missing requirements, and inspect every AI algorithm step-by-step.")
    choice = st.radio(
        "Select Advisor Track:",
        ["Insurance Policy Advisor", "Loan Eligibility & Offer Advisor"],
        index=0 if st.session_state.track == "Insurance Policy Advisor" else 1,
    )
    if choice != st.session_state.track:
        st.session_state.track = choice
        st.session_state.pop("answers", None)
    if st.button("Start Guided Questions ->", type="primary"):
        st.session_state.stage = 2
        st.rerun()

# ---------------- STAGE 2: QUESTIONNAIRE ----------------
elif st.session_state.stage == 2:
    st.subheader(f"Step 2: {st.session_state.track} — Tell us about yourself")

    if st.session_state.track == "Insurance Policy Advisor":
        c1, c2 = st.columns(2)
        with c1:
            age = st.slider("Your Age (Years)", 18, 70, 29)
            smoker = st.selectbox("Do you consume tobacco / smoke?", ["No", "Yes"])
            ped = st.selectbox("Any Pre-Existing Disease (PED)?", ["None", "Diabetes / Hypertension", "Cardiac History"])
        with c2:
            corp_cover = st.selectbox("Do you already have employer health cover?", ["Yes", "No"])
            budget = st.slider("Annual Insurance Budget (INR)", 8000, 40000, 18000, step=1000)
            goal_plan = st.selectbox(
                "Target Policy Goal to Verify:",
                ["Zero_Waiting_Health_Plan", "IRDAI_Combi_Life_Health_Plan", "PED_Day1_Rider_Plan", "Super_TopUp_15L_Plan"],
            )
        st.session_state.answers = {
            "age": age, "smoker": smoker, "ped": ped,
            "corp_cover": corp_cover, "budget": budget, "goal_plan": goal_plan,
        }
    else:
        c1, c2 = st.columns(2)
        with c1:
            income = st.number_input("Net Monthly Income (INR)", min_value=15000, max_value=500000, value=75000, step=5000)
            existing_emi = st.number_input("Existing Monthly EMIs (INR)", min_value=0, max_value=300000, value=12000, step=2000)
            cibil = st.slider("Current CIBIL Credit Score", 580, 850, 760)
        with c2:
            employment = st.selectbox("Profile / Registration", ["Salaried (2+ yrs)", "Udyam Registered MSME", "Self-Employed (< 1 yr)"])
            security = st.selectbox("Collateral / Co-Applicant", ["None", "Strong Co-Applicant (CIBIL 760+)", "Property Collateral"])
            goal_loan = st.selectbox(
                "Target Loan Goal to Verify:",
                ["Prime_Bank_Loan_11pct", "CGTMSE_Collateral_Free_MSME_Loan", "Secured_Low_Rate_Loan_9pct", "Manual_Underwriting_Bank_Loan"],
            )
        st.session_state.answers = {
            "income": income, "existing_emi": existing_emi, "cibil": cibil,
            "employment": employment, "security": security, "goal_loan": goal_loan,
        }

    if st.button("Research Market Rules & Analyze ->", type="primary"):
        st.session_state.stage = 3
        st.rerun()

# ---------------- STAGE 3: RESEARCH & FACT EXTRACTION ----------------
elif st.session_state.stage == 3:
    res = compute_results()
    if res is None:
        st.warning("Please complete Step 2 questions first.")
        st.stop()

    is_policy = st.session_state.track == "Insurance Policy Advisor"
    st.subheader("Step 3: Market Rule Research & Available Product Benchmarks")
    c1, c2 = st.columns([1.0, 1.35])
    with c1:
        st.markdown("**1. Extracted Logical Facts (Input to AI Engines)**")
        for f in res["facts"]:
            st.success(f"Fact: `{f}`")
    with c2:
        st.markdown("**2. 2026 Indian Regulatory & Underwriting Rules Checked**")
        for note in res["market_notes"]:
            st.info(note)

    st.markdown(
        "**3. Available Indian Market Policies & Indicative Premiums (2026)**"
        if is_policy
        else "**3. Available Bank & NBFC Loan Products, APRs & Eligibility Cutoffs (2026)**"
    )
    st.table(res["market_benchmarks"])

    if st.button("View Conclusions & Step-by-Step Algorithm Execution ->", type="primary"):
        st.session_state.stage = 4
        st.session_state.step_idx = 0
        st.rerun()

# ---------------- STAGE 4: CONCLUSIONS & SIDE-BY-SIDE TRACE ----------------
elif st.session_state.stage == 4:
    res = compute_results()
    if res is None:
        st.warning("Please complete Steps 2 and 3 first.")
        st.stop()

    ans = st.session_state.answers
    is_policy = st.session_state.track == "Insurance Policy Advisor"
    goal_key = ans["goal_plan"] if is_policy else ans["goal_loan"]

    st.subheader("Advisor Conclusions")
    m1, m2, m3, m4 = st.columns(4)
    inferred_list = res["fc"]["inferred"]
    m1.metric("Qualified Plans (Forward Chaining)", len(inferred_list))
    m2.metric("Target Goal Status (Backward Chaining)", "PROVED" if res["bc"]["proved"] else "MISSING ITEMS")
    m3.metric("Upgrade Hops (BFS)", f"{len(res['bfs']['path']) - 1} steps" if res["bfs"]["found"] else "Unreachable")
    m4.metric("Optimal Plan Score (Hill Climbing)", res["hc"]["best_score"])

    c_left, c_right = st.columns(2)
    with c_left:
        if res["bc"]["proved"]:
            st.success(f"Target `{goal_key}` is **APPROVED** based on your profile.")
        else:
            st.error(f"Target `{goal_key}` is **NOT YET MET**. Missing: `{', '.join(res['bc']['missing'])}`")
    with c_right:
        if res["bfs"]["found"]:
            st.write("**Shortest Valid Path (BFS):**", " -> ".join(res["bfs"]["path"]))
        else:
            st.write("**Shortest Valid Path (BFS):** No direct path under current conditions.")
        alloc_txt = " | ".join([f"{k}: INR {v:,}" for k, v in res["hc"]["allocation"].items()])
        st.write("**Best Budget Split (Hill Climbing):**", alloc_txt)

    if res["matched_plans"]:
        st.markdown("**Matched Recommendations (Derived via Forward Chaining):**")
        st.table(res["matched_plans"])

    st.divider()
    st.subheader("Side-by-Side Algorithm Execution Trace & Visual Animation")

    algo_choice = st.selectbox(
        "Select Algorithm to Inspect Step-by-Step:",
        ["Forward Chaining", "Backward Chaining", "BFS", "Hill Climbing"],
    )
    ctx = ALGO_CONTEXT[algo_choice]
    st.markdown(
        f"""
        <div class="context-banner">
            <h4>{ctx['title']}</h4>
            <p>{ctx['summary']}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    algo_map = {
        "Forward Chaining": res["fc"],
        "Backward Chaining": res["bc"],
        "BFS": res["bfs"],
        "Hill Climbing": res["hc"],
    }
    selected_run = algo_map[algo_choice]
    steps = selected_run["steps"]

    if st.session_state.step_idx >= len(steps):
        st.session_state.step_idx = 0

    b1, b2, b3, b4 = st.columns([0.9, 0.9, 1.4, 3.2])
    if b1.button("◀ Prev", use_container_width=True):
        st.session_state.step_idx = max(0, st.session_state.step_idx - 1)
    if b2.button("Next ▶", use_container_width=True):
        st.session_state.step_idx = min(len(steps) - 1, st.session_state.step_idx + 1)
    auto_play = b3.button("▶ Smooth Auto-Play", type="primary", use_container_width=True)
    st.session_state.step_idx = b4.slider("Trace Timeline Step", 0, len(steps) - 1, st.session_state.step_idx)

    placeholder = st.empty()

    def render_step_view(idx):
        step_data = steps[idx]
        with placeholder.container():
            st.progress((idx + 1) / len(steps), text=f"Execution Progress: Step {idx + 1} of {len(steps)} (Active Code Line {step_data['line']:02d})")
            col_vis, col_code, col_why = st.columns([1.3, 1.15, 0.95])
            with col_vis:
                st.markdown('<div class="panel-header">1. Visual State & Ordered Arrow Flow</div>', unsafe_allow_html=True)
                if algo_choice == "Hill Climbing":
                    fig = draw_hill_climbing_step(step_data)
                else:
                    base_g = POLICY_GRAPH if is_policy else LENDER_GRAPH
                    fig = draw_graph_step(algo_choice, step_data, base_graph=base_g, all_steps=steps)
                st.pyplot(fig, clear_figure=True)
                plt.close(fig)
            with col_code:
                st.markdown('<div class="panel-header">2. Synchronized Python Code & State</div>', unsafe_allow_html=True)
                render_highlighted_code(selected_run["code"], step_data["line"])
                st.json(step_data["vars"])
            with col_why:
                st.markdown(f'<div class="panel-header">3. Step {idx + 1} / {len(steps)} Explanation</div>', unsafe_allow_html=True)
                st.info(step_data["why"])

    if auto_play:
        for i in range(len(steps)):
            st.session_state.step_idx = i
            render_step_view(i)
            time.sleep(0.75)
    else:
        render_step_view(st.session_state.step_idx)
