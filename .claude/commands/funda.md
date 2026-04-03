Parse a Funda listing and extract inputs for the housing report.

URL to parse: **$ARGUMENTS**

---

## Step 1 — Fetch the listing

Use WebFetch on the URL provided in $ARGUMENTS. Retrieve the full HTML content of the page.

## Step 2 — Extract fields

From the fetched content, extract the following fields. Funda uses Dutch labels — refer to the mapping below. If a field is not present on the page, mark it as `None`.

| ReportInputs field | Dutch label(s) on Funda |
|--------------------|-------------------------|
| `address`          | Page title / breadcrumb (street + house number + city) |
| `purchase_price`   | "Vraagprijs", "Koopprijs", or the main price displayed |
| `vve`              | "Servicekosten", "VvE bijdrage", "Bijdrage VvE" (per month) |
| `erfpacht`         | "Erfpacht", "Canon" — note whether it's afgekocht (bought off) or ongoing; if afgekocht set to 0 |
| `new_build`        | "Nieuwbouw" in the status/type field → True; otherwise False |
| `woz_value`        | "WOZ-waarde" — may not be shown; mark None if absent |

Also extract these as informational context (not direct inputs but useful):
- Living area (`Woonoppervlakte`, m²)
- Plot size (`Perceeloppervlakte`, m²) — for houses
- Build year (`Bouwjaar`)
- Property type (`Soort object/woning`)
- Number of rooms (`Aantal kamers`)
- Energy label (`Energielabel`)
- Ownership type (`Eigendomssituatie`) — "Eigen grond" vs "Erfpacht"

## Step 3 — Output

Present results in this exact format:

### Funda Listing: {address}

**Extracted inputs** (ready to use in ReportInputs):
```
address       = "{address}"
purchase_price = {purchase_price}
vve           = {vve}          # €/mo — 0 if not applicable
erfpacht      = {erfpacht}     # €/mo — 0 if afgekocht or eigen grond
new_build     = {new_build}
woz_value     = {woz_value}    # None if not on listing
```

**Property info** (context only):
- Type: {property_type}
- Living area: {living_area} m²
- Build year: {build_year}
- Rooms: {rooms}
- Energy label: {energy_label}
- Ownership: {ownership_type}

**Still needs manual input** (not available on Funda):
- `mortgage_amount` — how much you plan to borrow
- `interest_rate` — your quoted rate (default 4.44%)
- `mortgage_term` — typically 30 years
- `fixed_rate_period` — your fixed-rate period
- `under_35_first` — are you under 35 buying your first home?
- `buyers_agent` — are you using a buyer's agent?
- `bank_guarantee` — are you using a bank guarantee?
- `appreciation` — expected annual home value growth (default 4%)
- `price_to_rent` — price-to-rent ratio for comparable rentals (default 20)
- `tax_rate` — your marginal income tax rate (default 37.5%)

---

If the page cannot be fetched (bot protection, redirect, etc.), say so clearly and ask the user to paste the listing details as text instead.
