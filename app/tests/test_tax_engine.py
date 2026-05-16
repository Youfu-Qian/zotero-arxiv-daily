from pathlib import Path

from app.data_models.models import (
    FederalResidencyStatus,
    FilingStatus,
    IncomeInputs,
    TaxComputationInput,
    TaxPayerProfile,
    WithholdingInputs,
)
from app.tax_engine.calculator import estimate_taxes


def test_estimate_with_mock_phd_student_data() -> None:
    inputs = TaxComputationInput(
        profile=TaxPayerProfile(
            tax_year=2026,
            filing_status=FilingStatus.SINGLE,
            federal_residency_status=FederalResidencyStatus.RESIDENT_ALIEN,
        ),
        income=IncomeInputs(
            w2_wages=45000,
            bank_interest_1099_int=300,
            income_1042_s=0,
            other_income=0,
            pretax_deductions=1000,
        ),
        withholding=WithholdingInputs(
            federal_withholding_w2=3500,
            ma_withholding_w2=1800,
        ),
    )

    result = estimate_taxes(inputs, Path("app/config"))

    assert result.federal_taxable_income > 0
    assert result.federal_tax > 0
    assert result.massachusetts_tax > 0


def test_dual_status_adds_warning() -> None:
    inputs = TaxComputationInput(
        profile=TaxPayerProfile(
            tax_year=2026,
            filing_status=FilingStatus.SINGLE,
            federal_residency_status=FederalResidencyStatus.DUAL_STATUS_OR_UNKNOWN,
        ),
        income=IncomeInputs(w2_wages=10000),
        withholding=WithholdingInputs(),
    )

    result = estimate_taxes(inputs, Path("app/config"))
    assert any("manual professional review" in w for w in result.warnings)


def test_quarterly_suggestion_zero_when_refund_expected() -> None:
    inputs = TaxComputationInput(
        profile=TaxPayerProfile(tax_year=2026),
        income=IncomeInputs(w2_wages=10000),
        withholding=WithholdingInputs(federal_withholding_w2=10000, ma_withholding_w2=10000),
    )

    result = estimate_taxes(inputs, Path("app/config"))
    assert result.quarterly_payment_suggestion_federal == 0
    assert result.quarterly_payment_suggestion_massachusetts == 0
