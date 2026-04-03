#!/usr/bin/env python3
"""
Amsterdam Housing Report -- CLI entry point.

Usage:
    python housing_report.py --input inputs.json
    python housing_report.py --input-json '{"purchase_price": 550000, ...}'
    python housing_report.py  # runs with built-in defaults
"""
import argparse
import json
import os
import sys
import tempfile
from dataclasses import asdict

# Windows console may not support UTF-8 by default; reconfigure to avoid crashes
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

from src.models import ReportInputs, ReportOutputs
from src.calculations import run_all
from src.charts import chart_buy_vs_rent, chart_capital_comparison, chart_monthly_costs
from src.pdf_builder import build_pdf


def _load_inputs(args) -> ReportInputs:
    if args.input_json:
        data = json.loads(args.input_json)
    elif args.input:
        with open(args.input) as f:
            data = json.load(f)
    else:
        return ReportInputs()  # built-in defaults

    inp = ReportInputs()
    for k, v in data.items():
        if hasattr(inp, k):
            setattr(inp, k, v)
    return inp


def _fmt_eur(v: float) -> str:
    if v < 0:
        return "(EUR {:,.0f})".format(abs(v)).replace(",", ".")
    return "EUR {:,.0f}".format(v).replace(",", ".")


def main():
    parser = argparse.ArgumentParser(
        description="Generate an Amsterdam housing buy-vs-rent PDF report."
    )
    parser.add_argument("--input",      help="Path to JSON input file")
    parser.add_argument("--input-json", help="JSON string of inputs")
    parser.add_argument("--output",     default="report.pdf", help="Output PDF path")
    parser.add_argument("--charts-dir", default=None,
                        help="Directory for chart PNGs (default: temp dir)")
    args = parser.parse_args()

    print("Loading inputs...")
    inp = _load_inputs(args)

    print("Running calculations...")
    bc, mc, sc, ht, rt, sb, breakeven = run_all(inp)

    outputs = ReportOutputs(
        inputs=inp,
        buying_costs=bc,
        monthly_costs=mc,
        selling_costs=sc,
        homeowner_table=ht,
        renter_table=rt,
        scenario_b_table=sb,
        breakeven_months=breakeven,
    )

    # Chart output directory
    charts_dir = args.charts_dir
    if charts_dir:
        os.makedirs(charts_dir, exist_ok=True)
        tmp_cleanup = False
    else:
        charts_dir = tempfile.mkdtemp(prefix="housing_charts_")
        tmp_cleanup = True

    chart1 = os.path.join(charts_dir, "chart_buy_vs_rent.png")
    chart2 = os.path.join(charts_dir, "chart_capital.png")
    chart3 = os.path.join(charts_dir, "chart_monthly.png")

    print("Generating charts...")
    chart_buy_vs_rent(ht, rt, breakeven, chart1)
    chart_capital_comparison(sb, inp.purchase_price, chart2)
    chart_monthly_costs(ht, rt, chart3)

    print(f"Building PDF -> {args.output}...")
    build_pdf(outputs, chart1, chart2, chart3, args.output)

    # Summary to stdout
    be_str = (f"{breakeven} months ({breakeven // 12} yr {breakeven % 12} mo)"
              if breakeven else "No crossover within 30 years")

    print()
    print("-" * 52)
    print(f"  Report generated: {args.output}")
    print("-" * 52)
    print(f"  Total Buying Costs:          {_fmt_eur(bc.total_buying_costs)}")
    print(f"  Total Net Monthly (Yr 1):    {_fmt_eur(mc.total_monthly_yr1)}/mo")
    print(f"  Breakeven:                   {be_str}")
    print(f"  Net Wealth -- Buy  (Yr 30):   {_fmt_eur(ht[30].net_wealth)}")
    print(f"  Net Wealth -- Rent (Yr 30):   {_fmt_eur(rt[30].net_wealth)}")
    print("-" * 52)

    if tmp_cleanup:
        import shutil
        shutil.rmtree(charts_dir, ignore_errors=True)

    return 0


if __name__ == "__main__":
    sys.exit(main())
