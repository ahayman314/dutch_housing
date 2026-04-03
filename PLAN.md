# Amsterdam Housing Report — Implementation & Verification Plan

## Reference Numbers (from Excel images)

These are the ground-truth values extracted from the Excel screenshots.
All verification checkpoints must match these exactly (or within rounding).

### Inputs used in Excel (default scenario)
| Parameter | Value |
|-----------|-------|
| Purchase Price | €550,000 |
| Under 35 & First Home | Yes |
| New-Build | No |
| Mortgage Amount | €550,000 |
| Interest Rate | 4.44% *(image 4 assumptions block)* |
| Mortgage Term | 30 years |
| Fixed-Rate Period | 10 years |
| WOZ Value | €700,000 |
| Marginal Tax Rate | 37.5% |
| Buyer's Agent | Yes |
| Bank Guarantee | Yes |
| Home Appreciation | 4.0% |
| Price-to-Rent Ratio | 20 |
| Rent Increase | 3.0% |
| Stock Market Return | 10.0% |
| Maintenance Reserve | 0.2% of value/yr |
| Erfpacht Canon | €200/mo |
| VvE Service Charge | €250/mo |

### Key output targets (image 5)
| Metric | Expected Value |
|--------|---------------|
| Total Buying Costs (initial cash outlay) | **€34,868** |
| NET WEALTH — HOMEOWNER at Year 30 | **€354,857** |
| NET WEALTH — RENTER at Year 30 | **(€802,080)** |
| Breakeven | **62 months** |

### Intermediate targets (images 1–4)
| Metric | Expected Value | Source |
|--------|---------------|--------|
| Transfer Tax (under-35 exemption, ≤€555k) | €0 | Image 1 |
| Buyer's Agent Cost | €550,000 × 1.5% × 1.21 = **€9,982.50** | Image 1 |
| Structural Survey | **€300** | Image 1 |
| Subtotal Property-Specific | **~€10,283** | Image 2 |
| Notary Deed of Transfer | **€1,250** | Image 2 |
| Notary Mortgage Deed | **€750** | Image 2 |
| Kadaster | **€135** | Image 2 |
| Appraisal | **€625** | Image 2 |
| Mortgage Advisor | **€2,275** | Image 2 |
| Bank Guarantee Fee | €550,000 × 10% × 1% = **€550** | Image 2 |
| Subtotal Transaction & Financing | **~€5,585** | Image 2 |
| Estimated Selling Costs | **~€9,983** | Image 3 |
| Monthly Running Costs (yr 1, base) | **€750** | Images 2–3 |
| Mortgage Payment (annuity, gross) | **~€2,749** | Image 4 |
| Total Net Monthly Cost (Year 1) | **~€2,849** | Image 3 |

> **Note**: Some intermediate values are partially obscured in the images. Where uncertain,
> the value is marked with `~`. Verify these against the Excel file directly once the
> script is producing output.

---

## Technology Stack

| Component | Library | Reason |
|-----------|---------|--------|
| Calculations | Pure Python (stdlib) | No dependencies needed; easier to audit |
| Charts | `matplotlib` | Standard, precise control over annotations |
| PDF | `reportlab` | Professional tables, multi-page layout, no browser needed |
| CLI interface | `argparse` | Accept JSON file or individual flags |
| Testing | `pytest` | Assert calculated values against reference targets |

```
pip install matplotlib reportlab pytest
```

---

## File Structure

```
housing_reports/
├── PLAN.md                    # This file
├── initial_spec.md
├── image_1.png ... image_5.png
│
├── src/
│   ├── models.py              # Input/output dataclasses
│   ├── calculations.py        # All financial math (Sheet 1 + Sheet 2)
│   ├── charts.py              # matplotlib chart generators
│   └── pdf_builder.py         # reportlab PDF assembly
│
├── housing_report.py          # Main entry point (CLI)
├── requirements.txt
│
├── tests/
│   ├── test_calculations.py   # Unit tests vs. reference numbers
│   └── test_charts.py         # Smoke tests (charts render without error)
│
└── housing_report_skill.md    # Claude skill definition
```

