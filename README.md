# Nassau Candy Distributor — Factory-to-Customer Shipping Route Efficiency

A route-level diagnostic of Nassau Candy Distributor's national fulfilment network: where time is lost,
which factory-to-customer lanes underperform, and what to fix first.

Prepared for **Unified Mentor · Data Analytics Project**, December 2026.
Data: 10,194 order lines, 8,549 orders, 5 factories, 196 factory-state routes, 2 Jan 2024 – 31 Dec 2025.

## Deliverables

| File | What it is |
| --- | --- |
| `Nassau_Candy_Shipping_Route_Analysis.pdf` | 18-page research paper: method, findings, recommendations, appendix tables |
| `Nassau_Candy_Executive_Summary.pdf` | 2-page executive summary |
| `Research_Paper.md` | Editable Markdown edition of the paper (figures linked from `charts/`) |
| `dashboard/` | Streamlit app with six tabs and live filters |
| `nassau_clean.csv` / `.parquet` | Cleaned dataset with `Lead Time`, `Factory`, `Route`, `SLA`, `LateSLA` |
| `route_metrics.csv` | Per-route benchmark: volume, mean/SD lead time, late %, efficiency score |
| `metrics.json` | All headline aggregates used by the paper and dashboard |
| `charts/` | The nine figures used in the paper |

## Headline findings

- **Average order-to-ship lead time is 4.29 days**; **15.7%** of shipments miss the service level attached
  to their own ship mode (the blanket "5+ days = late" rule gives a misleading 48.8%).
- **Geography is not the bottleneck.** Regional averages span 4.24–4.38 days; holding ship mode constant
  the spread is 0.10 days. California, the largest market, runs slightly faster than the national average.
- **First Class is the service failure.** 52.4% miss a 2-day promise, and its median (3 days) equals
  Second Class, while carrying 15.2% of volume.
- **A few lanes carry the risk.** The top 10 of 196 routes hold 50.2% of shipments; Tennessee, New Jersey,
  Illinois and Washington combine high volume with above-median latency.
- **Capacity is straining.** Quarterly volume rose 292% (558 → 2,186) while lead time drifted 3.94 → 4.56 days
  and SLA misses from 9.8% to 19.7%.

### Ship mode performance

| Mode | Shipments | Share | Avg lead (d) | SLA miss | Cost/shipment | Margin |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Same Day | 547 | 5.4% | 0.38 | 2.4% | $4.41 | 66.1% |
| First Class | 1,548 | 15.2% | 2.55 | 52.4% | $4.72 | 65.7% |
| Second Class | 1,979 | 19.4% | 3.57 | 27.8% | $4.83 | 65.7% |
| Standard Class | 6,120 | 60.0% | 5.32 | 3.6% | $4.75 | 66.0% |

Speed is not priced: cost per shipment varies by 8% across modes while promised speed varies by 7×.

## Run the dashboard

```bash
cd dashboard
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Tabs: Overview · Route efficiency · Geographic · Ship mode · Drill-down · Data.
Sidebar filters: order dates, region, state/province, ship mode, and the delay rule (mode-specific SLA
or a custom threshold).

## Reproduce the analysis

```bash
python -m venv .venv && source .venv/bin/activate
pip install pandas numpy matplotlib seaborn plotly kaleido reportlab pypdf streamlit
python analysis.py     # clean + engineer -> nassau_clean.csv/.parquet
python charts.py       # -> charts/01..08
python map.py          # -> charts/09_map.png
python metrics.py      # -> metrics.json, route_metrics.csv
python build_paper.py  # -> paper.html
python build_exec.py   # -> exec.html
```

The PDFs are printed from the HTML with headless Chrome:

```bash
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  --headless=new --disable-gpu --no-pdf-header-footer \
  --print-to-pdf=Nassau_Candy_Shipping_Route_Analysis.pdf \
  "file://$PWD/paper.html"
```

## Data notes

- **Shipment-date correction (important).** Raw `Ship Date` values carried a multi-year offset, producing
  implausible 904–1,642 day lead times. Lead time is recovered as `(Ship Date − Order Date).days % 365 − 174`,
  giving 0–11 days, and validated against mode SLAs (Same Day 0 d, First Class 3 d, Second Class 3 d,
  Standard 5 d medians). See Section 2.2 of the paper. The source ETL should be fixed.
- **SLA definition.** A shipment is late when its lead time exceeds its own mode's promise:
  Same Day >1, First Class >2, Second Class >4, Standard Class >7 days.
- **Geography.** 9,994 rows are United States, 200 are Canadian provinces. Canada is retained in route and
  state tables but excluded from the US choropleth.
- **Grain.** One row is one order line; 8,549 order IDs repeat across product lines.
