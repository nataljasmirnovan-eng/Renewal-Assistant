"""Generate the fictional contract set for the Renewal Assistant (WBS 2.1 and 2.2).

Every company, person, address and figure here is invented. The vendor is
"Lumora Analytics GmbH", a fictional SaaS company. Each customer account gets
an MSA, an order form and an SLA; two accounts get extra documents with
complications (an amendment and a PO mismatch, and an SLA breach).

Run:  python3 scripts/generate_contracts.py
Output: data/contracts/<account>/*.md
"""

import re
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "data" / "contracts"

DISCLAIMER = (
    "> **Fictional sample document** created for the Renewal Assistant capstone "
    "project. It is not a real contract. All companies, people, addresses and "
    "figures are invented."
)

VENDOR = {
    "name": "Lumora Analytics GmbH",
    "address": "Beispielstraße 12, 10115 Berlin, Germany",
    "reg": "Commercial register: Amtsgericht Berlin-Charlottenburg, HRB 000000 (fictional)",
    "signatory": "Jonas Albrecht",
    "title": "Chief Revenue Officer",
    "notice_email": "legal@lumora-analytics.example",
    "product": "Lumora Insight Cloud",
}

# ---------------------------------------------------------------------------
# Account parameters. The values here are the "truth" the answer key (2.4)
# will be built from.
# ---------------------------------------------------------------------------
ACCOUNTS = [
    {
        "slug": "01-nordhafen-logistik",
        "name": "Nordhafen Logistik GmbH",
        "short": "Nordhafen",
        "address": "Kaistraße 40, 20457 Hamburg, Germany",
        "reg": "Commercial register: Amtsgericht Hamburg, HRB 000001 (fictional)",
        "signatory": "Dr. Katrin Ehlers",
        "title": "Managing Director",
        "notice_email": "vertrag@nordhafen-logistik.example",
        "msa_no": "MSA-2024-NHL",
        "msa_date": "15 March 2024",
        "law": "the laws of the Federal Republic of Germany, excluding the UN Convention on Contracts for the International Sale of Goods",
        "venue": "the courts of Berlin, Germany",
        "default_notice_days": 60,
        "price_clause": "Lumora may increase the Fees for any Renewal Term by up to five percent (5%) over the Fees for the immediately preceding twelve (12) months by giving Customer written notice at least sixty (60) days before the Renewal Term starts, unless an Order Form states otherwise.",
        "payment_days": 30,
        "currency": "EUR",
        "sla_tier": "Standard",
    },
    {
        "slug": "02-brightwater-health",
        "name": "Brightwater Health Partners Ltd",
        "short": "Brightwater",
        "address": "18 Canal Wharf, Manchester M1 0AA, United Kingdom",
        "reg": "Registered in England and Wales, company no. 00000002 (fictional)",
        "signatory": "Priya Raman",
        "title": "Chief Operating Officer",
        "notice_email": "contracts@brightwater-health.example",
        "msa_no": "MSA-2025-BHP",
        "msa_date": "10 May 2025",
        "law": "the laws of England and Wales",
        "venue": "the courts of England and Wales",
        "default_notice_days": 60,
        "price_clause": "The Fees for each Renewal Term will increase by the annual percentage change in the UK Consumer Prices Index (CPI) published by the Office for National Statistics for the month that falls three (3) months before the Renewal Term starts, plus two percent (2%). The total increase for any Renewal Term will not exceed seven percent (7%). Lumora will confirm the adjusted Fees in writing at least sixty (60) days before the Renewal Term starts.",
        "payment_days": 30,
        "currency": "GBP",
        "sla_tier": "Premium",
    },
    {
        "slug": "03-calloway-retail",
        "name": "Calloway Retail Group, Inc.",
        "short": "Calloway",
        "address": "500 West Example Avenue, Suite 1200, Chicago, IL 60600, USA",
        "reg": "A Delaware corporation (fictional)",
        "signatory": "Marcus Hale",
        "title": "VP, Procurement",
        "notice_email": "legal-notices@calloway-retail.example",
        "msa_no": "MSA-2024-CRG",
        "msa_date": "January 22, 2024",
        "law": "the laws of the State of Illinois, USA, without regard to its conflict-of-laws rules",
        "venue": "the state and federal courts located in Cook County, Illinois",
        "default_notice_days": 60,
        "price_clause": "Lumora may increase the Fees for any Renewal Term by up to seven percent (7%) over the Fees for the immediately preceding twelve (12) months by giving Customer written notice at least forty-five (45) days before the Renewal Term starts, unless an Order Form states otherwise.",
        "payment_days": 45,
        "currency": "USD",
        "sla_tier": "Premium",
    },
    {
        "slug": "04-vesterlund-energi",
        "name": "Vesterlund Energi AS",
        "short": "Vesterlund",
        "address": "Eksempelgata 7, 0150 Oslo, Norway",
        "reg": "Organisation no. 000 000 004 (fictional)",
        "signatory": "Ingrid Solberg",
        "title": "Chief Digital Officer",
        "notice_email": "kontrakter@vesterlund-energi.example",
        "msa_no": "MSA-2025-VEN",
        "msa_date": "02.06.2025",
        "law": "the laws of Norway",
        "venue": "Oslo District Court (Oslo tingrett)",
        "default_notice_days": 60,
        "price_clause": "Lumora may increase the Fees for any Renewal Term by up to six percent (6%) over the Fees for the immediately preceding twelve (12) months by giving Customer written notice at least sixty (60) days before the Renewal Term starts, unless an Order Form states otherwise.",
        "payment_days": 30,
        "currency": "EUR",
        "sla_tier": "Premium",
    },
    {
        "slug": "05-kestrel-learning",
        "name": "Kestrel Learning B.V.",
        "short": "Kestrel",
        "address": "Voorbeeldlaan 21, 3500 AA Utrecht, the Netherlands",
        "reg": "Chamber of Commerce (KvK) no. 00000005 (fictional)",
        "signatory": "Sanne de Vries",
        "title": "Head of Operations",
        "notice_email": "legal@kestrel-learning.example",
        "msa_no": "MSA-2026-KLB",
        "msa_date": "10 February 2026",
        "law": "the laws of the Netherlands",
        "venue": "the District Court of Midden-Nederland (Utrecht)",
        "default_notice_days": 30,
        "price_clause": "Lumora may increase the Fees for any Renewal Term by up to three percent (3%) over the Fees for the immediately preceding twelve (12) months. Any increase is valid only if Lumora gives Customer written notice of it at least forty-five (45) days before the Renewal Term starts. If Lumora does not give notice in time, the Renewal Term renews at the Fees then in effect.",
        "payment_days": 30,
        "currency": "EUR",
        "sla_tier": "Standard",
    },
]

