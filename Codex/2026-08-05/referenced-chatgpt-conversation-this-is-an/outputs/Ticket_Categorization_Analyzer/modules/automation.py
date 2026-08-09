from __future__ import annotations

import pandas as pd


def automation_opportunities(frame: pd.DataFrame) -> pd.DataFrame:
    """Prioritise high-volume categories marked as suitable for automation."""
    summary = (frame.groupby(["Suggested Category", "Automation Potential"], dropna=False)
               .size().reset_index(name="Ticket Volume"))
    priority = {"High": 3, "Medium": 2, "Low": 1, "Review": 0}
    summary["Priority"] = summary["Automation Potential"].map(priority).fillna(0)
    return summary.sort_values(["Priority", "Ticket Volume"], ascending=[False, False]).drop(columns="Priority")
