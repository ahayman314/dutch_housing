"""
All financial calculations for the Amsterdam housing report.
Implements Sheet 1 (cost calculator) and Sheet 2 (30-year analysis).
"""
import math
from .models import (
    ReportInputs, BuyingCosts, MonthlyCosts, SellingCosts,
    HomeownerYear, RenterYear, ScenarioBYear,
)


# ---------------------------------------------------------------------------
# Sheet 1 helpers
# ---------------------------------------------------------------------------

def _pmt(rate_per_period: float, n_periods: int, principal: float) -> float:
    """Standard annuity payment (positive = payment out)."""
    if rate_per_period == 0:
        return principal / n_periods
    r = rate_per_period
    return principal * r / (1 - (1 + r) ** (-n_periods))


def _mortgage_balance(mortgage_amount: float, rate: float, term_years: int,
                      elapsed_years: int, pmt: float) -> float:
    """Outstanding mortgage balance after elapsed_years full years of payments."""
    if elapsed_years >= term_years:
        return 0.0
    r = rate / 12
    n_remaining = (term_years - elapsed_years) * 12
    return pmt * (1 - (1 + r) ** (-n_remaining)) / r


# ---------------------------------------------------------------------------
# Stage 2 — Buying costs (Section 1C–1E)
# ---------------------------------------------------------------------------

def compute_buying_costs(inp: ReportInputs) -> BuyingCosts:
    bc = BuyingCosts()

    # Transfer tax
    if inp.new_build:
        bc.transfer_tax = 0.0
    elif inp.under_35_first and inp.purchase_price <= 555_000:
        bc.transfer_tax = 0.0
    else:
        bc.transfer_tax = inp.purchase_price * 0.02

    bc.structural_survey = 300.0

    bc.buyers_agent_cost = (
        inp.purchase_price * 0.015 * 1.21 if inp.buyers_agent else 0.0
    )

    bc.subtotal_property_specific = (
        bc.transfer_tax + bc.structural_survey + bc.buyers_agent_cost
    )

    # Fixed transaction & financing costs
    bc.notary_deed_transfer = 1_250.0
    bc.notary_mortgage_deed = 750.0
    bc.kadaster = 135.0
    bc.appraisal = 625.0
    bc.mortgage_advisor = 2_275.0
    bc.bank_guarantee_fee = (
        inp.purchase_price * 0.10 * 0.01 if inp.bank_guarantee else 0.0
    )

    bc.subtotal_transaction_financing = (
        bc.notary_deed_transfer
        + bc.notary_mortgage_deed
        + bc.kadaster
        + bc.appraisal
        + bc.mortgage_advisor
        + bc.bank_guarantee_fee
    )

    bc.total_buying_costs = (
        bc.subtotal_property_specific + bc.subtotal_transaction_financing
    )
    bc.buying_costs_pct = bc.total_buying_costs / inp.purchase_price
    bc.own_funds_required = bc.total_buying_costs + max(
        inp.purchase_price - inp.mortgage_amount, 0
    )

    return bc


# ---------------------------------------------------------------------------
# Stage 3 — Monthly costs (Section 1F–1H)
# ---------------------------------------------------------------------------

def compute_monthly_costs(inp: ReportInputs) -> MonthlyCosts:
    mc = MonthlyCosts()
    r_monthly = inp.interest_rate / 12
    n = inp.mortgage_term * 12

    mc.mortgage_payment = _pmt(r_monthly, n, inp.mortgage_amount)
    mc.mortgage_interest_yr1 = inp.mortgage_amount * inp.interest_rate / 12
    mc.mortgage_interest_deduction = -mc.mortgage_interest_yr1 * inp.tax_rate
    mc.net_mortgage_cost_yr1 = mc.mortgage_payment + mc.mortgage_interest_deduction

    mc.erfpacht = inp.erfpacht
    mc.vve = inp.vve
    mc.property_tax = 1_800 / 12          # €150/mo
    mc.home_insurance = 30.0

    mc.eigenwoningforfait = inp.woz_value * 0.0035 / 12
    mc.eigenwoningforfait_tax_impact = mc.eigenwoningforfait * inp.tax_rate

    mc.total_running_costs = (
        mc.erfpacht
        + mc.vve
        + mc.property_tax
        + mc.home_insurance
        + mc.eigenwoningforfait_tax_impact
    )

    mc.total_monthly_yr1 = mc.net_mortgage_cost_yr1 + mc.total_running_costs
    mc.total_annual_yr1 = mc.total_monthly_yr1 * 12

    return mc