---

## Stage 1 — Project Setup

**Goal**: Runnable skeleton; script accepts inputs and prints them back.

### Tasks
- [ ] Create `requirements.txt` with `matplotlib`, `reportlab`, `pytest`
- [ ] Create `src/models.py` with `ReportInputs` and `ReportOutputs` dataclasses
- [ ] Create `housing_report.py` CLI entry point that reads a JSON input file and prints parsed inputs
- [ ] Create `tests/` directory with a placeholder test

### Verification
- Run `python housing_report.py --help` — no errors
- Run with a default JSON input — prints all 18 input fields correctly

---

## Stage 2 — Sheet 1: Buying Costs (Sections 1C–1E)

**Goal**: Calculate all one-time purchase costs.

### Tasks
- [ ] Implement `compute_buying_costs(inputs)` in `calculations.py`
  - Transfer tax: `0` if new_build or (under_35_first and price ≤ €555,000); else `price × 2%`
  - Structural survey: fixed €300
  - Buyer's agent: `price × 1.5% × 1.21` if yes, else 0
  - Subtotal property-specific
  - Fixed transaction costs: notary deed €1,250, mortgage deed €750, kadaster €135, appraisal €625, advisor €2,275
  - Bank guarantee: `price × 10% × 1%` if yes
  - Subtotal transaction & financing
  - `total_buying_costs = prop_specific + transaction`
  - `buying_costs_pct = total / price`
  - `own_funds_required = total + max(price - mortgage, 0)`

### Verification checkpoint
```
inputs: purchase_price=550000, under_35_first=True, new_build=False,
        mortgage_amount=550000, buyers_agent=True, bank_guarantee=True

expected:
  transfer_tax            = €0
  buyers_agent_cost       = €9,982.50
  structural_survey       = €300.00
  subtotal_prop_specific  ≈ €10,282.50
  bank_guarantee_fee      = €550.00
  subtotal_transaction    ≈ €5,585.00
  total_buying_costs      ≈ €34,868       ← IMAGE 5 TARGET
  own_funds_required      ≈ €34,868       (mortgage = full price, no gap)
```

---

## Stage 3 — Sheet 1: Monthly Costs (Sections 1F–1H)

**Goal**: Calculate year-1 monthly mortgage and running costs.

### Tasks
- [ ] Implement `compute_monthly_costs(inputs, buying_costs)` in `calculations.py`
  - `mortgage_payment = -PMT(rate/12, term*12, principal)` — use the standard annuity formula:
    `P × r/12 / (1 - (1 + r/12)^(-n×12))`
  - `mortgage_interest_yr1_monthly = principal × rate / 12`
  - `mortgage_interest_deduction = -interest_yr1_monthly × tax_rate`
  - `net_mortgage_cost_yr1 = mortgage_payment + mortgage_interest_deduction`
  - Running costs:
    - erfpacht (input)
    - vve (input)
    - property_tax: `1800 / 12 = €150/mo`
    - home_insurance: fixed `€30/mo`
    - eigenwoningforfait: `woz_value × 0.0035 / 12`
    - eigenwoningforfait_tax_impact: `eigenwoningforfait × tax_rate`
  - `total_running_costs = erfpacht + vve + property_tax + insurance + ewf_tax_impact`
  - `total_monthly_yr1 = net_mortgage_cost_yr1 + total_running_costs`

### Verification checkpoint
```
inputs: mortgage=550000, rate=4.44%, term=30, tax_rate=37.5%,
        woz=700000, erfpacht=200, vve=250

expected:
  mortgage_payment (gross)    ≈ €2,749/mo    ← image 4 row
  eigenwoningforfait          = 700000×0.0035/12 ≈ €204.17/mo
  ewf_tax_impact              ≈ €204.17 × 37.5% ≈ €76.56/mo
  total_running_costs         ≈ €200+€250+€150+€30+€76.56 = €706.56/mo
  total_monthly_yr1           ≈ €2,849/mo    ← IMAGE 3 TARGET
```

