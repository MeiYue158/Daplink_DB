"""
QA and Demo Data Pipeline for Dental Valuation

Capabilities:
- Generate demo raw datasets (tax return, P&L, productivity, procedures)
- Convert raw datasets → valuation JSON compatible with existing report generator
- Answer detailed questions using raw datasets with computed metrics
- Return: textual answer, the specific datasets/slices used, and a simple visualization

Dependencies: pandas, numpy, matplotlib, google-generativeai (optional for wording)
"""

from __future__ import annotations

import os
import io
import datetime as dt
from dataclasses import dataclass
from typing import Any, Dict, List, Tuple, Optional

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

try:
    import google.generativeai as genai
except Exception:  # pragma: no cover – optional
    genai = None


# -----------------------------------------------------------------------------
# 0 – LLM helper (optional, only for phrasing)
# -----------------------------------------------------------------------------

LLM_MODEL = "models/gemini-2.5-flash"

# Use the same API key as other parts of the application
GOOGLE_API_KEY = "AIzaSyATYMuGCBKEFHZ1s5G6UQLMZZmixHt-vJk"

def _summarize_with_llm(prompt: str) -> str:
    """Optional LLM phrasing. Falls back to prompt if LLM not available."""
    if genai is None:
        return prompt
    
    # Try to get API key from environment, then fall back to hardcoded key
    api_key = os.environ.get("GOOGLE_API_KEY", GOOGLE_API_KEY)
    if not api_key:
        return prompt
    
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel(LLM_MODEL)
        
        # Add rate limiting
        import time
        time.sleep(1)  # Simple rate limiting
        
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        error_str = str(e)
        if "429" in error_str or "quota" in error_str.lower():
            # Assuming st.warning is available from streamlit, otherwise remove
            # import streamlit as st
            # st.warning("API quota exceeded. Using simplified response.")
            print("API quota exceeded. Using simplified response.")
            return prompt
        else:
            # Assuming st.warning is available from streamlit, otherwise remove
            # import streamlit as st
            # st.warning(f"API error: {e}. Using simplified response.")
            print(f"API error: {e}. Using simplified response.")
            return prompt


# -----------------------------------------------------------------------------
# 1 – Demo raw data generation
# -----------------------------------------------------------------------------

