"""
PDF assembly using reportlab.
Produces a 6-page professional report.
"""
import os
from datetime import date

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm, mm
from reportlab.platypus import (
    BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer,
    Table, TableStyle, Image, HRFlowable, KeepTogether, NextPageTemplate,
    PageBreak,
)

from .models import ReportInputs, ReportOutputs

# ---------------------------------------------------------------------------
# Palette
# ---------------------------------------------------------------------------
DARK_BLUE   = colors.HexColor("#1F4E79")
MID_BLUE    = colors.HexColor("#2E75B6")
LIGHT_BLUE  = colors.HexColor("#D6E4F0")
DARK_GRAY   = colors.HexColor("#404040")
MID_GRAY    = colors.HexColor("#808080")
LIGHT_GRAY  = colors.HexColor("#F2F2F2")
ORANGE      = colors.HexColor("#C55A11")
GREEN       = colors.HexColor("#375623")
LIGHT_GREEN = colors.HexColor("#E2EFDA")
WHITE       = colors.white
BLACK       = colors.black
RED         = colors.HexColor("#C00000")

W, H = A4  # 595.27 x 841.89 pt
MARGIN = 1.8 * cm


# ---------------------------------------------------------------------------
# Formatters
# ---------------------------------------------------------------------------
def _fmt_eur(v: float, parens_negative: bool = True) -> str:
    if parens_negative and v < 0:
        return f"(€{abs(v):,.0f})".replace(",", ".")
    return f"€{v:,.0f}".replace(",", ".")


def _fmt_pct(v: float) -> str:
    return f"{v * 100:.1f}%"


def _fmt_mo(v: float) -> str:
    return f"€{v:,.0f}/mo".replace(",", ".")


# ---------------------------------------------------------------------------
# Styles
# ---------------------------------------------------------------------------
def _make_styles():
    base = getSampleStyleSheet()
    s = {}

    def add(name, **kw):
        s[name] = ParagraphStyle(name, **kw)

    add("title",      fontSize=18, textColor=DARK_BLUE, fontName="Helvetica-Bold",
        spaceAfter=4,  leading=22)
    add("subtitle",   fontSize=11, textColor=MID_BLUE,  fontName="Helvetica",
        spaceAfter=2,  leading=14)
    add("section",    fontSize=11, textColor=DARK_BLUE, fontName="Helvetica-Bold",
        spaceBefore=8, spaceAfter=4, leading=14)
    add("body",       fontSize=9,  textColor=DARK_GRAY, fontName="Helvetica",
        leading=12)
    add("body_small", fontSize=8,  textColor=DARK_GRAY, fontName="Helvetica",
        leading=10)
    add("label",      fontSize=8,  textColor=MID_GRAY,  fontName="Helvetica",
        leading=10)
    add("highlight",  fontSize=13, textColor=DARK_BLUE, fontName="Helvetica-Bold",
        leading=16, alignment=TA_CENTER)
    add("highlight_sub", fontSize=9, textColor=MID_GRAY, fontName="Helvetica",
        leading=11, alignment=TA_CENTER)
    add("callout_val",   fontSize=20, textColor=DARK_BLUE, fontName="Helvetica-Bold",
        leading=24, alignment=TA_CENTER)
    add("callout_neg",   fontSize=20, textColor=RED,       fontName="Helvetica-Bold",
        leading=24, alignment=TA_CENTER)
    add("callout_green", fontSize=20, textColor=GREEN,     fontName="Helvetica-Bold",
        leading=24, alignment=TA_CENTER)
    add("insight",    fontSize=9, textColor=DARK_GRAY, fontName="Helvetica-Oblique",
        leading=13, spaceBefore=6, spaceAfter=6,
        borderColor=MID_BLUE, borderWidth=1, borderPadding=8)

    return s


