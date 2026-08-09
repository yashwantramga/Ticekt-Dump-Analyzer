# Ticket Categorization & Volume Analyzer

A Python/Streamlit internal tool for categorising ticket dumps with keyword rules, analysing ticket volume, highlighting automation opportunities, and exporting an Excel report. No HTML or CSS is required.

## Open and run in VS Code

1. Open the `Ticket_Categorization_Analyzer` folder in VS Code.
2. Open the integrated terminal in that folder.
3. Create and activate a virtual environment:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

4. Install packages:

   ```powershell
   pip install -r requirements.txt
   ```

5. Start the app:

   ```powershell
   streamlit run app.py
   ```

Streamlit opens the tool in your browser. Use `data/sample_tickets.csv` to test it immediately.

> **Windows path-length note:** If package installation fails because the project path is too long, create the virtual environment in a short path such as `C:\ta_venv`, then use `C:\ta_venv\Scripts\python.exe -m pip install -r requirements.txt` and `C:\ta_venv\Scripts\python.exe -m streamlit run app.py`.

## Project layout

```
Ticket_Categorization_Analyzer/
├── app.py                  # Streamlit interface
├── modules/                # Reusable analysis logic
├── rules/sample_rules.csv  # Default keyword rules
├── data/sample_tickets.csv # Test ticket dump
├── reports/                # Place saved reports here (optional)
└── requirements.txt
```

## Rules format

Supply a CSV or Excel file with these columns:

| category | keywords | automation_potential |
|---|---|---|
| Password Reset | password reset\|forgot password\|unlock account | High |

- Separate alternative keywords with a vertical bar (`|`).
- Rules are evaluated top to bottom; the first matching rule wins.
- `automation_potential` can be `High`, `Medium`, `Low`, or `Review`.

## Supported ticket files

- CSV
- Excel (`.xlsx`), including workbooks with multiple worksheets

After upload, choose the description fields, assignment-group field, and optional created-date field in the sidebar. The app proposes likely columns automatically.

## Exported report

The Excel download contains categorised tickets, volume by category, automation opportunities, automation pivot, and (when selected) category-by-assignment-group pivot.
