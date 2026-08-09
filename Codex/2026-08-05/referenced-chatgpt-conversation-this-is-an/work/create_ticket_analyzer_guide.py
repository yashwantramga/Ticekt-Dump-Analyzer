from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


OUT = Path(r"C:\Users\LENOVO\Documents\Codex\2026-08-05\referenced-chatgpt-conversation-this-is-an\outputs\Ticket_Categorization_Analyzer_Guide.docx")
BLUE = "2E74B5"
DARK_BLUE = "1F4D78"
LIGHT_BLUE = "E8EEF5"
LIGHT_GRAY = "F2F4F7"
INK = RGBColor(30, 40, 50)


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shading = OxmlElement("w:shd")
    shading.set(qn("w:fill"), fill)
    tc_pr.append(shading)


def set_cell_width(cell, dxa):
    tc_pr = cell._tc.get_or_add_tcPr()
    width = tc_pr.find(qn("w:tcW"))
    if width is None:
        width = OxmlElement("w:tcW")
        tc_pr.append(width)
    width.set(qn("w:w"), str(dxa))
    width.set(qn("w:type"), "dxa")


def set_table_geometry(table, widths):
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    table.autofit = False
    tbl_pr = table._tbl.tblPr
    tbl_w = tbl_pr.first_child_found_in("w:tblW")
    tbl_w.set(qn("w:w"), str(sum(widths)))
    tbl_w.set(qn("w:type"), "dxa")
    tbl_ind = OxmlElement("w:tblInd")
    tbl_ind.set(qn("w:w"), "120")
    tbl_ind.set(qn("w:type"), "dxa")
    tbl_pr.append(tbl_ind)
    grid = table._tbl.tblGrid
    for col, width in zip(grid.gridCol_lst, widths):
        col.set(qn("w:w"), str(width))
    for row in table.rows:
        for cell, width in zip(row.cells, widths):
            set_cell_width(cell, width)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            margins = OxmlElement("w:tcMar")
            for side, value in [("top", "80"), ("start", "120"), ("bottom", "80"), ("end", "120")]:
                node = OxmlElement(f"w:{side}")
                node.set(qn("w:w"), value)
                node.set(qn("w:type"), "dxa")
                margins.append(node)
            cell._tc.get_or_add_tcPr().append(margins)


def font(run, size=11, bold=False, color=None):
    run.font.name = "Calibri"
    run._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
    run._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
    run.font.size = Pt(size)
    run.bold = bold
    if color:
        run.font.color.rgb = RGBColor.from_string(color)


def paragraph(doc, text="", style=None, bold_prefix=None):
    p = doc.add_paragraph(style=style)
    if bold_prefix and text.startswith(bold_prefix):
        font(p.add_run(bold_prefix), bold=True)
        font(p.add_run(text[len(bold_prefix):]))
    else:
        font(p.add_run(text))
    return p


def bullet(doc, text):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.25
    font(p.add_run(text))
    return p


def add_heading(doc, text, level=1):
    p = doc.add_paragraph(style=f"Heading {level}")
    run = p.add_run(text)
    font(run, size={1: 16, 2: 13, 3: 12}[level], bold=True, color=BLUE if level < 3 else DARK_BLUE)
    return p


def add_table(doc, headers, rows, widths):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    set_table_geometry(table, widths)
    for cell, header in zip(table.rows[0].cells, headers):
        set_cell_shading(cell, LIGHT_BLUE)
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        font(p.add_run(header), size=10, bold=True, color=DARK_BLUE)
    for row in rows:
        cells = table.add_row().cells
        for cell, value in zip(cells, row):
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            font(p.add_run(value), size=10)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return table


doc = Document()
section = doc.sections[0]
section.top_margin = section.bottom_margin = Inches(1)
section.left_margin = section.right_margin = Inches(1)
section.header_distance = Inches(0.492)
section.footer_distance = Inches(0.492)

styles = doc.styles
normal = styles["Normal"]
normal.font.name = "Calibri"
normal._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
normal.font.size = Pt(11)
normal.paragraph_format.space_after = Pt(6)
normal.paragraph_format.line_spacing = 1.25
for name, size, before, after, color in [("Heading 1", 16, 18, 10, BLUE), ("Heading 2", 13, 14, 7, BLUE), ("Heading 3", 12, 10, 5, DARK_BLUE)]:
    style = styles[name]
    style.font.name = "Calibri"
    style.font.size = Pt(size)
    style.font.color.rgb = RGBColor.from_string(color)
    style.paragraph_format.space_before = Pt(before)
    style.paragraph_format.space_after = Pt(after)