# ---------------------------------------------------------------------------
# Reusable table styles
# ---------------------------------------------------------------------------
def _cost_table_style(header_bg=DARK_BLUE, alt_bg=LIGHT_GRAY, total_row: int = None):
    cmds = [
        ("BACKGROUND",   (0, 0), (-1, 0),  header_bg),
        ("TEXTCOLOR",    (0, 0), (-1, 0),  WHITE),
        ("FONTNAME",     (0, 0), (-1, 0),  "Helvetica-Bold"),
        ("FONTSIZE",     (0, 0), (-1, -1), 8.5),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, alt_bg]),
        ("GRID",         (0, 0), (-1, -1), 0.3, colors.HexColor("#CCCCCC")),
        ("TOPPADDING",   (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 4),
        ("LEFTPADDING",  (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("ALIGN",        (1, 0), (-1, -1), "RIGHT"),
        ("ALIGN",        (0, 0), (0, -1),  "LEFT"),
    ]
    if total_row is not None:
        cmds += [
            ("BACKGROUND", (0, total_row), (-1, total_row), LIGHT_BLUE),
            ("FONTNAME",   (0, total_row), (-1, total_row), "Helvetica-Bold"),
            ("LINEABOVE",  (0, total_row), (-1, total_row), 1, DARK_BLUE),
        ]
    return TableStyle(cmds)


def _summary_box_style():
    return TableStyle([
        ("BACKGROUND",    (0, 0), (-1, 0),  DARK_BLUE),
        ("TEXTCOLOR",     (0, 0), (-1, 0),  WHITE),
        ("FONTNAME",      (0, 0), (-1, 0),  "Helvetica-Bold"),
        ("FONTSIZE",      (0, 0), (-1, -1), 9),
        ("ALIGN",         (0, 0), (-1, -1), "CENTER"),
        ("VALIGN",        (0, 0), (-1, -1), "MIDDLE"),
        ("GRID",          (0, 0), (-1, -1), 0.5, colors.HexColor("#CCCCCC")),
        ("TOPPADDING",    (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("BACKGROUND",    (0, 1), (-1, -1), LIGHT_GRAY),
    ])


# ---------------------------------------------------------------------------
# Page header / footer callbacks
# ---------------------------------------------------------------------------
def _header_footer(canvas, doc, inp: ReportInputs, page_title: str):
    canvas.saveState()
    # Header bar
    canvas.setFillColor(DARK_BLUE)
    canvas.rect(0, H - 1.2 * cm, W, 1.2 * cm, fill=1, stroke=0)
    canvas.setFillColor(WHITE)
    canvas.setFont("Helvetica-Bold", 10)
    canvas.drawString(MARGIN, H - 0.8 * cm, "Amsterdam Housing Report")
    canvas.setFont("Helvetica", 9)
    canvas.drawRightString(W - MARGIN, H - 0.8 * cm, page_title)

    # Footer
    canvas.setFillColor(MID_GRAY)
    canvas.setFont("Helvetica", 7.5)
    addr = inp.address or "Property"
    canvas.drawString(MARGIN, 0.6 * cm,
        f"{addr}  ·  Generated {date.today().strftime('%d %b %Y')}")
    canvas.drawRightString(W - MARGIN, 0.6 * cm, f"Page {doc.page}")
    canvas.restoreState()


# ---------------------------------------------------------------------------
# Individual page builders
# ---------------------------------------------------------------------------

def _page1(inp: ReportInputs, bc, mc, sc, s) -> list:
    story = []

    story.append(Paragraph("Amsterdam Housing Purchase", s["title"]))
    story.append(Paragraph("Buy vs. Rent Analysis — 30-Year Projection", s["subtitle"]))
    if inp.address:
        story.append(Paragraph(inp.address, s["body"]))
    story.append(HRFlowable(width="100%", thickness=1.5, color=DARK_BLUE, spaceAfter=8))

    # --- Key Inputs table (two-column layout) ---
    story.append(Paragraph("Key Inputs & Assumptions", s["section"]))

    left = [
        ["Parameter", "Value"],
        ["Purchase Price",            _fmt_eur(inp.purchase_price)],
        ["Mortgage Amount",           _fmt_eur(inp.mortgage_amount)],
        ["Interest Rate",             _fmt_pct(inp.interest_rate)],
        ["Mortgage Term",             f"{inp.mortgage_term} years"],
        ["Fixed-Rate Period",         f"{inp.fixed_rate_period} years"],
        ["WOZ Value",                 _fmt_eur(inp.woz_value)],
        ["Marginal Tax Rate",         _fmt_pct(inp.tax_rate)],
        ["Buyer Under 35 & First Home?", "Yes" if inp.under_35_first else "No"],
        ["New-Build Property?",       "Yes" if inp.new_build else "No"],
    ]
    right = [
        ["Parameter", "Value"],
        ["Home Appreciation (p.a.)",  _fmt_pct(inp.appreciation)],
        ["Price-to-Rent Ratio",       f"{inp.price_to_rent:.0f}×"],
        ["Monthly Rent (derived)",    _fmt_mo(inp.purchase_price / (inp.price_to_rent * 12))],
        ["Rent Increase (p.a.)",      _fmt_pct(inp.rent_increase)],
        ["Stock Market Return (p.a.)",_fmt_pct(inp.stock_return)],
        ["Maintenance Reserve (p.a.)",_fmt_pct(inp.maintenance_pct)],
        ["Erfpacht Canon",            _fmt_mo(inp.erfpacht)],
        ["VvE Service Charge",        _fmt_mo(inp.vve)],
        ["Buyer's Agent",             "Yes" if inp.buyers_agent else "No"],
        ["Bank Guarantee",            "Yes" if inp.bank_guarantee else "No"],
    ]

    col_w = (W - 2 * MARGIN - 0.5 * cm) / 2
    for data in (left, right):
        pass  # placeholder — built below

    tl = Table(left,  colWidths=[col_w * 0.6, col_w * 0.4])
    tr = Table(right, colWidths=[col_w * 0.6, col_w * 0.4])
    for t in (tl, tr):
        t.setStyle(_cost_table_style())
    two_col = Table([[tl, tr]], colWidths=[col_w + 0.25 * cm, col_w + 0.25 * cm])
    two_col.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"),
                                  ("LEFTPADDING", (0,0),(-1,-1), 0),
                                  ("RIGHTPADDING",(0,0),(-1,-1), 4)]))
    story.append(two_col)
    story.append(Spacer(1, 10))

    # --- Due diligence checklist ---
    story.append(Paragraph("Due Diligence Checklist", s["section"]))
    dd_data = [
        ["Item", "Status / Value", "Why It Matters"],
        ["Erfpacht Type",            "Perpetual / Temporary",   "Temporary canon can increase sharply at revision"],
        ["Erfpacht Revision Date",   "—",                       "Date when canon is renegotiated"],
        ["Erfpacht Buyout Status",   "Bought off / Annual",     "Bought-off = no ongoing canon cost"],
        ["VvE Active MJOP?",         "Yes / No",                "Multi-year maintenance plan = healthy association"],
        ["VvE Reserve Fund Adequate?","Yes / No",               "Underfunded VvE → surprise special assessments"],
        ["Energy Label",             "A–G",                     "Label A/B = lower energy bills; required disclosure"],
        ["WOZ vs. Asking Price",     f"{_fmt_eur(inp.woz_value)} vs {_fmt_eur(inp.purchase_price)}", "Large gap may signal over/under-pricing"],
        ["Year of Construction",     "—",                       "Pre-1993 = potential asbestos / lower insulation"],
        ["Building Type",            "Apartment / House",       "Apartment requires VvE; house may have more maintenance"],
    ]
    dd_table = Table(dd_data, colWidths=[3.8*cm, 4.5*cm, 8.0*cm])
    dd_table.setStyle(_cost_table_style(total_row=None))
    story.append(dd_table)

    return story


def _page2(inp: ReportInputs, bc, mc, sc, s) -> list:
    story = []
    story.append(Paragraph("Buying Costs Breakdown", s["section"]))
    story.append(HRFlowable(width="100%", thickness=1, color=DARK_BLUE, spaceAfter=6))

    # Property-specific
    story.append(Paragraph("Property-Specific Costs", s["body"]))
    prop_data = [
        ["Item", "Amount (€)", "Notes"],
        ["Transfer Tax (Overdrachtsbelasting)", _fmt_eur(bc.transfer_tax),
         "0% — under-35 first-home exemption" if bc.transfer_tax == 0 and inp.under_35_first
         else ("0% — new-build exemption" if inp.new_build else "2% of purchase price")],
        ["Structural Survey (Bouwkundige keuring)", _fmt_eur(bc.structural_survey), "Mid-range estimate"],
        ["Buyer's Agent Fee (Aankoopmakelaar)",
         _fmt_eur(bc.buyers_agent_cost),
         "1.5% + 21% VAT" if inp.buyers_agent else "Not used"],
        ["Subtotal — Property Specific", _fmt_eur(bc.subtotal_property_specific), ""],
    ]
    t = Table(prop_data, colWidths=[6.5*cm, 2.8*cm, 7.0*cm])
    t.setStyle(_cost_table_style(total_row=len(prop_data)-1))
    story.append(t)
    story.append(Spacer(1, 8))

    # Transaction & financing
    story.append(Paragraph("Transaction & Financing Costs", s["body"]))
    tx_data = [
        ["Item", "Amount (€)", "Notes"],
        ["Notary — Deed of Transfer",        _fmt_eur(bc.notary_deed_transfer),    "Fixed mid-range"],
        ["Notary — Mortgage Deed",           _fmt_eur(bc.notary_mortgage_deed),    "Fixed mid-range"],
        ["Kadaster Registration",            _fmt_eur(bc.kadaster),                "€90–180 range"],
        ["Property Appraisal (Taxatierapport)", _fmt_eur(bc.appraisal),            "€500–750 range"],
        ["Mortgage Advisor Fee",             _fmt_eur(bc.mortgage_advisor),        "€1,800–2,750 range"],
        ["Bank Guarantee Fee",               _fmt_eur(bc.bank_guarantee_fee),
         "1% of 10% deposit" if inp.bank_guarantee else "Not used"],
        ["Subtotal — Transaction & Financing", _fmt_eur(bc.subtotal_transaction_financing), ""],
    ]
    t2 = Table(tx_data, colWidths=[6.5*cm, 2.8*cm, 7.0*cm])
    t2.setStyle(_cost_table_style(total_row=len(tx_data)-1))
    story.append(t2)
    story.append(Spacer(1, 8))

    # Totals box
    totals_data = [
        ["Summary",                    ""],
        ["Purchase Price",             _fmt_eur(inp.purchase_price)],
        ["Total Buying Costs",         _fmt_eur(bc.total_buying_costs)],
        ["Buying Costs as % of Price", _fmt_pct(bc.buying_costs_pct)],
        ["Own Funds Required at Closing", _fmt_eur(bc.own_funds_required)],
    ]
    t3 = Table(totals_data, colWidths=[8*cm, 4*cm])
    t3.setStyle(TableStyle([
        ("BACKGROUND",   (0, 0), (-1, 0),  DARK_BLUE),
        ("TEXTCOLOR",    (0, 0), (-1, 0),  WHITE),
        ("FONTNAME",     (0, 0), (-1, 0),  "Helvetica-Bold"),
        ("FONTNAME",     (0, 4), (-1, 4),  "Helvetica-Bold"),
        ("BACKGROUND",   (0, 4), (-1, 4),  LIGHT_BLUE),
        ("FONTSIZE",     (0, 0), (-1, -1), 9),
        ("ROWBACKGROUNDS",(0,1), (-1, 3),  [WHITE, LIGHT_GRAY]),
        ("GRID",         (0, 0), (-1, -1), 0.3, colors.HexColor("#CCCCCC")),
        ("ALIGN",        (1, 0), (-1, -1), "RIGHT"),
        ("TOPPADDING",   (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 5),
        ("LEFTPADDING",  (0, 0), (-1, -1), 8),
    ]))
    story.append(t3)
    story.append(Spacer(1, 10))

    # Monthly cost breakdown
    story.append(Paragraph("Monthly Cost Breakdown — Year 1", s["section"]))
    monthly_data = [
        ["Item", "Monthly (€)", "Notes"],
        ["Gross Mortgage Payment (annuity)", _fmt_mo(mc.mortgage_payment),
         f"PMT at {_fmt_pct(inp.interest_rate)}, {inp.mortgage_term}yr"],
        ["Mortgage Interest Deduction (Hypotheekrenteaftrek)",
         _fmt_mo(mc.mortgage_interest_deduction),
         f"Interest yr1 × {_fmt_pct(inp.tax_rate)} tax rate"],
        ["Net Mortgage Cost (Year 1)",       _fmt_mo(mc.net_mortgage_cost_yr1), ""],
        ["Erfpacht Canon (ground lease)",    _fmt_mo(mc.erfpacht),   "User input"],
        ["VvE Service Charge",               _fmt_mo(mc.vve),        "User input"],
        ["Property Tax & Municipal Levies",  _fmt_mo(mc.property_tax), "€1,800/yr estimate"],
        ["Home Insurance",                   _fmt_mo(mc.home_insurance), "Fixed"],
        ["Eigenwoningforfait tax impact",    _fmt_mo(mc.eigenwoningforfait_tax_impact),
         f"WOZ × 0.35% / 12 × {_fmt_pct(inp.tax_rate)}"],
        ["Total Running Costs",              _fmt_mo(mc.total_running_costs), ""],
        ["TOTAL NET MONTHLY COST (Year 1)",  _fmt_mo(mc.total_monthly_yr1), ""],
    ]
    t4 = Table(monthly_data, colWidths=[6.5*cm, 2.8*cm, 7.0*cm])
    t4.setStyle(TableStyle([
        ("BACKGROUND",   (0, 0),  (-1, 0),  DARK_BLUE),
        ("TEXTCOLOR",    (0, 0),  (-1, 0),  WHITE),
        ("FONTNAME",     (0, 0),  (-1, 0),  "Helvetica-Bold"),
        ("BACKGROUND",   (0, 3),  (-1, 3),  LIGHT_BLUE),
        ("FONTNAME",     (0, 3),  (-1, 3),  "Helvetica-Bold"),
        ("BACKGROUND",   (0, 9),  (-1, 9),  LIGHT_BLUE),
        ("FONTNAME",     (0, 9),  (-1, 9),  "Helvetica-Bold"),
        ("BACKGROUND",   (0, 10), (-1, 10), DARK_BLUE),
        ("TEXTCOLOR",    (0, 10), (-1, 10), WHITE),
        ("FONTNAME",     (0, 10), (-1, 10), "Helvetica-Bold"),
        ("FONTSIZE",     (0, 0),  (-1, -1), 8.5),
        ("ROWBACKGROUNDS",(0, 1), (-1, 8),  [WHITE, LIGHT_GRAY]),
        ("GRID",         (0, 0),  (-1, -1), 0.3, colors.HexColor("#CCCCCC")),
        ("ALIGN",        (1, 0),  (-1, -1), "RIGHT"),
        ("TOPPADDING",   (0, 0),  (-1, -1), 4),
        ("BOTTOMPADDING",(0, 0),  (-1, -1), 4),
        ("LEFTPADDING",  (0, 0),  (-1, -1), 6),
    ]))
    story.append(t4)
    story.append(Spacer(1, 10))

    # Selling costs
    story.append(Paragraph("Estimated Selling Costs (at Purchase Price)", s["section"]))
    sell_data = [
        ["Item", "Amount (€)", "Notes"],
        ["Seller's Agent (Verkoopmakelaar)",  _fmt_eur(sc.sellers_agent),  "1.5% + 21% VAT"],
        ["Capital Gains Tax",                 "€0",                         "Not levied on primary residence in NL"],
        ["Transfer Tax (paid by buyer)",      "€0",                         "Seller does not pay"],
        ["Total Selling Costs",               _fmt_eur(sc.total_selling_costs), ""],
        ["As % of Sale Price",                _fmt_pct(sc.selling_costs_pct),   ""],
    ]
    t5 = Table(sell_data, colWidths=[6.5*cm, 2.8*cm, 7.0*cm])
    t5.setStyle(_cost_table_style(total_row=len(sell_data)-2))
    story.append(t5)

    return story


def _page3(ht, rt, breakeven_months, chart_path, monthly_chart_path, s) -> list:
    story = []
    story.append(Paragraph("Scenario A — Buy vs. Rent (Same Starting Capital)", s["section"]))
    story.append(HRFlowable(width="100%", thickness=1, color=DARK_BLUE, spaceAfter=6))

    buy30  = ht[30]
    rent30 = rt[30]

    # Summary box
    be_str = "No crossover" if breakeven_months is None else (
        f"{breakeven_months} months ({breakeven_months // 12} yr {breakeven_months % 12} mo)"
    )

    sum_data = [
        ["", "HOMEOWNER", "RENTER"],
        ["Home / Portfolio Value at Year 30",
         _fmt_eur(buy30.home_value),
         _fmt_eur(rt[30].stock_portfolio)],
        ["Mortgage Balance",   _fmt_eur(buy30.mortgage_balance), "—"],
        ["Home Equity",        _fmt_eur(buy30.home_equity),      "—"],
        ["Total Cash Outflow", _fmt_eur(buy30.cash_burned),      _fmt_eur(rt[30].rent_paid_cumulative)],
        ["NET WEALTH at Year 30",
         _fmt_eur(buy30.net_wealth),
         _fmt_eur(rent30.net_wealth)],
    ]
    t = Table(sum_data, colWidths=[6*cm, 4.5*cm, 4.5*cm])
    t.setStyle(TableStyle([
        ("BACKGROUND",   (0, 0),  (-1, 0),  DARK_BLUE),
        ("TEXTCOLOR",    (0, 0),  (-1, 0),  WHITE),
        ("FONTNAME",     (0, 0),  (-1, 0),  "Helvetica-Bold"),
        ("BACKGROUND",   (0, -1), (-1, -1), LIGHT_BLUE),
        ("FONTNAME",     (0, -1), (-1, -1), "Helvetica-Bold"),
        ("FONTSIZE",     (0, 0),  (-1, -1), 9),
        ("ROWBACKGROUNDS",(0, 1), (-1, -2), [WHITE, LIGHT_GRAY]),
        ("GRID",         (0, 0),  (-1, -1), 0.3, colors.HexColor("#CCCCCC")),
        ("ALIGN",        (1, 0),  (-1, -1), "RIGHT"),
        ("TOPPADDING",   (0, 0),  (-1, -1), 5),
        ("BOTTOMPADDING",(0, 0),  (-1, -1), 5),
        ("LEFTPADDING",  (0, 0),  (-1, -1), 8),
    ]))
    story.append(t)
    story.append(Spacer(1, 8))

    # Breakeven callout
    be_box = Table(
        [[Paragraph("Breakeven (months from purchase)", s["highlight_sub"])],
         [Paragraph(be_str, s["callout_green"])]],
        colWidths=[W - 2 * MARGIN],
    )
    be_box.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), LIGHT_GREEN),
        ("BOX",        (0, 0), (-1, -1), 1.5, GREEN),
        ("TOPPADDING",    (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    story.append(be_box)
    story.append(Spacer(1, 10))

    # Chart 1
    if os.path.exists(chart_path):
        img_w = W - 2 * MARGIN
        img_h = img_w * 0.55
        story.append(Image(chart_path, width=img_w, height=img_h))
    story.append(Spacer(1, 8))

    # Monthly cost comparison chart
    if os.path.exists(monthly_chart_path):
        img_w = W - 2 * MARGIN
        img_h = img_w * 0.4
        story.append(Image(monthly_chart_path, width=img_w, height=img_h))

    return story


def _page4(inp, ht, sb_table, chart_path, s) -> list:
    story = []
    story.append(Paragraph(
        f"Scenario B — Best Use of {_fmt_eur(inp.purchase_price)} in Cash",
        s["section"]))
    story.append(HRFlowable(width="100%", thickness=1, color=DARK_BLUE, spaceAfter=6))

    sb30 = sb_table[30]
    sum_data = [
        ["Strategy", "Net Wealth at Year 30"],
        ["Cash Buyer",                    _fmt_eur(sb30.cash_buyer)],
        ["Leveraged Buyer + Stocks",      _fmt_eur(sb30.leveraged_buyer)],
        ["Pure Investor (Rent + Invest)", _fmt_eur(sb30.pure_investor)],
    ]
    t = Table(sum_data, colWidths=[8*cm, 5*cm])
    t.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, 0),  DARK_BLUE),
        ("TEXTCOLOR",     (0, 0), (-1, 0),  WHITE),
        ("FONTNAME",      (0, 0), (-1, 0),  "Helvetica-Bold"),
        ("BACKGROUND",    (0, 2), (-1, 2),  LIGHT_BLUE),
        ("FONTNAME",      (0, 2), (-1, 2),  "Helvetica-Bold"),
        ("FONTSIZE",      (0, 0), (-1, -1), 9),
        ("ROWBACKGROUNDS",(0, 1), (-1, -1), [WHITE, LIGHT_GRAY]),
        ("GRID",          (0, 0), (-1, -1), 0.3, colors.HexColor("#CCCCCC")),
        ("ALIGN",         (1, 0), (-1, -1), "RIGHT"),
        ("TOPPADDING",    (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING",   (0, 0), (-1, -1), 8),
    ]))
    story.append(t)
    story.append(Spacer(1, 10))

    if os.path.exists(chart_path):
        img_w = W - 2 * MARGIN
        img_h = img_w * 0.55
        story.append(Image(chart_path, width=img_w, height=img_h))

    story.append(Spacer(1, 10))
    story.append(Paragraph(
        f"<b>Key Insight — The Leverage Effect:</b> The Leveraged Buyer strategy combines "
        f"home ownership (mortgage at {_fmt_pct(inp.interest_rate)}) with investing the remaining "
        f"equity in the stock market (assumed {_fmt_pct(inp.stock_return)} p.a.). Because the stock "
        f"return ({_fmt_pct(inp.stock_return)}) exceeds the mortgage rate ({_fmt_pct(inp.interest_rate)}), "
        f"leverage amplifies returns significantly over 30 years. The Pure Investor avoids property "
        f"risk but forgoes this amplification. The Cash Buyer eliminates mortgage costs but sacrifices "
        f"leverage entirely.",
        s["insight"]))

    return story