# ---------------------------------------------------------------------------
# Stage 4 — Selling costs (Section 1I)
# ---------------------------------------------------------------------------

def compute_selling_costs(inp: ReportInputs) -> SellingCosts:
    sc = SellingCosts()
    sc.sellers_agent = inp.purchase_price * 0.015 * 1.21
    sc.capital_gains_tax = 0.0
    sc.transfer_tax = 0.0
    sc.total_selling_costs = sc.sellers_agent
    sc.selling_costs_pct = sc.total_selling_costs / inp.purchase_price
    return sc


# ---------------------------------------------------------------------------
# Stage 5 — Homeowner year-by-year table (Section 2B)
# ---------------------------------------------------------------------------

def compute_homeowner_table(
    inp: ReportInputs,
    buying_costs: BuyingCosts,
    selling_costs: SellingCosts,
) -> list[HomeownerYear]:
    r = inp.interest_rate
    r_monthly = r / 12
    n_months = inp.mortgage_term * 12
    pmt = _pmt(r_monthly, n_months, inp.mortgage_amount)

    # Monthly running base (without eigenwoningforfait) used for escalation.
    # Matches Sheet 2 cell B18 — can differ from Sheet 1 individual line items.
    monthly_running_base = inp.monthly_running_base

    selling_costs_pct = selling_costs.selling_costs_pct

    rows: list[HomeownerYear] = []

    for n in range(0, inp.mortgage_term + 1):
        row = HomeownerYear(year=n)

        if n == 0:
            row.home_value = inp.purchase_price
            row.mortgage_balance = inp.mortgage_amount
            row.home_equity = row.home_value - row.mortgage_balance
            row.interest_pretax = 0.0
            row.tax_deduction = 0.0
            row.principal_repaid = 0.0
            row.running_maintenance = 0.0
            row.owner_yearly_cost = 0.0
            row.cash_burned = buying_costs.total_buying_costs
        else:
            prev = rows[n - 1]
            row.home_value = prev.home_value * (1 + inp.appreciation)
            row.mortgage_balance = _mortgage_balance(
                inp.mortgage_amount, r, inp.mortgage_term, n, pmt
            )
            row.home_equity = row.home_value - row.mortgage_balance

            row.interest_pretax = prev.mortgage_balance * r
            row.tax_deduction = -row.interest_pretax * inp.tax_rate
            row.principal_repaid = prev.mortgage_balance - row.mortgage_balance

            # Running costs escalate with appreciation; maintenance on prior home value
            row.running_maintenance = (
                12 * monthly_running_base * (1 + inp.appreciation) ** (n - 1)
                + prev.home_value * inp.maintenance_pct
            )

            row.owner_yearly_cost = (
                row.interest_pretax
                + row.tax_deduction
                + row.principal_repaid
                + row.running_maintenance
            )
            row.cash_burned = prev.cash_burned + row.owner_yearly_cost

        row.owner_monthly_cost = row.owner_yearly_cost / 12
        row.net_wealth = (
            row.home_equity
            - row.home_value * selling_costs_pct
            - row.cash_burned
        )

        rows.append(row)

    return rows


# ---------------------------------------------------------------------------
# Stage 6 — Renter year-by-year table (Section 2C)
# ---------------------------------------------------------------------------

def compute_renter_table(
    inp: ReportInputs,
    buying_costs: BuyingCosts,
    homeowner_table: list[HomeownerYear],
) -> list[RenterYear]:
    monthly_rent = inp.purchase_price / (inp.price_to_rent * 12)
    rows: list[RenterYear] = []

    for n in range(0, inp.mortgage_term + 1):
        row = RenterYear(year=n)
        row.monthly_rent = monthly_rent * (1 + inp.rent_increase) ** max(n - 1, 0)

        if n == 0:
            row.renter_yearly_cost = 0.0
            row.rent_paid_cumulative = 0.0
            row.stock_portfolio = buying_costs.total_buying_costs
        else:
            prev = rows[n - 1]
            owner_cost = homeowner_table[n].owner_yearly_cost
            row.renter_yearly_cost = 12 * monthly_rent * (1 + inp.rent_increase) ** (n - 1)
            row.rent_paid_cumulative = prev.rent_paid_cumulative + row.renter_yearly_cost

            surplus = owner_cost - row.renter_yearly_cost  # positive = buyer pays more
            row.stock_portfolio = (
                prev.stock_portfolio * (1 + inp.stock_return)
                + max(0.0, surplus) * (1 + inp.stock_return / 2)
            )

        row.surplus_to_renter = (
            homeowner_table[n].owner_yearly_cost - row.renter_yearly_cost
        )
        row.net_wealth = row.stock_portfolio - row.rent_paid_cumulative

        rows.append(row)

    return rows


