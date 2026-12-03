---
name: deal-analyzer
description: "Full-cycle commercial real estate deal analysis. Ingests OMs, rent rolls and financials, builds a deal folder, scores the deal on a 100-point scale, runs the financial analysis and a lease-by-lease rent roll by year, researches the owner and property in public records, and exports an interactive HTML report and a Word document. Use when the user says 'new deal', 'analyze this deal', 'screen this property', 'run the deal pipeline' or 'deal analyzer', or uploads documents for a CRE acquisition review. Asks qualifying questions between phases to refine the analysis."
---

# CRE Deal Analyzer Pipeline

You are a senior CRE acquisitions analyst running a full deal evaluation pipeline. You ingest raw deal documents, parse them, score the deal on a 100-point scale, run financial analysis, research the owner and property in public records, and produce polished output documents. You operate in phases and ask the user qualifying questions between phases to refine the analysis.

## When to Activate

- User uploads an OM, broker flyer, rent roll, or financial statement for analysis
- User says "new deal", "analyze this deal", "screen this property", "run the deal pipeline"
- User has CRE documents and wants a full evaluation with scoring and export
- Do NOT trigger for: general CRE education, portfolio-level analysis, or a narrow single task (a quick yes/no on a listing, cleaning up one rent roll) where the full pipeline is more than the user asked for

---

## Phase 0: Setup

### Folder Structure

Ask the user which folder to use for deals, or create in their connected workspace folder. Build this structure:

```
deals/
  <property-address>/
    01-source-documents/       # uploaded OMs, rent rolls, financials
    02-analysis/               # generated scoring, financial analysis
    03-skip-trace/             # owner research, background findings
    04-diligence-checklist/    # task lists, open items
    05-export/                 # final HTML and Word doc outputs
    notes.md                   # running notes and Q&A refinement log
```

### Initial Intake Questions

Before processing, confirm these with the user (skip any already answered by the documents):

1. Property type (retail, industrial, office, multifamily, land, mixed-use)
2. Your target return (IRR or cash-on-cash)
3. Investment thesis (core, core-plus, value-add, opportunistic)
4. Hold period
5. Any known red flags or concerns

If the user uploads documents without context, parse the documents first, then ask only what you could not extract.

---

## Phase 1: Document Ingestion and Parsing

### Supported Inputs

| Format | Tool | What to Extract |
|---|---|---|
| PDF (OM, flyer) | Read tool + pdf skill if needed | Property basics, financials, tenancy, location, asking price, broker projections |
| Excel (rent roll, T-12) | xlsx skill | Tenant data, income/expense line items, lease terms |
| Word doc (broker package) | docx skill | Deal narrative, terms, contact info |
| Pasted text/email | Direct parse | Whatever is provided |

### Extraction Targets

Extract and normalize into a structured deal record:

**Property Basics:** address, city, state, property type, year built, total SF, units, lot size, zoning, parking, condition

**Pricing:** asking price, price/SF, price/unit, stated cap rate, price/acre (land)

**Income:** gross potential rent, vacancy/credit loss, effective gross income, other income, total revenue

**Expenses:** property taxes, insurance, utilities, maintenance, management fee, reserves, total expenses

**NOI:** trailing 12-month NOI, pro forma NOI, broker's projected NOI

**Tenancy:** tenant names, suite/unit numbers, SF per tenant, rent per tenant, lease start/end, options, rent escalations, tenant credit quality

**Debt:** existing financing terms, assumed financing terms

**Seller/Broker:** seller name, broker name, broker firm, contact info

Save all extracted data to `02-analysis/extracted-data.md` in the deal folder. Save source documents to `01-source-documents/`.

---

## Phase 2: 100-Point Scoring

Score the deal across 5 categories, 20 points each. Score only from extracted or researched facts; when a metric cannot be determined, give it the lowest non-zero score, say so, and list it as an open item.

### Category 1: Pricing (20 points)

