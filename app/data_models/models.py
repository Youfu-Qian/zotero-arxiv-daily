from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class FilingStatus(str, Enum):
    SINGLE = "single"


class FederalResidencyStatus(str, Enum):
    RESIDENT_ALIEN = "resident_alien"
    NONRESIDENT_ALIEN = "nonresident_alien"
    DUAL_STATUS_OR_UNKNOWN = "dual_status_or_unknown"


class FormType(str, Enum):
    W2 = "W-2"
    F1042S = "1042-S"
    F1099INT = "1099-INT"
    F1099DIV = "1099-DIV"
    F1099B = "1099-B"
    F1098T = "1098-T"


@dataclass
class IncomeInputs:
    w2_wages: float = 0.0
    bank_interest_1099_int: float = 0.0
    income_1042_s: float = 0.0
    other_income: float = 0.0
    pretax_deductions: float = 0.0


@dataclass
class WithholdingInputs:
    federal_withholding_w2: float = 0.0
    federal_withholding_1042_s: float = 0.0
    ma_withholding_w2: float = 0.0
    ma_withholding_1042_s: float = 0.0


@dataclass
class TaxPayerProfile:
    tax_year: int
    filing_status: FilingStatus = FilingStatus.SINGLE
    federal_residency_status: FederalResidencyStatus = FederalResidencyStatus.RESIDENT_ALIEN


@dataclass
class TaxComputationInput:
    profile: TaxPayerProfile
    income: IncomeInputs
    withholding: WithholdingInputs
    estimated_tax_paid_federal: float = 0.0
    estimated_tax_paid_ma: float = 0.0


@dataclass
class BreakdownStep:
    name: str
    value: float
    note: str = ""


@dataclass
class TaxComputationResult:
    federal_taxable_income: float
    federal_tax: float
    massachusetts_taxable_income: float
    massachusetts_tax: float
    total_federal_withholding: float
    total_massachusetts_withholding: float
    federal_balance_due_or_refund: float
    massachusetts_balance_due_or_refund: float
    total_balance_due_or_refund: float
    quarterly_payment_suggestion_federal: float
    quarterly_payment_suggestion_massachusetts: float
    warnings: list[str] = field(default_factory=list)
    breakdown: list[BreakdownStep] = field(default_factory=list)


@dataclass
class ParsedDocument:
    form_type: FormType
    payer: str | None
    recipient: str | None
    tax_year: int | None
    income_amount: float | None
    federal_withholding: float | None
    state_withholding: float | None
    state_id: str | None
    raw_box_values: dict[str, Any] = field(default_factory=dict)
    confirmed_box_values: dict[str, Any] = field(default_factory=dict)


@dataclass
class ParseReviewBundle:
    raw_document_path: str
    extracted: ParsedDocument
    reviewer_notes: str = ""
