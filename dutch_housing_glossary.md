# Dutch Housing Terms & Input Parameter Glossary

This glossary defines all input parameters and Dutch-specific terms used in the Amsterdam Housing Buy vs. Rent Report.

---

## Input Parameters

These are the 18 values you provide when running the report. Everything else is either calculated from these or fixed by the model.

### Property & Purchase

**`purchase_price` — Purchase Price (€)**
The agreed or asking price for the property. Central to most cost calculations: transfer tax, agent fees, bank guarantee, and the price-to-rent ratio all derive from this figure.

**`new_build` — New-Build Property?**
Whether the property is newly constructed (*nieuwbouw*). New-builds are exempt from *overdrachtsbelasting* (transfer tax) because VAT (*BTW*) is already included in the purchase price.

**`under_35_first` — Buyer Under 35 & First Home?**
Whether the buyer is under 35 and purchasing their first home. Qualifying buyers pay 0% transfer tax on properties up to €555,000 (2026 threshold) under the *startersvrijstelling* exemption. Can only be claimed once in a lifetime.

**`mortgage_amount` — Mortgage Amount (€)**
The loan borrowed from the bank. Dutch law caps this at 100% of the appraised value. Any gap between the purchase price and this amount must be funded from own savings, on top of all buying costs.

**`woz_value` — WOZ Value (€)**
The official government-assessed value of the property (*Waardering Onroerende Zaken*), set annually by the municipality. Determines the monthly *eigenwoningforfait* tax charge and the WOZ-linked portion of municipal levies. Often lower than the purchase price in Amsterdam.

**`buyers_agent` — Using Buyer's Agent?**
Whether an *aankoopmakelaar* is engaged. Strongly recommended in Amsterdam. Fee is 1.5% of the purchase price + 21% VAT, paid at closing.

**`bank_guarantee` — Using Bank Guarantee?**
Whether a *bankgarantie* is used in place of a cash deposit to secure the 10% *waarborgsom* required by the purchase contract. Costs roughly 1% of the deposit amount (i.e. 0.1% of the purchase price).

---

### Mortgage

**`interest_rate` — Mortgage Interest Rate**
The annual rate on the mortgage. Dutch mortgages are typically annuity (*annuïteit*) structures: each monthly payment blends interest and principal, with interest shrinking over time as the balance falls.

**`mortgage_term` — Mortgage Term (years)**
Total repayment period. The standard Dutch term is 30 years; only a 30-year annuity mortgage qualifies for full *hypotheekrenteaftrek* (mortgage interest deduction).

**`fixed_rate_period` — Fixed-Rate Period (years)**
The number of years the interest rate is locked in (*rentevaste periode*). Defines when the rate is renegotiated and the window within which early repayment triggers a *boeterente* penalty.

**`tax_rate` — Marginal Tax Rate**
The buyer's marginal income tax rate (37.5% for most buyers in 2026). Controls two opposing effects: it amplifies the *hypotheekrenteaftrek* benefit (higher rate = bigger deduction) and the *eigenwoningforfait* cost (higher rate = bigger tax charge on deemed rental income).

---

### Monthly Property Costs

**`erfpacht` — Erfpacht Canon (€/mo)**
Monthly ground rent for the land beneath the property. Applies to ~80% of Amsterdam properties, which sit on municipally-owned land. Range: €0 (canon bought off) to €400+/mo. Can reset sharply at contractual revision dates — a key due diligence item.

**`vve` — VvE Service Charge (€/mo)**
Monthly contribution to the building's *Vereniging van Eigenaren* (owners' association). Covers shared maintenance, building insurance, and the *MJOP* reserve fund. Range: €100–400+/mo. An underfunded VvE is a financial liability.

**`maintenance_pct` — Maintenance Reserve (% of value/yr)**
Annual budget for interior upkeep, as a percentage of the home's current value. Scales with appreciation — as the home appreciates, so does the maintenance cost. Default 0.2% covers interior-only costs; exterior is the VvE's responsibility for apartments.

---

### Scenario Assumptions

These are forward-looking estimates that drive the 30-year buy vs. rent comparison. Sensitivity analysis varies each of these to test robustness.

**`appreciation` — Home Price Appreciation (%/yr)**
Assumed annual growth in property value. Also governs WOZ-linked costs (OZB, eigenwoningforfait) since WOZ tracks market value. Long-run Amsterdam average: ~2–4%.

**`price_to_rent` — Price-to-Rent Ratio**
Purchase price divided by annual market rent. Amsterdam typically sits at 20–25×. Used to derive the equivalent monthly rent (`purchase_price ÷ (ratio × 12)`), enabling a like-for-like comparison with buying.