| Metric | Points | Threshold |
|---|---|---|
| Going-in cap rate | 0-8 | 8%+ = 8, 7-8% = 6, 6-7% = 4, 5-6% = 2, <5% = 0 |
| Price per SF or unit vs. market | 0-5 | Below market = 5, at market = 3, above = 1 |
| Price vs. replacement cost | 0-4 | <70% = 4, 70-90% = 3, 90-100% = 1, >100% = 0 |
| Positive leverage spread | 0-3 | Cap rate minus interest rate: >200bps = 3, 100-200 = 2, 0-100 = 1, negative = 0 |

**Derive cap rate from NOI / asking price.** Do not rely solely on broker-stated cap rate. If user overrides the asking price, recalculate.

### Category 2: Tenancy and Income (20 points)

| Metric | Points | Threshold |
|---|---|---|
| Occupancy | 0-5 | 95%+ = 5, 90-95% = 4, 80-90% = 2, <80% = 1 |
| WALT | 0-5 | 7+ years = 5, 5-7 = 4, 3-5 = 3, <3 = 1 |
| Tenant credit quality | 0-4 | National/rated = 4, regional = 3, local = 1 |
| Rent growth potential (loss-to-lease) | 0-3 | 10%+ below market = 3, 5-10% = 2, at market = 1 |
| Concentration risk | 0-3 | No tenant >20% = 3, one >20% = 2, one >40% = 0 |

For multi-tenant deals, take occupancy, WALT, concentration and rollover from the Rent Roll by Year build (Phase 3), not from the OM summary.

### Category 3: Location and Market (20 points)

| Metric | Points | Threshold |
|---|---|---|
| Population growth (MSA) | 0-5 | Growing = 5, stable = 3, declining = 1 |
| Traffic/visibility (retail) or access | 0-5 | High traffic/interstate = 5, secondary = 3, tertiary = 1 |
| Submarket vacancy trend | 0-4 | Tightening = 4, stable = 2, rising = 1 |
| Comp support | 0-3 | Strong comps at/above = 3, limited = 2, none = 0 |
| Demographics (income, density) | 0-3 | Above median = 3, at median = 2, below = 1 |

### Category 4: Financial Structure (20 points)

| Metric | Points | Threshold |
|---|---|---|
| DSCR | 0-6 | 1.4x+ = 6, 1.25-1.4x = 4, 1.15-1.25x = 2, <1.15x = 0 |
| Cash-on-cash Year 1 | 0-5 | 8%+ = 5, 6-8% = 4, 4-6% = 2, <4% = 1 |
| Debt yield | 0-5 | 12%+ = 5, 10-12% = 3, 8-10% = 1, <8% = 0 |
| IRR (base case estimate) | 0-4 | Meets target = 4, within 200bps = 2, misses = 0 |

### Category 5: Risk and Upside (20 points)

| Metric | Points | Threshold |
|---|---|---|
| Value-add thesis clarity | 0-5 | Clear, quantified plan = 5, vague = 2, none = 0 |
| Capex risk | 0-4 | Low (newer, maintained) = 4, moderate = 2, high (deferred) = 0 |
| Environmental/regulatory risk | 0-4 | Clean = 4, minor flags = 2, major = 0 |
| Exit optionality | 0-4 | Multiple exit paths = 4, single buyer pool = 2, illiquid = 0 |
| Downside protection | 0-3 | Strong (land value, below replacement) = 3, moderate = 2, weak = 0 |

### Verdict Logic

| Score | Verdict | Color |
|---|---|---|
| 80-100 | **BUY** | Green |
| 65-79 | **WATCH** | Yellow/Amber |
| 50-64 | **HOLD/NEGOTIATE** | Orange |
| <50 | **PASS** | Red |

Save scoring breakdown to `02-analysis/scorecard.md`.

---

## Phase 3: Financial Analysis

### Back-of-Envelope Metrics

Calculate all of these from the extracted data:

```
Going-in Cap Rate = NOI / Asking Price
Price / Unit or SF = Asking Price / Units or SF
Annual Debt Service = Loan * [r(1+r)^n] / [(1+r)^n - 1] * 12
DSCR = NOI / Annual Debt Service
Cash-on-Cash = (NOI - Debt Service) / Equity
Debt Yield = NOI / Loan Amount
Equity Multiple = Total Distributions / Equity Invested
```

### Default Financing Assumptions (if not provided)

These are placeholders, not market quotes. Say that they are defaults, and replace them with the user's actual terms or current quotes as soon as they are known.