# Header and footer
header = section.header.paragraphs[0]
header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
font(header.add_run("Ticket Categorization & Volume Analyzer | User Guide"), size=9, color="666666")
footer = section.footer.paragraphs[0]
footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
font(footer.add_run("Internal reference guide"), size=9, color="666666")

title = doc.add_paragraph()
title.paragraph_format.space_after = Pt(4)
font(title.add_run("Ticket Categorization & Volume Analyzer"), size=24, bold=True, color=DARK_BLUE)
subtitle = doc.add_paragraph()
subtitle.paragraph_format.space_after = Pt(16)
font(subtitle.add_run("How the Streamlit tool works, how tickets are categorized, and how it differs from the previous HTML tool"), size=12, color="555555")

callout = doc.add_table(rows=1, cols=1)
set_table_geometry(callout, [9360])
set_cell_shading(callout.cell(0, 0), LIGHT_GRAY)
p = callout.cell(0, 0).paragraphs[0]
p.paragraph_format.space_after = Pt(0)
font(p.add_run("In one sentence: "), bold=True, color=DARK_BLUE)
font(p.add_run("the tool reads a CSV or Excel ticket dump, applies your keyword rules in order, shows the resulting volume and automation analysis, and lets you download the results as an Excel report."))

add_heading(doc, "1. What this tool does")
paragraph(doc, "This is a Python-based internal analysis tool built with Streamlit. It is opened in a browser, but it is not an HTML/CSS project that needs manual front-end development. The interface and reports are generated by Python.")
bullet(doc, "Accepts CSV and Excel ticket dumps, including Excel files with more than one worksheet.")
bullet(doc, "Lets the analyst choose the ticket-description fields, assignment-group field, and optional created-date field.")
bullet(doc, "Assigns a Suggested Category, Matched Keyword, and Automation Potential to every ticket.")
bullet(doc, "Shows volume drivers, category distribution, monthly trend (when a date is selected), assignment-group pivot, and automation pivot.")
bullet(doc, "Downloads a multi-sheet Excel report for sharing or further analysis.")

add_heading(doc, "2. End-to-end workflow")
add_table(doc, ["Step", "What the analyst does", "What the tool does"], [
    ("1. Upload", "Uploads a CSV or XLSX ticket export.", "Reads the data and displays its rows and columns."),
    ("2. Select fields", "Chooses the text, assignment group, and created-date columns.", "Uses those choices to search ticket text and create pivots/trends."),
    ("3. Choose rules", "Uploads a rules file or uses the included sample rules.", "Validates that category and keyword fields are present."),
    ("4. Analyze", "Reviews the dashboard and ticket-level results.", "Matches rules, calculates metrics, builds pivots, and highlights automation candidates."),
    ("5. Export", "Downloads the report.", "Creates an Excel workbook with analysis tabs."),
], [1000, 3500, 4860])

add_heading(doc, "3. How categorization works")
paragraph(doc, "The current version uses rule-based keyword categorization. It is transparent and deterministic: the same ticket data and the same rule file will give the same result every time.")
add_heading(doc, "Rule file structure", 2)
paragraph(doc, "Rules are supplied in CSV or Excel format. The included sample file is rules/sample_rules.csv. Each rule has these fields:")
add_table(doc, ["Field", "Meaning", "Example"], [
    ("category", "The business category applied to a matching ticket.", "Password Reset"),
    ("keywords", "One or more alternative terms separated with a vertical bar (|).", "password reset|forgot password|unlock account"),
    ("automation_potential", "Automation suitability shown in the dashboard and report.", "High"),
], [1850, 3650, 3860])
add_heading(doc, "Matching logic", 2)
paragraph(doc, "For every ticket, the tool combines the selected text columns, for example Short Description and Description. It then evaluates rules from top to bottom. Within a rule, it checks each keyword alternative. The first rule that matches is applied; later rules are not considered for that ticket.")
bullet(doc, "Contains keyword: checks keyword boundaries so a term such as VPN does not accidentally match a longer unrelated word.")
bullet(doc, "Exact phrase: searches for the typed phrase exactly as a continuous phrase, without considering case.")
bullet(doc, "No match: the ticket is marked Uncategorised, the matched keyword is blank, and automation potential is set to Review.")