**`rent_increase` — Rent Increase (%/yr)**
Annual rent inflation rate. Free-market (*vrije sector*) rents reset at lease renewal; long-run rate broadly tracks inflation at ~2–3%.

**`stock_return` — Stock Market Return (%/yr)**
Assumed annual return on an index fund portfolio. Used to model the renter's alternative: investing the buying costs and any monthly savings into the market. Long-run historical average: ~7–10%.

---

## Cost Reference

All costs in the model in one place. User inputs are shown in `code`. Fixed values are hardcoded constants.

### One-Time Buying Costs

| Cost | Value / Formula | Type |
|------|----------------|------|
| Transfer tax (*overdrachtsbelasting*) | 2% × `purchase_price` | Input-driven |
| — Under-35 first home ≤ €555k | 0% | Input-driven (exemption) |
| — New-build | 0% | Input-driven (exemption) |
| Buyer's agent (*aankoopmakelaar*) | 1.5% × 1.21 × `purchase_price` | Input-driven (if `buyers_agent`) |
| Bank guarantee (*bankgarantie*) | 0.1% × `purchase_price` | Input-driven (if `bank_guarantee`) |
| Structural survey (*bouwkundige keuring*) | €300 | Fixed |
| Notary — deed of transfer (*akte van levering*) | €1,250 | Fixed |
| Notary — mortgage deed (*hypotheekakte*) | €750 | Fixed |
| Kadaster registration | €135 | Fixed |
| Property appraisal (*taxatie*) | €625 | Fixed |
| Mortgage advisor (*hypotheekadviseur*) | €2,275 | Fixed |
| **Fixed subtotal** | **€5,335** | |

---

### Monthly Costs

| Cost | Value / Formula | Behaviour over 30 years |
|------|----------------|------------------------|
| **Fixed at purchase** | | |
| Mortgage payment (*annuïteit*) | PMT(`interest_rate`, `mortgage_term`, `mortgage_amount`) | Fixed for *rentevaste periode* |
| Erfpacht canon | `erfpacht` | Fixed (watch revision dates) |
| VvE service charge | `vve` | Fixed (watch VvE votes) |
| Home insurance (*opstalverzekering*) | €30 | Fixed flat rate |
| Sewage levy (*rioolheffing*) | ~€19 | Flat; set by municipality |
| Waste collection (*afvalstoffenheffing*) | ~€33 | Flat; set by municipality |
| Water board — residents (*ingezetenenomslag*) | ~€7 | Flat; set by water board |
| **Scales with `appreciation`** | | |
| OZB — property tax (*eigenaarsgedeelte*) | 0.0428% × WOZ / 12 | Rises as WOZ tracks home value |
| Water board — built property (*gebouwd*) | ~0.04% × WOZ / 12 | Rises as WOZ tracks home value |
| Eigenwoningforfait tax charge | 0.35% × WOZ × `tax_rate` / 12 | Rises as WOZ tracks home value |
| Maintenance reserve | `maintenance_pct` × home value / 12 | Rises directly with home value |
| **Declines with amortisation** | | |
| Mortgage interest portion | balance × `interest_rate` / 12 | Falls each year as balance shrinks |
| Hypotheekrenteaftrek benefit | interest × `tax_rate` | Falls with interest; benefit shrinks |

> **OZB rate note**: the municipality sets the OZB percentage annually and can adjust it independently of WOZ movements. Historically modest year-to-year changes; treated as a second-order effect and not modelled separately.

---

### Selling Costs

