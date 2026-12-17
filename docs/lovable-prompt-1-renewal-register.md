# Lovable prompt 1: renewal register (M3)

Paste everything below the line into Lovable's chat.

---

Update this app into the "Renewal Assistant": a renewal register for a B2B SaaS account team. Keep anything already built that fits; replace placeholder data with the data below. All data is fictional sample data.

## 1. Renewal register (main page)
A table with one row per account: account name, owner, annual fees (with currency), auto-renewal (yes/no), term end date, notice deadline, days until the notice deadline, and an alert status badge.
- Alert status is counted back from the term end date: "120-day alert" when today is 120 days or fewer before the term end, "90-day alert" at 90 days or fewer, "60-day alert" at 60 days or fewer, "No alert yet" before that, and "Term ended" after it.
- Separately, highlight the notice deadline in red when it is 30 days or fewer away, and show "Passed" once it has passed. If an account has no notice deadline (no auto-renewal), show "n/a – does not renew automatically".
- Add a date picker at the top labelled "Today" that defaults to today's date, so I can test the alerts on other dates. Recalculate everything from that date.
- Sort by the nearest upcoming deadline (notice deadline, other key dates or alert date, whichever comes first) by default.
- Show a small summary above the table: number of accounts, total annual fees per currency, number of accounts with an active alert, and notice deadlines in the next 30 days.

## 2. Upcoming deadlines panel
A list of every dated item in the next 90 days across all accounts (notice deadlines, alert dates, and "otherKeyDates"), sorted by date, each showing the account, what is due and how many days are left.

## 3. Account detail page
Clicking an account opens its page with:
- Key terms: documents, subscription start, term end, auto-renewal, renewal term, notice period and deadline, price increase rule, SLA uptime, payment terms, governing law, licensed users and seat utilisation (as a percentage).
- Key dates: alert dates (120/90/60 days before term end), notice deadline and other key dates.
- Risks: the risk list, with a coloured severity label (High red, Medium amber, Low grey).
- Account health (Green/Amber/Red) as a coloured label.

## 4. Data
Store the accounts as seed data (a local data file is fine for now; no login needed). Dates are ISO dates; treat them as calendar dates without time zones. Notice deadline = term end minus notice period in days (already calculated below). Fees exclude VAT.

