from __future__ import annotations

from pathlib import Path

from app.data_models.models import (
    BreakdownStep,
    FederalResidencyStatus,
    FilingStatus,
    TaxComputationInput,
    TaxComputationResult,
)
from app.tax_engine.config_loader import load_tax_year_config


def _compute_progressive_tax(taxable_income: float, brackets: list[dict]) -> float:
    if taxable_income <= 0:
        return 0.0

    tax = 0.0
    lower_bound = 0.0
    remaining = taxable_income

    for bracket in brackets:
        up_to = bracket["up_to"]
        rate = bracket["rate"]

        if up_to is None:
            tax += remaining * rate
            break

        bracket_width = max(0.0, up_to - lower_bound)
        taxable_at_this_rate = min(remaining, bracket_width)
        tax += taxable_at_this_rate * rate
        remaining -= taxable_at_this_rate
        lower_bound = up_to

        if remaining <= 0:
            break

    return round(tax, 2)


def estimate_taxes(inputs: TaxComputationInput, config_root: Path) -> TaxComputationResult:
    config = load_tax_year_config(inputs.profile.tax_year, config_root)

    if inputs.profile.filing_status != FilingStatus.SINGLE:
        raise ValueError("Only single filing status is currently supported.")

    warnings: list[str] = [config.get("disclaimer", "")]
    if inputs.profile.federal_residency_status == FederalResidencyStatus.DUAL_STATUS_OR_UNKNOWN:
        warnings.append("Dual-status/unknown selected: manual professional review is strongly recommended.")

    gross_income = (
        inputs.income.w2_wages
        + inputs.income.bank_interest_1099_int
        + inputs.income.income_1042_s
        + inputs.income.other_income
    )

    federal_standard_deduction = config["federal"]["standard_deduction"][inputs.profile.filing_status.value]
    federal_taxable_income = max(0.0, gross_income - inputs.income.pretax_deductions - federal_standard_deduction)
    federal_tax = _compute_progressive_tax(
        federal_taxable_income,
        config["federal"]["brackets"][inputs.profile.filing_status.value],
    )

    ma_personal_exemption = config["massachusetts"]["personal_exemption"][inputs.profile.filing_status.value]
    ma_taxable_income = max(0.0, gross_income - inputs.income.pretax_deductions - ma_personal_exemption)
    ma_tax = round(ma_taxable_income * config["massachusetts"]["flat_rate"], 2)

    total_fed_withholding = (
        inputs.withholding.federal_withholding_w2
        + inputs.withholding.federal_withholding_1042_s
        + inputs.estimated_tax_paid_federal
    )
    total_ma_withholding = (
        inputs.withholding.ma_withholding_w2
        + inputs.withholding.ma_withholding_1042_s
        + inputs.estimated_tax_paid_ma
    )

    fed_balance = round(federal_tax - total_fed_withholding, 2)
    ma_balance = round(ma_tax - total_ma_withholding, 2)
    total_balance = round(fed_balance + ma_balance, 2)

    fed_quarterly = round(max(0.0, fed_balance) / 4, 2)
    ma_quarterly = round(max(0.0, ma_balance) / 4, 2)

    breakdown = [
        BreakdownStep("Gross income", gross_income),
        BreakdownStep("Pre-tax deductions", -inputs.income.pretax_deductions),
        BreakdownStep("Federal standard deduction", -federal_standard_deduction),
        BreakdownStep("Federal taxable income", federal_taxable_income),
        BreakdownStep("Federal tax", federal_tax),
        BreakdownStep("Massachusetts personal exemption", -ma_personal_exemption),
        BreakdownStep("Massachusetts taxable income", ma_taxable_income),
        BreakdownStep("Massachusetts tax", ma_tax),
        BreakdownStep("Total federal withholding + estimates paid", total_fed_withholding),
        BreakdownStep("Total MA withholding + estimates paid", total_ma_withholding),
        BreakdownStep("Federal balance due (+) / refund (-)", fed_balance),
        BreakdownStep("Massachusetts balance due (+) / refund (-)", ma_balance),
    ]

    return TaxComputationResult(
        federal_taxable_income=federal_taxable_income,
        federal_tax=federal_tax,
        massachusetts_taxable_income=ma_taxable_income,
        massachusetts_tax=ma_tax,
        total_federal_withholding=total_fed_withholding,
        total_massachusetts_withholding=total_ma_withholding,
        federal_balance_due_or_refund=fed_balance,
        massachusetts_balance_due_or_refund=ma_balance,
        total_balance_due_or_refund=total_balance,
        quarterly_payment_suggestion_federal=fed_quarterly,
        quarterly_payment_suggestion_massachusetts=ma_quarterly,
        warnings=[w for w in warnings if w],
        breakdown=breakdown,
    )
