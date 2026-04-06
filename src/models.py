from dataclasses import dataclass, field
from typing import Optional


@dataclass
class ReportInputs:
    # Property
    address: str = ""
    purchase_price: float = 550_000
    under_35_first: bool = False
    new_build: bool = False

    # Mortgage
    mortgage_amount: float = 550_000
    interest_rate: float = 0.04         # 4.0%
    mortgage_term: int = 30
    fixed_rate_period: int = 10

    # Tax & valuation
    woz_value: float = 700_000
    tax_rate: float = 0.375             # 37.5%

    # Service providers
    buyers_agent: bool = True
    bank_guarantee: bool = True

    # Growth assumptions
    appreciation: float = 0.04          # 4.0% p.a.
    price_to_rent: float = 20
    rent_increase: float = 0.03         # 3.0% p.a.
    stock_return: float = 0.10          # 10.0% p.a.

    # Ongoing costs
    maintenance_pct: float = 0.002      # 0.2% of value p.a.
    erfpacht: float = 200               # €/mo  (Sheet 1 display)
    vve: float = 250                    # €/mo  (Sheet 1 display)
    # Sheet 2 uses a single running-costs base that can differ from Sheet 1 inputs.
    # Excel Sheet 2 cell B18 = 750 (erfpacht + VvE + property tax + insurance).
    monthly_running_base: float = 750   # €/mo  (used in 30-yr homeowner table)


@dataclass
class BuyingCosts:
    transfer_tax: float = 0
    structural_survey: float = 300
    buyers_agent_cost: float = 0
    subtotal_property_specific: float = 0

    notary_deed_transfer: float = 1_250
    notary_mortgage_deed: float = 750
    kadaster: float = 135
    appraisal: float = 625
    mortgage_advisor: float = 2_275
    bank_guarantee_fee: float = 0
    subtotal_transaction_financing: float = 0

    total_buying_costs: float = 0
    buying_costs_pct: float = 0
    own_funds_required: float = 0


@dataclass
class MonthlyCosts:
    mortgage_payment: float = 0             # gross annuity payment
    mortgage_interest_yr1: float = 0        # interest component, year 1
    mortgage_interest_deduction: float = 0  # tax benefit (negative)
    net_mortgage_cost_yr1: float = 0

    erfpacht: float = 0
    vve: float = 0
    property_tax: float = 150               # fixed €1,800/yr
    home_insurance: float = 30              # fixed
    eigenwoningforfait: float = 0
    eigenwoningforfait_tax_impact: float = 0
    total_running_costs: float = 0

    total_monthly_yr1: float = 0
    total_annual_yr1: float = 0


@dataclass
class SellingCosts:
    sellers_agent: float = 0
    capital_gains_tax: float = 0
    transfer_tax: float = 0
    total_selling_costs: float = 0
    selling_costs_pct: float = 0


@dataclass
class HomeownerYear:
    year: int = 0
    home_value: float = 0
    mortgage_balance: float = 0
    home_equity: float = 0
    interest_pretax: float = 0
    tax_deduction: float = 0
    principal_repaid: float = 0
    running_maintenance: float = 0
    owner_yearly_cost: float = 0
    cash_burned: float = 0
    owner_monthly_cost: float = 0
    net_wealth: float = 0


@dataclass
class RenterYear:
    year: int = 0
    monthly_rent: float = 0
    renter_yearly_cost: float = 0
    rent_paid_cumulative: float = 0
    stock_portfolio: float = 0
    net_wealth: float = 0
    surplus_to_renter: float = 0  # positive = buying costs more


@dataclass
class ScenarioBYear:
    year: int = 0
    cash_buyer: float = 0
    leveraged_buyer: float = 0
    pure_investor: float = 0


@dataclass
class ReportOutputs:
    inputs: ReportInputs = field(default_factory=ReportInputs)
    buying_costs: BuyingCosts = field(default_factory=BuyingCosts)
    monthly_costs: MonthlyCosts = field(default_factory=MonthlyCosts)
    selling_costs: SellingCosts = field(default_factory=SellingCosts)
    homeowner_table: list[HomeownerYear] = field(default_factory=list)
    renter_table: list[RenterYear] = field(default_factory=list)
    scenario_b_table: list[ScenarioBYear] = field(default_factory=list)
    breakeven_months: Optional[int] = None