def generate_demo_raw_data(seed: int = 42) -> Dict[str, pd.DataFrame]:
    rng = np.random.default_rng(seed)

    # P&L monthly data for trailing 12 months
    months = pd.date_range(end=pd.Timestamp.today().normalize(), periods=12, freq="ME")
    revenue = rng.normal(loc=130_000, scale=12_000, size=12).clip(min=95_000)
    hyg_cost = revenue * rng.uniform(0.11, 0.16, size=12)
    supplies = revenue * rng.uniform(0.05, 0.08, size=12)
    rent = np.full(12, 14_200.0)
    payroll = revenue * rng.uniform(0.18, 0.24, size=12)
    utilities = np.full(12, 1_200.0)
    other = revenue * rng.uniform(0.03, 0.05, size=12)
    pnl = pd.DataFrame(
        {
            "month": months,
            "revenue": revenue.round(2),
            "hygiene_cost": hyg_cost.round(2),
            "supplies": supplies.round(2),
            "rent": rent.round(2),
            "payroll": payroll.round(2),
            "utilities": utilities.round(2),
            "other": other.round(2),
        }
    )
    pnl["ebitda"] = (
        pnl["revenue"]
        - pnl[["hygiene_cost", "supplies", "rent", "payroll", "utilities", "other"]].sum(axis=1)
    ).round(2)

    # Tax return (simplified annualized)
    tax_return = pd.DataFrame(
        {
            "category": [
                "Gross Receipts",
                "Returns and Allowances",
                "Cost of Goods Sold",
                "Compensation of Officers",
                "Salaries and Wages",
                "Rent",
                "Taxes and Licenses",
                "Depreciation",
                "Advertising",
                "Other Deductions",
            ],
            "amount": [
                pnl["revenue"].sum(),
                -12_500.0,
                -pnl["supplies"].sum(),
                -180_000.0,
                -pnl["payroll"].sum(),
                -pnl["rent"].sum(),
                -21_000.0,
                -36_000.0,
                -12_000.0,
                -pnl["other"].sum(),
            ],
        }
    )

    # Procedures by service
    services = [
        "Hygiene",
        "Exam & X-Ray",
        "Restorative",
        "Endo",
        "Perio",
        "Prostho",
        "Implants",
        "Ortho",
    ]
    service_mix = rng.dirichlet(np.ones(len(services)))
    total_procs = 6800
    avg_price = np.array([120, 180, 320, 950, 600, 1200, 2200, 3500])
    proc_counts = (service_mix * total_procs).astype(int)
    procedures = pd.DataFrame(
        {
            "service": services,
            "count": proc_counts,
            "revenue_per_proc": avg_price,
        }
    )
    procedures["revenue"] = (procedures["count"] * procedures["revenue_per_proc"]).round(2)

    # Productivity by doctor and service
    doctors = ["Dr. Smith", "Dr. Lee", "Dr. Patel", "RDH Jones", "RDH Kim"]
    doctor_roles = {
        "Dr. Smith": "Dentist",
        "Dr. Lee": "Dentist",
        "Dr. Patel": "Dentist",
        "RDH Jones": "Hygienist",
        "RDH Kim": "Hygienist",
    }
    rows = []
    for svc, svc_count in zip(services, proc_counts):
        # Split each service across doctors
        weights = rng.dirichlet(np.ones(len(doctors)))
        doc_counts = (weights * svc_count).astype(int)
        for doc, cnt in zip(doctors, doc_counts):
            if cnt == 0:
                continue
            price = procedures.loc[procedures["service"] == svc, "revenue_per_proc"].iloc[0]
            rows.append(
                {
                    "doctor": doc,
                    "role": doctor_roles[doc],
                    "service": svc,
                    "count": int(cnt),
                    "revenue": float(cnt * price),
                }
            )
    productivity = pd.DataFrame(rows)

    return {
        "pnl": pnl,
        "tax_return": tax_return,
        "procedures": procedures,
        "productivity": productivity,
    }


# -----------------------------------------------------------------------------
# 2 – Raw → JSON conversion (simple heuristic SDE)
# -----------------------------------------------------------------------------

def raw_to_json(raw: Dict[str, pd.DataFrame], clinic_name: str = "Demo Dental NYC") -> Dict[str, Any]:
    pnl = raw["pnl"]
    procedures = raw["procedures"]

    revenue_t12 = float(pnl["revenue"].sum())
    ebitda_t12 = float(pnl["ebitda"].sum())

    # Simple SDE approximation
    depreciation = 36_000.0
    interest = 12_000.0
    owner_salary_minus_market = 60_000.0
    owner_perks = 18_000.0
    non_recurring = 7_000.0
    net_profit_pre_tax = max(0.0, ebitda_t12 - (depreciation + interest))
    total_sde = (
        net_profit_pre_tax
        + owner_salary_minus_market
        + owner_perks
        + interest
        + depreciation
        + non_recurring
    )

    # Service mix insight
    svc_mix = (
        procedures[["service", "revenue"]]
        .groupby("service")
        .sum()
        .sort_values("revenue", ascending=False)
    )
    top_services = svc_mix.head(3).index.tolist()

    json_payload = {
        "Clinic": clinic_name,
        "Valuation_Date": pd.Timestamp.today().date().isoformat(),
        "Revenue_Trailing12": round(revenue_t12, 2),
        "EBITDA_Trailing12": round(ebitda_t12, 2),
        "Total_SDE": round(total_sde, 2),
        "SDE": {
            "Net_Profit_pre_tax": round(net_profit_pre_tax, 2),
            "Owner_Salary_minus_Market": owner_salary_minus_market,
            "Owner_Perks": owner_perks,
            "Interest": interest,
            "Depreciation": depreciation,
            "Amortization": 4_000.0,
            "Non_Recurring": non_recurring,
        },
        "Addback_Justifications": {
            "Net_Profit_pre_tax": "Derived from EBITDA minus non-cash items (depreciation, interest).",
            "Owner_Salary_minus_Market": "Owner compensation above market normalized as add-back.",
            "Owner_Perks": "Personal benefits paid by the practice.",
            "Interest": "Buyer likely refinances, so added back.",
            "Depreciation": "Non-cash expense.",
            "Amortization": "Non-cash amortization of past intangibles.",
            "Non_Recurring": "One-time adjustments.",
        },
        "Valuation_Multiples": {"EBITDA_multiple": 4.5, "Revenue_multiple": 0.8},
        "Debt_Service_Annual": 168_000.0,
        "Buyer_Tax_Rate": 0.25,
        "Practice_Overview": {
            "Location": "Midtown Manhattan, NY",
            "Patient_Base": "~95% FFS, ~2,000 active patients",
            "Operatories": 6,
            "Technology": ["Digital X-ray", "Scanner", "CBCT"],
            "Top_Services_By_Revenue": top_services,
        },
    }
    return json_payload