NUM_WORDS = {30: "thirty", 45: "forty-five", 60: "sixty", 90: "ninety"}


def signature_block(a, date_text):
    return f"""## Signatures

| For {VENDOR['name']} | For {a['name']} |
|---|---|
| Name: {VENDOR['signatory']} | Name: {a['signatory']} |
| Title: {VENDOR['title']} | Title: {a['title']} |
| Date: {date_text} | Date: {date_text} |
| Signature: *signed electronically* | Signature: *signed electronically* |
"""


def msa(a):
    n = a["default_notice_days"]
    return f"""{DISCLAIMER}

# Master Subscription Agreement

**Agreement no.:** {a['msa_no']}
**Effective Date:** {a['msa_date']}

This Master Subscription Agreement (the "**Agreement**") is entered into between:

1. **{VENDOR['name']}**, {VENDOR['address']}, {VENDOR['reg']} ("**Lumora**"); and
2. **{a['name']}**, {a['address']}, {a['reg']} ("**Customer**").

## 1. Definitions

1.1 "**Order Form**" means an ordering document signed by both parties that references this Agreement and lists the Services, quantities, Fees and Subscription Term.

1.2 "**Services**" means the {VENDOR['product']} software-as-a-service platform and related support services described in an Order Form.

1.3 "**Subscription Term**" means the period stated in an Order Form during which Customer may use the Services, including any Renewal Term.

1.4 "**Renewal Term**" has the meaning given in Section 4.2.

1.5 "**SLA**" means the Service Level Agreement attached to or referenced in the Order Form.

1.6 "**Fees**" means the amounts payable for the Services as stated in an Order Form.

## 2. Services

2.1 Lumora will make the Services available to Customer during each Subscription Term in accordance with this Agreement, the applicable Order Form and the SLA.

2.2 Customer may permit its employees and contractors ("**Users**") to use the Services up to the number of subscriptions purchased. User subscriptions may not be shared.

2.3 Customer may add subscriptions during a Subscription Term. Added subscriptions are co-terminous with the existing Subscription Term and are charged pro rata at the per-unit price then in effect, unless the parties agree otherwise in writing.

## 3. Customer Obligations

3.1 Customer is responsible for its Users' compliance with this Agreement, for the accuracy of the data it uploads, and for keeping its login credentials confidential.

3.2 Customer will not resell the Services, reverse-engineer them, or use them to build a competing product.

## 4. Term and Renewal

4.1 **Agreement term.** This Agreement starts on the Effective Date and continues until all Order Forms under it have expired or been terminated.

4.2 **Renewal of subscriptions.** Unless an Order Form states otherwise, each Subscription Term automatically renews for successive periods of twelve (12) months (each a "**Renewal Term**") unless either party gives the other written notice of non-renewal at least {NUM_WORDS[n]} ({n}) days before the end of the then-current Subscription Term.

4.3 **Termination for cause.** Either party may terminate an Order Form by written notice if the other party materially breaches this Agreement and does not cure the breach within thirty (30) days after receiving written notice of it.

4.4 **Effect of termination.** On expiry or termination, Customer's right to use the Services ends. For thirty (30) days after that date, Lumora will make Customer's data available for export. If Customer terminates for Lumora's uncured breach, Lumora will refund any prepaid Fees for the remaining part of the Subscription Term.

## 5. Fees and Payment

5.1 Fees are stated in the Order Form, are exclusive of VAT and similar taxes, and are invoiced annually in advance unless the Order Form states otherwise.

5.2 Invoices are payable within {a['payment_days']} days of the invoice date. Overdue amounts bear interest at the statutory rate applicable under the governing law.

5.3 If Customer issues a purchase order, it does so for its internal administrative purposes only. Terms, prices, dates or quantities in a purchase order do not modify this Agreement or any Order Form, and a missing or incorrect purchase order does not relieve Customer of its obligation to pay invoiced Fees.

## 6. Price Adjustments

6.1 {a['price_clause']}

6.2 Fees are fixed during the initial Subscription Term of an Order Form unless that Order Form states otherwise.

## 7. Service Levels

7.1 Lumora will provide the Services in accordance with the SLA. Service credits under the SLA are Customer's sole and exclusive remedy for unavailability of the Services, except for any termination right expressly stated in the SLA.

## 8. Confidentiality

8.1 Each party will keep the other party's confidential information confidential and use it only to perform this Agreement. This obligation survives for three (3) years after the Agreement ends.

## 9. Data Protection

9.1 To the extent Lumora processes personal data on behalf of Customer, the parties' Data Processing Agreement applies and forms part of this Agreement.

## 10. Warranties

10.1 Lumora warrants that the Services will perform materially in accordance with the documentation during the Subscription Term. Customer's remedy for breach of this warranty is correction of the defect or, if Lumora cannot correct it within a reasonable time, termination of the affected Order Form and a refund of prepaid Fees for the remaining period.

## 11. Limitation of Liability

11.1 Except for breach of confidentiality, a party's indemnity obligations, or liability that cannot be limited by law, each party's total liability under this Agreement is limited to the Fees paid or payable by Customer in the twelve (12) months before the event giving rise to the claim.

## 12. General

12.1 **Order of precedence.** If documents conflict, the following order applies: (a) any amendment signed by both parties, for the documents it amends; (b) the Order Form; (c) the SLA; (d) this Agreement.

12.2 **Notices.** Notices under this Agreement must be in writing and sent by email with confirmation of receipt, or by courier, to: Lumora: {VENDOR['notice_email']}; Customer: {a['notice_email']}. A notice is effective on the day it is received.

12.3 **Amendments.** Changes to this Agreement or an Order Form are valid only if made in writing and signed by both parties.

12.4 **Governing law and venue.** This Agreement is governed by {a['law']}. The parties submit to the exclusive jurisdiction of {a['venue']}.

12.5 **Entire agreement.** This Agreement, together with all Order Forms, the SLA and the Data Processing Agreement, is the entire agreement between the parties on its subject matter.

{signature_block(a, a['msa_date'])}"""


