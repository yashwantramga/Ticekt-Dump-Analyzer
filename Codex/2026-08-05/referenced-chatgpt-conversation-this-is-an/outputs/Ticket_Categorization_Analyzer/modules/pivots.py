from __future__ import annotations

import pandas as pd


def volume_by_category(frame: pd.DataFrame) -> pd.DataFrame:
    return (frame.groupby("Suggested Category", dropna=False)
            .size().reset_index(name="Ticket Volume")
            .sort_values("Ticket Volume", ascending=False))


def category_assignment_pivot(frame: pd.DataFrame, assignment_column: str | None) -> pd.DataFrame:
    if not assignment_column:
        return pd.DataFrame()
    return pd.crosstab(frame["Suggested Category"], frame[assignment_column], margins=True).reset_index()


def automation_pivot(frame: pd.DataFrame) -> pd.DataFrame:
    return pd.crosstab(frame["Suggested Category"], frame["Automation Potential"], margins=True).reset_index()


def trend_by_month(frame: pd.DataFrame, date_column: str | None) -> pd.DataFrame:
    if not date_column:
        return pd.DataFrame()
    dates = pd.to_datetime(frame[date_column], errors="coerce")
    trend = frame.assign(Month=dates.dt.to_period("M").astype(str)).dropna(subset=["Month"])
    return trend.groupby(["Month", "Suggested Category"]).size().reset_index(name="Ticket Volume")
