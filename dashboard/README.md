# Nassau Candy — Shipping Route Efficiency Dashboard

Interactive Streamlit app that reproduces the research paper's findings with live filters.

## Run

```bash
cd dashboard
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Open http://localhost:8501.

## What you can do

- **Filters (sidebar):** order-date range, region, state/province, ship mode, and the delay rule
  (mode-specific SLA or a custom day threshold).
- **Overview:** KPIs, lead-time distribution, quarterly volume/lead-time trend, priority-lane quadrant.
- **Route efficiency:** top/bottom 10 routes, efficiency score, volume-vs-lead-time scatter, full leaderboard.
- **Geographic:** US choropleth of SLA miss rate, regional averages, states to investigate.
- **Ship mode:** time vs promise, cost per shipment, margin, full mode table.
- **Drill-down:** pick a factory and state, see the order-to-ship timeline and order-level records.
- **Data:** filtered rows and a CSV download.

## Data

`data/nassau_clean.csv` is the cleaned dataset (10,194 order lines). `Lead Time` is the corrected
order-to-ship duration; see Section 2 of the research paper for why the raw ship date needed correction.
Columns added by the cleaning step: `Factory`, `Route`, `SLA`, `LateSLA`.

## Rebuild the cleaned data

The cleaning logic is documented in the research paper (Section 2). In short: parse dates as DD-MM-YYYY,
compute `raw = ship - order`, set `Lead Time = raw % 365 - 174` to recover the annual day-level offset,
map each product to its factory, and flag late shipments against the mode SLA.
