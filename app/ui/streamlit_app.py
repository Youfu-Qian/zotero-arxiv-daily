from __future__ import annotations

from pathlib import Path

import streamlit as st

from app.data_models.models import (
    FederalResidencyStatus,
    FilingStatus,
    IncomeInputs,
    TaxComputationInput,
    TaxPayerProfile,
    WithholdingInputs,
)
from app.tax_engine.calculator import estimate_taxes


CONFIG_ROOT = Path(__file__).resolve().parents[1] / "config"


def main() -> None:
    st.set_page_config(page_title="Local Tax Estimator", layout="wide")
    st.title("Local-First Personal Tax Estimator")
    st.warning(
        "Disclaimer: This is an estimation tool, not tax filing software or legal/tax advice. "
        "Always verify with official IRS and Massachusetts DOR guidance."
    )

    with st.form("tax_input"):
        st.subheader("Profile")
        col1, col2, col3 = st.columns(3)
        with col1:
            tax_year = st.number_input("Tax year", min_value=2020, max_value=2100, value=2026, step=1)
        with col2:
            filing_status = st.selectbox("Filing status", options=[FilingStatus.SINGLE.value])
        with col3:
            residency = st.selectbox(
                "Federal residency status",
                options=[s.value for s in FederalResidencyStatus],
            )

        st.subheader("Income")
        w2_wages = st.number_input("W-2 wages/stipend", min_value=0.0, value=0.0, step=100.0)
        bank_interest = st.number_input("Bank interest / 1099-INT", min_value=0.0, value=0.0, step=10.0)
        income_1042_s = st.number_input("1042-S income", min_value=0.0, value=0.0, step=10.0)
        other_income = st.number_input("Other income", min_value=0.0, value=0.0, step=10.0)
        pretax_deductions = st.number_input("Pre-tax deductions", min_value=0.0, value=0.0, step=10.0)

        st.subheader("Withholding and estimated payments")
        fed_w2 = st.number_input("Federal withholding (W-2)", min_value=0.0, value=0.0, step=10.0)
        fed_1042 = st.number_input("Federal withholding (1042-S)", min_value=0.0, value=0.0, step=10.0)
        ma_w2 = st.number_input("MA withholding (W-2)", min_value=0.0, value=0.0, step=10.0)
        ma_1042 = st.number_input("MA withholding (1042-S)", min_value=0.0, value=0.0, step=10.0)
        fed_est_paid = st.number_input("Federal estimated tax already paid", min_value=0.0, value=0.0, step=10.0)
        ma_est_paid = st.number_input("MA estimated tax already paid", min_value=0.0, value=0.0, step=10.0)

        submitted = st.form_submit_button("Estimate")

    if submitted:
        payload = TaxComputationInput(
            profile=TaxPayerProfile(
                tax_year=int(tax_year),
                filing_status=FilingStatus(filing_status),
                federal_residency_status=FederalResidencyStatus(residency),
            ),
            income=IncomeInputs(
                w2_wages=w2_wages,
                bank_interest_1099_int=bank_interest,
                income_1042_s=income_1042_s,
                other_income=other_income,
                pretax_deductions=pretax_deductions,
            ),
            withholding=WithholdingInputs(
                federal_withholding_w2=fed_w2,
                federal_withholding_1042_s=fed_1042,
                ma_withholding_w2=ma_w2,
                ma_withholding_1042_s=ma_1042,
            ),
            estimated_tax_paid_federal=fed_est_paid,
            estimated_tax_paid_ma=ma_est_paid,
        )

        result = estimate_taxes(payload, CONFIG_ROOT)

        for warning in result.warnings:
            st.info(warning)

        st.subheader("Results")
        st.metric("Federal tax", f"${result.federal_tax:,.2f}")
        st.metric("Massachusetts tax", f"${result.massachusetts_tax:,.2f}")
        st.metric("Total balance due (+) / refund (-)", f"${result.total_balance_due_or_refund:,.2f}")
        st.metric("Quarterly federal suggestion", f"${result.quarterly_payment_suggestion_federal:,.2f}")
        st.metric("Quarterly MA suggestion", f"${result.quarterly_payment_suggestion_massachusetts:,.2f}")

        st.subheader("Step-by-step breakdown")
        st.table([
            {"Step": step.name, "Value": round(step.value, 2), "Note": step.note}
            for step in result.breakdown
        ])


if __name__ == "__main__":
    main()