# ---------------------------------------------------------------------------
# Order forms. Written individually because each one varies.
# ---------------------------------------------------------------------------

def order_form(a, header_rows, products, fee_notes, renewal, pricing, special, date_text):
    rows = "\n".join(f"| {k} | {v} |" for k, v in header_rows)
    prod = "\n".join("| " + " | ".join(r) + " |" for r in products)
    return f"""{DISCLAIMER}

# Order Form

| Field | Details |
|---|---|
{rows}

This Order Form is governed by the Master Subscription Agreement {a['msa_no']} between {VENDOR['name']} ("**Lumora**") and {a['name']} ("**Customer**"). Capitalised terms have the meaning given in the Agreement.

## 1. Services and Fees

| Service | Quantity | Unit price (per year) | Annual amount |
|---|---|---|---|
{prod}

{fee_notes}

## 2. Renewal

{renewal}

## 3. Price Adjustment

{pricing}

## 4. Service Levels

The **{a['sla_tier']} SLA** applies to this Order Form (see the attached Service Level Agreement).

## 5. Special Terms

{special}

{signature_block(a, date_text)}"""


ORDER_FORMS = {
    "01-nordhafen-logistik": dict(
        header_rows=[
            ("Order Form no.", "OF-2024-031"),
            ("Order date", "20 March 2024"),
            ("Customer", "Nordhafen Logistik GmbH"),
            ("Billing contact", "Accounts Payable, rechnungen@nordhafen-logistik.example"),
            ("Account owner (Lumora)", "Lena Fischer, Customer Success Manager"),
            ("Subscription Start Date", "1 April 2024"),
            ("Initial Subscription Term", "36 months, ending 31 March 2027"),
            ("Currency", "EUR"),
            ("Payment terms", "Annually in advance, net 30 days"),
        ],
        products=[
            ("Lumora Insight Cloud – Core Platform (User subscriptions)", "120", "EUR 600.00", "EUR 72,000.00"),
            ("Premium Support", "1", "EUR 12,000.00", "EUR 12,000.00"),
            ("**Total annual Fees**", "", "", "**EUR 84,000.00**"),
        ],
        fee_notes="Fees are invoiced on 1 April of each year of the Subscription Term. All amounts exclude VAT.",
        renewal="After the Initial Subscription Term, this Order Form automatically renews for successive Renewal Terms of twelve (12) months. Either party may prevent renewal by giving written notice of non-renewal **at least ninety (90) days** before the end of the then-current Subscription Term. This replaces the notice period in Section 4.2 of the Agreement for this Order Form.",
        pricing="Fees are fixed for the Initial Subscription Term. At the start of each Renewal Term, the Fees increase by **four percent (4%)** over the Fees for the preceding twelve (12) months. No separate notice of this increase is required. This replaces Section 6.1 of the Agreement for this Order Form.",
        special="Onboarding for up to three (3) Customer locations was included in the first-year Fees. No other special terms.",
        date_text="20 March 2024",
    ),
    "02-brightwater-health": dict(
        header_rows=[
            ("Order Form no.", "OF-2025-044"),
            ("Order date", "20 May 2025"),
            ("Customer", "Brightwater Health Partners Ltd"),
            ("Billing contact", "Finance Team, ap@brightwater-health.example"),
            ("Account owner (Lumora)", "Tom Whitaker, Account Manager"),
            ("Subscription Start Date", "1 June 2025"),
            ("Initial Subscription Term", "Twenty-four (24) months from the Subscription Start Date"),
            ("Currency", "GBP"),
            ("Payment terms", "Annually in advance, net 30 days"),
        ],
        products=[
            ("Lumora Insight Cloud – Core Platform (User subscriptions)", "80", "GBP 570.00", "GBP 45,600.00"),
            ("Advanced Forecasting add-on", "1", "GBP 10,800.00", "GBP 10,800.00"),
            ("**Total annual Fees**", "", "", "**GBP 56,400.00**"),
        ],
        fee_notes="Fees are invoiced on the Subscription Start Date and on each anniversary of it. All amounts exclude VAT.",
        renewal="Renewal is governed by Section 4.2 of the Agreement.",
        pricing="Fees are fixed for the Initial Subscription Term. Price adjustments on renewal follow Section 6.1 of the Agreement.",
        special="Customer is a healthcare provider. Lumora confirms that Customer data is hosted in the United Kingdom. Customer may request one (1) on-site training day per contract year at no extra charge.",
        date_text="20 May 2025",
    ),
    "03-calloway-retail": dict(
        header_rows=[
            ("Order Form no.", "OF-2024-008"),
            ("Order date", "February 1, 2024"),
            ("Customer", "Calloway Retail Group, Inc."),
            ("Billing contact", "Accounts Payable, ap-invoices@calloway-retail.example"),
            ("Account owner (Lumora)", "Daniel Brooks, Account Executive"),
            ("Subscription Start Date", "February 15, 2024"),
            ("Initial Subscription Term", "36 months, ending February 14, 2027"),
            ("Currency", "USD"),
            ("Payment terms", "Annually in advance, net 45 days"),
        ],
        products=[
            ("Lumora Insight Cloud – Core Platform (User subscriptions)", "200", "USD 450.00", "USD 90,000.00"),
            ("Premium Support", "1", "USD 15,000.00", "USD 15,000.00"),
            ("**Total annual Fees (Year 1)**", "", "", "**USD 105,000.00**"),
        ],
        fee_notes="Fees are invoiced on February 15 of each year. Fees for Years 2 and 3 are adjusted as described in Section 3. Customer requires a valid purchase order number on every invoice.",
        renewal="After the Initial Subscription Term, this Order Form automatically renews for successive Renewal Terms of twelve (12) months unless either party gives written notice of non-renewal at least sixty (60) days before the end of the then-current Subscription Term.",
        pricing="The Fees increase by **three percent (3%)** on each anniversary of the Subscription Start Date (February 15, 2025 and February 15, 2026) and at the start of each Renewal Term, in each case over the Fees for the preceding twelve (12) months. This replaces Sections 6.1 and 6.2 of the Agreement for this Order Form.",
        special="Customer may add Core Platform subscriptions in blocks of 25 at the then-current per-unit price, pro rata and co-terminous (Section 2.3 of the Agreement).",
        date_text="February 1, 2024",
    ),
    "04-vesterlund-energi": dict(
        header_rows=[
            ("Order Form no.", "OF-2025-052"),
            ("Order date", "10.06.2025"),
            ("Customer", "Vesterlund Energi AS"),
            ("Billing contact", "Faktura, faktura@vesterlund-energi.example"),
            ("Account owner (Lumora)", "Lena Fischer, Customer Success Manager"),
            ("Subscription Start Date", "01.07.2025"),
            ("Subscription Term", "01.07.2025 – 30.06.2027 (24 months)"),
            ("Currency", "EUR"),
            ("Payment terms", "Annually in advance, net 30 days"),
        ],
        products=[
            ("Lumora Insight Cloud – Core Platform (User subscriptions)", "150", "EUR 520.00", "EUR 78,000.00"),
            ("Advanced Forecasting add-on", "1", "EUR 14,000.00", "EUR 14,000.00"),
            ("Premium Support", "1", "EUR 9,000.00", "EUR 9,000.00"),
            ("**Total annual Fees**", "", "", "**EUR 101,000.00**"),
        ],
        fee_notes="Fees are invoiced on 1 July 2025 and 1 July 2026. For SLA purposes, the monthly Fee is one twelfth of the annual Fees (EUR 8,416.67). All amounts exclude VAT.",
        renewal="**This Order Form does not renew automatically.** Section 4.2 of the Agreement does not apply. The Subscription Term ends on 30.06.2027 unless the parties sign a new Order Form. Lumora will send Customer a written renewal proposal no later than ninety (90) days before the end of the Subscription Term.",
        pricing="Fees are fixed for the Subscription Term. If the parties renew, the Fees for the first twelve (12) months of the renewal will not exceed the Fees for the final twelve (12) months of this Subscription Term by more than six percent (6%).",
        special="Customer is part of a regulated energy group. Customer may audit Lumora's security controls once per contract year with thirty (30) days' notice.",
        date_text="10.06.2025",
    ),
    "05-kestrel-learning": dict(
        header_rows=[
            ("Order Form no.", "OF-2026-012"),
            ("Order date", "12 February 2026"),
            ("Customer", "Kestrel Learning B.V."),
            ("Billing contact", "Finance, finance@kestrel-learning.example"),
            ("Account owner (Lumora)", "Tom Whitaker, Account Manager"),
            ("Subscription Start Date", "1 March 2026"),
            ("Initial Subscription Term", "Twelve (12) months"),
            ("Currency", "EUR"),
            ("Payment terms", "Annually in advance, net 30 days"),
        ],
        products=[
            ("Lumora Insight Cloud – Core Platform (User subscriptions)", "40", "EUR 480.00", "EUR 19,200.00"),
            ("Standard Support", "1", "included", "EUR 0.00"),
            ("**Total annual Fees**", "", "", "**EUR 19,200.00**"),
        ],
        fee_notes="Fees are invoiced on the Subscription Start Date. All amounts exclude VAT.",
        renewal="This Order Form renews in accordance with Section 4.2 of the Agreement.",
        pricing="Price adjustments on renewal follow Section 6.1 of the Agreement.",
        special="First-year discount: the list price of EUR 540.00 per User has been reduced to EUR 480.00 for the Initial Subscription Term only.",
        date_text="12 February 2026",
    ),
}