def _page5(ht, rt, s) -> list:
    story = []
    story.append(Paragraph("Year-by-Year: Homeowner Scenario", s["section"]))

    # Homeowner table — show every year
    h_data = [["Yr", "Home Value", "Mortgage Bal.", "Equity",
                "Interest", "Tax Ded.", "Principal", "Running+Maint", "Cash Burned", "Net Wealth"]]
    for row in ht:
        h_data.append([
            str(row.year),
            _fmt_eur(row.home_value),
            _fmt_eur(row.mortgage_balance),
            _fmt_eur(row.home_equity),
            _fmt_eur(row.interest_pretax),
            _fmt_eur(row.tax_deduction),
            _fmt_eur(row.principal_repaid),
            _fmt_eur(row.running_maintenance),
            _fmt_eur(row.cash_burned),
            _fmt_eur(row.net_wealth),
        ])

    col_ws = [0.6*cm, 1.9*cm, 1.9*cm, 1.9*cm, 1.7*cm, 1.7*cm, 1.7*cm, 2.2*cm, 2.2*cm, 2.0*cm]
    t = Table(h_data, colWidths=col_ws, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0),  (-1, 0),  DARK_BLUE),
        ("TEXTCOLOR",     (0, 0),  (-1, 0),  WHITE),
        ("FONTNAME",      (0, 0),  (-1, 0),  "Helvetica-Bold"),
        ("FONTSIZE",      (0, 0),  (-1, -1), 7),
        ("ROWBACKGROUNDS",(0, 1),  (-1, -1), [WHITE, LIGHT_GRAY]),
        ("BACKGROUND",    (0, -1), (-1, -1), LIGHT_BLUE),
        ("FONTNAME",      (0, -1), (-1, -1), "Helvetica-Bold"),
        ("GRID",          (0, 0),  (-1, -1), 0.25, colors.HexColor("#CCCCCC")),
        ("ALIGN",         (1, 0),  (-1, -1), "RIGHT"),
        ("TOPPADDING",    (0, 0),  (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0),  (-1, -1), 2),
        ("LEFTPADDING",   (0, 0),  (-1, -1), 3),
        ("RIGHTPADDING",  (0, 0),  (-1, -1), 3),
    ]))
    story.append(t)
    story.append(Spacer(1, 12))

    story.append(Paragraph("Year-by-Year: Renter Scenario", s["section"]))
    r_data = [["Yr", "Monthly Rent", "Yearly Rent", "Rent Paid (Cum.)",
                "Stock Portfolio", "Net Wealth", "Surplus to Renter"]]
    for row in rt:
        r_data.append([
            str(row.year),
            _fmt_mo(row.monthly_rent),
            _fmt_eur(row.renter_yearly_cost),
            _fmt_eur(row.rent_paid_cumulative),
            _fmt_eur(row.stock_portfolio),
            _fmt_eur(row.net_wealth),
            _fmt_eur(row.surplus_to_renter),
        ])

    col_ws2 = [0.7*cm, 2.2*cm, 2.2*cm, 2.5*cm, 2.8*cm, 2.5*cm, 2.8*cm]
    t2 = Table(r_data, colWidths=col_ws2, repeatRows=1)
    t2.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0),  (-1, 0),  DARK_BLUE),
        ("TEXTCOLOR",     (0, 0),  (-1, 0),  WHITE),
        ("FONTNAME",      (0, 0),  (-1, 0),  "Helvetica-Bold"),
        ("FONTSIZE",      (0, 0),  (-1, -1), 7),
        ("ROWBACKGROUNDS",(0, 1),  (-1, -1), [WHITE, LIGHT_GRAY]),
        ("BACKGROUND",    (0, -1), (-1, -1), LIGHT_BLUE),
        ("FONTNAME",      (0, -1), (-1, -1), "Helvetica-Bold"),
        ("GRID",          (0, 0),  (-1, -1), 0.25, colors.HexColor("#CCCCCC")),
        ("ALIGN",         (1, 0),  (-1, -1), "RIGHT"),
        ("TOPPADDING",    (0, 0),  (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0),  (-1, -1), 2),
        ("LEFTPADDING",   (0, 0),  (-1, -1), 3),
        ("RIGHTPADDING",  (0, 0),  (-1, -1), 3),
    ]))
    story.append(t2)

    return story


