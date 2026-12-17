"""Build the answer key (WBS 2.4) and the account data (WBS 2.3) for the fictional contract set.

Outputs
  data/answer-key/answer-key.xlsx   Key terms, scoring sheet, expected renewal register, risk flags
  data/answer-key/answer-key.json   Same expected values, machine-readable, for automated scoring
  data/account-data/account-data.xlsx   Accounts, monthly usage, support tickets
  data/account-data/*.csv           Usage and tickets as CSV (for the app)

All values must match the contracts made by scripts/generate_contracts.py.
Run:  python3 scripts/build_sample_workbooks.py
"""

import csv
import json
from datetime import date, timedelta
from pathlib import Path

from openpyxl import Workbook
from openpyxl.comments import Comment
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = Path(__file__).resolve().parent.parent
AK_DIR = ROOT / "data" / "answer-key"
AD_DIR = ROOT / "data" / "account-data"
REFERENCE_DATE = date(2026, 12, 16)

FONT = "Arial"
F_BODY = Font(name=FONT, size=10)
F_INPUT = Font(name=FONT, size=10, color="0000FF")
F_LINK = Font(name=FONT, size=10, color="008000")
F_HEAD = Font(name=FONT, size=10, bold=True, color="FFFFFF")
F_TITLE = Font(name=FONT, size=14, bold=True)
F_BOLD = Font(name=FONT, size=10, bold=True)
F_NOTE = Font(name=FONT, size=9, italic=True, color="555555")
FILL_HEAD = PatternFill("solid", fgColor="2E6F8E")
FILL_KEY = PatternFill("solid", fgColor="FFFF00")
FILL_ALT = PatternFill("solid", fgColor="EEF3F6")
THIN = Side(style="thin", color="BBBBBB")
BOX = Border(top=THIN, bottom=THIN, left=THIN, right=THIN)
WRAP = Alignment(wrap_text=True, vertical="top")
DATE_FMT = "dd mmm yyyy"

# ---------------------------------------------------------------------------
# Expected key terms. Order of ACCOUNTS = order of columns on the Key terms sheet.
# A value of None means "n/a" (does not apply to this contract).
# ---------------------------------------------------------------------------
ACCOUNTS = [
    {
        "id": "NHL", "name": "Nordhafen Logistik GmbH",
        "docs": "MSA-2024-NHL; Order Form OF-2024-031; Standard SLA",
        "owner": "Lena Fischer (CSM)",
        "currency": "EUR", "annual_fees": 84000, "users": 120,
        "start": date(2024, 4, 1), "end": date(2027, 3, 31),
        "auto_renewal": "Yes", "renewal_months": 12, "notice_days": 90,
        "price_rule": "Fixed 4% increase at each renewal; no notice needed",
        "price_notice_days": None,
        "sla": 0.995, "payment_days": 30, "law": "Germany",
    },
    {
        "id": "BHP", "name": "Brightwater Health Partners Ltd",
        "docs": "MSA-2025-BHP; Order Form OF-2025-044; Premium SLA",
        "owner": "Tom Whitaker (AM)",
        "currency": "GBP", "annual_fees": 56400, "users": 80,
        "start": date(2025, 6, 1), "end": date(2027, 5, 31),
        "auto_renewal": "Yes", "renewal_months": 12, "notice_days": 60,
        "price_rule": "UK CPI + 2%, capped at 7%; Lumora confirms in writing 60 days before renewal",
        "price_notice_days": 60,
        "sla": 0.999, "payment_days": 30, "law": "England and Wales",
    },
    {
        "id": "CRG", "name": "Calloway Retail Group, Inc.",
        "docs": "MSA-2024-CRG; Order Form OF-2024-008 as amended by Amendment No. 1 (AMD-2025-CRG-01); Premium SLA",
        "owner": "Daniel Brooks (AE)",
        "currency": "USD", "annual_fees": 137891.25, "users": 250,
        "start": date(2024, 2, 15), "end": date(2027, 8, 14),
        "auto_renewal": "Yes", "renewal_months": 12, "notice_days": 90,
        "price_rule": "5% increase at each renewal (Amendment No. 1, s.4); no notice needed",
        "price_notice_days": None,
        "sla": 0.999, "payment_days": 45, "law": "Illinois, USA",
    },
    {
        "id": "VEN", "name": "Vesterlund Energi AS",
        "docs": "MSA-2025-VEN; Order Form OF-2025-052; Premium SLA",
        "owner": "Lena Fischer (CSM)",
        "currency": "EUR", "annual_fees": 101000, "users": 150,
        "start": date(2025, 7, 1), "end": date(2027, 6, 30),
        "auto_renewal": "No", "renewal_months": None, "notice_days": None,
        "price_rule": "Fixed for the term; renewal fees capped at +6% over the final year (max EUR 107,060)",
        "price_notice_days": None,
        "sla": 0.999, "payment_days": 30, "law": "Norway",
    },
    {
        "id": "KLB", "name": "Kestrel Learning B.V.",
        "docs": "MSA-2026-KLB; Order Form OF-2026-012; Standard SLA",
        "owner": "Tom Whitaker (AM)",
        "currency": "EUR", "annual_fees": 19200, "users": 40,
        "start": date(2026, 3, 1), "end": date(2027, 2, 28),
        "auto_renewal": "Yes", "renewal_months": 12, "notice_days": 30,
        "price_rule": "Up to 3% increase, only if Lumora gives notice 45 days before renewal; otherwise same fees",
        "price_notice_days": 45,
        "sla": 0.995, "payment_days": 30, "law": "Netherlands",
    },
]

