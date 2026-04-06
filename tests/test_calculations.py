"""
Verification tests — numbers verified against 'Amsterdam Housing.xlsx'.

Sheet 1: Amsterdam Home Costs
Sheet 2: 30-Year Analysis V2

Run with: pytest tests/test_calculations.py -v
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest
from src.models import ReportInputs
from src.calculations import (
    compute_buying_costs,
    compute_monthly_costs,
    compute_selling_costs,
    compute_homeowner_table,
    compute_renter_table,
    compute_breakeven,
)

# ---------------------------------------------------------------------------
# Reference inputs — verified against Excel (Amsterdam Housing.xlsx)
# ---------------------------------------------------------------------------
# Sheet 1 inputs:
#   interest_rate = 4.0%, under_35_first = No, price_to_rent = 20
# Sheet 2 inputs (may differ from Sheet 1):
#   price_to_rent = 18, monthly_running_base = 750 (hardcoded in Sheet 2 cell B18)
REF = ReportInputs(
    address="Test property, Amsterdam",
    purchase_price=550_000,
    under_35_first=False,       # Excel C8 = "No"
    new_build=False,
    mortgage_amount=550_000,
    interest_rate=0.04,         # Excel C12 = 4.0%
    mortgage_term=30,
    fixed_rate_period=10,
    woz_value=700_000,
    tax_rate=0.375,
    buyers_agent=True,
    bank_guarantee=True,
    appreciation=0.04,
    price_to_rent=18,           # Excel Sheet 2 C11 = 18 (differs from Sheet 1 C22 = 20)
    rent_increase=0.03,
    stock_return=0.10,
    maintenance_pct=0.002,
    erfpacht=200,
    vve=250,
    monthly_running_base=750,   # Excel Sheet 2 C18 = 750
)


# ---------------------------------------------------------------------------
# Checkpoint A — Buying costs  (Excel Sheet 1, rows 33–51)
# ---------------------------------------------------------------------------
class TestBuyingCosts:
    def setup_method(self):
        self.bc = compute_buying_costs(REF)

    def test_transfer_tax_standard(self):
        """Under_35=No → 2% transfer tax. Excel C33 = 11,000."""
        assert self.bc.transfer_tax == pytest.approx(11_000.0, rel=1e-6)

    def test_buyers_agent(self):
        """Excel C35 = 9,982.50."""
        assert self.bc.buyers_agent_cost == pytest.approx(9_982.50, rel=1e-6)

    def test_structural_survey(self):
        """Excel C34 = 300."""
        assert self.bc.structural_survey == 300.0

    def test_subtotal_property_specific(self):
        """Excel C37 = 21,282.50."""
        assert self.bc.subtotal_property_specific == pytest.approx(21_282.50, rel=1e-6)

    def test_bank_guarantee_fee(self):
        """Excel C47 = 550."""
        assert self.bc.bank_guarantee_fee == pytest.approx(550.0, rel=1e-6)

    def test_fixed_transaction_costs(self):
        assert self.bc.notary_deed_transfer == 1_250.0
        assert self.bc.notary_mortgage_deed == 750.0
        assert self.bc.kadaster == 135.0
        assert self.bc.appraisal == 625.0
        assert self.bc.mortgage_advisor == 2_275.0

    def test_subtotal_transaction_financing(self):
        """Excel C49 = 5,585."""
        assert self.bc.subtotal_transaction_financing == pytest.approx(5_585.0, rel=1e-6)

    def test_total_buying_costs(self):
        """Excel C51 = 26,867.50."""
        assert self.bc.total_buying_costs == pytest.approx(26_867.50, rel=1e-6)

    def test_buying_costs_pct(self):
        """Excel C52 = 4.885%."""
        assert self.bc.buying_costs_pct == pytest.approx(0.04885, rel=1e-3)

    def test_own_funds_required(self):
        """Excel C54 = 26,867.50 (mortgage covers full price)."""
        assert self.bc.own_funds_required == pytest.approx(26_867.50, rel=1e-6)

    def test_transfer_tax_under35_exempt(self):
        """Under-35 first-home buyer at ≤€555k → 0% transfer tax."""
        from src.models import ReportInputs
        inp = ReportInputs(purchase_price=550_000, under_35_first=True, new_build=False,
                           buyers_agent=False, bank_guarantee=False)
        bc = compute_buying_costs(inp)
        assert bc.transfer_tax == 0.0

    def test_transfer_tax_new_build(self):
        from src.models import ReportInputs
        inp = ReportInputs(purchase_price=550_000, new_build=True,
                           buyers_agent=False, bank_guarantee=False)
        bc = compute_buying_costs(inp)
        assert bc.transfer_tax == 0.0


# ---------------------------------------------------------------------------
# Checkpoint B — Monthly costs  (Excel Sheet 1, rows 58–81)
# ---------------------------------------------------------------------------
class TestMonthlyCosts:
    def setup_method(self):
        self.mc = compute_monthly_costs(REF)

    def test_mortgage_payment(self):
        """Excel C58 = 2,625.784…"""
        assert self.mc.mortgage_payment == pytest.approx(2_625.784, rel=1e-4)

    def test_mortgage_interest_yr1(self):
        """Excel C61 = 1,833.333…  (550,000 × 4% / 12)"""
        assert self.mc.mortgage_interest_yr1 == pytest.approx(1_833.333, rel=1e-4)

    def test_mortgage_interest_deduction(self):
        """Excel C62 = -687.50."""
        assert self.mc.mortgage_interest_deduction == pytest.approx(-687.50, rel=1e-4)

    def test_net_mortgage_cost_yr1(self):
        """Excel C64 = 1,938.284…"""
        assert self.mc.net_mortgage_cost_yr1 == pytest.approx(1_938.284, rel=1e-4)

    def test_eigenwoningforfait(self):
        """Excel C74 = 204.167  (700,000 × 0.35% / 12)"""
        assert self.mc.eigenwoningforfait == pytest.approx(204.167, rel=1e-4)

    def test_eigenwoningforfait_tax_impact(self):
        """Excel C75 = 76.5625  (204.167 × 37.5%)"""
        assert self.mc.eigenwoningforfait_tax_impact == pytest.approx(76.5625, rel=1e-4)

    def test_total_running_costs(self):
        """Excel C77 = 706.5625."""
        assert self.mc.total_running_costs == pytest.approx(706.5625, rel=1e-4)

    def test_total_monthly_yr1(self):
        """Excel C79 = 2,644.847…"""
        assert self.mc.total_monthly_yr1 == pytest.approx(2_644.847, rel=1e-4)

    def test_total_annual_yr1(self):
        """Excel C123 = 31,738.16."""
        assert self.mc.total_annual_yr1 == pytest.approx(31_738.16, rel=1e-3)


# ---------------------------------------------------------------------------
# Checkpoint F — Selling costs  (Excel Sheet 1, rows 85–98)
# ---------------------------------------------------------------------------
class TestSellingCosts:
    def setup_method(self):
        self.sc = compute_selling_costs(REF)

    def test_sellers_agent(self):
        """Excel C85 = 9,982.50."""
        assert self.sc.sellers_agent == pytest.approx(9_982.50, rel=1e-6)

    def test_selling_costs_pct(self):
        """Excel C98 = 1.815%."""
        assert self.sc.selling_costs_pct == pytest.approx(0.01815, rel=1e-4)


# ---------------------------------------------------------------------------
# Checkpoint C — Homeowner table  (Excel Sheet 2, cols B–M)
# ---------------------------------------------------------------------------
class TestHomeownerTable:
    def setup_method(self):
        bc = compute_buying_costs(REF)
        sc = compute_selling_costs(REF)
        self.ht = compute_homeowner_table(REF, bc, sc)

    def test_year0_home_value(self):
        assert self.ht[0].home_value == 550_000

    def test_year0_mortgage_balance(self):
        assert self.ht[0].mortgage_balance == 550_000

    def test_year0_home_equity(self):
        assert self.ht[0].home_equity == 0

    def test_year0_cash_burned(self):
        """Excel J24 = 26,868."""
        assert self.ht[0].cash_burned == pytest.approx(26_868, rel=1e-3)

    def test_year0_net_wealth(self):
        """Excel M24 = -36,850.50."""
        assert self.ht[0].net_wealth == pytest.approx(-36_850.50, rel=1e-3)

    def test_year1_home_value(self):
        """Excel C25 = 572,000."""
        assert self.ht[1].home_value == pytest.approx(572_000, rel=1e-6)

    def test_year1_interest(self):
        """Excel F25 = 22,000  (550,000 × 4%)."""
        assert self.ht[1].interest_pretax == pytest.approx(22_000, rel=1e-5)

    def test_year1_running_maintenance(self):
        """Excel I25 = 10,100  (12×750×1 + 550,000×0.2%)."""
        assert self.ht[1].running_maintenance == pytest.approx(10_100, rel=1e-5)

    def test_year10_net_wealth(self):
        """Excel M34 = -24,102.95."""
        assert self.ht[10].net_wealth == pytest.approx(-24_102.95, rel=1e-3)

    def test_year30_home_value(self):
        """Excel C54 = 1,783,868.63."""
        assert self.ht[30].home_value == pytest.approx(1_783_868.63, rel=1e-5)

    def test_year30_mortgage_balance(self):
        """Excel D54 = 0."""
        assert self.ht[30].mortgage_balance == pytest.approx(0, abs=1)

    def test_year30_cash_burned(self):
        """Excel J54 = 1,396,633.94."""
        assert self.ht[30].cash_burned == pytest.approx(1_396_633.94, rel=1e-4)

    def test_year30_net_wealth(self):
        """Excel M54 = 354,857.47."""
        assert self.ht[30].net_wealth == pytest.approx(354_857.47, rel=1e-4)


# ---------------------------------------------------------------------------
# Checkpoint D — Renter table  (Excel Sheet 2, cols O–S)
# ---------------------------------------------------------------------------
class TestRenterTable:
    def setup_method(self):
        bc = compute_buying_costs(REF)
        sc = compute_selling_costs(REF)
        ht = compute_homeowner_table(REF, bc, sc)
        self.rt = compute_renter_table(REF, bc, ht)
        self.ht = ht

    def test_year0_stock_portfolio(self):
        """Excel R24 = 26,868 (starts with total buying costs)."""
        assert self.rt[0].stock_portfolio == pytest.approx(26_868, rel=1e-3)

    def test_year0_net_wealth(self):
        """Excel S24 = 26,868."""
        assert self.rt[0].net_wealth == pytest.approx(26_868, rel=1e-3)

    def test_monthly_rent_yr1(self):
        """Excel Q25 = 2,546.296…  (550,000 / (18×12))."""
        assert self.rt[1].monthly_rent == pytest.approx(2_546.296, rel=1e-4)

    def test_year1_renter_yearly_cost(self):
        """Excel P25 = 30,555.56."""
        assert self.rt[1].renter_yearly_cost == pytest.approx(30_555.56, rel=1e-4)

    def test_year1_surplus(self):
        """Excel N25 = 2,980.14 (owner costs more in yr1)."""
        assert self.rt[1].surplus_to_renter == pytest.approx(2_980.14, rel=1e-3)

    def test_year1_stock_portfolio(self):
        """Excel R25 = 32,683.95."""
        assert self.rt[1].stock_portfolio == pytest.approx(32_683.95, rel=1e-4)

    def test_year1_net_wealth(self):
        """Excel S25 = 2,128.40."""
        assert self.rt[1].net_wealth == pytest.approx(2_128.40, rel=1e-3)

    def test_year30_rent_paid(self):
        """Excel O54 = 1,453,693.26."""
        assert self.rt[30].rent_paid_cumulative == pytest.approx(1_453_693.26, rel=1e-4)

    def test_year30_stock_portfolio(self):
        """Excel R54 = 651,612.79."""
        assert self.rt[30].stock_portfolio == pytest.approx(651_612.79, rel=1e-4)

    def test_year30_net_wealth(self):
        """Excel S54 = -802,080.47."""
        assert self.rt[30].net_wealth == pytest.approx(-802_080.47, rel=1e-4)


# ---------------------------------------------------------------------------
# Checkpoint E — Breakeven  (Excel Sheet 2, C65)
# ---------------------------------------------------------------------------
class TestBreakeven:
    def test_breakeven_32_months(self):
        """Excel C65 = 32 months."""
        bc = compute_buying_costs(REF)
        sc = compute_selling_costs(REF)
        ht = compute_homeowner_table(REF, bc, sc)
        rt = compute_renter_table(REF, bc, ht)
        months = compute_breakeven(ht, rt)
        assert months == pytest.approx(32, abs=1)
