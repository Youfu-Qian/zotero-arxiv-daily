from __future__ import annotations

from pathlib import Path

from app.data_models.models import FormType, ParseReviewBundle, ParsedDocument
from app.parsers.interfaces import TaxDocumentParser


class StubW2Parser(TaxDocumentParser):
    def parse(self, document_path: Path) -> ParseReviewBundle:
        extracted = ParsedDocument(
            form_type=FormType.W2,
            payer="STUB_PAYER",
            recipient="STUB_RECIPIENT",
            tax_year=None,
            income_amount=None,
            federal_withholding=None,
            state_withholding=None,
            state_id=None,
            raw_box_values={"box_1": None, "box_2": None, "box_17": None},
            confirmed_box_values={},
        )
        return ParseReviewBundle(raw_document_path=str(document_path), extracted=extracted)