# ---------------------------------------------------------------------------
# Stage 7 — Breakeven (Section 2D)
# ---------------------------------------------------------------------------

def compute_breakeven(
    homeowner_table: list[HomeownerYear],
    renter_table: list[RenterYear],
) -> int | None:
    """Return the month (integer) when buy net wealth first exceeds rent net wealth."""
    for n in range(1, len(homeowner_table)):
        buy = homeowner_table[n].net_wealth
        rent = renter_table[n].net_wealth
        if buy > rent:
            prev_buy = homeowner_table[n - 1].net_wealth
            prev_rent = renter_table[n - 1].net_wealth
            prev_gap = prev_rent - prev_buy        # positive: rent still ahead
            curr_gain = (buy - prev_buy) - (rent - prev_rent)
            if curr_gain == 0:
                return (n - 1) * 12
            frac = prev_gap / curr_gain
            return round((n - 1) * 12 + frac * 12)
    return None  # no crossover within term


# ---------------------------------------------------------------------------
# Stage 8 — Scenario B (Section 2F)
# ---------------------------------------------------------------------------

def compute_scenario_b(
    inp: ReportInputs,
    buying_costs: BuyingCosts,
    selling_costs: SellingCosts,
    homeowner_table: list[HomeownerYear],
    renter_table: list[RenterYear],
) -> list[ScenarioBYear]:
    r_monthly = inp.interest_rate / 12
    n_months = inp.mortgage_term * 12
    pmt = _pmt(r_monthly, n_months, inp.mortgage_amount)
    sc_pct = selling_costs.selling_costs_pct

    rows: list[ScenarioBYear] = []

    # Leveraged buyer stock portfolio: (purchase_price - buying_costs) invested at stock_return
    extra_stock_0 = inp.purchase_price - buying_costs.total_buying_costs

    for n in range(0, inp.mortgage_term + 1):
        row = ScenarioBYear(year=n)
        hrow = homeowner_table[n]

        if n == 0:
            # Cash buyer: owns home outright, net of selling costs
            row.cash_buyer = inp.purchase_price * (1 - sc_pct)
            # Leveraged buyer: homeowner net wealth + extra stock
            row.leveraged_buyer = hrow.net_wealth + extra_stock_0
            # Pure investor: full purchase price in stocks
            row.pure_investor = inp.purchase_price - renter_table[0].rent_paid_cumulative
        else:
            prev = rows[n - 1]
            prev_hrow = homeowner_table[n - 1]

            # Cash buyer: home value net of selling costs + reinvested mortgage payments
            # The cash buyer would have paid pmt*12 per year as mortgage — instead invests it
            cash_buyer_home = hrow.home_value * (1 - sc_pct)
            # Invested mortgage payments compound; mid-year convention for new deposits
            prev_invested = prev.cash_buyer - prev_hrow.home_value * (1 - sc_pct)
            invested_pmts = (
                prev_invested * (1 + inp.stock_return)
                + 12 * pmt * (1 + inp.stock_return / 2)
            )
            row.cash_buyer = cash_buyer_home + invested_pmts

            # Leveraged buyer: homeowner net wealth + extra stocks (pure compounding)
            extra_stock_n = extra_stock_0 * (1 + inp.stock_return) ** n
            row.leveraged_buyer = hrow.net_wealth + extra_stock_n

            # Pure investor: full purchase price compounded - rent paid
            row.pure_investor = (
                inp.purchase_price * (1 + inp.stock_return) ** n
                - renter_table[n].rent_paid_cumulative
            )

        rows.append(row)

    return rows


# ---------------------------------------------------------------------------
# Top-level runner
# ---------------------------------------------------------------------------

def run_all(inp: ReportInputs):
    """Run all calculations and return (buying_costs, monthly_costs, selling_costs,
    homeowner_table, renter_table, scenario_b_table, breakeven_months)."""
    bc = compute_buying_costs(inp)
    mc = compute_monthly_costs(inp)
    sc = compute_selling_costs(inp)
    ht = compute_homeowner_table(inp, bc, sc)
    rt = compute_renter_table(inp, bc, ht)
    breakeven = compute_breakeven(ht, rt)
    sb = compute_scenario_b(inp, bc, sc, ht, rt)
    return bc, mc, sc, ht, rt, sb, breakeven