# Where each term is found, per account (document and clause).
SOURCES = {
    "NHL": {
        "currency": "Order Form, header", "annual_fees": "Order Form s.1", "users": "Order Form s.1",
        "start": "Order Form, header", "end": "Order Form, header (36 months, ending 31 Mar 2027)",
        "auto_renewal": "Order Form s.2", "renewal_months": "Order Form s.2",
        "notice_days": "Order Form s.2 (overrides MSA s.4.2: 60 days)",
        "notice_deadline": "Calculated: term end minus 90 days",
        "price_rule": "Order Form s.3 (overrides MSA s.6.1: up to 5%)", "price_notice_deadline": "Order Form s.3: no notice needed",
        "sla": "Standard SLA s.1.1", "payment_days": "Order Form header; MSA s.5.2", "law": "MSA s.12.4",
    },
    "BHP": {
        "currency": "Order Form, header", "annual_fees": "Order Form s.1", "users": "Order Form s.1",
        "start": "Order Form, header", "end": "Calculated: 24 months from 1 Jun 2025 (Order Form header)",
        "auto_renewal": "MSA s.4.2 (Order Form s.2 refers to it)", "renewal_months": "MSA s.4.2",
        "notice_days": "MSA s.4.2 (Order Form is silent)",
        "notice_deadline": "Calculated: term end minus 60 days",
        "price_rule": "MSA s.6.1 (Order Form s.3 refers to it)",
        "price_notice_deadline": "Calculated: renewal start (1 Jun 2027) minus 60 days",
        "sla": "Premium SLA s.1.1", "payment_days": "Order Form header; MSA s.5.2", "law": "MSA s.12.4",
    },
    "CRG": {
        "currency": "Order Form, header", "annual_fees": "Amendment No. 1 s.4.2 (fees from 15 Feb 2026)",
        "users": "Amendment No. 1 s.1.1 (200 + 50)",
        "start": "Order Form, header", "end": "Amendment No. 1 s.2.1 (was 14 Feb 2027 in the Order Form)",
        "auto_renewal": "Order Form s.2", "renewal_months": "Order Form s.2",
        "notice_days": "Amendment No. 1 s.3.1 (was 60 days in the Order Form)",
        "notice_deadline": "Calculated: amended term end minus 90 days",
        "price_rule": "Amendment No. 1 s.4.1 (was 3% in the Order Form)", "price_notice_deadline": "Amendment No. 1 s.4.1: no notice needed",
        "sla": "Premium SLA s.1.1", "payment_days": "Order Form header; MSA s.5.2 (the PO's net 60 does not apply: MSA s.5.3)",
        "law": "MSA s.12.4",
    },
    "VEN": {
        "currency": "Order Form, header", "annual_fees": "Order Form s.1", "users": "Order Form s.1",
        "start": "Order Form, header", "end": "Order Form, header",
        "auto_renewal": "Order Form s.2 (switches off MSA s.4.2)", "renewal_months": "Order Form s.2: no automatic renewal",
        "notice_days": "Order Form s.2: no notice period (contract simply ends)",
        "notice_deadline": "n/a. Key date instead: Lumora's renewal proposal due 1 Apr 2027 (90 days before end)",
        "price_rule": "Order Form s.3", "price_notice_deadline": "Order Form s.3: no notice mechanism",
        "sla": "Premium SLA s.1.1", "payment_days": "Order Form header; MSA s.5.2", "law": "MSA s.12.4",
    },
    "KLB": {
        "currency": "Order Form, header", "annual_fees": "Order Form s.1", "users": "Order Form s.1",
        "start": "Order Form, header", "end": "Calculated: 12 months from 1 Mar 2026",
        "auto_renewal": "MSA s.4.2 (Order Form s.2 refers to it)", "renewal_months": "MSA s.4.2",
        "notice_days": "MSA s.4.2: 30 days (Order Form is silent)",
        "notice_deadline": "Calculated: term end minus 30 days",
        "price_rule": "MSA s.6.1 (Order Form s.3 refers to it)",
        "price_notice_deadline": "Calculated: renewal start (1 Mar 2027) minus 45 days",
        "sla": "Standard SLA s.1.1", "payment_days": "Order Form header; MSA s.5.2", "law": "MSA s.12.4",
    },
}

# Rows of the Key terms sheet: (key, label, kind, scoring)
# kind: text | money | int | date | pct | yesno | calc-date
# scoring: auto (exact match) or manual (reviewer judges the wording)
FIELDS = [
    ("currency", "Currency", "text", "auto"),
    ("annual_fees", "Current annual fees", "money", "auto"),
    ("users", "Licensed users (seats)", "int", "auto"),
    ("start", "Subscription start date", "date", "auto"),
    ("end", "Current term end date", "date", "auto"),
    ("auto_renewal", "Auto-renewal", "yesno", "auto"),
    ("renewal_months", "Renewal term (months)", "int", "auto"),
    ("notice_days", "Notice period for non-renewal (days)", "int", "auto"),
    ("notice_deadline", "Last day to give notice of non-renewal", "calc-date", "auto"),
    ("price_rule", "Price increase at renewal", "text", "manual"),
    ("price_notice_deadline", "Last day for Lumora's price-increase notice", "calc-date", "auto"),
    ("sla", "Availability commitment (SLA)", "pct", "auto"),
    ("payment_days", "Payment terms (days)", "int", "auto"),
    ("law", "Governing law", "text", "manual"),
]

