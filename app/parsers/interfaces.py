from __future__ import annotations

from pathlib import Path
from typing import Protocol

from app.data_models.models import ParseReviewBundle


class TaxDocumentParser(Protocol):
    def parse(self, document_path: Path) -> ParseReviewBundle:
        """Return raw extraction output. Human review is required before use."""


class HumanReviewRequiredError(Exception):
    """Raised when downstream code attempts to use unconfirmed extracted values."""