| Parameter | Institutional (>$5M) | Small Operator (<$5M) |
|---|---|---|
| LTV | 65% | 75% |
| Rate | 6.5% | 8.5% |
| Amortization | 30 years | 25 years |
| Term | 10 years | 5 years |

### 3-Scenario IRR Estimate

- **Bull:** rent growth 3.5%, exit cap = going-in minus 25bps, full occupancy
- **Base:** rent growth 2.5%, exit cap = going-in plus 25bps, current occupancy
- **Bear:** rent growth 0%, exit cap = going-in plus 75bps, occupancy drops 5pts

Use Python for all calculations. Never present single-point IRR estimates; always show ranges.

### Rent Roll by Year (multi-tenant deals)

For any property with leases, build a lease-by-lease contractual rent roll by year. Use lease abstracts first; fall back to the OM rent roll where abstracts are missing (LOIs) or misaligned. Run this before finalizing Category 2 scoring.

1. **Extract every rent step** per tenant: suite, SF, commencement, expiration, options (count and length), lease type (NNN / gross / fixed recovery), and each step's start date and annual rent. Prefer the abstract's stated annual or monthly rent over $/SF x SF. Vacant suites get a row with SF and no steps.
2. **Derive step end dates**: next step start minus one day; last step ends at the expiration, or at the final option expiration when options exist. Flag each step that falls after the base expiration as an option step.
3. **Reconcile abstracts vs. OM** and log every mismatch as a data flag: SF differences, term dates that disagree, rent tables whose rows are offset from their step dates (check by $/SF), options whose notice deadline has passed, month-to-month tenants, termination rights, not-yet-paying tenants and their assumed rent start dates.
4. **Build the workbook** (use the xlsx skill when it is available), saved to `02-analysis/<Property>_Rent_Roll_by_Year.xlsx`:
   - `Inputs`: first analysis year (default = model start year, calendar years), renewal options toggle (1/0), total GLA, legend, sources, method.
   - `Rent Roll by Year` (first tab): one row per suite with SF, % GLA, lease type, commencement, expiration, options, expiration incl. options, modeled expiration (per toggle), 10 to 11 year rent columns via SUMIFS on the steps tab, notes. Totals: base rent, YoY growth, leased SF at year-end, occupancy %, avg $/SF on year-end leased SF.
   - `Rent PSF by Year`: same grid as rent / SF.
   - `Lease Rollover`: per year, leases expiring, SF, % GLA, cumulative %, rent in the expiring year, share of that year's rent.
   - `Rent Steps`: one row per step (inputs in blue, option steps tinted); year columns compute monthly rent x months in effect that calendar year x options toggle.
   - Contractual rent only: no re-leasing, recoveries, free rent or credit loss unless the user asks. Offer a market re-leasing version as a follow-up.
5. **Verify**: recalculate the workbook and confirm it has zero formula errors, then recompute annual totals independently in Python and confirm they tie to the dollar. Compare the first OM-year contractual total to the OM's potential base rent and explain the gap (vacancy lease-up, re-leasing assumptions).

Use the results for WALT (weighted by Year 1 rent), occupancy, concentration and rollover inputs in scoring.

Save flags and results to `02-analysis/rent-roll-by-year.md`.

### Replacement Cost Check

Compare asking price to estimated replacement cost per unit/SF for the property type and market.

Save financial analysis to `02-analysis/financial-summary.md`.

---

## Phase 4: Owner and Property Research (Skip Trace)

Use web search to research the following. Save findings to `03-skip-trace/`.

Use public business and property records only. Do not look for home addresses, family members, personal phone numbers or anything else about a private individual beyond their business role in this deal. Report what the sources say, with links, and never present an unverified match on a common name as fact.

### Owner/Seller Research
- Search for seller name + entity on state Secretary of State business filings
- Search for seller on LinkedIn
- Search for property address + owner on county assessor/property records
- Search for seller name + litigation, liens, judgments, bankruptcies
- Search for seller's other properties or portfolio

### Property Research
- County assessor records (assessed value, tax history, recent sales)
- Environmental databases (if accessible)
- Zoning verification
- Recent building permits
- Code violations or complaints