def sla(a):
    if a["sla_tier"] == "Premium":
        target = "99.9%"
        credits = """| Monthly Availability | Service credit (% of monthly Fee) |
|---|---|
| 99.9% or higher | none |
| 99.5% to below 99.9% | 5% |
| 99.0% to below 99.5% | 10% |
| below 99.0% | 25% |"""
        support = """| Priority | Definition | First response | Target resolution |
|---|---|---|---|
| P1 – Critical | Services unavailable or unusable for all Users | 30 minutes, 24/7 | 4 hours |
| P2 – High | Major function impaired, no workaround | 2 business hours | 1 business day |
| P3 – Normal | Minor function impaired or workaround available | 1 business day | 5 business days |"""
        chronic = """## 6. Chronic Availability Failure

6.1 If Monthly Availability is below **99.5%** in any **two (2) months within a rolling three (3) month period**, Customer may terminate the affected Order Form by giving Lumora thirty (30) days' written notice.

6.2 Customer must exercise this right within sixty (60) days after the end of the second month in which availability fell below 99.5%. If Customer does not do so, the right lapses for that occurrence.

6.3 On termination under this Section, Lumora will refund any prepaid Fees for the period after the termination date. No early termination charges apply.
"""
    else:
        target = "99.5%"
        credits = """| Monthly Availability | Service credit (% of monthly Fee) |
|---|---|
| 99.5% or higher | none |
| 99.0% to below 99.5% | 5% |
| 98.0% to below 99.0% | 10% |
| below 98.0% | 20% |"""
        support = """| Priority | Definition | First response | Target resolution |
|---|---|---|---|
| P1 – Critical | Services unavailable or unusable for all Users | 2 hours (business days, 08:00–18:00 CET) | 1 business day |
| P2 – High | Major function impaired, no workaround | 1 business day | 3 business days |
| P3 – Normal | Minor function impaired or workaround available | 2 business days | 10 business days |"""
        chronic = ""

    sec_n = 7 if chronic else 6
    return f"""{DISCLAIMER}

# Service Level Agreement – {a['sla_tier']}

This Service Level Agreement ("**SLA**") forms part of the Master Subscription Agreement {a['msa_no']} between {VENDOR['name']} ("**Lumora**") and {a['name']} ("**Customer**") and applies to every Order Form that names the {a['sla_tier']} SLA.

## 1. Availability Commitment

1.1 Lumora will make the Services available with a **Monthly Availability of at least {target}**.

1.2 "**Monthly Availability**" means the total minutes in a calendar month, minus the minutes of Downtime, divided by the total minutes in that month, expressed as a percentage.

1.3 "**Downtime**" means any period in which the Services are unavailable to all Users, as measured by Lumora's external monitoring. Downtime excludes Scheduled Maintenance and outages caused by Customer, by Customer's networks, or by force majeure events.

## 2. Scheduled Maintenance

2.1 Lumora may perform Scheduled Maintenance for up to eight (8) hours per month, announced at least five (5) business days in advance, outside 07:00–20:00 CET on business days.

## 3. Service Credits

3.1 If Monthly Availability falls below the commitment, Customer is entitled to the following service credit:

{credits}

3.2 Service credits for a single month are capped at thirty percent (30%) of the monthly Fee. The monthly Fee is one twelfth of the annual Fees for the affected Order Form.

## 4. Claiming Credits

4.1 Customer must claim a service credit in writing within **thirty (30) days after the end of the month** in which the shortfall occurred. Claims received later are void.

4.2 Approved credits are applied to Customer's next invoice. Credits are not paid out in cash, except on expiry or termination of the Subscription Term.

## 5. Support Response Times

{support}

{chronic}
## {sec_n}. Reporting

{sec_n}.1 Lumora publishes a monthly availability report in the customer portal by the tenth (10th) business day of the following month.
"""


