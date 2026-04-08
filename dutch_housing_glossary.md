# Dutch Housing Terms & Input Parameter Glossary

This glossary defines all input parameters and Dutch-specific terms used in the Amsterdam Housing Buy vs. Rent Report.

---

## Parameter Source Summary

Of the 18 user inputs, three groups based on what you need to provide them:

| Source | Parameters |
|--------|-----------|
| **From the listing** | `purchase_price`, `new_build`, `erfpacht`, `vve`, `woz_value` |
| **Buyer-specific** | `under_35_first`, `buyers_agent`, `bank_guarantee`, `mortgage_amount`, `interest_rate`, `mortgage_term`, `fixed_rate_period`, `tax_rate` |
| **Market assumptions** | `appreciation`, `price_to_rent`, `rent_increase`, `stock_return`, `maintenance_pct` |

**Notes:**
- `woz_value` is usually stated in the listing or instantly looked up at [woz-waardeloket.nl](https://www.woz-waardeloket.nl) using the address
- `erfpacht` and `vve` must be disclosed by the seller for any Amsterdam apartment — if missing from the listing, ask the agent before viewing
- `price_to_rent` is not in the listing but can be estimated from comparable rental listings for the same address or building
- `mortgage_amount` has a ceiling set by the listing (`purchase_price`), but the actual amount depends on the buyer's income and the appraisal
- `maintenance_pct` is grouped with market assumptions as it is a modelling convention, not a property-specific fact
- **Utility costs** (`utility_costs`) are not currently in the model — gas, electricity, and water consumption cancel out in the buy vs. rent comparison since both scenarios pay identical bills for the same property. However, they are a significant real monthly cost (~€150–200/mo) and should be included for honest budgeting. See proposed parameter below.

---

## Parameter Summary

User inputs shown in `code`. Derived costs (fixed, formula-driven, or conditional) in plain text.

| # | Name | Example | Description / Formula |
|---|------|---------|----------------------|
| **One-Time Buying — Property & Transaction** | | | |
| 1 | `purchase_price` | €550,000 | Agreed purchase price; basis for most cost calculations |
| 2 | `new_build` | No | Exempt from transfer tax if Yes |
| 3 | `under_35_first` | No | 0% transfer tax if Yes and price ≤ €555k (*startersvrijstelling*) |
| 4 | `buyers_agent` | Yes | Adds 1.5% × 1.21 × price to buying costs if Yes |
| 5 | `bank_guarantee` | Yes | Adds 0.1% × price; needed when buyer lacks liquid cash for the 10% deposit (*waarborgsom*) — typical with a near-100% mortgage |
| 6 | Structural survey (*bouwkundige keuring*) | €300 | Fixed mid-range estimate |
| 7 | Notary — deed of transfer (*akte van levering*) | €1,250 | Fixed mid-range estimate |
| 8 | Kadaster registration | €135 | Flat fee per deed, set by government tariff; transfer deed only — mortgage deed registration (~€135) is a separate fee not included in the model |
| **One-Time Buying — Mortgage** | | | |
| 9 | `mortgage_amount` | €550,000 | Loan amount; max 100% of appraised value |
| 9b | `use_nhg` *(proposed)* | No | NHG guarantee — adds 0.6% × `mortgage_amount` as one-time premium; in return lowers `interest_rate` by ~0.3–0.5%. Only available if `mortgage_amount` ≤ NHG limit (~€435,000 in 2026) |
| 10 | Property appraisal (*taxatie*) | €625 | €500–750 range; required by the bank before lending |
| 11 | Mortgage advisor (*hypotheekadviseur*) | €2,275 | €1,800–2,750 range; optional but recommended |
| 12 | Notary — mortgage deed (*hypotheekakte*) | €750 | Fixed mid-range estimate |
| **Mortgage** | | | |
| 13 | `interest_rate` | 4.44% | Annual mortgage interest rate |
| 14 | `mortgage_term` | 30 years | Total repayment period |
| 15 | `fixed_rate_period` | 10 years | Rate lock-in period; early exit triggers *boeterente* |
| 16 | `tax_rate` | 37.5% | Marginal income tax rate; scales both deduction and eigenwoningforfait |
| 17 | `woz_value` | €700,000 | Municipality-assessed value; basis for eigenwoningforfait and OZB |
| 18 | Mortgage interest portion | ~€2,035/mo yr 1 | `mortgage_balance` × `interest_rate` / 12; declines with amortisation |
| 19 | Hypotheekrenteaftrek benefit | ~−€763/mo yr 1 | Mortgage interest × `tax_rate`; declines with amortisation |
| 20 | Eigenwoningforfait tax charge | ~€77/mo | 0.35% × `woz_value` × `tax_rate` / 12; scales with `appreciation` |
| **Monthly Property Costs** | | | |
| 21 | `erfpacht` | €200/mo | Ground lease canon; €0 if bought off |
| 22 | `vve` | €250/mo | Owners' association service charge |
| 23 | `maintenance_pct` | 0.2%/yr | Interior upkeep as % of current home value; scales with `appreciation` |
| 23b | `utility_costs` *(proposed)* | €175/mo | Monthly gas (if applicable) + electricity + water. Structure depends on heating type: gas properties pay a variable gas bill + ~€20–25/mo standing charge; heat pump properties pay higher electricity but no gas; district heating pays a flat provider fee. Water adds ~€21/mo regardless. Cancels out in buy vs. rent comparison but needed for honest monthly budgeting |
| 24 | Home insurance (*opstalverzekering*) | €30/mo | Fixed flat rate |
| 25 | Sewage levy (*rioolheffing*) | ~€19/mo | Owner only; Amsterdam charges to the property owner, not the occupant |
| 26 | Waste collection (*afvalstoffenheffing*) | ~€33/mo | **Renter also pays** — charged to the occupant (*gebruiker*); renters receive this bill directly |
| 27 | Water board — residents (*ingezetenenomslag*) | ~€7/mo | **Renter also pays** — flat per-resident charge regardless of tenure |
| 28 | OZB — property tax (*eigenaarsgedeelte*) | ~€25/mo | Owner only; residential user portion (*gebruikersgedeelte*) abolished 2006. 0.0428% × `woz_value` / 12; scales with `appreciation` |
| 29 | Water board — built property (*gebouwd*) | ~€23/mo | ~0.04% × `woz_value` / 12; scales with `appreciation` |
| **Scenario Assumptions** | | | |
| 30 | `appreciation` | 4.0%/yr | Annual home price growth; governs all WOZ-linked cost increases |
| 31 | `price_to_rent` | 20× | Derives monthly rent: `purchase_price` ÷ (ratio × 12) |
| 32 | `rent_increase` | 3.0%/yr | Annual rent inflation |
| 33 | `stock_return` | 10.0%/yr | Assumed **gross** return on index fund portfolio (renter scenario). The renter's portfolio is subject to Box 3 wealth tax (~2.2%/yr on portfolio value above the ~€57,000 exemption), reducing the effective net return to roughly 7–8% at typical portfolio sizes. The model does not apply Box 3, which overstates the renter's net wealth over 30 years |
| **Selling** | | | |
| 34 | Seller's agent (*verkoopmakelaar*) | ~1.815% of sale price | 1.5% × 1.21 × sale price |
| 35 | Capital gains tax | €0 | Not levied on primary residences in NL |
| 36 | Transfer tax (seller's side) | €0 | Paid by the buyer, not the seller |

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
| Property appraisal (*taxatie*) | €500–750; example €625 | Required only if taking a mortgage; not needed for cash buyers |
| Mortgage advisor (*hypotheekadviseur*) | €1,800–2,750; example €2,275 | Optional — can go direct to a bank, but independent advice is strongly recommended |
| NHG premium (*borgtochtprovisie*) | 0.6% × `mortgage_amount` | Only if `use_nhg`; not applicable above ~€435,000 mortgage |
| **Fixed subtotal** (survey + notary × 2 + kadaster) | **€2,435** | Appraisal and advisor add ~€2,900 at examples if applicable |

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

> **Renter levy note**: *afvalstoffenheffing* (~€33/mo) and *ingezetenenomslag* (~€7/mo) are paid by renters too — they are not exclusively ownership costs. Strictly speaking, these ~€40/mo should appear in both the buyer and renter scenarios and therefore not affect the net wealth comparison. The current model counts them only on the owner side, which slightly overstates the cost of buying relative to renting.

---

### Selling Costs

| Cost | Value / Formula | Notes |
|------|----------------|-------|
| Seller's agent (*verkoopmakelaar*) | 1.5% × 1.21 × sale price | Known as %; €-amount depends on future sale price |
| Capital gains tax | €0 | Not levied on primary residences in the Netherlands |
| Transfer tax (seller's side) | €0 | Paid by the buyer, not the seller |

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
Monthly contribution to the building's *Vereniging van Eigenaren* (owners' association). Covers shared maintenance, building insurance, and the *MJOP* reserve fund. Range: €100–400+/mo.

The model treats this as fixed, but in practice VvE charges change over time — typically upward. The main drivers:

**Predictable increases:**
- **Annual budget vote** — the VvE holds an *Algemene Ledenvergadering* (ALV, annual general meeting) each year where the budget is approved and the monthly charge can be adjusted by member vote
- **MJOP revisions** — the multi-year maintenance plan is updated every 5–10 years; as buildings age and planned works approach, required reserves typically increase
- **Inflation** — building maintenance, insurance, and contractor costs rise over time, gradually pushing up the budget

**Unpredictable increases:**
- **Special assessments** (*extra bijdrage* / *naheffing*) — if the reserve fund is insufficient for a major unexpected repair (roof, facade, elevator, foundation), the VvE can levy a one-off charge on all owners, sometimes running to thousands of euros per apartment
- **Energy upgrade requirements** — increasingly, VvE's are being pushed (or legally required) to invest in insulation, heat pumps, or solar panels for communal areas, which can cause step-changes in the monthly charge
- **Underfunded reserve catch-up** — a VvE that has historically charged too little will need to significantly increase contributions once the shortfall becomes apparent

**What this means for the model:**
The `vve` input captures the charge at the time of purchase. For a 30-year horizon, treating it as flat understates true costs — a reasonable adjustment would be to grow it in line with `rent_increase` (inflation proxy) for the predictable component, on top of which special assessments are unmodelled tail risk. An underfunded VvE at purchase is a red flag precisely because it signals future catch-up increases are likely.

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

## Mortgage Clauses & Expat Considerations

### Standard Mortgage Clauses

**Penalty-free repayment allowance (boetevrije ruimte)**
Most Dutch mortgages allow you to repay a portion of the original principal each year without triggering a early repayment penalty (boeterente). The standard allowance is **10–20% of the original loan per year** — the exact percentage is set by the lender and stated in the mortgage offer (hypotheekofferte). Repayments within this allowance are free; anything above it incurs the penalty.

| Lender type | Typical boetevrije ruimte |
|-------------|--------------------------|
| Most major banks | 10% of original principal/yr |
| Some lenders (e.g. Triodos, Knab) | 20% of original principal/yr |
| NHG mortgage | Typically 10% |

**Implication:** On a €550,000 mortgage at 10% allowance, you can repay up to €55,000/year penalty-free. If you plan to overpay aggressively, compare lenders on this figure — it can meaningfully affect your total interest cost.

---

**Early repayment penalty (boeterente)**
If you repay more than the boetevrije ruimte allows — or repay the entire mortgage early — during the fixed-rate period, the bank charges a penalty. It is calculated as the **interest differential** between your original rate and the current market rate for the remaining fixed period, applied to the amount being repaid early.

Example: original rate 4.44%, current market rate 3.5%, 5 years remaining on a €400,000 balance → penalty ≈ €400,000 × (4.44% − 3.5%) × ~4.5 years ≈ ~€17,000.

When rates have risen since you fixed, the penalty is zero or minimal (the bank is happy to get the money back at a now-higher rate). When rates have fallen, the penalty is substantial.

---

**Owner-occupancy requirement (eigenwoningvereiste)**
Dutch residential mortgages are issued specifically for a primary residence. The contract requires that you live in the property as your main home. This has two significant implications:

1. **Rental prohibition (verhuurverbod)** — see below
2. **Tax treatment** — the mortgage interest deduction (hypotheekrenteaftrek) and eigenwoningforfait only apply while the property is your primary residence (Box 1). If you move out, the property shifts to Box 3, you lose the deduction, and a different tax treatment applies.

---

**Rental prohibition (verhuurverbod)**
Virtually all Dutch residential mortgages contain an explicit clause prohibiting rental of the property without the bank's prior written consent. This is not a minor condition — breaching it gives the bank the right to **demand immediate full repayment** of the mortgage (opeisbaarheid).

**If you want to rent the property out:**
- You must request written permission from the bank before doing so
- Most banks will only grant temporary permission (e.g. if you are on a short-term international assignment) — not indefinite rental
- NHG mortgages: the NHG guarantee immediately lapses on rental; the interest rate benefit is lost
- Permanent rental requires refinancing to a **buy-to-let mortgage** (verhuurhypotheek) — a different product with meaningfully different terms (see below)

**Tax consequences of renting out:**
- Property exits the eigenwoningregime (Box 1) and enters Box 3
- Hypotheekrenteaftrek (mortgage interest deduction) is lost entirely
- Eigenwoningforfait no longer applies
- The property's net value is instead taxed annually under Box 3 wealth tax (~2.2% effective rate on the equity)

---

**Buy-to-let mortgage (verhuurhypotheek)**
A separate mortgage product for properties that will be rented out. Key differences from a residential mortgage:

| Feature | Residential mortgage | Buy-to-let mortgage |
|---------|---------------------|-------------------|
| Interest rate | ~4–5% | ~5–7% |
| Maximum LTV | 100% | 70–80% |
| Hypotheekrenteaftrek | Yes (primary residence) | No |
| Rental income assessment | N/A | Lender assesses rental yield |
| NHG | Available (if ≤ €435k) | Not available |

If you intend to eventually rent the property out, the financial model changes substantially — higher rate, lower LTV, and no tax deduction mean the buy-to-let scenario is significantly more expensive than the owner-occupier scenario modelled here.

---

### Expat-Specific Considerations

**EU vs. non-EU citizenship**
EU/EEA citizens have the same rights as Dutch nationals to purchase property and obtain a mortgage. Non-EU citizens (including UK nationals post-Brexit, Americans, Australians, etc.) can also buy and borrow, but face additional lender scrutiny and some banks will decline non-EU applicants outright — particularly for higher LTV mortgages. An independent mortgage advisor is especially important for non-EU expats as they know which lenders are expat-friendly.

**Residency and BSN requirement**
To obtain a Dutch mortgage you must:
- Be registered at a Dutch address (ingeschreven bij de gemeente)
- Have a BSN (burgerservicenummer — citizen service number) and DigiD
- Non-residents applying for a Dutch mortgage face very restricted options and typically much lower maximum LTV (60–70%)

**Employment contract type**
Lenders are cautious about temporary contracts. If you are on a fixed-term contract:
- Many lenders require the contract to have at least 6–12 months remaining
- A *werkgeversverklaring* (employer's intention statement) saying the contract is expected to be renewed helps significantly
- Self-employed expats and those employed by a foreign company face the most restrictions — some lenders will not lend to these profiles at all

**30% ruling (30%-regeling)**
The Dutch 30% ruling allows qualifying expats to receive 30% of their gross salary tax-free. For mortgage purposes:
- Most lenders only count the **base taxable salary** (after applying the ruling) for affordability calculations — not the gross including the tax-free portion
- This reduces your maximum mortgage compared to what your total gross salary would suggest
- Some lenders treat it differently; your mortgage advisor should specifically address this
- The ruling has a maximum duration (currently 5 years), after which your taxable income increases — this affects your future hypotheekrenteaftrek benefit and affordability

**Leaving the Netherlands — the core expat risk**
If you leave the Netherlands while still holding a residential mortgage:
- You are likely in breach of the owner-occupancy clause
- You must either: sell the property, get written rental permission from the bank (temporary), or refinance to a buy-to-let mortgage
- If you sell during the fixed-rate period, the boeterente applies to the full outstanding balance
- Plan your fixed-rate period length accordingly — a 5-year fixed period gives more flexibility than a 10-year if there is any chance you leave within the decade

**Foreign income and currency risk**
If your income is paid in a foreign currency (USD, GBP, etc.):
- Some Dutch lenders will not accept foreign-currency income at all
- Those that do typically apply a haircut (e.g. count only 80% of converted income) to account for exchange rate risk
- Your mortgage advisor should identify lenders that accept your specific income profile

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
An independent inspection of the physical condition of a property, carried out by a certified building advisor (*bouwkundig adviseur*). Distinct from the *taxatie* (appraisal), which determines value — the *bouwkundige keuring* determines condition.

**What it covers:**
- Structural elements: foundation, load-bearing walls, floors, roof construction
- Exterior: facade, brickwork, pointing, gutters, drainage
- Woodwork: window frames, doors, floors — checked for rot and woodworm
- Roof covering: tiles, flat roof membranes, flashings
- Basic installations: plumbing, drainage, electrical panel age
- Insulation and moisture/damp issues
- Asbestos risk flag for properties built before 1994

**What it does not cover:**
- Interior finishes or cosmetic condition
- Foundation investigation (*funderingsonderzoek*) — this is a separate, more expensive study. Particularly relevant in Amsterdam, where many properties rest on wooden piles below the water table that can rot over time. If foundation risk is suspected, a separate investigation is strongly advised.
- Legal or planning issues (handled by the notary)

**The report:**
The inspector produces a written *keuringsrapport* rating the condition of each element and estimating two cost figures: immediate repair costs and expected maintenance costs over the next 5–10 years. The immediate repair cost estimate is the critical number — buyers typically negotiate a price reduction or invoke a get-out clause (*ontbindende voorwaarde*) if it exceeds a pre-agreed threshold, commonly 2% of the purchase price or a fixed amount around €10,000.

**Who initiates and performs it:**
The **buyer** initiates and pays for the survey — it is entirely in their interest. The seller has no obligation to commission one, though some proactively do to signal transparency; buyers may still want their own independent report regardless.

The buyer (or their *aankoopmakelaar*) selects and books an independent certified inspector (*bouwkundig adviseur*). The inspector must have no relationship with the seller or seller's agent. The *aankoopmakelaar* will typically recommend inspectors they trust and can handle the scheduling. The seller must provide access to the property but otherwise plays no role in the inspection itself.

The inspector is not the same person as the *taxateur* (appraiser) — they are different professionals with different mandates: the taxateur determines value for the bank; the bouwkundig adviseur determines physical condition for the buyer.

**Process:**
1. Buyer (or *aankoopmakelaar*) books an independent inspector and agrees a time with the seller
2. Inspector visits the property for 1–3 hours; buyer is encouraged to attend and ask questions
3. Written *keuringsrapport* delivered within 2–3 business days
4. Buyer reviews findings and decides to proceed, renegotiate, or pull out under the *ontbindende voorwaarde*

**Costs:**
The fee depends on property size and type. Typical ranges:

| Property type | Typical cost |
|--------------|-------------|
| Apartment up to 100m² | €175–275 |
| House 100–200m² | €275–375 |
| Large house / monumental property | €375–600+ |
| + Asbestos investigation | +€100–200 |
| + Foundation risk assessment | +€300–800 |

The model uses **€300** as a mid-range estimate for a standard Amsterdam apartment. In practice, in a competitive market buyers sometimes skip the survey to make their bid more attractive — this is a financial risk, as undiscovered defects become the buyer's problem after transfer.

**Aankoopmakelaar / Verkoopmakelaar — Buyer's Agent / Seller's Agent**
Licensed real estate agents (*NVM* or *VBO* certified) representing the buyer or seller respectively. The *aankoopmakelaar* acts exclusively for the buyer's interests: advising on valuation, negotiating price, and reviewing legal documents. Commission is typically 1.0–1.5% + 21% BTW of the purchase price.

**MJOP (Meerjarenonderhoudsplan) — Multi-Year Maintenance Plan**
A legally required planning document for VvE associations that outlines scheduled maintenance work for the building over a 10–40 year horizon and ensures the reserve fund is adequately funded. The absence of a current MJOP or an underfunded reserve is a significant red flag.

**Kadaster — Land Registry**
The *Kadaster* (Netherlands Cadastre, Land Registry and Mapping Agency) is the official government authority that registers all real estate ownership, boundaries, and rights in the Netherlands. Registration with the Kadaster is what makes a property transfer or mortgage legally effective against third parties — without it, the transaction exists only on paper between the two parties.

**Fee structure:**
The Kadaster charges a flat fee per deed registered, set by the Dutch government via the *Kadasterwet* tariff schedule and updated periodically. The fee is the same regardless of property value — it is not percentage-based.

| Registration | Fee (2025) |
|-------------|-----------|
| Deed of transfer (*akte van levering*) | ~€135 |
| Mortgage deed (*hypotheekakte*) | ~€135 |
| **Total for a standard mortgage purchase** | **~€270** |

The model includes only €135 (transfer deed). The mortgage deed registration fee is a separate charge not currently included in the model's buying cost calculation.

**Notariële Akte van Levering — Notary Deed of Transfer**
The legal document drawn up by a civil-law notary (*notaris*) that formally transfers ownership of the property from seller to buyer. Must be signed before a notary and registered with the Kadaster.

The fee (model: €1,250; typical range: €900–1,500) is a professional service fee, not a government charge. Dutch civil-law notaries are highly regulated, licensed officers of the law who carry significant personal liability for the transaction — which explains the cost. Their work on a transfer goes well beyond drafting a document:

**Due diligence before signing:**
- Verifies the seller's legal authority to sell (checks for bankruptcy, court orders, co-ownership restrictions)
- Reviews the *voorlopig koopcontract* (preliminary purchase agreement) for completeness
- Checks the Kadaster for any existing encumbrances, liens, or *erfpacht* conditions on the property
- Verifies identity of all signing parties

**Financial settlement on the day:**
- Receives the full purchase price from the buyer's bank into a notary escrow account (*derdengeldenrekening*)
- Pays off any outstanding mortgage the seller has on the property
- Remits *overdrachtsbelasting* (transfer tax) directly to the *Belastingdienst* (tax authority) on behalf of the buyer
- Transfers the net proceeds to the seller
- The notary is personally liable if any of these payments go wrong

**After signing:**
- Submits the signed deed for registration at the Kadaster
- Issues the *eigendomsbewijs* (proof of ownership) to the buyer

**Is it negotiable?**
Yes — notary fees for property transactions were deregulated in the Netherlands and are set by each firm. Online and discount notaries (e.g. *Knab Notaris*, *Notarissen.nl*) often charge €600–900 for straightforward transactions. The buyer chooses the notary and pays the fee. Using a cheaper notary carries no legal disadvantage as long as they are properly certified.

**Hypotheekakte — Mortgage Deed**
The notarial deed recording the mortgage agreement between the buyer and the bank. Like the transfer deed, it must be drawn up by a notary and registered with the Kadaster before the mortgage is legally effective.

**Taxatie / Taxatierapport — Property Appraisal**
An independent valuation of the property by a certified appraiser (*taxateur*). Required by Dutch banks before granting a mortgage — the loan cannot exceed 100% of the appraised value, so the bank needs an independent number to lend against. Not required for cash buyers. Typical cost: €500–750; model uses €625 as the mid-range default.

**Boeterente — Early Repayment Penalty**
A fee charged by the bank if the mortgage is repaid (fully or partially) before the end of the fixed-rate period. The penalty compensates the bank for lost interest income. The amount depends on the remaining term, the current market rate, and the original rate.

**Startersvrijstelling — First-Time Buyer Transfer Tax Exemption**
A transfer tax exemption available to buyers who are under 35 years old, purchasing their first home, and buying a property priced at or below the annual threshold (€555,000 in 2026). Qualifying buyers pay 0% *overdrachtsbelasting* instead of the standard 2%. The buyer must declare eligibility to the notary before the deed is signed; the exemption can only be claimed once in a lifetime.

**Waarborgsom — Purchase Deposit**
The 10% deposit of the purchase price that the buyer must place in escrow with the notary within a few weeks of signing the preliminary purchase agreement (*voorlopig koopcontract*). It serves as security for the seller. Buyers who cannot fund this in cash use a *bankgarantie* (bank guarantee) instead. If the buyer withdraws without a valid *ontbindende voorwaarde* (get-out clause), the deposit is forfeited to the seller.

**Energielabel — Energy Performance Certificate**
A mandatory rating (A++++ to G) indicating the energy efficiency of the property, required for all property sales in the Netherlands. The label is based on insulation quality, heating system, windows, and ventilation. It is the primary determinant of monthly energy costs and is always stated in the listing.

**Why it matters financially:**
The gap between a well-rated and poorly-rated Amsterdam apartment is significant — often €150–300/month in energy bills, which over 30 years compounds into a material difference in total cost of ownership. An E, F, or G label also signals capital expenditure: insulation, heat pump installation, and double glazing upgrades can run €10,000–40,000+.

**Typical monthly energy costs by label** (Amsterdam apartment, 2-person household, 2025 prices):

**Heating systems and gas:**
Not all Amsterdam properties use gas. The heating type is usually stated in the listing and determines the cost structure:

| Heating type | Gas bill | Electricity bill | Standing charges | Notes |
|-------------|----------|-----------------|-----------------|-------|
| Gas boiler (*CV-ketel*) | Variable (consumption) | Low | ~€20–25/mo gas grid (*Liander*) + ~€10/mo electricity | Most common in older properties; volatile gas price risk |
| Heat pump (*warmtepomp*) | €0 | Higher | ~€10/mo electricity only | No gas connection; lower volatility |
| District heating (*stadsverwarming*) | €0 | Low | Flat fee ~€50–80/mo to provider (e.g. Vattenfall) | No gas, no heat pump; cost set by provider contract |

**Amsterdam gas-free policy (*aardgasvrij*):**
Amsterdam aims to have all properties gas-free by 2040. Properties currently on gas will face a mandatory conversion at some point — either a heat pump installation or connection to a district heating network. Estimated cost: €8,000–25,000+ depending on property type and insulation level. This is an unmodelled future capital cost for gas-heated properties.

**Energy cost estimates by label** (Amsterdam, 2-person household, 2025 prices, gas heating unless noted):

| Label | Heating type | Gas | Electricity | Total/mo |
|-------|-------------|-----|------------|---------|
| A++++ / A+++ | Heat pump | €0 | €50–70 | €50–80 |
| A++ / A+ | Heat pump or district heating | €0–flat fee | €40–60 | €80–120 |
| A / B | Efficient gas or heat pump | €40–80 | €40–60 | €120–180 |
| C / D | Gas boiler, moderate insulation | €100–150 | €40–60 | €180–260 |
| E / F | Older gas boiler, poor insulation | €180–270 | €40–60 | €260–380 |
| G | Inefficient gas, uninsulated | €300–450 | €40–60 | €380–550+ |

**Water costs (Waternet Amsterdam):**
Amsterdam's water supply and sewage are both managed by **Waternet**. Water consumption is billed separately from the waterboard taxes already in the model — those are property levies; this is metered usage.

| Component | Basis | Approx. cost |
|-----------|-------|-------------|
| Vastrecht (standing charge) | Fixed per connection | ~€7/mo |
| Verbruik (consumption) | ~€1.50/m³; avg. household ~110 m³/yr | ~€14/mo |
| **Total** | | **~€21/mo** |

Water costs do not vary with energy label and are the same whether you rent or own.

**Model treatment:**
Utility costs (gas, electricity, water) are not included in the current buy vs. rent comparison because they are identical in both scenarios — they cancel out. They should be included as an informational line in the monthly cost breakdown for budgeting purposes, using the proposed `utility_costs` input. The energy portion is driven by the listing's energy label; water adds a roughly fixed ~€21/mo on top.

**Mortgage note:** some lenders (*NHG*, green mortgage products) offer a rate discount of 0.1–0.2% for properties with an A or B label, which would reduce `interest_rate` slightly.

---

**NHG (Nationale Hypotheek Garantie) — National Mortgage Guarantee**
A government-backed guarantee scheme administered by the *Stichting Waarborgfonds Eigen Woningen* (WEW). The NHG guarantees the mortgage lender against loss if the borrower defaults and the sale proceeds don't cover the outstanding balance. In return, participating lenders offer a lower interest rate — typically 0.3–0.5% below non-NHG rates.

**Eligibility (2026):**
- Mortgage amount must not exceed the NHG limit (~€435,000, adjusted annually)
- The property must be the buyer's primary residence
- The mortgage must be an annuity or linear structure (not interest-only)

**Cost:**
A one-time *borgtochtprovisie* (guarantee premium) of **0.6% of the mortgage amount** is paid at closing. For a €400,000 mortgage this is €2,400. This is a buying cost not currently in the model.

**Break-even:**
The premium pays back via the lower interest rate. At 0.4% rate saving on a €400,000 mortgage, the annual saving is ~€1,600/yr — recouping the €2,400 premium in under 2 years. For eligible buyers it is almost always worth taking.

**Model implication:**
The example uses a €550,000 mortgage, which exceeds the NHG limit — so NHG is not applicable to the default scenario. For properties under ~€435,000, `use_nhg` should be added as a parameter: it adds the premium to buying costs and reduces `interest_rate` by ~0.3–0.5%.

---

**Vermogensrendementsheffing — Box 3 Wealth Tax**
An annual tax on savings and investments held in Box 3 (capital income) under the Dutch income tax system. It applies to the net value of assets above a tax-free threshold (~€57,000 per person in 2026) and uses a deemed return rate rather than taxing actual returns.

**How it works (2026 system):**
The tax authority assigns notional return rates to different asset classes:
- Bank savings: ~1.44% deemed return
- Investments (stocks, funds): ~6.04% deemed return
- The combined deemed return is then taxed at **36%**

For a stock portfolio, the effective annual Box 3 burden works out to approximately **6.04% × 36% ≈ 2.2% of portfolio value per year**.

**Impact on the renter scenario:**
The model uses `stock_return` of 10% gross. After Box 3, the net return on a growing portfolio is approximately:

| Portfolio size | Gross return | Box 3 cost | Net return |
|---------------|-------------|-----------|-----------|
| €50,000 (below threshold) | 10.0% | ~€0 | ~10.0% |
| €100,000 | 10.0% | ~€940/yr | ~9.1% |
| €300,000 | 10.0% | ~€5,300/yr | ~8.2% |
| €600,000 | 10.0% | ~€11,900/yr | ~8.0% |

Over 30 years this compounds significantly. The current model overstates the renter's net wealth by not applying Box 3. A conservative adjustment is to reduce `stock_return` to ~7.5–8.0% to approximate a net-of-tax return.

**Note:** The Box 3 system is currently under legal challenge in the Netherlands following a Supreme Court ruling (*kerstarrest*, 2021). The government is transitioning to a system based on actual returns. The exact rate may change; the ~2.2% effective burden is based on 2026 draft rules.

---

**Voorlopig Koopcontract — Preliminary Purchase Agreement**
The binding contract signed by buyer and seller after the offer is accepted, typically within one week. Despite the word *voorlopig* (preliminary), it is legally binding on both parties from the moment of signing. The final ownership transfer happens weeks later at the notary via the *akte van levering*.

**Key contents:**
- Agreed purchase price and any inclusions (*roerende zaken*)
- Transfer date
- *Ontbindende voorwaarden* (get-out clauses) — most commonly financing approval and structural survey results
- *Waarborgsom* (10% deposit) deadline and method (cash or bank guarantee)

**Three-day cooling-off period (*bedenktijd*):**
The buyer (not the seller) has 3 business days after signing to withdraw without penalty or reason. After this window closes, withdrawal without a valid *ontbindende voorwaarde* forfeits the 10% deposit to the seller.

---

**Ontbindende Voorwaarden — Get-Out Clauses**
Conditions written into the *voorlopig koopcontract* that allow the buyer to cancel the purchase without penalty if specific circumstances arise. The two standard clauses in Dutch residential transactions are:

- ***Voorbehoud van financiering*** (financing clause): the buyer can cancel if they cannot obtain mortgage approval within an agreed period (typically 4–6 weeks). The buyer must provide a rejection letter from at least one lender. This is the most common clause and is almost always included.
- ***Voorbehoud van bouwkundige keuring*** (survey clause): the buyer can cancel if the structural survey reveals immediate repair costs above a pre-agreed threshold (typically 2% of purchase price or a fixed amount such as €10,000).

**In competitive markets:**
Buyers sometimes waive one or both clauses to make their offer more attractive. Waiving the financing clause is a significant risk — if the mortgage falls through, the buyer loses the 10% deposit. Waiving the survey clause means accepting the property's condition sight unseen structurally.

---

**Bouwjaar — Year of Construction**
The year the building was originally constructed, always stated in the listing and Kadaster records. It is one of the most informative single data points for assessing risk and costs:

| Era | Key risks and implications |
|-----|--------------------------|
| Pre-1940 | Wooden pile foundations (check *funderingsonderzoek*); likely no cavity wall insulation; asbestos possible in additions/repairs |
| 1940–1970 | Concrete pile or shallow foundation; asbestos common in roofing, flooring, and insulation materials; poor energy efficiency |
| 1970–1993 | Asbestos still used until 1993 ban; improving insulation standards but often still energy label D–F |
| 1994–2010 | Post-asbestos ban; moderate insulation; typically energy label C–D |
| 2011–2020 | Modern insulation standards; typically label A–B |
| Post-2021 | Near-zero energy (*BENG* standard); label A++ or better; heat pump standard |

**Amsterdam-specific note on foundations:**
Many pre-1970 Amsterdam properties rest on wooden piles driven into the peat and sand below the water table. As long as the piles remain submerged they last indefinitely — but if the water table drops (due to leaks, adjacent construction, or drainage changes), the exposed wood rots. Foundation repair (*funderingsherstel*) is one of the largest financial risks in Amsterdam real estate, with costs typically running €50,000–150,000+. A *bouwjaar* before 1970 is a trigger to commission a *funderingsonderzoek* before committing.
