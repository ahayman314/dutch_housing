Amsterdam Housing Buy vs. Rent — PDF Report Generator Skill
Goal
Build a Claude skill that generates a professional PDF report for a given Amsterdam property listing, analyzing whether to buy or rent over 30 years. The report takes user inputs about a specific listing and produces all calculations, summary tables, and charts found in the source model.![alt text](image.png)

SHEET 1: Amsterdam Home Costs — Cost Calculator
1A. User Inputs (Editable Parameters)
All inputs are provided by the user for a specific listing. Defaults shown in brackets.

Parameter	Variable	Default	Notes
Purchase Price (€)	purchase_price	550,000	Asking / agreed price
Buyer Under 35 & First Home?	under_35_first	"No"	Yes = 0% transfer tax if ≤ €555,000
New-Build Property?	new_build	"No"	Yes = no transfer tax at all
Mortgage Amount (€)	mortgage_amount	550,000	Max 100% of appraised value
Mortgage Interest Rate	interest_rate	4.0%	Current ~4% typical
Mortgage Term (years)	mortgage_term	30	Standard: 30 years
Fixed-Rate Period (years)	fixed_rate_period	10	For early repayment penalty reference
WOZ Value (€)	woz_value	700,000	May differ from purchase price; used for eigenwoningforfait
Marginal Tax Rate	tax_rate	37.5%	37.5% for most buyers (2026 NL rules)
Using Buyer's Agent?	buyers_agent	"Yes"	Recommended in Amsterdam
Using Bank Guarantee?	bank_guarantee	"Yes"	~1% of 10% deposit
Home Price Appreciation (annual)	appreciation	4.0%	Long-term Amsterdam average ~2–4%
Price-to-Rent Ratio	price_to_rent	20	Amsterdam typical: 20–25× annual rent
Rent Increase (annual)	rent_increase	3.0%	Typically tracks inflation (~2–3%)
Stock Market Return (annual)	stock_return	10.0%	Long-term index fund assumption
Maintenance Reserve (annual, % of value)	maintenance_pct	0.2%	Interior upkeep; 1% is conservative rule
Erfpacht Canon (ground lease, monthly)	erfpacht	€200	€0–400+; ~80% of Amsterdam properties
VvE Service Charge (monthly)	vve	€250	€100–400+; apartments only
1B. Derived Monthly Rent
monthly_rent = purchase_price / (price_to_rent * 12)
1C. Buying Costs — Property-Specific
Item	Formula	Notes
Transfer Tax	IF(new_build="Yes", 0, IF(under_35_first="Yes" AND purchase_price<=555000, 0, purchase_price * 0.02))	2% standard; exemptions for under-35 first-time & new-build
Structural Survey	300 (fixed)	€200–400 range; use 300 mid-range
Buyer's Agent	IF(buyers_agent="Yes", purchase_price * 0.015 * 1.21, 0)	1.5% + 21% VAT
Subtotal Property-Specific	Sum of above	
1D. Buying Costs — Transaction & Financing
Item	Amount	Notes
Notary — Deed of Transfer	€1,250	Fixed mid-range estimate
Notary — Mortgage Deed	€750	Fixed mid-range estimate
Kadaster Registration	€135	€90–180 range
Property Appraisal	€625	€500–750 range
Mortgage Advisor Fee	€2,275	€1,800–2,750 range
Bank Guarantee Fee	IF(bank_guarantee="Yes", purchase_price * 0.10 * 0.01, 0)	~1% of the 10% deposit
Subtotal Transaction & Financing	Sum of above	
1E. Total Buying Costs
total_buying_costs = subtotal_property_specific + subtotal_transaction_financing buying_costs_pct = total_buying_costs / purchase_price own_funds_required = total_buying_costs + MAX(purchase_price - mortgage_amount, 0)
1F. Monthly Mortgage Costs
mortgage_payment = -PMT(interest_rate/12, mortgage_term*12, mortgage_amount) # annuity formula mortgage_interest_yr1_monthly = mortgage_amount * interest_rate / 12 mortgage_interest_deduction = -mortgage_interest_yr1_monthly * tax_rate net_mortgage_cost_yr1 = mortgage_payment + mortgage_interest_deduction
1G. Monthly Property Running Costs
Item	Formula
Erfpacht Canon	erfpacht (user input)
VvE Service Charge	vve (user input)
Property Tax & Municipal Levies	1800 / 12 = €150/mo
Home Insurance	€30/mo (fixed)
Eigenwoningforfait (deemed rental value)	woz_value * 0.0035 / 12
Tax Impact of Eigenwoningforfait	eigenwoningforfait * tax_rate
Total Running Costs	erfpacht + vve + property_tax + insurance + eigenwoningforfait_tax_impact
1H. Total Net Monthly Cost (Year 1)
total_monthly_yr1 = net_mortgage_cost_yr1 + total_running_costs total_annual_yr1 = total_monthly_yr1 * 12
1I. Selling Costs
Item	Formula	Notes
Seller's Agent	purchase_price * 0.015 * 1.21	1–2% + 21% VAT
Capital Gains Tax	0	NL does not tax gains on primary residence
Transfer Tax	0	Paid by buyer, not seller
Early Repayment Penalty	TBD	Depends on lender terms
Total Selling Costs	Seller's agent only	
As % of Sale Price	total_selling / purchase_price	~1.8%
1J. Due Diligence Checklist (display in report)
Include a checklist table with these items (user fills in status):