| Cost | Value / Formula | Notes |
|------|----------------|-------|
| Seller's agent (*verkoopmakelaar*) | 1.5% × 1.21 × sale price | Known as %; €-amount depends on future sale price |
| Capital gains tax | €0 | Not levied on primary residences in the Netherlands |
| Transfer tax (seller's side) | €0 | Paid by the buyer, not the seller |

---

## Dutch Legal & Tax Terms

**Overdrachtsbelasting — Transfer Tax**
A one-time property transfer tax paid by the buyer at the time of purchase. The standard rate is 2% of the purchase price. Exemptions apply for first-time buyers under 35 (*startersvrijstelling*, 0% up to €555,000) and new-build properties (0%, as BTW already applies).

**Hypotheekrenteaftrek — Mortgage Interest Deduction**
A tax benefit allowing homeowners to deduct mortgage interest payments from their taxable income. The deduction is applied at the buyer's marginal tax rate. Since 2023, the deduction rate has been capped and is being phased down over time to align with the lower tax bracket.

**Eigenwoningforfait — Deemed Rental Value**
A notional income added to a homeowner's taxable income to account for the benefit of living in their own home, set at 0.35% of the WOZ value per year. It is partially offset by the *hypotheekrenteaftrek*, but the net effect adds to the owner's tax burden.

**Erfpacht — Ground Lease**
A real-property right allowing someone to use and build on land owned by another party (often the municipality in Amsterdam) in exchange for a periodic *canon* payment. The lease can be *eeuwigdurend* (perpetual) or *tijdelijk* (temporary). Temporary leases carry the risk of significant canon increases at revision dates.

**VvE (Vereniging van Eigenaren) — Homeowners' Association**
The mandatory legal entity for all apartment buildings in the Netherlands. Every apartment owner is automatically a member. The VvE manages the building's shared spaces and infrastructure, levies monthly service charges, and must maintain an *MJOP* (multi-year maintenance plan) and a reserve fund.

**WOZ-waarde — Government-Assessed Property Value**
The official market valuation issued annually by the municipality under the *Wet Waardering Onroerende Zaken*. It serves as the tax base for *eigenwoningforfait*, local property tax (*OZB*), and certain wealth tax calculations.

**Bouwkundige Keuring — Structural Survey**
An independent inspection of the physical condition of a property, carried out by a certified building advisor. Highly recommended before signing a purchase agreement, particularly for older Dutch homes. Typical cost: €200–400.

**Aankoopmakelaar / Verkoopmakelaar — Buyer's Agent / Seller's Agent**
Licensed real estate agents (*NVM* or *VBO* certified) representing the buyer or seller respectively. The *aankoopmakelaar* acts exclusively for the buyer's interests: advising on valuation, negotiating price, and reviewing legal documents. Commission is typically 1.0–1.5% + 21% BTW of the purchase price.

**MJOP (Meerjarenonderhoudsplan) — Multi-Year Maintenance Plan**
A legally required planning document for VvE associations that outlines scheduled maintenance work for the building over a 10–40 year horizon and ensures the reserve fund is adequately funded. The absence of a current MJOP or an underfunded reserve is a significant red flag.

**Kadaster — Land Registry**
The *Kadaster* (Netherlands Cadastre, Land Registry and Mapping Agency) is the official government authority that registers all real estate ownership, boundaries, and rights in the Netherlands. Registration of the transfer deed and mortgage deed with the Kadaster is a mandatory step in every property transaction. Fee: approximately €90–180.

**Notariële Akte van Levering — Notary Deed of Transfer**
The legal document drawn up by a civil-law notary (*notaris*) that formally transfers ownership of the property from seller to buyer. Must be signed before a notary and registered with the Kadaster.

**Hypotheekakte — Mortgage Deed**
The notarial deed recording the mortgage agreement between the buyer and the bank. Like the transfer deed, it must be drawn up by a notary and registered with the Kadaster before the mortgage is legally effective.

**Taxatie / Taxatierapport — Property Appraisal**
An independent valuation of the property by a certified appraiser (*taxateur*). Required by Dutch banks before granting a mortgage, as the loan cannot exceed 100% of the appraised value. Typical cost: €500–750.

**Boeterente — Early Repayment Penalty**
A fee charged by the bank if the mortgage is repaid (fully or partially) before the end of the fixed-rate period. The penalty compensates the bank for lost interest income. The amount depends on the remaining term, the current market rate, and the original rate.

**Startersvrijstelling — First-Time Buyer Transfer Tax Exemption**
A transfer tax exemption available to buyers who are under 35 years old, purchasing their first home, and buying a property priced at or below the annual threshold (€555,000 in 2026). Qualifying buyers pay 0% *overdrachtsbelasting* instead of the standard 2%. The buyer must declare eligibility to the notary before the deed is signed; the exemption can only be claimed once in a lifetime.

**Waarborgsom — Purchase Deposit**
The 10% deposit of the purchase price that the buyer must place in escrow with the notary within a few weeks of signing the preliminary purchase agreement (*voorlopig koopcontract*). It serves as security for the seller. Buyers who cannot fund this in cash use a *bankgarantie* (bank guarantee) instead. If the buyer withdraws without a valid *ontbindende voorwaarde* (get-out clause), the deposit is forfeited to the seller.

**Energielabel — Energy Performance Certificate**
A mandatory rating (A++++ to G) indicating the energy efficiency of the property, required for all property sales in the Netherlands. Higher-rated homes have lower energy bills and tend to command a price premium. The label is based on insulation quality, heating system, windows, and other features. An E, F, or G rating signals significant upgrade costs (insulation, heat pump, double glazing) and may affect mortgage conditions, as some lenders offer preferential rates for energy-efficient homes.