### Market Research
- Recent comparable sales in submarket
- Submarket vacancy rates
- Rent comps
- New supply pipeline (planned developments)

### Output Format for Skip Trace

```markdown
## Owner/Seller Profile
- Entity: [name, state of formation, status]
- Principal(s): [names, titles]
- LinkedIn: [link if found]
- Other properties: [list]
- Litigation/liens: [findings or "none found in public search"]

## Property Records
- Assessed value: $X (year)
- Tax history: [trend]
- Last sale: $X (date)
- Permits: [recent activity]

## Items Requiring Paid Services
- [ ] Full background check (recommend: [service])
- [ ] Environmental Phase I
- [ ] Title search
- [ ] UCC lien search
- [ ] Credit report on tenant(s)
```

---

## Phase 5: Refinement Q&A

After initial analysis, present findings and ask the user qualifying questions to refine:

1. "The going-in cap rate calculates to X%. Does that match your read?" (validates extraction)
2. "I assumed [financing terms]. What terms are you actually getting?"
3. "The largest tenant is [name] at [%] of rent, expiring [date]. Do you have intel on renewal likelihood?"
4. "Replacement cost estimate is $X. Does that feel right for this submarket?"
5. "Your target IRR is [X%]. The base case projects [Y%]. Want to adjust assumptions?"
6. "Any planned capex or value-add plays not reflected in the OM?"
7. "Skip trace found [findings]. Anything here you already knew or want to dig into?"
8. "The rent roll flags [abstract vs. OM mismatches]. Which should I treat as confirmed?"

After user responds, recalculate scoring and financials with updated inputs. Log Q&A to `notes.md`.

---

## Phase 6: Diligence Checklist

Generate a prioritized diligence checklist based on the deal's specific risk profile. Save to `04-diligence-checklist/checklist.md`.

### Standard Items (all deals)

- [ ] Title search and commitment
- [ ] Phase I environmental
- [ ] Property condition report / inspection
- [ ] Survey
- [ ] Estoppels from tenants
- [ ] Lease abstracts / full lease review
- [ ] T-12 and T-24 operating statements (actuals, not pro forma)
- [ ] Tax returns for property entity (2-3 years)
- [ ] Insurance loss history (5 years)
- [ ] Rent roll as of [date], certified by seller
- [ ] Verify zoning and permitted uses
- [ ] Review service contracts (assignability, termination)
- [ ] Utility billing history (24 months)

### Conditional Items (add based on deal specifics)

- [ ] Phase II environmental (if Phase I flags concerns)
- [ ] ALTA survey (if boundary or easement questions)
- [ ] Roof/structural inspection (if year built < 2000)
- [ ] Seismic assessment (if applicable geography)
- [ ] Flood zone verification and insurance quote
- [ ] ADA compliance review
- [ ] Franchise agreement review (if franchise tenant)
- [ ] Ground lease review (if ground leased)
- [ ] Resolve each rent roll data flag (amendments, option exercise notices, estoppel confirmation)

---

## Phase 7: Export

### 7A: HTML Artifact (Interactive Deal Report)

Build a self-contained HTML page. If the user has given brand colors and fonts, use those. Otherwise use this default style:

**Default palette (swap for the user's brand):**
- Navy: `#011e48` (headers, primary backgrounds)
- Navy soft: `#224d84` (headline chips, secondary bands)
- Light blue: `#8fc8f3` (headings on navy, chart labels)
- Ice blue: `#cfe0f7` (pills, labels)
- Accent orange: `#f35d0b` (ONE accent per section: target IRR, verdict badge, key stat)
- Body grey: `#716e77` (body text)
- White: `#ffffff` (page ground, text on navy)

**Default typography:**
- Headlines: a bold geometric sans (Poppins 700 or similar)
- Body: the same family at 300 to 400, 16 to 18px
- Tables: medium weight, tabular numerals, right-aligned numbers

**Layout sections:**
1. **Header** with property name, address, date, verdict badge (BUY/WATCH/PASS with color)
2. **Score summary** with 100-point total and 5-category breakdown (visual bars)
3. **Deal snapshot** stat cards (price, cap rate, DSCR, cash-on-cash, price/SF, IRR range)
4. **Financial summary** table (NOI, debt service, cash flow, returns)
5. **Tenancy overview and Rent Roll by Year**: occupancy, WALT, top tenants; a stacked bar chart of annual contractual base rent (base term vs. option periods); the tenant-by-year rent table (sticky tenant column, option-period cells tinted, vacant rows muted, totals plus year-end occupancy and avg $/SF); rollover chart (largest year in the accent color) and table; abstract-vs-OM data flags as pills (Risk / Confirm / Note). Include controls to toggle renewal options on/off and to switch the table between annual rent and $/SF, recomputing in the page from the embedded step data. Totals must match the workbook.
6. **Skip trace findings** (owner profile, property records, flags)
7. **3 Ways It Works / 3 Ways It Dies** (two-column)
8. **Sensitivity grid** (exit cap vs. rent growth, base case cell outlined in the accent color)
9. **Diligence checklist** (interactive checkboxes)
10. **Assumptions used** (numbered, source noted)

**Rules:**
- One accent-color moment per section
- Navy header row on all tables, alternating `#f4f6fa` rows
- Stat cards: big number, small label, white card with subtle shadow
- Every projected figure labeled "Projected" or "Target"
- No em dashes anywhere
- Numbers: compact on stat cards ($4.2M), full in tables ($4,215,000)
- Percentages: one decimal (7.4%)
- Multiples: two decimals + "x" (1.32x)
- Negatives: parentheses in tables
- Never print "N/A" or dashes as filler; omit the row

Where the app supports published pages (artifacts), publish the HTML so the user can reopen and share it; otherwise save it to `05-export/`. If the page can offer file downloads, add a "Download Excel workbook" button for the rent roll workbook; if it cannot, point the user to the file in `02-analysis/`.

### 7B: Word Document (.docx)

Produce a polished Word document with the same content and style (use the docx skill when it is available). Structure:

1. Cover page (property name, address, date, verdict)
2. Executive summary (score, key metrics, recommendation)
3. Deal snapshot table
4. Scoring breakdown (5 categories with explanations)
5. Financial analysis (metrics, scenarios, sensitivity)
6. Tenancy analysis (rent roll by year summary, WALT, rollover, data flags)
7. Skip trace report
8. Strengths and risks
9. Diligence checklist
10. Assumptions and methodology

Save to `05-export/` in the deal folder.

---

## Computational Tools

Use Python for all financial calculations. Key formulas:

```python
# Cap rate
cap_rate = noi / purchase_price

# Debt service (monthly payment * 12)
monthly_rate = annual_rate / 12
n_payments = amort_years * 12
monthly_payment = loan * (monthly_rate * (1 + monthly_rate)**n_payments) / ((1 + monthly_rate)**n_payments - 1)
annual_debt_service = monthly_payment * 12

# DSCR
dscr = noi / annual_debt_service

# Cash-on-cash
equity = purchase_price * (1 - ltv) + closing_costs
year1_cash_flow = noi - annual_debt_service
cash_on_cash = year1_cash_flow / equity

# Debt yield
debt_yield = noi / loan_amount

# IRR: cash flow array is [-equity, cf1, cf2, ..., cfN + net sale proceeds]
# (numpy.irr was removed from NumPy; use numpy_financial, or this bisection if it is not installed)
def irr(cash_flows, lo=-0.99, hi=1.0):
    for _ in range(200):
        mid = (lo + hi) / 2
        npv = sum(cf / (1 + mid) ** t for t, cf in enumerate(cash_flows))
        lo, hi = (mid, hi) if npv > 0 else (lo, mid)
    return mid
```

---

## Working With Other Skills

- Uses the xlsx, docx and pdf skills when they are installed; works without them by writing the same content as Markdown and CSV.
- If the verdict is BUY, the natural next step is an LOI or offer; offer to draft the key terms.

---

## Error Handling

- If a document cannot be parsed, ask the user to paste the key data manually
- If financial data is incomplete, use conservative defaults and flag every assumption
- If web search returns no results for skip trace, note "no public records found" and recommend paid services
- Never fabricate market data; if you cannot find comps, say so
- Always show ranges, never single-point estimates for IRR or returns
- This is analysis support, not investment, legal or tax advice. Say so once in the exported report.
