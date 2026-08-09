from __future__ import annotations

import pandas as pd
from modules.utils import to_excel_bytes


def build_report(tickets: pd.DataFrame, volume: pd.DataFrame, assignment: pd.DataFrame,
                 automation: pd.DataFrame, opportunities: pd.DataFrame) -> bytes:
    sheets = {
        "Categorised Tickets": tickets,
        "Volume by Category": volume,
        "Automation Opportunities": opportunities,
        "Automation Pivot": automation,
    }
    if not assignment.empty:
        sheets["Category by Assignment"] = assignment
    return to_excel_bytes(sheets)