---

## Stage 4 — Sheet 1: Selling Costs (Section 1I)

**Goal**: Estimate exit costs.

### Tasks
- [ ] Implement `compute_selling_costs(inputs)` in `calculations.py`
  - Seller's agent: `price × 1.5% × 1.21`
  - Capital gains tax: 0 (NL primary residence)
  - Transfer tax (seller): 0
  - Total selling costs = seller's agent only
  - `selling_costs_pct = total / price` → should be ≈ 1.815%

### Verification checkpoint
```
expected:
  sellers_agent       = 550000 × 1.5% × 1.21 = €9,982.50  ← IMAGE 3 TARGET
  selling_costs_pct   ≈ 1.815%
```

---

## Stage 5 — Sheet 2: Homeowner Year-by-Year Table (Section 2B)

**Goal**: 31-row table (year 0–30) for the homeowner scenario.

### Tasks
- [ ] Implement `compute_homeowner_table(inputs, buying_costs, monthly_costs)` in `calculations.py`
- [ ] For each year n = 0..30:
  - `home_value[0] = purchase_price`; `home_value[n] = home_value[n-1] × (1 + appreciation)`
  - `mortgage_balance[0] = mortgage_amount`
  - `mortgage_balance[n] = PMT × (1 - (1 + r/12)^(-(term-n)×12)) / (r/12)` for n < term; else 0
    where `r = interest_rate`, `PMT = mortgage_payment`
  - `home_equity[n] = home_value[n] - mortgage_balance[n]`
  - `interest_pretax[n] = mortgage_balance[n-1] × interest_rate` (0 for n=0)
  - `tax_deduction[n] = -interest_pretax[n] × tax_rate` (negative = benefit)
  - `principal_repaid[n] = mortgage_balance[n-1] - mortgage_balance[n]`
  - `running_maintenance[n] = 12 × monthly_running_base × (1+appreciation)^(n-1) + home_value[n-1] × maintenance_pct`
    where `monthly_running_base = erfpacht + vve + property_tax + insurance` (€750 base, no eigenwoningforfait)
  - `owner_yearly_cost[n] = interest_pretax + tax_deduction + principal_repaid + running_maintenance`
  - `cash_burned[0] = total_buying_costs`; `cash_burned[n] = cash_burned[n-1] + owner_yearly_cost[n]`
  - `net_wealth_buy[n] = home_equity[n] - home_value[n] × selling_costs_pct - cash_burned[n]`

### Verification checkpoint
```
Year 0:
  home_value       = €550,000
  mortgage_balance = €550,000
  home_equity      = €0
  cash_burned      = €34,868
  net_wealth_buy   = €0 - €550,000×1.815% - €34,868 = ≈ -€44,851

Year 30:
  home_value       ≈ €1,702,654  ← IMAGE 5 TARGET
  mortgage_balance = €0
  home_equity      ≈ €1,702,654
  net_wealth_buy   ≈ €354,857    ← IMAGE 5 TARGET
```

---

## Stage 6 — Sheet 2: Renter Year-by-Year Table (Section 2C)

**Goal**: 31-row renter table with stock portfolio compounding.

### Tasks
- [ ] Implement `compute_renter_table(inputs, buying_costs, homeowner_table)` in `calculations.py`
- [ ] For each year n = 0..30:
  - `monthly_rent = purchase_price / (price_to_rent × 12)`
  - `renter_yearly_cost[n] = 12 × monthly_rent × (1 + rent_increase)^(n-1)` (0 for n=0)
  - `rent_paid[n] = rent_paid[n-1] + renter_yearly_cost[n]`
  - `surplus[n] = owner_yearly_cost[n] - renter_yearly_cost[n]` (positive = buying costs more)
  - `stock_portfolio[0] = total_buying_costs`
  - `stock_portfolio[n] = portfolio[n-1] × (1 + stock_return) + max(0, surplus[n]) × (1 + stock_return/2)`
  - `net_wealth_rent[n] = stock_portfolio[n] - rent_paid[n]`