# ---------------------------------------------------------------------------
# Complication documents (WBS 2.2)
# ---------------------------------------------------------------------------

CALLOWAY_AMENDMENT = f"""{DISCLAIMER}

# Amendment No. 1 to Order Form OF-2024-008

**Amendment no.:** AMD-2025-CRG-01
**Amendment Effective Date:** September 1, 2025
**Between:** {VENDOR['name']} ("**Lumora**") and Calloway Retail Group, Inc. ("**Customer**")
**Amends:** Order Form OF-2024-008 dated February 1, 2024 (the "**Order Form**"), under Master Subscription Agreement MSA-2024-CRG

## Background

Customer is expanding the Services to its e-commerce division and wishes to add User subscriptions and extend the Subscription Term. The parties therefore agree to amend the Order Form as follows. All other terms of the Order Form remain unchanged.

## 1. Additional Subscriptions

1.1 With effect from the Amendment Effective Date, Customer purchases **50 additional Core Platform User subscriptions**, bringing the total to **250 User subscriptions**.

1.2 The additional subscriptions are charged at USD 463.50 per User per year (the Year 2 per-unit price), pro rata from September 1, 2025 to February 14, 2026. Lumora will invoice this pro-rata amount (USD 10,603.36, for 167 days) on the Amendment Effective Date.

## 2. Extension of the Subscription Term

2.1 The Initial Subscription Term is extended by six (6) months. The section "Initial Subscription Term" in the header of the Order Form is replaced with: "**42 months, ending August 14, 2027**."

2.2 The period from February 15, 2027 to August 14, 2027 is the "**Extension Period**". Fees for the Extension Period are **USD 72,392.91** and are invoiced on February 15, 2027.

## 3. Renewal Notice Period

3.1 Section 2 (Renewal) of the Order Form is amended so that written notice of non-renewal must be given **at least ninety (90) days** before the end of the then-current Subscription Term (instead of sixty (60) days).

## 4. Price Adjustment

4.1 Section 3 (Price Adjustment) of the Order Form is replaced with: "The Fees increase by **five percent (5%)** on February 15, 2026 and at the start of each Renewal Term, in each case over the Fees for the preceding twelve (12) months."

4.2 For clarity, the annual Fees from February 15, 2026 are:

| Item | Calculation | Amount |
|---|---|---|
| Fees for the 12 months before Feb 15, 2026 (200 Users + Premium Support, Year 2) | USD 105,000.00 × 1.03 | USD 108,150.00 |
| Additional 50 Users at Year 2 price | 50 × USD 463.50 | USD 23,175.00 |
| Subtotal | | USD 131,325.00 |
| **Annual Fees from February 15, 2026 (+5%)** | USD 131,325.00 × 1.05 | **USD 137,891.25** |

## 5. Purchase Orders

5.1 Customer will issue a new or revised purchase order that reflects this Amendment before the next invoice date.

{signature_block({'name': 'Calloway Retail Group, Inc.', 'signatory': 'Marcus Hale', 'title': 'VP, Procurement'}, 'August 27, 2025')}"""