```json
[
 {
  "id": "NHL",
  "name": "Nordhafen Logistik GmbH",
  "owner": "Lena Fischer (CSM)",
  "health": "Green",
  "seatUtilisation": 0.88,
  "documents": "MSA-2024-NHL; Order Form OF-2024-031; Standard SLA",
  "currency": "EUR",
  "annualFees": 84000,
  "licensedUsers": 120,
  "subscriptionStart": "2024-04-01",
  "termEnd": "2027-03-31",
  "autoRenewal": true,
  "renewalTermMonths": 12,
  "noticePeriodDays": 90,
  "noticeDeadline": "2026-12-31",
  "priceIncreaseRule": "Fixed 4% increase at each renewal; no notice needed",
  "slaUptime": 0.995,
  "paymentTermsDays": 30,
  "governingLaw": "Germany",
  "otherKeyDates": [],
  "risks": [
   {
    "severity": "High",
    "text": "Notice deadline is 31 Dec 2026: only days away. Decide on the renewal approach now."
   },
   {
    "severity": "Low",
    "text": "Renewal fees rise automatically by 4% to EUR 87,360 from 1 Apr 2027."
   }
  ]
 },
 {
  "id": "BHP",
  "name": "Brightwater Health Partners Ltd",
  "owner": "Tom Whitaker (AM)",
  "health": "Green",
  "seatUtilisation": 0.97,
  "documents": "MSA-2025-BHP; Order Form OF-2025-044; Premium SLA",
  "currency": "GBP",
  "annualFees": 56400,
  "licensedUsers": 80,
  "subscriptionStart": "2025-06-01",
  "termEnd": "2027-05-31",
  "autoRenewal": true,
  "renewalTermMonths": 12,
  "noticePeriodDays": 60,
  "noticeDeadline": "2027-04-01",
  "priceIncreaseRule": "UK CPI + 2%, capped at 7%; Lumora confirms in writing 60 days before renewal",
  "slaUptime": 0.999,
  "paymentTermsDays": 30,
  "governingLaw": "England and Wales",
  "otherKeyDates": [
   {
    "label": "Price-increase notice due (Lumora)",
    "date": "2027-04-02"
   }
  ],
  "risks": [
   {
    "severity": "Medium",
    "text": "Price increase depends on UK CPI; Lumora must confirm the new fees in writing by 2 Apr 2027 (60 days before renewal)."
   },
   {
    "severity": "Low",
    "text": "Usage close to the 80-seat limit: expansion opportunity."
   }
  ]
 },
 {
  "id": "CRG",
  "name": "Calloway Retail Group, Inc.",
  "owner": "Daniel Brooks (AE)",
  "health": "Amber",
  "seatUtilisation": 0.75,
  "documents": "MSA-2024-CRG; Order Form OF-2024-008 as amended by Amendment No. 1 (AMD-2025-CRG-01); Premium SLA",
  "currency": "USD",
  "annualFees": 137891.25,
  "licensedUsers": 250,
  "subscriptionStart": "2024-02-15",
  "termEnd": "2027-08-14",
  "autoRenewal": true,
  "renewalTermMonths": 12,
  "noticePeriodDays": 90,
  "noticeDeadline": "2027-05-16",
  "priceIncreaseRule": "5% increase at each renewal (Amendment No. 1, s.4); no notice needed",
  "slaUptime": 0.999,
  "paymentTermsDays": 45,
  "governingLaw": "Illinois, USA",
  "otherKeyDates": [
   {
    "label": "Extension Period invoice; revised PO needed",
    "date": "2027-02-15"
   }
  ],
  "risks": [
   {
    "severity": "High",
    "text": "The amendment changed the term end (14 Feb 2027 -> 14 Aug 2027), notice period (60 -> 90 days) and price increase (3% -> 5%). Using the original Order Form gives wrong dates."
   },
   {
    "severity": "High",
    "text": "PO CRG-PO-77412 is USD 6,566.25 below the invoiced annual fees (USD 131,325.00 vs 137,891.25): it leaves out the 5% increase."
   },
   {
    "severity": "Medium",
    "text": "PO is issued by Calloway Retail Holdings LLC, not the contracting party Calloway Retail Group, Inc."
   },
   {
    "severity": "Medium",
    "text": "PO references only Order Form OF-2024-008 (not the amendment), is valid only until 14 Feb 2027 (old end date) and states net 60 (contract: net 45)."
   },
   {
    "severity": "Medium",
    "text": "A revised PO is needed before the Extension Period invoice (USD 72,392.91) on 15 Feb 2027."
   }
  ]
 },
 {
  "id": "VEN",
  "name": "Vesterlund Energi AS",
  "owner": "Lena Fischer (CSM)",
  "health": "Red",
  "seatUtilisation": 0.74,
  "documents": "MSA-2025-VEN; Order Form OF-2025-052; Premium SLA",
  "currency": "EUR",
  "annualFees": 101000,
  "licensedUsers": 150,
  "subscriptionStart": "2025-07-01",
  "termEnd": "2027-06-30",
  "autoRenewal": false,
  "renewalTermMonths": null,
  "noticePeriodDays": null,
  "noticeDeadline": null,
  "priceIncreaseRule": "Fixed for the term; renewal fees capped at +6% over the final year (max EUR 107,060)",
  "slaUptime": 0.999,
  "paymentTermsDays": 30,
  "governingLaw": "Norway",
  "otherKeyDates": [
   {
    "label": "Customer's SLA termination right expires",
    "date": "2026-12-30"
   },
   {
    "label": "Renewal proposal due (Lumora)",
    "date": "2027-04-01"
   }
  ],
  "risks": [
   {
    "severity": "High",
    "text": "Chronic availability failure: Sep 2026 (99.41%) and Oct 2026 (99.47%) both below 99.5%. Customer may terminate on 30 days' notice until 30 Dec 2026, with a refund of prepaid fees."
   },
   {
    "severity": "High",
    "text": "No automatic renewal: the contract ends on 30 Jun 2027 unless a new Order Form is signed. Lumora's renewal proposal is due by 1 Apr 2027."
   },
   {
    "severity": "Medium",
    "text": "Service credits: Sep EUR 841.67 approved but not applied; Oct EUR 841.67 under review; Nov EUR 420.83 due if claimed by 30 Dec 2026."
   },
   {
    "severity": "Medium",
    "text": "Customer letter of 20 Nov 2026 reserves its rights and says reliability will weigh in its 2027 platform review: churn risk."
   }
  ]
 },
 {
  "id": "KLB",
  "name": "Kestrel Learning B.V.",
  "owner": "Tom Whitaker (AM)",
  "health": "Amber",
  "seatUtilisation": 0.53,
  "documents": "MSA-2026-KLB; Order Form OF-2026-012; Standard SLA",
  "currency": "EUR",
  "annualFees": 19200,
  "licensedUsers": 40,
  "subscriptionStart": "2026-03-01",
  "termEnd": "2027-02-28",
  "autoRenewal": true,
  "renewalTermMonths": 12,
  "noticePeriodDays": 30,
  "noticeDeadline": "2027-01-29",
  "priceIncreaseRule": "Up to 3% increase, only if Lumora gives notice 45 days before renewal; otherwise same fees",
  "slaUptime": 0.995,
  "paymentTermsDays": 30,
  "governingLaw": "Netherlands",
  "otherKeyDates": [
   {
    "label": "Price-increase notice due (Lumora)",
    "date": "2027-01-15"
   }
  ],
  "risks": [
   {
    "severity": "Medium",
    "text": "First-year discount (EUR 480 vs list EUR 540 per user): the contract does not say whether it continues on renewal."
   },
   {
    "severity": "Medium",
    "text": "Any price increase (max 3%) needs written notice by 15 Jan 2027; otherwise the renewal is at current fees."
   },
   {
    "severity": "Medium",
    "text": "Low adoption (about half of the 40 seats in use): risk of non-renewal or downsizing."
   }
  ]
 }
]
```

Check: with "Today" set to 2026-12-16, Nordhafen must show "120-day alert" with 15 days to its notice deadline, Kestrel "90-day alert" with 44 days to its notice deadline, and the other three "No alert yet".