### Verification checkpoint
```
Year 0:
  monthly_rent         = 550000 / (20×12) = €2,291.67/mo
  stock_portfolio[0]   = €34,868  (same starting capital as buyer)
  rent_paid[0]         = €0
  net_wealth_rent[0]   = €34,868

Year 30:
  net_wealth_rent      ≈ (€802,080)   ← IMAGE 5 TARGET (negative)
  rent_paid[30]        = accumulated rent over 30 years
```

---

## Stage 7 — Breakeven Calculation (Section 2D)

**Goal**: Find the month when net_wealth_buy first exceeds net_wealth_rent.

### Tasks
- [ ] Implement `compute_breakeven(homeowner_table, renter_table)` using linear interpolation:
  ```python
  # Find first year where buy overtakes rent
  for n in range(1, 31):
      if net_wealth_buy[n] > net_wealth_rent[n]:
          prev_gap = net_wealth_rent[n-1] - net_wealth_buy[n-1]
          curr_gap = net_wealth_buy[n] - net_wealth_rent[n]
          frac = prev_gap / (prev_gap + curr_gap)
          breakeven_months = round((n-1)*12 + frac*12)
          break
  ```

### Verification checkpoint
```
expected: breakeven_months = 62    ← IMAGE 5 TARGET
          breakeven_years  = 5 years, 2 months
```

---

## Stage 8 — Scenario B (Section 2F)

**Goal**: Three-strategy comparison for someone with the full purchase price in cash.

### Tasks
- [ ] Implement `compute_scenario_b(inputs, buying_costs, homeowner_table, renter_table)`:
  - **Cash Buyer**: No mortgage; invests annual mortgage-payment-equivalent into stocks
    - `cash_buyer[0] = home_value[0] × (1 - selling_costs_pct)`
    - `cash_buyer[n] = home_value[n] × (1 - selling_costs_pct) + accumulated_invested_pmts[n]`
    - where `accumulated_invested_pmts` grows by reinvesting `12 × mortgage_payment` each year
  - **Leveraged Buyer + Stocks**:
    - `stock_portfolio_extra[0] = purchase_price - total_buying_costs`
    - `stock_portfolio_extra[n] = portfolio[n-1] × (1 + stock_return)` (pure compounding, no additions)
    - `leveraged_buyer[n] = net_wealth_buy[n] + stock_portfolio_extra[n]`
  - **Pure Investor** (rent + invest everything):
    - `pure_investor[n] = purchase_price × (1 + stock_return)^n - rent_paid[n]`

---

## Stage 9 — Charts

**Goal**: Two production-quality line charts saved as PNG, embedded in PDF.

### Chart 1: Net Wealth Over 30 Years — Buy vs. Rent
- [ ] X-axis: Year 0–30; Y-axis: Net Wealth in €M
- [ ] Series 1: Net Wealth (Buy) — blue line
- [ ] Series 2: Net Wealth (Rent) — orange/red line
- [ ] Mark crossover point with a vertical dashed line + annotation ("Breakeven: 62 months")
- [ ] Both lines start diverged at year 0 (buy deeply negative, rent positive)

### Chart 2: Best Use of €550k Over 30 Years
- [ ] X-axis: Year 0–30; Y-axis: Net Wealth in €M
- [ ] Series 1: Cash Buyer — green
- [ ] Series 2: Leveraged Buyer + Stocks — blue (should dominate long-term)
- [ ] Series 3: Pure Investor — orange
- [ ] Legend in top-left

### Verification
- Charts must render without error
- Y-axis ranges must be consistent with image 5 (buy vs rent chart shows range approx −€1.5M to €2M)
- Leveraged Buyer line must finish highest in Chart 2