# -----------------------------------------------------------------------------
# 3 – Question Answering over raw datasets
# -----------------------------------------------------------------------------

@dataclass
class QAResult:
    answer_markdown: str
    used_datasets: Dict[str, pd.DataFrame]
    figure: Optional[Any] = None  # matplotlib Figure


def _format_df_head(df: pd.DataFrame, n: int = 15) -> str:
    return df.head(n).to_markdown(index=False)


def _service_mix(raw: Dict[str, pd.DataFrame]) -> Tuple[pd.DataFrame, plt.Figure]:
    procedures = raw["procedures"]
    mix = (
        procedures.groupby("service")["revenue"].sum().reset_index().sort_values("revenue", ascending=False)
    )
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.bar(mix["service"], mix["revenue"], color="#2E86C1")
    ax.set_ylabel("Revenue ($)")
    ax.set_title("Service Mix by Revenue")
    ax.tick_params(axis='x', rotation=30)
    fig.tight_layout()
    return mix, fig


def _doctor_share_within_service(raw: Dict[str, pd.DataFrame], service: str) -> Tuple[pd.DataFrame, plt.Figure]:
    prod = raw["productivity"]
    df = prod[prod["service"].str.lower() == service.lower()].groupby(["doctor", "service"]).agg(
        count=("count", "sum"), revenue=("revenue", "sum")
    ).reset_index().sort_values("revenue", ascending=False)
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.bar(df["doctor"], df["revenue"], color="#27AE60")
    ax.set_ylabel("Revenue ($)")
    ax.set_title(f"Doctor Share – {service}")
    ax.tick_params(axis='x', rotation=30)
    fig.tight_layout()
    return df, fig


def _sde_explanation(json_data: Dict[str, Any]) -> Tuple[pd.DataFrame, plt.Figure]:
    sde = pd.DataFrame(
        {
            "component": list(json_data["SDE"].keys()),
            "amount": list(json_data["SDE"].values()),
        }
    )
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.barh(sde["component"], sde["amount"], color="#8E44AD")
    ax.set_xlabel("Amount ($)")
    ax.set_title("SDE Components")
    fig.tight_layout()
    return sde, fig