Erfpacht Type: Perpetual / Temporary
Erfpacht Revision Date
Erfpacht Buyout Status: Bought off / Annual / Perpetual
VvE Active MJOP? Yes / No
VvE Reserve Fund Adequate? Yes / No
Energy Label: A–G
WOZ Value vs. Asking Price
Year of Construction
Building Type: Apartment / House
SHEET 2: 30-Year Buy vs. Rent Analysis
2A. Key Assumptions Block
These feed from Sheet 1 or are set directly:

Assumption	Source/Value
Purchase Price	purchase_price
Mortgage Amount	mortgage_amount
Interest Rate	interest_rate
Mortgage Term	mortgage_term (30)
Home Appreciation	appreciation
Price-to-Rent Ratio	price_to_rent
Monthly Rent (from ratio)	purchase_price / (price_to_rent * 12)
Rent Increase (annual)	rent_increase
Stock Market Return	stock_return
Maintenance (% of value/yr)	maintenance_pct
Total Buying Costs / Initial Cash Outlay	total_buying_costs (from Sheet 1)
Selling Costs (% of sale)	1.815% (fixed, = selling_costs / purchase_price)
Monthly Running Costs (yr 1)	erfpacht + vve + property_tax + insurance (before eigenwoningforfait, use €750 base)
Mortgage Payment (annuity)	-PMT(interest_rate/12, mortgage_term*12, mortgage_amount)
Marginal Tax Rate	tax_rate
2B. Homeowner Scenario — Year-by-Year Table (Year 0–30)
For each year n from 0 to 30, compute:

Column	Formula
Home Value	Year 0: purchase_price; Year n: home_value[n-1] * (1 + appreciation)
Mortgage Balance	Year 0: mortgage_amount; Year n: IF(n >= mortgage_term, 0, PMT * (1 - (1 + r/12)^(-(mortgage_term - n)*12)) / (r/12)) where r = interest_rate, PMT = mortgage_payment
Home Equity	home_value[n] - mortgage_balance[n]
Interest (pre-tax)	Year 0: 0; Year n: mortgage_balance[n-1] * interest_rate
Tax Deduction	Year 0: 0; Year n: -mortgage_balance[n-1] * interest_rate * tax_rate
Principal Repaid	Year 0: 0; Year n: mortgage_balance[n-1] - mortgage_balance[n]
Running + Maintenance	Year 0: 0; Year n: 12 * monthly_running_costs * (1 + appreciation)^(n-1) + home_value[n-1] * maintenance_pct
Owner Yearly Cost	interest + tax_deduction + principal_repaid + running_maintenance
Cash Burned	Year 0: total_buying_costs; Year n: cash_burned[n-1] + owner_yearly_cost[n]
Owner Monthly Cost	owner_yearly_cost / 12
Net Wealth (Buy)	home_equity - home_value * selling_costs_pct - cash_burned
2C. Renter Scenario — Year-by-Year Table (Year 0–30)
Column	Formula
Rent Paid (cumulative)	Year 0: 0; Year n: rent_paid[n-1] + 12 * monthly_rent * (1 + rent_increase)^(n-1)
Renter Yearly Cost	rent_paid[n] - rent_paid[n-1]
Renter Monthly Cost	renter_yearly_cost / 12
Stock Portfolio	Year 0: total_buying_costs (same starting capital); Year n: portfolio[n-1] * (1 + stock_return) + MAX(0, owner_yearly_cost[n] - renter_yearly_cost[n]) * (1 + stock_return/2) — i.e., the renter invests any surplus (when buying costs more than renting) at mid-year
Net Wealth (Rent)	stock_portfolio - rent_paid
Surplus to Renter	owner_yearly_cost - renter_yearly_cost (positive = buying costs more)
2D. Breakeven Calculation
The breakeven is the month when Net Wealth (Buy) first exceeds Net Wealth (Rent). Use linear interpolation:

idx = count of years where Net_Wealth_Buy <= Net_Wealth_Rent prev_buy = Net_Wealth_Buy[idx-1], curr_buy = Net_Wealth_Buy[idx] prev_rent = Net_Wealth_Rent[idx-1], curr_rent = Net_Wealth_Rent[idx] breakeven_months = (idx-1)*12 + 12 * ((prev_rent - prev_buy) / ((curr_buy - prev_buy) - (curr_rent - prev_rent)))
Round to nearest integer.

2E. Scenario A Results — "Starting with €X buying costs"
Both homeowner and renter start with the same initial cash (= total buying costs).

