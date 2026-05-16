# Local-First Personal Tax Estimator (Prototype)

## Implementation plan and assumptions

### Plan (this first version)
1. Build a modular backend-first architecture where tax calculations are independent from the UI.
2. Put tax-year rules in JSON config files and keep computation logic generic.
3. Create a simple Streamlit interface for manual data entry and transparent breakdown.
4. Add parser interfaces/stubs and a human-review-first document flow scaffold.
5. Add pytest tests for core estimation behavior.

### Assumptions
- This is a **planning/estimation tool only**, not filing software.
- 2026 values are placeholders and must be verified from official IRS and MA DOR guidance.
- Filing status support starts with `single`.
- Resident/nonresident tax treatment is not fully specialized yet; dual/unknown status triggers warnings.

## Project structure

```text
app/
  config/
    tax_year_2026_placeholder.json
  data_models/
    models.py
  forms/
    normalizer.py
  parsers/
    interfaces.py
    stub_parsers.py
  reports/
  tax_engine/
    config_loader.py
    calculator.py
  tests/
    test_tax_engine.py
  ui/
    streamlit_app.py
sample_data/
```

## Features included in this first version
- Manual estimator inputs:
  - W-2 wages
  - federal withholding
  - Massachusetts withholding
  - bank interest / 1099-INT
  - 1042-S income and withholding
  - other income
  - pre-tax deductions
  - estimated tax payments made
- Tax year selection (config-driven).
- Filing status selection (`single` for now).
- Federal residency status selection with manual-review warning for dual/unknown.
- Outputs:
  - federal taxable income and federal tax
  - MA taxable income and MA tax
  - withholding totals
  - balance due/refund estimates
  - quarterly payment suggestions
  - step-by-step breakdown table

## Run locally on Windows

### Prerequisites
- Python 3.13
- pip

### Setup
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install streamlit pytest
```

### Run the Streamlit app
```powershell
streamlit run app/ui/streamlit_app.py
```

### Run tests
```powershell
pytest app/tests -q
```

## Tax parameter configuration
- Tax rules are loaded from `app/config/tax_year_<YEAR>_placeholder.json`.
- You can add new years by copying and editing config files.
- **TODO:** Verify every numeric value from official IRS + MA DOR sources before relying on output.

## Document-reading architecture (scaffold)
- `parsers/interfaces.py` defines parser contracts.
- `parsers/stub_parsers.py` includes initial W-2 parser stub.
- `forms/normalizer.py` keeps `raw_box_values` and `confirmed_box_values` separate.
- Intended workflow:
  1. Parse uploaded form (raw extraction).
  2. Show extracted values to user.
  3. User edits/confirms values.
  4. Only confirmed values feed tax engine.

## TODO roadmap

### Parsing and form support
- Add concrete parsers for:
  - W-2
  - 1042-S
  - 1099-INT
- Then extend to:
  - 1099-DIV
  - 1099-B
  - 1098-T
- Add PDF text extraction adapters and optional local OCR adapters.
- Add confidence scoring by field and explicit “needs review” flags.

### Tax logic improvements
- Add resident vs nonresident specialized federal logic.
- Add multi-status filing options beyond single.
- Add MA-specific edge cases (e.g., interest/dividend treatment where applicable).
- Add safe-harbor module using prior-year tax and annualized income options.

### Scenario and planning modules
- Scenario planner:
  - additional interest
  - estimated tax payment what-if
  - withholding continuation projection
- Paycheck extrapolator for biweekly/monthly paychecks.
- Estimated tax helper:
  - due dates tracker
  - payments made tracker
  - remaining payment suggestions

### Reporting and export
- CSV/JSON export of summaries and normalized form data.
- Markdown report generation.
- Optional PDF report generation.

### Privacy and security
- Keep all processing local by default.
- Put future cloud integrations behind explicit, off-by-default opt-in.
- Add local encrypted storage option for sensitive records.

## Disclaimer
This tool provides educational estimates only and does not replace professional tax advice or official tax filing software.