---

## Stage 10 — PDF Assembly (6 pages)

**Goal**: A professional PDF matching the Excel output structure.

### Page 1 — Property Overview & Key Inputs
- [ ] Report title: "Amsterdam Housing Purchase — Buy vs. Rent Analysis"
- [ ] Property address / listing details (user-provided string)
- [ ] Two-column inputs table (all 18 parameters, formatted with € and %)
- [ ] Due diligence checklist (9 items from spec Section 1J, with Status / Why It Matters columns)

### Page 2 — Buying Costs Breakdown
- [ ] Section 1C: Property-specific costs table
- [ ] Section 1D: Transaction & financing costs table
- [ ] Totals box: total buying costs, buying costs as % of price, own funds required
- [ ] Section 1F–1H: Monthly cost breakdown (mortgage gross, tax deduction, running costs, total net)
- [ ] Section 1I: Selling costs estimate

### Page 3 — Scenario A: Buy vs. Rent (Same Starting Capital)
- [ ] Summary box (2-column): Homeowner Net Wealth vs. Renter Net Wealth at Year 30
- [ ] Breakeven callout (large text): "62 months (5 years, 2 months)"
- [ ] Chart 1: Net Wealth Buy vs. Rent (full width)
- [ ] Monthly cost comparison table (owner vs. renter, year 1, year 5, year 10, year 20, year 30)

### Page 4 — Scenario B: Best Use of Capital
- [ ] Summary box (3-column): Cash Buyer / Leveraged Buyer+Stocks / Pure Investor at Year 30
- [ ] Chart 2: Three-strategy capital comparison (full width)
- [ ] Key insight paragraph on leverage effect (stock_return > interest_rate amplification)

### Page 5 — Detailed Year-by-Year Tables
- [ ] Homeowner table: Year, Home Value, Mortgage Balance, Home Equity, Interest, Tax Deduction, Principal Repaid, Running+Maint., Cash Burned, Net Wealth
- [ ] Renter table: Year, Monthly Rent, Rent Paid (cumul.), Stock Portfolio, Net Wealth, Surplus to Renter

### Page 6 — Sensitivity Analysis
- [ ] Vary appreciation (2%, 3%, 4%, 5%, 6%) → breakeven month for each
- [ ] Vary stock return (6%, 8%, 10%, 12%) → Year 30 net wealth (buy) and (rent) for each
- [ ] Vary interest rate (3%, 3.5%, 4%, 4.44%, 5%, 5.5%) → monthly cost and breakeven for each
- [ ] Formatted as three small tables

---

## Stage 11 — CLI Entry Point & Skill Definition

### `housing_report.py`
- [ ] Accept `--input <json_file>` or `--input-json '<json_string>'`
- [ ] Accept `--output <pdf_path>` (default: `report_<address>_<date>.pdf`)
- [ ] Print summary to stdout on completion:
  ```
  Report generated: report_amsterdam_2026-04-03.pdf
  ─────────────────────────────────────────────────
  Total Buying Costs:        €34,868
  Total Net Monthly (Yr 1):  €2,849
  Breakeven:                 62 months
  Net Wealth Buy (Yr 30):    €354,857
  Net Wealth Rent (Yr 30):   (€802,080)
  ```

### `housing_report_skill.md`
- [ ] Skill name: `housing-report`
- [ ] Prompt template that asks Claude to:
  1. Collect inputs from user (or parse a listing description)
  2. Build the JSON input file
  3. Run `python housing_report.py --input-json '...' --output report.pdf`
  4. Report key metrics back to the user

---

## Stage 12 — Tests & Verification

### Unit tests (`tests/test_calculations.py`)

