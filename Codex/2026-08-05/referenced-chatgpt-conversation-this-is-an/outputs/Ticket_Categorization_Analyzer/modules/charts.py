from __future__ import annotations

import pandas as pd
import plotly.express as px


def category_bar(volume: pd.DataFrame):
    return px.bar(volume.head(15), x="Suggested Category", y="Ticket Volume", color="Suggested Category",
                  title="Top Volume Drivers", text_auto=True).update_layout(showlegend=False, xaxis_title="Category")


def category_donut(volume: pd.DataFrame):
    return px.pie(volume, names="Suggested Category", values="Ticket Volume", hole=0.45,
                  title="Category Distribution")


def monthly_trend(trend: pd.DataFrame):
    return px.line(trend, x="Month", y="Ticket Volume", color="Suggested Category", markers=True,
                   title="Ticket Volume Trend")
