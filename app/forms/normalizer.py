from __future__ import annotations

from app.data_models.models import ParsedDocument


def apply_manual_confirmation(extracted: ParsedDocument, confirmed_box_values: dict) -> ParsedDocument:
    """Keep raw extracted values and separately store human-confirmed values."""
    extracted.confirmed_box_values = dict(confirmed_box_values)
    return extracted