add_heading(doc, "Example: why rule order matters", 2)
add_table(doc, ["Rule order", "Category", "Keywords", "Result for: 'VPN access request'"], [
    ("1", "VPN Access", "vpn|remote access", "VPN Access (first match)"),
    ("2", "Access Request", "access request|permission", "Not evaluated after rule 1 matches"),
], [950, 1950, 2900, 3560])
paragraph(doc, "Place more specific rules above broader rules. For example, put VPN Access above Access Request when you want VPN tickets to form their own category.", bold_prefix="Place more specific rules above broader rules. ")

add_heading(doc, "4. Outputs available in the tool")
add_table(doc, ["Screen or output", "Purpose"], [
    ("Dashboard", "Shows total tickets, categorization coverage, high automation-potential count, top volume drivers, category distribution, and optional monthly trend."),
    ("Pivots", "Shows Category vs Assignment Group and Category vs Automation Potential for operational follow-up."),
    ("Categorised Tickets", "Shows every original ticket row plus Suggested Category, Matched Keyword, and Automation Potential."),
    ("Rules & Export", "Shows the active rules and downloads the Excel workbook."),
    ("Excel report", "Includes Categorised Tickets, Volume by Category, Automation Opportunities, Automation Pivot, and Category by Assignment when selected."),
], [2500, 6860])

add_heading(doc, "5. Comparison with the previously designed HTML tool")
paragraph(doc, "Based on the features described for the earlier offline HTML page, both tools serve the same business purpose: ticket classification and volume analysis. The difference is mainly the implementation and maintainability.")
add_table(doc, ["Area", "Earlier HTML tool", "This Streamlit/Python tool"], [
    ("Technology", "Offline page built with HTML/CSS and browser-side logic.", "Python application with Streamlit; no custom HTML/CSS is required."),
    ("Data processing", "Depends on the logic built into the page.", "Uses reusable Python modules with pandas for file handling and analysis."),
    ("Rules", "Rule editor or linked rules as provided in the earlier design.", "Uses a simple CSV/XLSX rule file that can be versioned, reviewed, and updated without changing code."),
    ("Categorization", "Similar intent: apply rules to tickets.", "First-match keyword rules, visible Matched Keyword, and explicit Uncategorised fallback."),
    ("Analysis", "Top drivers, pivots, automation dashboard, distribution, and export were part of the prior design.", "Implements those same analysis areas as dashboard charts, tables, pivots, and Excel output."),
    ("Maintenance", "Changes may require editing the HTML page or its embedded logic.", "Rules can normally change independently; code is split into modules for upload, categorization, pivots, charts, automation, export, and utilities."),
    ("Deployment", "A static file can be opened locally.", "Runs locally with Python or can later be hosted internally as a controlled web application."),
], [1850, 3755, 3755])

add_heading(doc, "6. Important practical points")
bullet(doc, "This is not AI/LLM categorization. It is a keyword-rule engine, which makes it easier to audit and explain to service-management teams.")
bullet(doc, "Good categories depend on good rules. Review Uncategorised tickets and high-volume categories regularly, then add or refine keywords.")
bullet(doc, "A ticket can receive only one Suggested Category in the current version because the first matching rule wins.")
bullet(doc, "The Automation Potential value comes from the matching rule; it is a prioritization label, not a guarantee that automation is feasible.")

add_heading(doc, "7. Suggested operating process")
paragraph(doc, "Use a monthly or quarterly review cycle:")
for text in [
    "Export the latest ticket data from the service-management system.",
    "Run the tool with the current approved rules file.",
    "Review Uncategorised tickets and the highest-volume categories.",
    "Update the rules file with approved new keywords or refined categories.",
    "Use the automation opportunities output to choose candidates for self-service, scripts, knowledge articles, or workflow automation.",
]:
    p = doc.add_paragraph(style="List Number")
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.25
    font(p.add_run(text))

add_heading(doc, "8. Where to edit the tool")
add_table(doc, ["Need", "Where to change it"], [
    ("Add or change categories/keywords", "rules/sample_rules.csv or an uploaded rules file"),
    ("Change dashboard behaviour", "app.py and modules/charts.py"),
    ("Change matching logic", "modules/categorizer.py"),
    ("Change report tabs", "modules/export.py"),
    ("Change pivots or volume summaries", "modules/pivots.py and modules/automation.py"),
], [3400, 5960])

doc.save(OUT)
print(OUT)