# Risk flags the renewal brief should raise (4.1/4.3). Not part of the 90% extraction score.
RISKS = [
    ("NHL", "High", "Notice deadline is 31 Dec 2026: only days away. Decide on the renewal approach now.", "Order Form s.2"),
    ("NHL", "Low", "Renewal fees rise automatically by 4% to EUR 87,360 from 1 Apr 2027.", "Order Form s.3"),
    ("BHP", "Medium", "Price increase depends on UK CPI; Lumora must confirm the new fees in writing by 2 Apr 2027 (60 days before renewal).", "MSA s.6.1"),
    ("BHP", "Low", "Usage close to the 80-seat limit: expansion opportunity.", "Account data: usage"),
    ("CRG", "High", "The amendment changed the term end (14 Feb 2027 -> 14 Aug 2027), notice period (60 -> 90 days) and price increase (3% -> 5%). Using the original Order Form gives wrong dates.", "Amendment No. 1"),
    ("CRG", "High", "PO CRG-PO-77412 is USD 6,566.25 below the invoiced annual fees (USD 131,325.00 vs 137,891.25): it leaves out the 5% increase.", "PO vs Amendment No. 1 s.4.2"),
    ("CRG", "Medium", "PO is issued by Calloway Retail Holdings LLC, not the contracting party Calloway Retail Group, Inc.", "PO vs Order Form"),
    ("CRG", "Medium", "PO references only Order Form OF-2024-008 (not the amendment), is valid only until 14 Feb 2027 (old end date) and states net 60 (contract: net 45).", "PO vs Amendment No. 1; MSA s.5.2-5.3"),
    ("CRG", "Medium", "A revised PO is needed before the Extension Period invoice (USD 72,392.91) on 15 Feb 2027.", "Amendment No. 1 s.2.2 and s.5.1"),
    ("VEN", "High", "Chronic availability failure: Sep 2026 (99.41%) and Oct 2026 (99.47%) both below 99.5%. Customer may terminate on 30 days' notice until 30 Dec 2026, with a refund of prepaid fees.", "Premium SLA s.6; service report"),
    ("VEN", "High", "No automatic renewal: the contract ends on 30 Jun 2027 unless a new Order Form is signed. Lumora's renewal proposal is due by 1 Apr 2027.", "Order Form s.2"),
    ("VEN", "Medium", "Service credits: Sep EUR 841.67 approved but not applied; Oct EUR 841.67 under review; Nov EUR 420.83 due if claimed by 30 Dec 2026.", "Premium SLA s.3-4; service report"),
    ("VEN", "Medium", "Customer letter of 20 Nov 2026 reserves its rights and says reliability will weigh in its 2027 platform review: churn risk.", "Customer letter"),
    ("KLB", "Medium", "First-year discount (EUR 480 vs list EUR 540 per user): the contract does not say whether it continues on renewal.", "Order Form s.5"),
    ("KLB", "Medium", "Any price increase (max 3%) needs written notice by 15 Jan 2027; otherwise the renewal is at current fees.", "MSA s.6.1"),
    ("KLB", "Medium", "Low adoption (about half of the 40 seats in use): risk of non-renewal or downsizing.", "Account data: usage"),
]


def style_header(ws, row, cols):
    for c in range(1, cols + 1):
        cell = ws.cell(row=row, column=c)
        cell.font, cell.fill, cell.alignment, cell.border = F_HEAD, FILL_HEAD, WRAP, BOX