def answer_question(question: str, raw: Dict[str, pd.DataFrame], json_data: Optional[Dict[str, Any]] = None) -> QAResult:
    q = question.strip().lower()

    # 1) Service mix
    if any(kw in q for kw in ["service mix", "服务占比", "各项服务占比", "按服务收入", "by service"]):
        mix, fig = _service_mix(raw)
        total_rev = float(mix["revenue"].sum())
        mix["share_%"] = (mix["revenue"] / total_rev * 100).round(2)
        prompt = (
            f"Summarize the service mix. Total revenue ${total_rev:,.0f}.\n\n"
            f"Top services: {', '.join(mix.head(3)['service'].tolist())}."
        )
        answer = _summarize_with_llm(prompt)
        return QAResult(answer_markdown=answer, used_datasets={"service_mix": mix}, figure=fig)

    # 2) Doctor share within a service
    if any(kw in q for kw in ["doctor", "医生", "provider"]) and any(
        kw in q for kw in ["share", "占比", "within", "在", "service", "服务"]
    ):
        # Try to extract a service name token by matching known services
        services = raw["procedures"]["service"].unique().tolist()
        chosen = None
        for svc in services:
            if svc.lower() in q:
                chosen = svc
                break
        if chosen is None:
            # default to top service by revenue
            chosen = (
                raw["procedures"].groupby("service")["revenue"].sum().sort_values(ascending=False).index[0]
            )
        df, fig = _doctor_share_within_service(raw, chosen)
        total = float(df["revenue"].sum())
        df["share_%"] = (df["revenue"] / total * 100).round(2)
        answer = _summarize_with_llm(
            f"Show each doctor's revenue share within {chosen}. Total ${total:,.0f}."
        )
        return QAResult(answer_markdown=answer, used_datasets={f"doctor_share_{chosen}": df}, figure=fig)

    # 3) Explain SDE computation
    if any(kw in q for kw in ["sde", "加回", "加项", "seller's discretionary earnings", "算法", "怎么算"]):
        if json_data is None:
            raise ValueError("SDE explanation requires JSON data; generate JSON first.")
        sde_df, fig = _sde_explanation(json_data)
        total_sde = float(sum(json_data["SDE"].values()))
        explanation = (
            "SDE is calculated as Net Profit pre-tax plus add-backs: Owner Salary above market, "
            "Owner Perks, Interest, Depreciation/Amortization, and Non-Recurring expenses."
        )
        answer = _summarize_with_llm(
            f"Total SDE is ${total_sde:,.0f}. {explanation}"
        )
        return QAResult(answer_markdown=answer, used_datasets={"SDE_breakdown": sde_df}, figure=fig)

    # 4) Revenue trend
    if any(kw in q for kw in ["revenue trend", "收入趋势", "月度收入", "趋势", "month"]):
        pnl = raw["pnl"][ ["month", "revenue"] ].copy()
        fig, ax = plt.subplots(figsize=(6, 4))
        ax.plot(pnl["month"], pnl["revenue"], marker="o", color="#D35400")
        ax.set_title("Monthly Revenue – Trailing 12")
        ax.set_ylabel("Revenue ($)")
        ax.grid(True, alpha=0.3)
        fig.autofmt_xdate()
        total_rev = float(pnl["revenue"].sum())
        answer = _summarize_with_llm(
            f"Show trailing-12 monthly revenue. Total ${total_rev:,.0f}. Highlight any seasonality."
        )
        return QAResult(answer_markdown=answer, used_datasets={"pnl_revenue": pnl}, figure=fig)

    # Default fallback – describe available datasets
    cols = {k: list(v.columns) for k, v in raw.items()}
    answer = (
        "I can help with service mix, doctor shares within a service, SDE breakdown, and revenue trends.\n\n"
        f"Available datasets and columns: {cols}"
    )
    return QAResult(answer_markdown=answer, used_datasets={})


# -----------------------------------------------------------------------------
# 4 – Example questions for the demo UI
# -----------------------------------------------------------------------------

def example_questions() -> List[str]:
    return [
        "Show service mix by revenue with a chart",
        "Within Restorative, what is each doctor's revenue share?",
        "Explain how SDE is computed for this clinic",
        "Show the monthly revenue trend for the last 12 months",
    ]

