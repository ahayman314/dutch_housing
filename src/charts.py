"""
Chart generators for the Amsterdam housing report.
Returns file paths to saved PNG images.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker

from .models import HomeownerYear, RenterYear, ScenarioBYear

_BLUE   = "#1F4E79"
_ORANGE = "#C55A11"
_GREEN  = "#375623"
_GRAY   = "#595959"
_LIGHT  = "#D6E4F0"


def _euro_formatter(x, _):
    if abs(x) >= 1_000_000:
        return f"€{x/1_000_000:.1f}M"
    if abs(x) >= 1_000:
        return f"€{x/1_000:.0f}k"
    return f"€{x:.0f}"


def chart_buy_vs_rent(
    homeowner_table: list[HomeownerYear],
    renter_table: list[RenterYear],
    breakeven_months: int | None,
    output_path: str,
) -> str:
    years = [r.year for r in homeowner_table]
    buy_wealth = [r.net_wealth for r in homeowner_table]
    rent_wealth = [r.net_wealth for r in renter_table]

    fig, ax = plt.subplots(figsize=(10, 5.5))
    fig.patch.set_facecolor("white")

    ax.plot(years, buy_wealth,  color=_BLUE,   linewidth=2.5, label="Net Wealth — Buy",  zorder=3)
    ax.plot(years, rent_wealth, color=_ORANGE, linewidth=2.5, label="Net Wealth — Rent", zorder=3)
    ax.axhline(0, color=_GRAY, linewidth=0.8, linestyle="--", zorder=1)

    # Shade area where buying is ahead
    ax.fill_between(years, buy_wealth, rent_wealth,
                    where=[b > r for b, r in zip(buy_wealth, rent_wealth)],
                    alpha=0.08, color=_BLUE, zorder=1)

    # Breakeven annotation
    if breakeven_months is not None:
        be_year = breakeven_months / 12
        # Interpolate wealth at breakeven
        n = int(be_year)
        frac = be_year - n
        be_wealth = buy_wealth[n] + frac * (buy_wealth[min(n+1, 30)] - buy_wealth[n])
        ax.axvline(be_year, color=_GREEN, linewidth=1.5, linestyle=":", zorder=2)
        ax.plot(be_year, be_wealth, "o", color=_GREEN, markersize=8, zorder=4)
        label_x = be_year + 0.3
        ax.annotate(
            f"Breakeven\n{breakeven_months} months",
            xy=(be_year, be_wealth),
            xytext=(label_x, be_wealth + max(abs(min(rent_wealth)), abs(max(buy_wealth))) * 0.08),
            fontsize=8.5, color=_GREEN, fontweight="bold",
            arrowprops=dict(arrowstyle="-", color=_GREEN, lw=1),
        )

    ax.yaxis.set_major_formatter(mticker.FuncFormatter(_euro_formatter))
    ax.set_xlabel("Year", fontsize=10)
    ax.set_ylabel("Net Wealth (€)", fontsize=10)
    ax.set_title("Net Wealth Over 30 Years: Buy vs. Rent", fontsize=13, fontweight="bold", pad=12)
    ax.legend(fontsize=9, loc="upper left")
    ax.set_xlim(0, 30)
    ax.grid(axis="y", alpha=0.3, zorder=0)
    ax.spines[["top", "right"]].set_visible(False)

    fig.tight_layout()
    fig.savefig(output_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return output_path


def chart_capital_comparison(
    scenario_b_table: list[ScenarioBYear],
    purchase_price: float,
    output_path: str,
) -> str:
    years         = [r.year for r in scenario_b_table]
    cash_buyer    = [r.cash_buyer    for r in scenario_b_table]
    leveraged     = [r.leveraged_buyer for r in scenario_b_table]
    pure_investor = [r.pure_investor for r in scenario_b_table]

    fig, ax = plt.subplots(figsize=(10, 5.5))
    fig.patch.set_facecolor("white")

    ax.plot(years, leveraged,     color=_BLUE,   linewidth=2.5, label="Leveraged Buyer + Stocks", zorder=3)
    ax.plot(years, pure_investor, color=_ORANGE, linewidth=2.5, label="Pure Investor (Rent + Invest All)", zorder=3)
    ax.plot(years, cash_buyer,    color=_GREEN,  linewidth=2.5, label="Cash Buyer", zorder=3)
    ax.axhline(0, color=_GRAY, linewidth=0.8, linestyle="--", zorder=1)

    ax.yaxis.set_major_formatter(mticker.FuncFormatter(_euro_formatter))
    ax.set_xlabel("Year", fontsize=10)
    ax.set_ylabel("Net Wealth (€)", fontsize=10)
    pp_fmt = f"€{purchase_price:,.0f}".replace(",", ".")
    ax.set_title(
        f"I Have {pp_fmt} — Best Use of Capital Over 30 Years",
        fontsize=13, fontweight="bold", pad=12,
    )
    ax.legend(fontsize=9, loc="upper left")
    ax.set_xlim(0, 30)
    ax.grid(axis="y", alpha=0.3, zorder=0)
    ax.spines[["top", "right"]].set_visible(False)

    fig.tight_layout()
    fig.savefig(output_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return output_path


def chart_monthly_costs(
    homeowner_table: list[HomeownerYear],
    renter_table: list[RenterYear],
    output_path: str,
) -> str:
    years = [r.year for r in homeowner_table if r.year > 0]
    owner_monthly  = [r.owner_monthly_cost for r in homeowner_table if r.year > 0]
    renter_monthly = [r.monthly_rent * 12 / 12 for r in renter_table if r.year > 0]  # already monthly

    fig, ax = plt.subplots(figsize=(10, 4))
    fig.patch.set_facecolor("white")

    ax.plot(years, owner_monthly,  color=_BLUE,   linewidth=2, label="Owner Monthly Cost",  zorder=3)
    ax.plot(years, renter_monthly, color=_ORANGE, linewidth=2, label="Renter Monthly Cost", zorder=3)

    ax.yaxis.set_major_formatter(mticker.FuncFormatter(_euro_formatter))
    ax.set_xlabel("Year", fontsize=10)
    ax.set_ylabel("Monthly Cost (€)", fontsize=10)
    ax.set_title("Monthly Cost Comparison: Owner vs. Renter", fontsize=12, fontweight="bold", pad=10)
    ax.legend(fontsize=9)
    ax.set_xlim(1, 30)
    ax.grid(axis="y", alpha=0.3)
    ax.spines[["top", "right"]].set_visible(False)

    fig.tight_layout()
    fig.savefig(output_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return output_path