def widths(ws, ws_widths):
    for i, w in enumerate(ws_widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w


def fmt_for(kind, currency=None):
    return {
        "money": '#,##0.00', "int": "0", "date": DATE_FMT, "calc-date": DATE_FMT, "pct": "0.0%",
    }.get(kind, "@")


# ---------------------------------------------------------------------------
# Answer key workbook
# ---------------------------------------------------------------------------
def build_answer_key():
    wb = Workbook()

    # README -----------------------------------------------------------------
    rd = wb.active
    rd.title = "README"
    rd["A1"] = "Answer key: Renewal Assistant sample contracts (WBS 2.4)"
    rd["A1"].font = F_TITLE
    rd["A3"], rd["B3"] = "Reference date (\"today\" for tests)", REFERENCE_DATE
    rd["A3"].font = F_BOLD
    rd["B3"].font, rd["B3"].fill, rd["B3"].number_format = F_INPUT, FILL_KEY, DATE_FMT
    rd["B3"].comment = Comment("Fixed so test results are repeatable. Replace with =TODAY() to see live alerts.", "Answer key")
    lines = [
        "",
        "Sheets",
        "Key terms: the correct value of 14 key terms for each of the 5 accounts (70 data points). Blue = typed in from the contracts, black = calculated.",
        "Scoring: paste the tool's answers into the yellow column. Dates, numbers and yes/no are checked automatically; for the 2 text terms, enter 1 (correct) or 0 in the override column. The summary shows the accuracy against the 90% target.",
        "Expected register: the renewal register the tool should produce (Milestone M3), with 120/90/60-day alerts.",
        "Risk flags: what each renewal brief should point out (used for 4.1 and 4.3, not part of the 90% score).",
        "",
        "Conventions",
        "Term end date = last day of the term (inclusive). The renewal term starts the next day.",
        "Last day to give notice = term end date minus the notice period in days (\"at least N days before the end of the term\").",
        "Last day for a price-increase notice = renewal start date minus the required days (\"at least N days before the Renewal Term starts\").",
        "Alerts at 120, 90 and 60 days are counted back from the term end date. The notice deadline is shown separately because it can fall before or after an alert.",
        "n/a = the term does not apply to that contract. The tool should also say n/a (or equivalent) to score.",
        "Amounts exclude VAT and are in the contract currency.",
        "",
        "All companies, people and figures are fictional.",
    ]
    for i, t in enumerate(lines, start=4):
        rd.cell(row=i, column=1, value=t).font = F_BOLD if t in ("Sheets", "Conventions") else F_BODY
    widths(rd, [120, 16])
    REF = "README!$B$3"

    # Key terms ----------------------------------------------------------------
    kt = wb.create_sheet("Key terms")
    kt["A1"] = "Key terms per account (expected values)"
    kt["A1"].font = F_TITLE
    hdr = ["Key term", "Scoring"] + [a["name"] for a in ACCOUNTS]
    for c, h in enumerate(hdr, start=1):
        kt.cell(row=3, column=c, value=h)
    style_header(kt, 3, len(hdr))
    kt.cell(row=4, column=1, value="Governing documents").font = F_BOLD
    for j, a in enumerate(ACCOUNTS):
        c = kt.cell(row=4, column=3 + j, value=a["docs"])
        c.font, c.alignment = F_INPUT, WRAP

    cell_of = {}  # (account id, field key) -> "C7"
    for i, (key, label, kind, scoring) in enumerate(FIELDS):
        r = 5 + i
        kt.cell(row=r, column=1, value=label).font = F_BOLD
        kt.cell(row=r, column=2, value=scoring).font = F_BODY
        for j, a in enumerate(ACCOUNTS):
            col = 3 + j
            L = get_column_letter(col)
            cell = kt.cell(row=r, column=col)
            cell_of[(a["id"], key)] = f"{L}{r}"
            if key == "notice_deadline":
                end, nd = cell_of[(a["id"], "end")], cell_of[(a["id"], "notice_days")]
                cell.value = f'=IF(ISNUMBER({nd}),{end}-{nd},"n/a")'
                cell.font = F_BODY
            elif key == "price_notice_deadline":
                end = cell_of[(a["id"], "end")]
                days = a["price_notice_days"]
                if days is None:
                    cell.value, cell.font = "n/a", F_INPUT
                else:
                    cell.value = f"={end}+1-{days}"
                    cell.font = F_BODY
                    cell.comment = Comment(f"Renewal start (term end + 1 day) minus {days} days.", "Answer key")
            else:
                v = a[key]
                cell.value = "n/a" if v is None else v
                cell.font = F_INPUT
            cell.number_format = fmt_for(kind)
            cell.alignment = WRAP
            cell.border = BOX
            src = SOURCES[a["id"]].get(key)
            if src and not cell.comment:
                cell.comment = Comment("Source: " + src, "Answer key")
        for c in (1, 2):
            kt.cell(row=r, column=c).border = BOX
    last_kt = 4 + len(FIELDS)
    kt.cell(row=last_kt + 2, column=1, value="Hover over a value to see where it comes from in the contracts (cell comment).").font = F_NOTE
    widths(kt, [38, 9] + [30] * len(ACCOUNTS))
    kt.freeze_panes = "C5"

    # Scoring --------------------------------------------------------------------
    sc = wb.create_sheet("Scoring")
    sc["A1"] = "Scoring: tool answers vs answer key"
    sc["A1"].font = F_TITLE
    sc["A2"] = "Paste the tool's answer in column F (yellow). Use the same format: dates as dates, numbers as numbers, n/a where a term does not apply. For 'manual' rows, enter 1 or 0 in column G."
    sc["A2"].font = F_NOTE
    head = ["Account", "Key term", "Scoring", "Expected value", "Source in contracts",
            "Tool's answer", "Reviewer override (1/0)", "Correct (1/0)"]
    HR = 4
    for c, h in enumerate(head, start=1):
        sc.cell(row=HR, column=c, value=h)
    style_header(sc, HR, len(head))
    r = HR + 1
    dv = DataValidation(type="list", formula1='"0,1"', allow_blank=True)
    sc.add_data_validation(dv)
    for a in ACCOUNTS:
        for key, label, kind, scoring in FIELDS:
            sc.cell(row=r, column=1, value=a["name"]).font = F_BODY
            sc.cell(row=r, column=2, value=label).font = F_BODY
            sc.cell(row=r, column=3, value=scoring).font = F_BODY
            e = sc.cell(row=r, column=4, value=f"='Key terms'!{cell_of[(a['id'], key)]}")
            e.font, e.number_format = F_LINK, fmt_for(kind)
            sc.cell(row=r, column=5, value=SOURCES[a["id"]].get(key, "")).font = F_BODY
            t = sc.cell(row=r, column=6)
            t.fill, t.font, t.number_format = FILL_KEY, F_INPUT, fmt_for(kind)
            o = sc.cell(row=r, column=7)
            o.font = F_INPUT
            dv.add(o)
            # Auto: numbers within 0.005 (rounding), text compared case-insensitively.
            sc.cell(row=r, column=8, value=(
                f'=IF(G{r}<>"",G{r},IF(F{r}="","",IF(C{r}="manual","",'
                f'IF(AND(ISNUMBER(D{r}),ISNUMBER(F{r})),IF(ABS(D{r}-F{r})<0.005,1,0),'
                f'IF(LOWER(TRIM(D{r}&""))=LOWER(TRIM(F{r}&"")),1,0)))))'
            )).font = F_BODY
            for c in range(1, 9):
                sc.cell(row=r, column=c).border = BOX
                sc.cell(row=r, column=c).alignment = WRAP
            r += 1
    first, last = HR + 1, r - 1
    s = last + 2
    summary = [
        ("Data points in the answer key", f"=COUNTA(B{first}:B{last})", "0"),
        ("Scored so far", f'=COUNT(H{first}:H{last})', "0"),
        ("Correct", f"=SUM(H{first}:H{last})", "0"),
        ("Accuracy (of scored)", f'=IF(B{s+1}=0,"",B{s+2}/B{s+1})', "0.0%"),
        ("Target", 0.9, "0%"),
        ("Target met?", f'=IF(B{s+1}<B{s},"Not all scored yet",IF(B{s+3}>=B{s+4},"Yes","No"))', "@"),
    ]
    for i, (label, val, nf) in enumerate(summary):
        sc.cell(row=s + i, column=1, value=label).font = F_BOLD
        c = sc.cell(row=s + i, column=2, value=val)
        c.number_format = nf
        c.font = F_INPUT if label == "Target" else F_BOLD
    sc.cell(row=s + 4, column=3, value="From the project charter: at least 90% of key terms correct.").font = F_NOTE
    widths(sc, [30, 36, 9, 26, 46, 22, 12, 10])
    sc.freeze_panes = sc.cell(row=HR + 1, column=3)

    # Expected register --------------------------------------------------------
    rg = wb.create_sheet("Expected register")
    rg["A1"] = "Expected renewal register (Milestone M3)"
    rg["A1"].font = F_TITLE
    rg["A2"] = "Status as of the reference date on the README sheet. Alerts count back from the term end date."
    rg["A2"].font = F_NOTE
    head = ["Account", "Owner", "Annual fees", "Currency", "Auto-renewal", "Term end", "Renewal starts",
            "Notice deadline", "Days to notice deadline", "120-day alert", "90-day alert", "60-day alert",
            "Days to term end", "Alert status", "Other key date"]
    for c, h in enumerate(head, start=1):
        rg.cell(row=4, column=c, value=h)
    style_header(rg, 4, len(head))
    other = {
        "NHL": "", "BHP": "Price-increase notice by 2 Apr 2027",
        "CRG": "Extension Period invoice 15 Feb 2027 (revised PO needed)",
        "VEN": "Renewal proposal due 1 Apr 2027; termination right until 30 Dec 2026",
        "KLB": "Price-increase notice by 15 Jan 2027",
    }
    for i, a in enumerate(ACCOUNTS):
        r = 5 + i
        k = lambda key: f"'Key terms'!{cell_of[(a['id'], key)]}"
        vals = [
            (a["name"], F_BODY, "@"), (a["owner"], F_INPUT, "@"),
            (f"={k('annual_fees')}", F_LINK, "#,##0.00"), (f"={k('currency')}", F_LINK, "@"),
            (f"={k('auto_renewal')}", F_LINK, "@"), (f"={k('end')}", F_LINK, DATE_FMT),
            (f"=F{r}+1", F_BODY, DATE_FMT), (f"={k('notice_deadline')}", F_LINK, DATE_FMT),
            (f'=IF(ISNUMBER(H{r}),H{r}-{REF},"n/a")', F_BODY, "0"),
            (f"=F{r}-120", F_BODY, DATE_FMT), (f"=F{r}-90", F_BODY, DATE_FMT), (f"=F{r}-60", F_BODY, DATE_FMT),
            (f"=F{r}-{REF}", F_BODY, "0"),
            (f'=IF({REF}>F{r},"Term ended",IF({REF}>=L{r},"60-day alert",IF({REF}>=K{r},"90-day alert",'
             f'IF({REF}>=J{r},"120-day alert","No alert yet"))))', F_BOLD, "@"),
            (other[a["id"]], F_INPUT, "@"),
        ]
        for c, (v, f, nf) in enumerate(vals, start=1):
            cell = rg.cell(row=r, column=c, value=v)
            cell.font, cell.number_format, cell.border, cell.alignment = f, nf, BOX, WRAP
    widths(rg, [30, 20, 13, 9, 11, 13, 13, 14, 11, 13, 13, 13, 10, 14, 34])
    rg.freeze_panes = "B5"

    # Risk flags -------------------------------------------------------------------
    rk = wb.create_sheet("Risk flags")
    rk["A1"] = "Risks the renewal brief should flag"
    rk["A1"].font = F_TITLE
    names = {a["id"]: a["name"] for a in ACCOUNTS}
    head = ["Account", "Severity", "What the brief should say", "Source", "Flagged by the tool? (1/0)"]
    for c, h in enumerate(head, start=1):
        rk.cell(row=3, column=c, value=h)
    style_header(rk, 3, len(head))
    for i, (aid, sev, text, src) in enumerate(RISKS):
        r = 4 + i
        for c, v in enumerate([names[aid], sev, text, src, None], start=1):
            cell = rk.cell(row=r, column=c, value=v)
            cell.font, cell.border, cell.alignment = F_INPUT if c < 5 else F_INPUT, BOX, WRAP
        rk.cell(row=r, column=5).fill = FILL_KEY
    rl = 4 + len(RISKS)
    rk.cell(row=rl + 1, column=4, value="Flags found").font = F_BOLD
    rk.cell(row=rl + 1, column=5, value=f'=IF(COUNT(E4:E{rl-1})=0,"",SUM(E4:E{rl-1})&" of "&COUNTA(C4:C{rl-1}))').font = F_BOLD
    widths(rk, [30, 10, 80, 34, 14])
    rk.freeze_panes = "A4"

    for ws in wb.worksheets:
        ws.sheet_view.showGridLines = ws.title != "README"
    AK_DIR.mkdir(parents=True, exist_ok=True)
    wb.save(AK_DIR / "answer-key.xlsx")

    # JSON copy ---------------------------------------------------------------------
    def iso(d):
        return d.isoformat() if isinstance(d, date) else d

    out = {"reference_date": REFERENCE_DATE.isoformat(), "conventions": lines[8:14], "accounts": []}
    for a in ACCOUNTS:
        nd = a["end"] - timedelta(days=a["notice_days"]) if a["notice_days"] else None
        pnd = a["end"] + timedelta(days=1 - a["price_notice_days"]) if a["price_notice_days"] else None
        terms = {}
        for key, label, kind, scoring in FIELDS:
            v = {"notice_deadline": nd, "price_notice_deadline": pnd}.get(key, a.get(key))
            terms[key] = {"label": label, "expected": iso(v), "scoring": scoring, "source": SOURCES[a["id"]].get(key)}
        out["accounts"].append({
            "id": a["id"], "name": a["name"], "documents": a["docs"], "terms": terms,
            "alerts": {d: (a["end"] - timedelta(days=d)).isoformat() for d in (120, 90, 60)},
            "risks": [{"severity": s, "text": t, "source": src} for aid, s, t, src in RISKS if aid == a["id"]],
        })
    (AK_DIR / "answer-key.json").write_text(json.dumps(out, indent=2, ensure_ascii=False))
    return out


# ---------------------------------------------------------------------------
# Account data (2.3)
# ---------------------------------------------------------------------------
MONTHS = [date(2026, m, 1) for m in range(1, 12)]  # Jan-Nov 2026

# Active users per month (Jan..Nov 2026). None = before the subscription started.
ACTIVE = {
    "NHL": [98, 101, 103, 104, 102, 99, 96, 100, 104, 106, 107],                       # steady ~85%
    "BHP": [61, 64, 66, 69, 70, 72, 73, 74, 76, 77, 79],                               # growing toward 80-seat cap
    "CRG": [168, 171, 176, 181, 184, 186, 183, 188, 190, 187, 189],                    # 250 seats, ~75%
    "VEN": [131, 133, 134, 132, 135, 133, 134, 130, 118, 109, 106],                    # drop after Sep/Oct outages
    "KLB": [None, None, 14, 19, 22, 23, 21, 20, 22, 21, 20],                          # weak adoption of 40 seats
}
REPORTS = {
    "NHL": [410, 422, 431, 440, 428, 405, 398, 415, 436, 447, 452],
    "BHP": [180, 192, 205, 214, 221, 230, 236, 244, 251, 259, 268],
    "CRG": [690, 702, 735, 760, 771, 790, 768, 802, 815, 798, 806],
    "VEN": [520, 528, 533, 519, 541, 530, 536, 512, 441, 398, 384],
    "KLB": [None, None, 31, 44, 52, 55, 49, 46, 50, 47, 45],
}
FORECAST = {  # Advanced Forecasting add-on: users who ran a forecast (only BHP and VEN have it)
    "BHP": [22, 24, 26, 27, 29, 31, 33, 34, 36, 37, 39],
    "VEN": [41, 43, 44, 42, 45, 46, 44, 43, 37, 33, 31],
}

TICKETS = [
    # id, account, opened, closed, priority, category, subject, status, CSAT (1-5 or None)
    ("T-1041", "NHL", "2026-02-11", "2026-02-12", "P3", "How-to", "How to schedule a weekly depot report by email", "Closed", 5),
    ("T-1187", "NHL", "2026-05-06", "2026-05-08", "P2", "Integration", "Nightly import from the warehouse system failing", "Closed", 4),
    ("T-1322", "NHL", "2026-09-15", "2026-09-22", "P3", "Feature request", "Request: route-level cost dashboard for the new Bremen site", "Closed", 4),
    ("T-1418", "NHL", "2026-11-24", None, "P3", "Commercial", "Asks whether 20 more users can be added for the Bremen site", "Open", None),
    ("T-1052", "BHP", "2026-02-19", "2026-02-19", "P3", "How-to", "Setting up role-based access for clinic managers", "Closed", 5),
    ("T-1203", "BHP", "2026-05-14", "2026-05-15", "P2", "Data", "Patient-volume forecast shows wrong week numbering", "Closed", 4),
    ("T-1290", "BHP", "2026-08-03", "2026-08-03", "P3", "Training", "Booked the annual on-site training day (October)", "Closed", 5),
    ("T-1377", "BHP", "2026-10-21", "2026-10-22", "P3", "Commercial", "User limit almost reached: asks for a quote for 20 extra users", "Closed", 5),
    ("T-1065", "CRG", "2026-01-27", "2026-01-29", "P3", "Billing", "PO number needed for the February invoice", "Closed", 3),
    ("T-1098", "CRG", "2026-03-09", "2026-03-20", "P2", "Billing", "Invoice INV-2026-0212 on hold: amount exceeds PO CRG-PO-77412", "Closed", 2),
    ("T-1101", "CRG", "2026-03-23", None, "P2", "Billing", "Short payment of USD 6,566.25 on INV-2026-0212; AP asks for PO change order", "Open", None),
    ("T-1256", "CRG", "2026-06-30", "2026-07-02", "P2", "Integration", "E-commerce order feed not loading after the e-commerce platform change", "Closed", 3),
    ("T-1340", "CRG", "2026-09-29", "2026-09-30", "P3", "How-to", "Training request for 40 new e-commerce users", "Closed", 4),
    ("T-1301", "VEN", "2026-09-12", "2026-09-12", "P1", "Outage", "Platform unavailable (INC-26-0912)", "Closed", 1),
    ("T-1310", "VEN", "2026-09-27", "2026-09-27", "P1", "Outage", "Dashboards and API down (INC-26-0927)", "Closed", 2),
    ("T-1312", "VEN", "2026-10-14", "2026-10-15", "P3", "Commercial", "Service credit claim for September 2026", "Closed", 3),
    ("T-1355", "VEN", "2026-10-19", "2026-10-19", "P1", "Outage", "Platform unavailable again (INC-26-1019)", "Closed", 1),
    ("T-1360", "VEN", "2026-10-20", None, "P2", "Escalation", "Executive escalation: root-cause analysis requested by the CDO", "Open", None),
    ("T-1402", "VEN", "2026-11-14", "2026-11-14", "P2", "Outage", "Forecasting and imports unavailable (INC-26-1114)", "Closed", 2),
    ("T-1405", "VEN", "2026-11-20", None, "P3", "Commercial", "Service credit claim for October 2026 (letter of 20.11.2026)", "Open", None),
    ("T-1112", "KLB", "2026-03-04", "2026-03-10", "P2", "Onboarding", "SSO login fails for teachers' accounts", "Closed", 3),
    ("T-1145", "KLB", "2026-04-08", "2026-04-15", "P3", "Onboarding", "Need help building course-completion dashboards", "Closed", 3),
    ("T-1240", "KLB", "2026-06-22", "2026-06-29", "P3", "How-to", "Exports to the learning platform are slow", "Closed", 2),
    ("T-1388", "KLB", "2026-11-02", None, "P3", "Commercial", "Asks what next year's price will be and whether fewer users are possible", "Open", None),
]

ACCOUNT_INFO = {  # segment, industry, account owner, health (Lumora's own rating), notes
    "NHL": ("Mid-market", "Logistics", "Lena Fischer (CSM)", "Green", "Stable, high usage; expanding to a new site."),
    "BHP": ("Mid-market", "Healthcare", "Tom Whitaker (AM)", "Green", "Fast-growing usage; near seat limit."),
    "CRG": ("Enterprise", "Retail", "Daniel Brooks (AE)", "Amber", "Open billing dispute over the PO; e-commerce users still ramping up."),
    "VEN": ("Enterprise", "Energy", "Lena Fischer (CSM)", "Red", "Outages in Sep-Nov 2026; executive escalation; usage falling."),
    "KLB": ("SMB", "Education", "Tom Whitaker (AM)", "Amber", "Low adoption; asking about price and fewer users."),
}


def build_account_data():
    acc = {a["id"]: a for a in ACCOUNTS}
    wb = Workbook()

    ws = wb.active
    ws.title = "Accounts"
    ws["A1"] = "Account overview (as of 16 Dec 2026)"
    ws["A1"].font = F_TITLE
    head = ["ID", "Account", "Segment", "Industry", "Account owner", "Licensed users", "Annual fees", "Currency",
            "Avg active users (Sep-Nov)", "Seat utilisation", "Open tickets", "P1 tickets in 2026",
            "Health (Lumora rating)", "Notes"]
    for c, h in enumerate(head, start=1):
        ws.cell(row=3, column=c, value=h)
    style_header(ws, 3, len(head))
    for i, a in enumerate(ACCOUNTS):
        r = 4 + i
        seg, ind, owner, health, notes = ACCOUNT_INFO[a["id"]]
        vals = [
            (a["id"], F_INPUT, "@"), (a["name"], F_INPUT, "@"), (seg, F_INPUT, "@"), (ind, F_INPUT, "@"),
            (owner, F_INPUT, "@"), (a["users"], F_INPUT, "0"), (a["annual_fees"], F_INPUT, "#,##0.00"),
            (a["currency"], F_INPUT, "@"),
            (f"=AVERAGEIFS(Usage!$D:$D,Usage!$A:$A,A{r},Usage!$C:$C,\">=\"&DATE(2026,9,1))", F_LINK, "0"),
            (f"=I{r}/F{r}", F_BODY, "0%"),
            (f'=COUNTIFS(Tickets!$B:$B,A{r},Tickets!$H:$H,"Open")', F_LINK, "0"),
            (f'=COUNTIFS(Tickets!$B:$B,A{r},Tickets!$E:$E,"P1")', F_LINK, "0"),
            (health, F_INPUT, "@"), (notes, F_INPUT, "@"),
        ]
        for c, (v, f, nf) in enumerate(vals, start=1):
            cell = ws.cell(row=r, column=c, value=v)
            cell.font, cell.number_format, cell.border, cell.alignment = f, nf, BOX, WRAP
    ws.cell(row=10, column=1, value="Fictional data. Blue = typed-in data, black = calculated, green = calculated from another sheet.").font = F_NOTE
    widths(ws, [6, 30, 12, 12, 20, 10, 13, 9, 12, 11, 9, 10, 12, 50])
    ws.freeze_panes = "C4"

    us = wb.create_sheet("Usage")
    head = ["Account ID", "Account", "Month", "Active users", "Licensed users", "Seat utilisation",
            "Reports created", "Forecasting users (add-on)"]
    for c, h in enumerate(head, start=1):
        us.cell(row=1, column=c, value=h)
    style_header(us, 1, len(head))
    usage_rows = []
    r = 2
    for aid in ACTIVE:
        for m, month in enumerate(MONTHS):
            au = ACTIVE[aid][m]
            if au is None:
                continue
            fc = FORECAST.get(aid, [None] * 11)[m]
            row = [aid, acc[aid]["name"], month, au, acc[aid]["users"], f"=D{r}/E{r}", REPORTS[aid][m], fc if fc is not None else "n/a"]
            fmts = ["@", "@", "mmm yyyy", "0", "0", "0%", "0", "0"]
            for c, (v, nf) in enumerate(zip(row, fmts), start=1):
                cell = us.cell(row=r, column=c, value=v)
                cell.font = F_BODY if c == 6 else F_INPUT
                cell.number_format = nf
                cell.border = BOX
            usage_rows.append({"account_id": aid, "month": month.strftime("%Y-%m"), "active_users": au,
                               "licensed_users": acc[aid]["users"], "seat_utilisation": round(au / acc[aid]["users"], 3),
                               "reports_created": REPORTS[aid][m], "forecasting_users": fc})
            r += 1
    widths(us, [10, 30, 11, 12, 13, 13, 13, 14])
    us.freeze_panes = "A2"
    us.auto_filter.ref = f"A1:H{r-1}"

    tk = wb.create_sheet("Tickets")
    head = ["Ticket", "Account ID", "Account", "Opened", "Priority", "Category", "Subject", "Status", "Closed",
            "Days open", "CSAT (1-5)"]
    for c, h in enumerate(head, start=1):
        tk.cell(row=1, column=c, value=h)
    style_header(tk, 1, len(head))
    ticket_rows = []
    for i, (tid, aid, opened, closed, prio, cat, subj, status, csat) in enumerate(TICKETS):
        r = 2 + i
        od = date.fromisoformat(opened)
        cd = date.fromisoformat(closed) if closed else None
        row = [tid, aid, acc[aid]["name"], od, prio, cat, subj, status, cd if cd else "",
               f'=IF(I{r}="",DATE(2026,12,16)-D{r},I{r}-D{r})', csat if csat else ""]
        fmts = ["@", "@", "@", DATE_FMT, "@", "@", "@", "@", DATE_FMT, "0", "0"]
        for c, (v, nf) in enumerate(zip(row, fmts), start=1):
            cell = tk.cell(row=r, column=c, value=v)
            cell.font = F_BODY if c == 10 else F_INPUT
            cell.number_format, cell.border, cell.alignment = nf, BOX, WRAP
        ticket_rows.append({"ticket": tid, "account_id": aid, "opened": opened, "closed": closed, "priority": prio,
                            "category": cat, "subject": subj, "status": status, "csat": csat})
    tk.cell(row=len(TICKETS) + 3, column=1, value="Days open for open tickets counted to 16 Dec 2026.").font = F_NOTE
    widths(tk, [9, 10, 28, 12, 8, 14, 60, 8, 12, 9, 9])
    tk.freeze_panes = "A2"
    tk.auto_filter.ref = f"A1:K{len(TICKETS)+1}"

    AD_DIR.mkdir(parents=True, exist_ok=True)
    wb.save(AD_DIR / "account-data.xlsx")
    for name, rows in (("usage.csv", usage_rows), ("support-tickets.csv", ticket_rows)):
        with open(AD_DIR / name, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)


if __name__ == "__main__":
    build_answer_key()
    build_account_data()
    print("Wrote", AK_DIR, "and", AD_DIR)