CALLOWAY_PO = f"""{DISCLAIMER}

# Purchase Order

**Calloway Retail Holdings LLC**  
Procurement Services – Shared Services Center  
500 West Example Avenue, Suite 1200, Chicago, IL 60600, USA

| Field | Details |
|---|---|
| PO number | **CRG-PO-77412** |
| PO date | January 20, 2026 |
| Vendor | Lumora Analytics GmbH, Beispielstraße 12, 10115 Berlin, Germany |
| Vendor no. | V-20931 |
| Bill to | Calloway Retail Holdings LLC, Accounts Payable, ap-invoices@calloway-retail.example |
| Contract reference | Order Form OF-2024-008 |
| Requested by | Marcus Hale, VP Procurement |
| Cost center | 4410 – Merchandising Analytics |
| Payment terms | Net 60 |
| PO valid until | February 14, 2027 |

## Line Items

| Line | Description | Qty | Unit | Unit price | Amount |
|---|---|---|---|---|---|
| 1 | Lumora Insight Cloud subscription, 15 Feb 2026 – 14 Feb 2027 | 250 | User/yr | USD 463.50 | USD 115,875.00 |
| 2 | Premium Support, 15 Feb 2026 – 14 Feb 2027 | 1 | yr | USD 15,450.00 | USD 15,450.00 |
| | **PO total** | | | | **USD 131,325.00** |

## Terms

Invoices must quote the PO number and must not exceed the PO total. Invoices that exceed the PO total will be put on hold until a PO change order is approved. This PO is subject to Calloway's standard purchasing terms unless a signed agreement with the vendor states otherwise.

*Approved electronically by: R. Okafor, Procurement Manager, January 20, 2026*
"""