```python
# Reference inputs matching the Excel default scenario
REFERENCE_INPUTS = {
    "purchase_price": 550_000,
    "under_35_first": True,
    "new_build": False,
    "mortgage_amount": 550_000,
    "interest_rate": 0.0444,        # 4.44%
    "mortgage_term": 30,
    "woz_value": 700_000,
    "tax_rate": 0.375,
    "buyers_agent": True,
    "bank_guarantee": True,
    "appreciation": 0.04,
    "price_to_rent": 20,
    "rent_increase": 0.03,
    "stock_return": 0.10,
    "maintenance_pct": 0.002,
    "erfpacht": 200,
    "vve": 250,
}
```

#### Checkpoint A — Buying costs
```python
def test_buying_costs():
    r = compute_buying_costs(REFERENCE_INPUTS)
    assert r.transfer_tax == 0                        # under-35 exemption
    assert r.buyers_agent_cost == pytest.approx(9982.50, rel=1e-3)
    assert r.structural_survey == 300
    assert r.bank_guarantee_fee == pytest.approx(550.00, rel=1e-3)
    assert r.total_buying_costs == pytest.approx(34_868, rel=1e-2)   # IMAGE 5
```

#### Checkpoint B — Monthly costs
```python
def test_monthly_costs():
    r = compute_monthly_costs(REFERENCE_INPUTS, buying_costs)
    assert r.mortgage_payment == pytest.approx(2_749, rel=1e-2)      # IMAGE 4
    assert r.total_monthly_yr1 == pytest.approx(2_849, rel=1e-2)     # IMAGE 3
```

#### Checkpoint C — Homeowner table
```python
def test_homeowner_table_year30():
    tbl = compute_homeowner_table(...)
    assert tbl[30].home_value    == pytest.approx(1_702_654, rel=1e-2)  # IMAGE 5
    assert tbl[30].net_wealth    == pytest.approx(354_857, rel=1e-2)    # IMAGE 5
```

#### Checkpoint D — Renter table
```python
def test_renter_table_year30():
    tbl = compute_renter_table(...)
    assert tbl[30].net_wealth == pytest.approx(-802_080, rel=1e-2)      # IMAGE 5
```

#### Checkpoint E — Breakeven
```python
def test_breakeven():
    months = compute_breakeven(homeowner_table, renter_table)
    assert months == 62                                                  # IMAGE 5
```

#### Checkpoint F — Selling costs
```python
def test_selling_costs():
    r = compute_selling_costs(REFERENCE_INPUTS)
    assert r.sellers_agent == pytest.approx(9_982.50, rel=1e-3)        # IMAGE 3
    assert r.selling_costs_pct == pytest.approx(0.01815, rel=1e-2)
```

### Integration test
- [ ] Run full pipeline with reference inputs → assert PDF is created and > 0 bytes
- [ ] Spot-check printed summary output matches all 5 key targets

### Manual visual verification
- [ ] Open generated PDF; compare Page 2 cost tables against images 1–3
- [ ] Compare Page 3 chart shape against image 5 (buy starts ~-€44k, crosses rent at ~62 months)
- [ ] Compare Page 5 year-by-year table rows against image 4 (first 10 rows visible)
- [ ] Check year 30 final row matches image 5 summary numbers exactly

---

## Implementation Order & Dependencies

```
Stage 1  (setup)
    ↓
Stage 2  (buying costs)      ← Checkpoint A
    ↓
Stage 3  (monthly costs)     ← Checkpoint B + F
    ↓
Stage 4  (selling costs)
    ↓
Stage 5  (homeowner table)   ← Checkpoint C
    ↓
Stage 6  (renter table)      ← Checkpoint D
    ↓
Stage 7  (breakeven)         ← Checkpoint E
    ↓
Stage 8  (scenario B)
    ↓
Stage 9  (charts)
    ↓
Stage 10 (PDF assembly)
    ↓
Stage 11 (CLI + skill def)
    ↓
Stage 12 (tests — run throughout, finalize here)
```

Each stage should pass its verification checkpoint before the next begins.
Stages 2–7 are the critical path; stages 8–11 can be partially parallelized once stage 7 is verified.
