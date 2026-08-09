from __future__ import annotations

from pathlib import Path
import pandas as pd
import streamlit as st

from modules.automation import automation_opportunities
from modules.categorizer import categorise_tickets
from modules.charts import category_bar, category_donut, monthly_trend
from modules.export import build_report
from modules.pivots import automation_pivot, category_assignment_pivot, trend_by_month, volume_by_category
from modules.upload import read_rules_file, read_ticket_file, workbook_sheets
from modules.utils import find_best_column

st.set_page_config(page_title="Ticket Categorization & Volume Analyzer", page_icon="🎫", layout="wide")
st.title("🎫 Ticket Categorization & Volume Analyzer")
st.caption("Upload a ticket dump, apply keyword rules, review volume drivers, and export the analysis.")

ROOT = Path(__file__).parent
DEFAULT_RULES = ROOT / "rules" / "sample_rules.csv"

with st.sidebar:
    st.header("1. Upload data")
    ticket_file = st.file_uploader("Ticket dump (CSV or Excel)", type=["csv", "xlsx"])
    rules_file = st.file_uploader("Rules file (optional CSV or Excel)", type=["csv", "xlsx"])
    st.caption("If no rules file is uploaded, the included sample rules are used.")

if not ticket_file:
    st.info("Upload a ticket dump to begin. A sample file is available at `data/sample_tickets.csv`.")
    st.stop()

try:
    sheets = workbook_sheets(ticket_file)
    selected_sheet = sheets[0] if len(sheets) == 1 else st.sidebar.selectbox("Worksheet", sheets)
    tickets = read_ticket_file(ticket_file, None if ticket_file.name.lower().endswith(".csv") else selected_sheet)
    rules = read_rules_file(rules_file) if rules_file else pd.read_csv(DEFAULT_RULES)
except Exception as exc:
    st.error(f"Could not read the uploaded file: {exc}")
    st.stop()

st.success(f"Loaded {len(tickets):,} tickets with {len(tickets.columns)} columns.")
with st.expander("Preview uploaded tickets", expanded=False):
    st.dataframe(tickets.head(20), use_container_width=True)

with st.sidebar:
    st.header("2. Analysis settings")
    likely_text = [column for column in tickets.columns if any(word in column.lower() for word in ["description", "summary", "detail", "title"])]
    text_columns = st.multiselect("Text columns to categorise", tickets.columns, default=likely_text or list(tickets.columns[:1]))
    assignment_default = find_best_column(tickets.columns, ["Assignment Group", "Assigned To Group", "Support Group"])
    assignment_column = st.selectbox("Assignment group column", ["(None)"] + list(tickets.columns),
                                     index=(list(tickets.columns).index(assignment_default) + 1) if assignment_default else 0)
    date_default = find_best_column(tickets.columns, ["Created Date", "Opened At", "Created", "Open Date"])
    date_column = st.selectbox("Created-date column (optional)", ["(None)"] + list(tickets.columns),
                               index=(list(tickets.columns).index(date_default) + 1) if date_default else 0)
    matching_mode = st.radio("Matching mode", ["Contains keyword", "Exact phrase"], horizontal=True)

assignment_column = None if assignment_column == "(None)" else assignment_column
date_column = None if date_column == "(None)" else date_column
result = categorise_tickets(tickets, rules, text_columns, matching_mode)
volume = volume_by_category(result)
assignment = category_assignment_pivot(result, assignment_column)
automation = automation_pivot(result)
opportunities = automation_opportunities(result)
trend = trend_by_month(result, date_column)

total = len(result)
categorised = int((result["Suggested Category"] != "Uncategorised").sum())
high_auto = int((result["Automation Potential"] == "High").sum())
a, b, c = st.columns(3)
a.metric("Total tickets", f"{total:,}")
b.metric("Categorised", f"{categorised:,}", f"{categorised / total:.0%}" if total else "0%")
c.metric("High automation potential", f"{high_auto:,}")

tab1, tab2, tab3, tab4 = st.tabs(["Dashboard", "Pivots", "Categorised Tickets", "Rules & Export"])
with tab1:
    left, right = st.columns(2)
    left.plotly_chart(category_bar(volume), use_container_width=True)
    right.plotly_chart(category_donut(volume), use_container_width=True)
    if not trend.empty:
        st.plotly_chart(monthly_trend(trend), use_container_width=True)
    st.subheader("Automation Opportunities")
    st.dataframe(opportunities, use_container_width=True, hide_index=True)
with tab2:
    st.subheader("Category vs Assignment Group")
    st.dataframe(assignment if not assignment.empty else pd.DataFrame({"Note": ["Select an assignment group column in the sidebar."]}), use_container_width=True, hide_index=True)
    st.subheader("Category vs Automation Potential")
    st.dataframe(automation, use_container_width=True, hide_index=True)
with tab3:
    st.dataframe(result, use_container_width=True, hide_index=True)
with tab4:
    st.subheader("Active rules")
    st.dataframe(rules, use_container_width=True, hide_index=True)
    report = build_report(result, volume, assignment, automation, opportunities)
    st.download_button("Download Excel report", data=report, file_name="ticket_analysis_report.xlsx",
                       mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