VESTERLUND_SLA_REPORT = f"""{DISCLAIMER}

# Monthly Service Report – Availability Summary

**Customer:** Vesterlund Energi AS
**Order Form:** OF-2025-052 (Premium SLA, availability commitment 99.9%)
**Reporting period:** July – November 2026
**Prepared by:** Lumora Analytics GmbH, Site Reliability Engineering
**Report date:** 05.12.2026

## Monthly Availability

| Month | Minutes in month | Downtime (minutes) | Monthly Availability | Commitment met? |
|---|---|---|---|---|
| July 2026 | 44,640 | 9 | 99.98% | Yes |
| August 2026 | 44,640 | 31 | 99.93% | Yes |
| September 2026 | 43,200 | 255 | 99.41% | **No** |
| October 2026 | 44,640 | 237 | 99.47% | **No** |
| November 2026 | 43,200 | 52 | 99.88% | **No** |

## Incidents Affecting Availability

| Incident | Date | Duration | Priority | Summary | Root cause |
|---|---|---|---|---|---|
| INC-26-0912 | 12.09.2026 | 3 h 15 min | P1 | Platform unavailable in the EU-North region | Failed database failover during a storage upgrade |
| INC-26-0927 | 27.09.2026 | 1 h 0 min | P1 | Dashboards and API unavailable | Expired TLS certificate on the load balancer |
| INC-26-1019 | 19.10.2026 | 3 h 57 min | P1 | Platform unavailable in the EU-North region | Repeat of the storage failover fault (fix from INC-26-0912 not yet deployed to all nodes) |
| INC-26-1114 | 14.11.2026 | 52 min | P2 | Forecasting module and data imports unavailable | Network misconfiguration after a planned change |

## Remediation Status

- Storage failover fix deployed to all EU-North nodes on 02.11.2026.
- Automated certificate renewal and expiry alerts introduced on 30.09.2026.
- Root-cause analysis for INC-26-1114 in progress.

## Service Credits

| Month | Claim received | Credit tier | Credit amount | Status |
|---|---|---|---|---|
| September 2026 | 14.10.2026 | 10% | EUR 841.67 | Approved, not yet applied |
| October 2026 | 20.11.2026 | 10% | EUR 841.67 | Under review |
| November 2026 | – | 5% | EUR 420.83 | No claim received yet |
"""

