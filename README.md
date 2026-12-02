# CredPolicy AI Platform

A modular Python & Streamlit decision-support platform combining a PolicyBazaar-style **Insurance Policy Advisor** and a **Loan Eligibility & Offer Advisor** with interactive, step-by-step algorithm execution traces.

## Project Structure
```text
CredPolicy_AI_Platform/
├── .streamlit/
│   └── config.toml
├── app.py
├── requirements.txt
├── README.md
├── algorithms/
│   ├── __init__.py
│   ├── forward_chaining.py
│   ├── backward_chaining.py
│   ├── bfs.py
│   └── hill_climbing.py
├── modules/
│   ├── __init__.py
│   ├── policy_engine.py
│   └── loan_engine.py
├── utils/
│   ├── __init__.py
│   └── visualizer.py
└── tests/
    ├── __init__.py
    └── test_all.py
```

## Setup & Run
```bash
pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m streamlit run app.py
```