Metric	Formula
HOMEOWNER	
Home Value at Year 30	home_value[30]
Mortgage Balance	mortgage_balance[30] (should be 0)
Home Equity	home_equity[30]
Total Cash Burned (net tax)	cash_burned[30]
NET WEALTH — HOMEOWNER	net_wealth_buy[30]
RENTER	
Total Rent Paid	rent_paid[30]
Stock Portfolio	stock_portfolio[30]
NET WEALTH — RENTER	net_wealth_rent[30]
Breakeven	breakeven_months months
2F. Scenario B Results — "Best use of €550k in cash?"
This compares three strategies for someone with the full purchase price in cash:

Cash Buyer
Year 0: home_value[0] * (1 - selling_costs_pct) Year n: home_value[n] * (1 - selling_costs_pct) + (prev_total - home_value[n-1]*(1-selling_costs_pct)) * (1 + stock_return) + 12 * mortgage_payment * (1 + stock_return/2)
The cash buyer owns the home outright (no mortgage) and invests what would have been mortgage payments into stocks.

Leveraged Buyer + Stocks
Net Wealth = Net_Wealth_Buy[n] + stock_523k_portfolio[n]
Where the stock_523k_portfolio is (purchase_price - total_buying_costs) invested at stock_return with pure compounding:

Year 0: purchase_price - total_buying_costs Year n: portfolio[n-1] * (1 + stock_return)
Pure Investor (Rent + Invest Everything)
Net Wealth = purchase_price * (1 + stock_return)^n - rent_paid[n]
Invests the entire purchase price in stocks and pays rent.

CHARTS TO GENERATE
Chart 1: "Net Wealth Over 30 Years: Buy vs. Rent"
Type: Line chart
X-axis: Year (0–30)
Series 1: Net Wealth (Buy) — from column M/Z
Series 2: Net Wealth (Rent) — from column S/AA
Key feature: Lines cross at the breakeven point. Buy starts negative (buying costs), Rent starts positive (invested buying costs). Over time Buy overtakes Rent.
Highlight: Mark the crossover / breakeven point
Chart 2: "I Have €550k — Best Use of Capital Over 30 Years"
Type: Line chart
X-axis: Year (0–30)
Series 1: Cash Buyer (column U)
Series 2: Leveraged Buyer + Stocks (column V)
Series 3: Pure Investor (column W)
Key feature: Shows that leveraged buying + investing the remainder dramatically outperforms due to leverage amplifying returns when stock_return > interest_rate.
Additional Charts to Consider for the PDF:
Monthly cost comparison (Owner vs. Renter) over 30 years (columns L vs Q)
Home equity buildup vs. mortgage balance over time (columns C, D, E)
Cumulative cash burned (Buy) vs cumulative rent paid (columns J vs O)
PDF REPORT STRUCTURE
Page 1: Property Overview & Key Inputs
Property address / listing details (user-provided)
All key assumptions in a clean table
Due diligence checklist
Page 2: Buying Costs Breakdown
Property-specific costs table
Transaction & financing costs table
Total buying costs and own funds required
Monthly cost breakdown (mortgage net of tax + running costs)
Selling costs estimate
Page 3: Scenario A — Buy vs. Rent (Same Starting Capital)
Summary box: Homeowner net wealth vs. Renter net wealth at Year 30
Breakeven: X months (Y years, Z months)
Chart 1: Net Wealth Buy vs. Rent over 30 years
Monthly cost comparison chart (Owner vs. Renter)
Page 4: Scenario B — Best Use of €X (Full Cash Available)
Summary box: Cash Buyer vs. Leveraged Buyer + Stocks vs. Pure Investor
Chart 2: Three-strategy capital comparison
Key insight text about leverage effect
Page 5: Detailed Year-by-Year Tables
Homeowner table (Home Value, Mortgage Balance, Equity, Costs, Net Wealth)
Renter table (Rent Paid, Stock Portfolio, Net Wealth)
Page 6: Sensitivity Analysis (optional but recommended)
Vary appreciation rate (2%, 3%, 4%, 5%, 6%) — show breakeven for each
Vary stock market return (6%, 8%, 10%, 12%) — show final net wealth comparison
Vary interest rate — impact on monthly costs and breakeven
FORMATTING NOTES
All currency in € with thousands separator (€550,000)
Percentages to 1 decimal (4.0%, 37.5%)
Negative values in parentheses: (€802,080)
Color coding: Blue text for user-editable inputs, green/dark for calculated values, red/orange for warnings
The model is Netherlands-specific: uses Dutch tax rules (hypotheekrenteaftrek / mortgage interest deduction, eigenwoningforfait, overdrachtsbelasting / transfer tax, etc.)
KEY DUTCH HOUSING TERMS (for report labels)
Overdrachtsbelasting: Transfer tax (2% standard, 0% exemptions)
Hypotheekrenteaftrek: Mortgage interest deduction (deductible at marginal tax rate)
Eigenwoningforfait: Deemed rental value (0.35% of WOZ value added to taxable income)
Erfpacht: Ground lease (common in Amsterdam, ~80% of properties)
VvE: Owners' association (mandatory for apartments)
WOZ-waarde: Government-assessed property value (basis for eigenwoningforfait)
Bouwkundige keuring: Structural survey
Aankoopmakelaar / Verkoopmakelaar: Buyer's / Seller's agent
MJOP: Multi-year maintenance plan (for VvE)
Kadaster: Land registry