VESTERLUND_LETTER = f"""{DISCLAIMER}

# Letter: Service Credit Claim and Reservation of Rights

**From:** Vesterlund Energi AS, Eksempelgata 7, 0150 Oslo, Norway
**To:** Lumora Analytics GmbH, legal@lumora-analytics.example
**Copy:** Lena Fischer, Customer Success Manager
**Date:** 20.11.2026
**Subject:** Order Form OF-2025-052 – service credit claim for October 2026 and reservation of rights

Dear Sir or Madam,

We refer to the Premium SLA that applies to Order Form OF-2025-052.

**1. October 2026.** Your monitoring shows that Monthly Availability in October 2026 was 99.47%, caused mainly by the outage of 19.10.2026 (INC-26-1019). We hereby claim the service credit of 10% of the monthly Fee for October 2026, in addition to the credit for September 2026 that we claimed by email on 14.10.2026.

**2. Repeated outages.** The outage of 19.10.2026 was a repeat of the fault behind INC-26-0912 in September. Monthly Availability was below 99.5% in both September and October 2026. We note that Section 6 of the SLA (Chronic Availability Failure) gives us the right to terminate the Order Form in this situation. We have not yet decided whether to exercise that right and **expressly reserve all our rights** under the Agreement and the SLA.

**3. Request.** Please send us, by 04.12.2026, (a) a written root-cause analysis for both outages, (b) confirmation that the fix has been deployed, and (c) your proposal for how Lumora will prevent a repeat before our renewal discussions next year.

Our internal review of digital platforms for 2027 is under way, and the reliability of Lumora Insight Cloud will be an important factor in it.

Kind regards,

Ingrid Solberg
Chief Digital Officer, Vesterlund Energi AS
"""


def write(path, text):
    """Write a document; keep "**Label:** value" header lines on separate lines."""
    text = re.sub(r"^(\*\*[^*\n]+:\*\* .+)$", r"\1  ", text, flags=re.M)
    path.write_text(text)


def main():
    for a in ACCOUNTS:
        d = OUT / a["slug"]
        d.mkdir(parents=True, exist_ok=True)
        write(d / "01-master-subscription-agreement.md", msa(a))
        write(d / "02-order-form.md", order_form(a, **ORDER_FORMS[a["slug"]]))
        write(d / "03-service-level-agreement.md", sla(a))

    cal = OUT / "03-calloway-retail"
    write(cal / "04-amendment-no-1.md", CALLOWAY_AMENDMENT)
    write(cal / "05-purchase-order-CRG-PO-77412.md", CALLOWAY_PO)

    ves = OUT / "04-vesterlund-energi"
    write(ves / "04-monthly-service-report-2026-07-to-11.md", VESTERLUND_SLA_REPORT)
    write(ves / "05-customer-letter-2026-11-20.md", VESTERLUND_LETTER)

    print(f"Wrote contracts to {OUT}")


if __name__ == "__main__":
    main()