def _page6(inp, bc, sc, ht, rt, s) -> list:
    """Sensitivity analysis — vary key parameters."""
    from .calculations import (
        compute_buying_costs, compute_homeowner_table,
        compute_renter_table, compute_breakeven, compute_selling_costs,
    )
    import dataclasses

    story = []
    story.append(Paragraph("Sensitivity Analysis", s["section"]))
    story.append(HRFlowable(width="100%", thickness=1, color=DARK_BLUE, spaceAfter=6))

    # --- Vary appreciation ---
    story.append(Paragraph("Effect of Home Appreciation Rate on Breakeven", s["body"]))
    app_data = [["Appreciation", "Breakeven (months)", "Homeowner NW yr30", "Renter NW yr30"]]
    for app in [0.02, 0.03, 0.04, 0.05, 0.06]:
        i2 = dataclasses.replace(inp, appreciation=app)
        bc2 = compute_buying_costs(i2)
        sc2 = compute_selling_costs(i2)
        ht2 = compute_homeowner_table(i2, bc2, sc2)
        rt2 = compute_renter_table(i2, bc2, ht2)
        be2 = compute_breakeven(ht2, rt2)
        be_str = f"{be2}" if be2 else "No crossover"
        app_data.append([
            _fmt_pct(app),
            be_str,
            _fmt_eur(ht2[30].net_wealth),
            _fmt_eur(rt2[30].net_wealth),
        ])
    t_app = Table(app_data, colWidths=[3*cm, 3.5*cm, 4.5*cm, 4.5*cm])
    t_app.setStyle(_cost_table_style())
    story.append(t_app)
    story.append(Spacer(1, 10))

    # --- Vary stock return ---
    story.append(Paragraph("Effect of Stock Market Return (Renter Scenario)", s["body"]))
    sr_data = [["Stock Return", "Renter NW yr30", "Homeowner NW yr30", "Breakeven (months)"]]
    for sr in [0.06, 0.08, 0.10, 0.12]:
        i2 = dataclasses.replace(inp, stock_return=sr)
        bc2 = compute_buying_costs(i2)
        sc2 = compute_selling_costs(i2)
        ht2 = compute_homeowner_table(i2, bc2, sc2)
        rt2 = compute_renter_table(i2, bc2, ht2)
        be2 = compute_breakeven(ht2, rt2)
        be_str = f"{be2}" if be2 else "No crossover"
        sr_data.append([
            _fmt_pct(sr),
            _fmt_eur(rt2[30].net_wealth),
            _fmt_eur(ht2[30].net_wealth),
            be_str,
        ])
    t_sr = Table(sr_data, colWidths=[3*cm, 4.5*cm, 4.5*cm, 3.5*cm])
    t_sr.setStyle(_cost_table_style())
    story.append(t_sr)
    story.append(Spacer(1, 10))

    # --- Vary interest rate ---
    story.append(Paragraph("Effect of Mortgage Interest Rate", s["body"]))
    ir_data = [["Interest Rate", "Monthly Gross PMT", "Net Monthly yr1", "Breakeven (months)"]]
    for ir in [0.03, 0.035, 0.04, 0.0444, 0.05, 0.055]:
        from .calculations import compute_monthly_costs
        i2 = dataclasses.replace(inp, interest_rate=ir)
        bc2 = compute_buying_costs(i2)
        mc2 = compute_monthly_costs(i2)
        sc2 = compute_selling_costs(i2)
        ht2 = compute_homeowner_table(i2, bc2, sc2)
        rt2 = compute_renter_table(i2, bc2, ht2)
        be2 = compute_breakeven(ht2, rt2)
        be_str = f"{be2}" if be2 else "No crossover"
        ir_data.append([
            _fmt_pct(ir),
            _fmt_mo(mc2.mortgage_payment),
            _fmt_mo(mc2.total_monthly_yr1),
            be_str,
        ])
    t_ir = Table(ir_data, colWidths=[3*cm, 3.5*cm, 3.5*cm, 3.5*cm])
    t_ir.setStyle(_cost_table_style())
    story.append(t_ir)

    return story


