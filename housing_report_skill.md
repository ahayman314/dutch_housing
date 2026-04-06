# /housing-report

Generate a professional 6-page PDF report analyzing whether to buy or rent a specific Amsterdam property over 30 years.

## What this skill does

1. Collects property and financial inputs from the user (or parses a listing description)
2. Runs all Dutch housing cost calculations (overdrachtsbelasting, hypotheekrenteaftrek, eigenwoningforfait, erfpacht, VvE, etc.)
3. Produces a PDF with buying costs breakdown, 30-year buy vs. rent comparison, charts, year-by-year tables, and sensitivity analysis

## Usage

```
/housing-report
```

Optionally pass a JSON input directly:
```
/housing-report {"purchase_price": 650000, "interest_rate": 0.042, "address": "Prinsengracht 123"}
```

---

## Instructions for Claude

When this skill is invoked:

### Step 1 — Collect inputs

If the user provided a JSON argument, parse it and skip to Step 2. Otherwise, ask for the inputs below. Group them into two messages to avoid overwhelming the user.

**Message 1 — Property & mortgage (required):**
- Property address or description (for the report header)
- Purchase price (€)
- Mortgage amount (€) — usually same as purchase price
- Mortgage interest rate (%) — current ~4%
- WOZ value (€) — government-assessed value, may differ from purchase price
- Buyer under 35 and first home? (Yes/No) — affects transfer tax
- New-build property? (Yes/No)

**Message 2 — Assumptions (show defaults, let user confirm or change):**
| Parameter | Default | Description |
|-----------|---------|-------------|
| Erfpacht Canon | €200/mo | Ground lease; €0 if bought off |
| VvE Service Charge | €250/mo | Owners' association; €0 for houses |
| Home Appreciation | 4.0% | Long-term Amsterdam average |
| Price-to-Rent Ratio | 18 | Use 18–25× depending on neighbourhood |
| Stock Market Return | 10.0% | Long-term index fund assumption |
| Marginal Tax Rate | 37.5% | Use 49.5% if income > €75k |
| Using Buyer's Agent? | Yes | Recommended in Amsterdam |
| Using Bank Guarantee? | Yes | ~1% of deposit |

If the user says "use defaults" or "looks good", proceed immediately.

### Step 2 — Build the JSON input

Construct a JSON object from the collected values. Any parameter not provided uses the default from `ReportInputs` in `src/models.py`.

```json
{
  "address": "<address>",
  "purchase_price": <number>,
  "mortgage_amount": <number>,
  "interest_rate": <decimal>,
  "woz_value": <number>,
  "under_35_first": <true|false>,
  "new_build": <false|true>,
  "erfpacht": <number>,
  "vve": <number>,
  "appreciation": <decimal>,
  "price_to_rent": <number>,
  "stock_return": <decimal>,
  "tax_rate": <decimal>,
  "buyers_agent": <true|false>,
  "bank_guarantee": <true|false>
}
```

### Step 3 — Run the report

```bash
cd C:/Users/andre/repos/housing_reports
python housing_report.py --input-json '<json>' --output "report_<address>_<date>.pdf"
```

### Step 4 — Report back to the user

After the script completes, share:
1. The PDF file path
2. The key summary metrics printed by the script:
   - Total one-time buying costs
   - Total net monthly cost (Year 1)
   - Breakeven (months from purchase)
   - Net wealth — Buy at Year 30
   - Net wealth — Rent at Year 30
3. One sentence of plain-language interpretation, e.g.:
   *"At these assumptions, buying breaks even after X months and leaves you €Y better off than renting after 30 years."*

---

## Dutch housing glossary (for explaining terms to the user)

| Dutch term | English | Notes |
|-----------|---------|-------|
| Overdrachtsbelasting | Transfer tax | 2% standard; 0% under-35 first home ≤€555k; 0% new-build |
| Hypotheekrenteaftrek | Mortgage interest deduction | Deductible at marginal tax rate |
| Eigenwoningforfait | Deemed rental value | 0.35% of WOZ added to taxable income |
| Erfpacht | Ground lease | ~80% of Amsterdam; can have step-up at revision |
| VvE | Owners' association | Mandatory for apartments; check MJOP & reserve fund |
| WOZ-waarde | Government assessed value | Basis for eigenwoningforfait; may differ from sale price |
| Bouwkundige keuring | Structural survey | Recommended for pre-1980 properties |
| Aankoopmakelaar | Buyer's agent | 1–2% + VAT; strongly recommended in Amsterdam |
| MJOP | Multi-year maintenance plan | Required for healthy VvE |
| Kadaster | Land registry | Registers ownership and mortgage |
