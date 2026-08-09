from __future__ import annotations

from io import BytesIO
import pandas as pd


def workbook_sheets(uploaded_file) -> list[str]:
    """List worksheets for an Excel upload; CSV uploads have one virtual sheet."""
    if uploaded_file.name.lower().endswith(".csv"):
        return ["CSV data"]
    contents = uploaded_file.getvalue()
    return pd.ExcelFile(BytesIO(contents)).sheet_names


def read_ticket_file(uploaded_file, sheet_name: str | None = None) -> pd.DataFrame:
    """Read a CSV or XLSX upload into a clean table."""
    contents = BytesIO(uploaded_file.getvalue())
    if uploaded_file.name.lower().endswith(".csv"):
        frame = pd.read_csv(contents)
    else:
        frame = pd.read_excel(contents, sheet_name=sheet_name)
    frame.columns = [str(column).strip() for column in frame.columns]
    return frame.dropna(how="all").reset_index(drop=True)


def read_rules_file(uploaded_file) -> pd.DataFrame:
    """Read a rules upload and validate its required columns."""
    frame = read_ticket_file(uploaded_file)
    required = {"category", "keywords"}
    actual = {str(column).strip().lower() for column in frame.columns}
    missing = required - actual
    if missing:
        raise ValueError("Rules file is missing: " + ", ".join(sorted(missing)))
    frame.columns = [str(column).strip().lower() for column in frame.columns]
    return frame