# ---------------------------------------------------------------------------
# Main builder
# ---------------------------------------------------------------------------

def build_pdf(
    outputs: ReportOutputs,
    chart1_path: str,
    chart2_path: str,
    monthly_chart_path: str,
    output_path: str,
) -> str:
    inp = outputs.inputs
    bc  = outputs.buying_costs
    mc  = outputs.monthly_costs
    sc  = outputs.selling_costs
    ht  = outputs.homeowner_table
    rt  = outputs.renter_table
    sb  = outputs.scenario_b_table
    be  = outputs.breakeven_months

    s = _make_styles()

    # Build per-page stories
    pages = [
        ("Property Overview & Key Inputs",  _page1(inp, bc, mc, sc, s)),
        ("Buying Costs Breakdown",           _page2(inp, bc, mc, sc, s)),
        ("Scenario A — Buy vs. Rent",        _page3(ht, rt, be, chart1_path, monthly_chart_path, s)),
        ("Scenario B — Best Use of Capital", _page4(inp, ht, sb, chart2_path, s)),
        ("Year-by-Year Tables",              _page5(ht, rt, s)),
        ("Sensitivity Analysis",             _page6(inp, bc, sc, ht, rt, s)),
    ]

    # Flatten into a single story with page breaks and header callbacks
    full_story = []
    for i, (page_title, page_story) in enumerate(pages):
        if i > 0:
            full_story.append(PageBreak())
        full_story.extend(page_story)

    # Document with per-page header/footer
    doc = BaseDocTemplate(
        output_path,
        pagesize=A4,
        leftMargin=MARGIN,
        rightMargin=MARGIN,
        topMargin=1.5 * cm,
        bottomMargin=1.5 * cm,
    )

    # We use a single frame + single page template; header/footer injected via onPage
    page_titles = [t for t, _ in pages]

    class _PageCounter:
        def __init__(self): self.idx = -1
    counter = _PageCounter()

    def _on_page(canvas, doc):
        counter.idx = doc.page - 1
        title = page_titles[min(counter.idx, len(page_titles) - 1)]
        _header_footer(canvas, doc, inp, title)

    frame = Frame(
        MARGIN, 1.2 * cm,
        W - 2 * MARGIN, H - 1.2 * cm - 1.5 * cm,
        id="main",
    )
    template = PageTemplate(id="main", frames=[frame], onPage=_on_page)
    doc.addPageTemplates([template])
    doc.build(full_story)
    return output_path
