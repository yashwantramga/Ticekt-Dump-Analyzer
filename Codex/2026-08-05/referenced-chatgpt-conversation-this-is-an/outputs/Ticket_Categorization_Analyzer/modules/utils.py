from __future__ import annotations

from io import BytesIO
import re
from typing import Iterable

import pandas as pd


def normalise_name(value: str) -> str:
    """Return a comparison-friendly version of a column name."""
    return re.sub(r"[^a-z0-9]", "", str(value).lower())


def find_best_column(columns: Iterable[str], candidates: list[str]) -> str | None:
    """Find an exact, then partial, match from a list of likely column names."""
    available = list(columns)
    normalised = {normalise_name(column): column for column in available}
    for candidate in candidates:
        if normalise_name(candidate) in normalised:
            return normalised[normalise_name(candidate)]
    for candidate in candidates:
        expected = normalise_name(candidate)
        for key, original in normalised.items():
            if expected in key or key in expected:
                return original
    return None


def clean_text(series: pd.Series) -> pd.Series:
    return series.fillna("").astype(str).str.replace(r"\s+", " ", regex=True).str.strip()


def to_excel_bytes(sheets: dict[str, pd.DataFrame]) -> bytes:
    """Create a multi-sheet Excel workbook in memory."""
    buffer = BytesIO()
    with pd.ExcelWriter(buffer, engine="xlsxwriter") as writer:
        for sheet_name, frame in sheets.items():
            safe_name = sheet_name[:31]
            frame.to_excel(writer, sheet_name=safe_name, index=False)
            worksheet = writer.sheets[safe_name]
            worksheet.freeze_panes(1, 0)
            for index, column in enumerate(frame.columns):
                width = min(max(len(str(column)) + 2, 12), 42)
                worksheet.set_column(index, index, width)
    return buffer.getvalue()
