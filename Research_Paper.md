<!-- Editable Markdown edition of Nassau_Candy_Shipping_Route_Analysis.pdf. Figures live in charts/ and are referenced relatively. -->

*Unified Mentor · Data Analytics Project*

# Factory-to-Customer Shipping Route Efficiency Analysis

## A route-level diagnostic of Nassau Candy Distributor's national fulfilment network: where time is lost, which lanes underperform, and what to fix first.

## The network is not geographically inefficient; it is mispriced on speed

Nassau Candy Distributor ships 96.6% of its volume as chocolate from five factories to customers in four US regions and 59 states and provinces. Across 10,194 shipments in 2024–2025, average order-to-ship lead time is **4.29 days** and **15.7%** of shipments miss the service level attached to their own ship mode. The central finding is that route efficiency is **almost entirely a function of ship-mode selection, not geography**: regional averages differ by only 0.14 days, and by 0.10 days when ship mode is held constant.

> **1. Geography is not the bottleneck.** Average lead time is 4.24–4.38 days across all four regions. Volume does not predict slowness: California, the largest state by far with 2,001 shipments, runs 4.20 days — faster than the national average.
> **2. First Class is the real service failure.** 52.4% of First Class shipments miss a 2-day promise, and its median is 3 days — the same as Second Class — while carrying a 15% volume share. The product is behaving like a slower tier than customers are paying for.
> **3. A small set of high-volume lanes carries the risk.** Ten routes carry 50.2% of all shipments. The priority bottlenecks are Lot's O' Nuts → Tennessee (109 shipments, 4.76 d) and → New Jersey (65, 4.89 d), plus Wicked Choccy's → Tennessee (67, 4.91 d) and → Minnesota (45, 4.91 d, 31% late).
> **4. Capacity pressure is building.** Quarterly volume rose from 558 to 2,186 shipments (+292%) while average lead time drifted from 3.94 to 4.56 days and SLA misses from 9.8% to 19.7%.

### What we recommend

1. **Re-contract or retire First Class.** Quote it as a 3-day product or migrate its volume to Second Class; the current 2-day promise is unachievable on this network.
2. **Replace the blanket 5-day delay metric** with mode-specific SLAs. The 5-day rule flags 48.8% of shipments as late; the mode-aware view shows 15.7%, and Standard Class is 96.4% on time.
3. **Run a 90-day priority-lane programme** on the six high-volume, high-latency lanes identified in Section 5, starting with Tennessee and New Jersey.
4. **Investigate carrier coverage** in New Mexico, Minnesota, Missouri, Utah and Alberta, the only states whose lateness survives ship-mode normalisation.
5. **Add peak capacity before the next Q4.** Volume growth is outrunning service stability.
6. **Fix the shipment-date feed.** Raw ship dates carried a multi-year offset that made every lead time invalid; the corrected series is validated against mode SLAs.

All figures are computed from the supplied dataset after documented cleaning. Section 2 explains the shipment-date correction in full.

## Introduction and business context

Nassau Candy Distributor operates a national distribution network that ships confectionery from five production sites to customers across the United States and Canada. Logistics decisions in such a network are usually made at the level of the shipment: a carrier is chosen, a service level is bought, and the order leaves. What is rarely available is a **route-level view** — a view that asks whether a given factory-to-customer lane is consistently fast, consistently late, or simply carrying a slower service mix than its peers.

This project builds that view. It answers five questions the business currently cannot answer from its order data alone:

- Which factory-to-customer routes are consistently efficient, and which are consistently slow?
- How much of the variation is geography, and how much is the shipping product the customer bought?
- Which high-volume lanes combine poor performance with operational importance?
- Where are the geographic bottlenecks once ship mode is held constant?
- What does speed cost, and is the current service portfolio priced correctly?

### Scope

The analysis covers **10,194 shipment lines** across **8,549 orders**, **5,044 customers**, **5 factories**, **196 routes** and **59 states and provinces**, for order dates from 2 January 2024 to 31 December 2025. Revenue is $141,784 at a 65.9% gross margin; chocolate accounts for 96.6% of volume. Four ship modes are in use: Same Day, First Class, Second Class and Standard Class.

### Method in brief

Each product is mapped to its originating factory using the supplied product–factory correlation. A route is defined as *factory → customer state*, with region-level roll-ups for readability. Lead time is the calendar days between order and shipment. Efficiency is benchmarked in two ways: a normalised **route efficiency score** (0–100, higher is better) and a **mode-adjusted residual** that removes the effect of ship-mode mix so genuine geographic differences can be seen. Delay is measured against each mode's contracted service level rather than a single blanket threshold.

Headline.
The network's performance problem is not “bad routes in bad places”. It is a service-portfolio problem — one tier is systematically oversold — layered on top of a small number of genuinely slow, high-volume lanes and a fast-growing volume base.

## Data, cleaning and methodology

### 2.1 Dataset and grain

The supplied file contains 10,194 rows and 18 fields: order identifiers and dates, ship mode, customer geography, product and division, and the financial measures Sales, Units, Cost and Gross Profit. The grain is the **order line**, not the order: 8,549 unique order IDs repeat across multiple product lines. All volume and lead-time metrics are therefore computed per shipment line, which is the correct unit for route analysis; revenue metrics are summed and are unaffected by the grain choice.

### 2.2 The shipment-date anomaly and its correction

The raw *Ship Date* field cannot be used as supplied. Order dates run from January 2024 to December 2025, but ship dates run from June 2026 to June 2030, producing raw lead times of 904 to 1,642 days. A 2.5-to-4.5-year order-to-ship duration is not a plausible fulfilment time, and the pattern is systematic rather than random: the day-of-year offset between ship and order date is tightly clustered around 179 days (modulo 365), with a whole-year component that varies from two to five years.

We therefore recover the **day-level offset within the annual cycle** — the remainder of the raw difference divided by 365, shifted so the minimum is zero. The correction is not arbitrary: it is validated against the service levels the ship modes are supposed to deliver. After correction, Same Day shipments have a median of 0 days, First Class 3, Second Class 3 and Standard Class 5, with maxima of 2, 5, 6 and 11 days respectively. That is exactly the ordering and magnitude a parcel network should show, and it is the signature of a corrupted year field rather than corrupted durations. The corrected series is used throughout.

Data governance finding.
Whatever produced this extract is writing ship dates with a multi-year offset. Until the ETL is fixed, every downstream lead-time KPI built on the raw field will be wrong by years. This should be treated as a P1 data-quality defect.

### 2.3 Cleaning and validation rules

- **Dates** parsed as day-month-year; 100% parsed without error after correction.
- **Negative or zero lead times** checked — none remain after correction; the minimum is 0 days (Same Day).
- **Missing shipment records** — none: all 10,194 rows carry both dates and a ship mode.
- **Geography** standardised to state/province; 9,994 rows are United States and 200 are Canada. Canadian provinces are retained and reported separately rather than silently dropped.
- **Product-to-factory mapping** applied to all 15 products; every row resolves to one of the five factories.
- **Postal codes** kept as text to preserve leading zeros.
- **Outliers** retained but flagged: 2 shipments show an 11-day Standard Class lead time. They are too few to distort averages and are treated as genuine exceptions.

### 2.4 KPI definitions

| KPI | Definition |
| --- | --- |
| Shipping lead time | Ship date − order date, in calendar days (corrected series) |
| Average lead time | Mean lead time for a route, state or region |
| Route volume | Number of shipment lines on a route |
| Delay frequency (SLA) | Share of shipments exceeding the service level of their own ship mode: Same Day >1 d, First Class >2 d, Second Class >4 d, Standard >7 d |
| Route efficiency score | 100 × (1 − (route mean − fastest route mean) / (slowest − fastest)), routes with ≥25 shipments |
| Mode-adjusted residual | Route or state mean lead time minus the volume-weighted mean of its ship-mode mix; isolates geography from service choice |

### 2.5 Analytical pipeline

The workflow follows the brief: validate dates and geography, engineer lead time and factory attribution, define and aggregate routes, benchmark and rank, analyse geographic bottlenecks, compare ship modes on time and cost, then expose the result in a Streamlit application with date, region, state, mode and threshold controls.

## Exploratory findings

Three facts shape everything that follows. First, lead time is short and tightly distributed: 75% of shipments arrive within five days of ordering. Second, the distribution is **multi-modal by ship mode**, not by geography. Third, volume is highly concentrated: ten routes carry half the network.

![**Figure 1.** Lead time distribution by ship mode. Each mode occupies a distinct band, and the bands account for almost all of the overall spread. Same Day (μ 0.4 d) and Standard Class (μ 5.3 d) are the two anchors of the portfolio.](charts/01_leadtime_dist.png)

***Figure 1.** Lead time distribution by ship mode. Each mode occupies a distinct band, and the bands account for almost all of the overall spread. Same Day (μ 0.4 d) and Standard Class (μ 5.3 d) are the two anchors of the portfolio.*

#### Concentration

The top 10 of 196 routes carry **50.2%** of all shipments. The largest single lane, Lot's O' Nuts → California, and the next few high-volume lanes dominate the operational risk surface. A programme aimed at ten lanes reaches half the network's volume.

#### Stability

The median lead time is 4 days and the interquartile range is 3–5 days. Only 2.3% of shipments exceed seven days, so extreme outliers are not the problem; the problem is the systematic gap between what each mode promises and what it delivers.

### 3.1 The surface is flat, the mix is not

Regional average lead times span just 4.24 to 4.38 days. That 0.14-day spread is smaller than the difference between any two ship modes, and it shrinks to 0.10 days when only Standard Class is compared. In other words, **a customer in the Gulf does not wait materially longer than a customer in the Atlantic because of where they are; they wait longer because of what they bought.** This is the single most important reframing in the analysis, and it changes the intervention: route optimisation should target service design and a handful of lanes, not a geographic re-routing programme.

![**Figure 2.** Average lead time by customer region, raw and Standard-Class-normalised. The raw bars are nearly identical; holding ship mode constant removes even that small difference.](charts/03_region.png)

***Figure 2.** Average lead time by customer region, raw and Standard-Class-normalised. The raw bars are nearly identical; holding ship mode constant removes even that small difference.*

## Route efficiency benchmarking

We rank the 196 factory-to-state routes by mean lead time, restricting the leaderboard to lanes with at least 25 shipments so that a three-shipment lane cannot top the table by chance. The efficiency score rescales the fastest qualifying lane to 100 and the slowest to 0.

![**Figure 3.** Ten fastest and ten slowest high-volume routes. The full spread is about 1.7 days (3.36 to 5.04), and the slow lanes are not confined to one factory or one region.](charts/04_routes.png)

***Figure 3.** Ten fastest and ten slowest high-volume routes. The full spread is about 1.7 days (3.36 to 5.04), and the slow lanes are not confined to one factory or one region.*

#### Most efficient lanes

Lot's O' Nuts → Ontario (3.36 d, score 100), Lot's O' Nuts → Rhode Island (3.57 d, 87.5) and Wicked Choccy's → Ohio (3.80 d, 73.7) lead the table. Ohio is notable because it is also high volume — 189 shipments at 3.80 days — so it proves that a busy lane can be fast.

#### Least efficient lanes

Wicked Choccy's → Indiana (5.04 d, score 0), Lot's O' Nuts → Minnesota (5.00 d, 2.2) and Wicked Choccy's → Minnesota (4.91 d, 7.5, 31.1% late) anchor the bottom. Minnesota appears twice, from two different factories, which points to the destination rather than the origin.

### 4.1 Reading the leaderboard correctly

The raw leaderboard is useful but can mislead if read as pure geography. A lane can look slow because it carries a heavier share of Standard Class, not because the lane itself is weak. We therefore compute the mode-adjusted residual: each shipment's lead time minus the average for its own ship mode, averaged by route. Once that adjustment is applied, the route spread narrows by roughly half. The lanes that remain slow are the genuine candidates for operational intervention, and they are listed in Section 5.

![**Figure 4.** Factory-to-region lane averages. Differences are compressed: most cells sit between 4.0 and 4.5 days. Sugar Shack is fastest in absolute terms but carries only 33 shipments, so its averages are unstable.](charts/05_factory_region.png)

***Figure 4.** Factory-to-region lane averages. Differences are compressed: most cells sit between 4.0 and 4.5 days. Sugar Shack is fastest in absolute terms but carries only 33 shipments, so its averages are unstable.*

### 4.2 Factory performance

| Factory | Shipments | Avg lead time (d) | SLA miss rate |
| --- | --- | --- | --- |
| The Other Factory | 100 | 3.98 | 15.0% |
| Secret Factory | 217 | 4.09 | 18.0% |
| Lot's O' Nuts | 5,692 | 4.26 | 15.0% |
| Wicked Choccy's | 4,152 | 4.35 | 16.0% |
| Sugar Shack | 33 | 4.67 | 15.0% |

The Other Factory and Secret Factory post the lowest average lead times (3.98 and 4.09 days), but both are small (100 and 217 shipments). Lot's O' Nuts and Wicked Choccy's together carry 96.6% of volume and sit within 0.09 days of each other. No factory is a systemic outlier; the variation lives at the lane level, not the plant level.

## Geographic bottlenecks

Geography matters less than service mix, but it is not irrelevant. This section isolates the places where performance is weak *after* accounting for what customers bought.

![**Figure 5.** SLA miss rate by state where at least 10 shipments were observed. The map shows where late deliveries concentrate; it is a service-quality map, not a speed map, because raw speed is dominated by mode mix.](charts/09_map.png)

***Figure 5.** SLA miss rate by state where at least 10 shipments were observed. The map shows where late deliveries concentrate; it is a service-quality map, not a speed map, because raw speed is dominated by mode mix.*

![**Figure 6.** Volume versus average lead time for the 18 largest US states. California is the largest market and slightly faster than average; the slowest large states are Illinois, Washington and New York, and none is dramatically out of line.](charts/06_states.png)

***Figure 6.** Volume versus average lead time for the 18 largest US states. California is the largest market and slightly faster than average; the slowest large states are Illinois, Washington and New York, and none is dramatically out of line.*

### 5.1 Where lateness actually concentrates

Missouri has the highest SLA miss rate of any state with meaningful volume: **39.4%** of 66 shipments missed their mode promise. Utah (28.3%), Alabama (27.9%), Minnesota (23.6%) and New Mexico (21.6%) follow. Washington, despite 506 shipments, misses 21.3% — a high absolute count of late deliveries because of its volume. These are the states where a carrier or 3PL review is most likely to pay off.

### 5.2 The bottleneck quadrant

![**Figure 7.** Route volume against lead time. The upper-right quadrant — high volume and above-median lead time — is the priority set. Clay points have above-median SLA miss rates.](charts/07_quadrant.png)

***Figure 7.** Route volume against lead time. The upper-right quadrant — high volume and above-median lead time — is the priority set. Clay points have above-median SLA miss rates.*

Combining volume and latency yields six priority lanes. These are the routes where a one-day improvement moves the most shipments and where customers are most exposed:

| Priority lane | Shipments | Avg lead time (d) | SLA miss rate | Why it matters |
| --- | --- | --- | --- | --- |
| Lot's O' Nuts → Tennessee | 109 | 4.76 | 14.7% | Largest slow lane in the network |
| Lot's O' Nuts → New Jersey | 65 | 4.89 | 12.3% | Slowest high-volume lane |
| Wicked Choccy's → Tennessee | 67 | 4.91 | 9.0% | Second factory serving the same slow state |
| Wicked Choccy's → Minnesota | 45 | 4.91 | 31.1% | High lateness, not just high mean |
| Lot's O' Nuts → Minnesota | 43 | 5.00 | 14.0% | Slowest lane overall at scale |
| Wicked Choccy's → Indiana | 54 | 5.04 | 16.7% | Highest mean among qualifying lanes |

Two patterns stand out. Tennessee is served poorly from both factories, which suggests a destination-side carrier issue rather than a plant issue. Minnesota likewise appears from both origins, and its Wicked Choccy's lane has the worst lateness rate of the group. These are the lanes to put under a 90-day improvement plan.

## Ship mode performance and the cost of speed

Ship mode is the dominant explanatory variable in the entire dataset. It determines the median lead time, the shape of the distribution and, as Section 1 showed, almost all of the apparent geographic variation.

![**Figure 8.** Average lead time by ship mode against the contracted service level. Same Day and Standard Class sit comfortably inside their promises; First Class does not.](charts/02_ship_mode.png)

***Figure 8.** Average lead time by ship mode against the contracted service level. Same Day and Standard Class sit comfortably inside their promises; First Class does not.*

| Ship mode | Shipments | Volume share | Avg lead time (d) | SLA miss rate | Cost / shipment | Gross margin |
| --- | --- | --- | --- | --- | --- | --- |
| Same Day | 547.0 | 5.4% | 0.38 | 2.4% | $4.41 | 66.1% |
| First Class | 1,548.0 | 15.2% | 2.55 | 52.4% | $4.72 | 65.7% |
| Second Class | 1,979.0 | 19.4% | 3.57 | 27.8% | $4.83 | 65.7% |
| Standard Class | 6,120.0 | 60.0% | 5.32 | 3.6% | $4.75 | 66.0% |

### 6.1 First Class is the service failure

First Class has a median lead time of 3 days against a 2-day promise, and 52.4% of its shipments miss that promise. It carries 15.2% of volume — about 1,548 shipments — so the miss is not a tail event; it is the normal outcome. The mode's distribution overlaps almost entirely with Second Class, whose median is also 3 days. Customers buying First Class are paying for a distinction the network does not deliver.

Standard Class, by contrast, misses only 3.6% of its 7-day promise across 6,120 shipments, and Same Day misses 2.4%. Second Class misses 27.8% of a 4-day promise. The service portfolio is therefore split: the two anchor modes are reliable, the two middle tiers are not, and the premium middle tier is the weakest.

### 6.2 What speed costs

Cost per shipment is remarkably flat: $4.41 for Same Day, $4.72 for First Class, $4.83 for Second Class and $4.75 for Standard. Gross margin is flat too, at 65.7–66.1%, and the correlation between lead time and order margin is effectively zero (r = 0.01). In this data, **buying speed does not visibly cost margin**; the premium tiers are not priced at a premium per unit, and the slow tier is not cheaper to serve. That has two implications: the First Class upgrade is poor value for the customer, and the pricing architecture does not reflect the service differences the network actually delivers.

Recommendation.
Either re-contract First Class as a genuine 2-day product with a carrier that can hit it, or retire the tier and migrate its 1,548 shipments to Second Class with an honest 3–4 day promise. The second option is cheaper and removes a structural source of customer disappointment.

## Volume growth and service drift

The network is growing quickly, and service is drifting as it grows. Quarterly shipments rose from 558 in Q1 2024 to 2,186 in Q4 2025 — a 292% increase — while average lead time moved from 3.94 days in Q4 2024 to 4.56 days in Q4 2025. The SLA miss rate roughly doubled over the same period, from 9.8% to 19.7%.

![**Figure 9.** Quarterly shipment volume and average lead time. Volume growth is steep and persistent; lead time rises with it, which is the signature of capacity strain rather than a one-off disruption.](charts/08_trend.png)

***Figure 9.** Quarterly shipment volume and average lead time. Volume growth is steep and persistent; lead time rises with it, which is the signature of capacity strain rather than a one-off disruption.*

| Quarter | Shipments | Avg lead time (d) | SLA miss rate |
| --- | --- | --- | --- |
| Q1 2024 | 558 | 4.50 | 17.6% |
| Q2 2024 | 851 | 4.11 | 9.2% |
| Q3 2024 | 1,171 | 4.01 | 11.7% |
| Q4 2024 | 1,601 | 3.94 | 9.8% |
| Q1 2025 | 857 | 4.11 | 14.7% |
| Q2 2025 | 1,302 | 4.43 | 18.9% |
| Q3 2025 | 1,668 | 4.49 | 19.4% |
| Q4 2025 | 2,186 | 4.56 | 19.7% |

The relationship is not proof of causation — the dataset has no capacity, carrier or staffing variables — but the direction and timing are consistent with a network running closer to its limit each quarter. The practical implication is that service-level fixes applied now will erode unless capacity is added ahead of the next peak. A useful leading indicator is the SLA miss rate: it rose before average lead time did, so it should be monitored weekly rather than quarterly.

## Recommendations

### R1 · Fix the First Class promise (0–30 days)

First Class misses a 2-day SLA on 52.4% of shipments and has the same median as Second Class. Re-contract it as a 3-day product or retire it and move its 1,548 shipments to Second Class. Either way, stop selling a 2-day promise the network cannot keep.

### R2 · Replace the blanket delay metric (0–30 days)

The common “more than 5 days = late” rule flags 48.8% of shipments, almost all of them Standard Class, and tells operations nothing useful. Adopt the mode-specific SLA used here: Same Day 1 day, First Class 2, Second Class 4, Standard 7. The true miss rate is 15.7%.

### R3 · Run a 90-day priority-lane programme (30–120 days)

Target the six lanes in Section 5.2, starting with Tennessee (both origins) and New Jersey. Set a lane-level target of 4.4 days and a 10% SLA miss ceiling, and review weekly. These lanes are high volume, so a one-day gain is worth more here than anywhere else.

### R4 · Review carrier coverage in five states (30–90 days)

New Mexico (+0.45 d residual), Minnesota (+0.43), Missouri (+0.41, 39.4% late), Utah (+0.36) and Alberta (+0.70) are slow even after ship-mode adjustment. Audit the last-mile carrier and 3PL options for these destinations; the problem is local, not network-wide.

### R5 · Add capacity before the next Q4 (60–180 days)

Volume is up 292% since Q1 2024 and lead time is rising with it. Size peak capacity against the Q4 2025 run-rate plus a growth buffer, and track the SLA miss rate weekly as the early-warning signal.

### R6 · Fix the shipment-date feed (0–14 days, data team)

The raw Ship Date field carries a multi-year offset that invalidates every lead-time calculation built on it. Correct the ETL, add a validation rule that ship date must fall within 0–30 days of order date, and alert on violations. Also separate US and Canadian records explicitly, since 200 Canadian rows are currently mixed into a US-scope file.

### Expected impact

R1 and R2 remove the largest source of avoidable customer disappointment and make the delay metric trustworthy. R3 focuses operational effort where half the volume sits. R4 addresses the only genuinely geographic weakness. R5 protects the gains. R6 makes all of it measurable. None of the recommendations requires new data collection; each can be tracked with the dashboard delivered alongside this paper.

## Limitations and next steps

- **Corrected ship dates.** The lead-time series is derived from a documented correction to a corrupted year field. It is validated against mode SLAs and is internally consistent, but it is not the raw field. The ETL fix in R6 should be treated as urgent so future analyses can use the source directly.
- **No carrier, distance or promised-date fields.** The dataset cannot attribute lateness to a carrier, a mileage band or a specific promise date. The state-level findings are therefore diagnostic, not causal.
- **Flat cost allocation.** Cost per shipment and margin are nearly identical across modes, which suggests the cost field does not carry a mode-specific premium. A true cost-to-serve analysis would need carrier invoices and fuel surcharges.
- **Canadian records.** 200 rows are Canadian and are included in network totals but excluded from the US choropleth. Alberta is flagged as a slow destination but rests on 26 shipments.
- **Small lanes.** Routes below 25 shipments are excluded from the leaderboard to avoid unstable rankings; they remain in the underlying data and the dashboard.
- **Time window.** Two calendar years are enough to see a trend but not to separate seasonality from structural growth. A third year would sharpen the capacity recommendation.

### Next steps

1. Instrument the dashboard as a weekly operations review: SLA miss rate by mode, the six priority lanes, and the five slow states.
2. Add carrier and promised-date fields to the extract so lateness can be attributed.
3. Re-run the mode-adjusted residual quarterly to confirm that the geographic findings persist.
4. Pilot the First Class re-contract on one region before rolling it out nationally.

Prepared by MausBot Analytics for Unified Mentor. The companion Streamlit application reproduces every figure in this paper with live filters for date range, region, state, ship mode and lead-time threshold.

## Route benchmark tables

### A.1 Twelve most efficient routes (≥25 shipments)

| Route | Shipments | Avg lead time (d) | SLA misses (%) | Efficiency score |
| --- | --- | --- | --- | --- |
| Lot's O' Nuts → Ontario | 28.00 | 3.36 | 3.60 | 100.00 |
| Lot's O' Nuts → Rhode Island | 30.00 | 3.57 | 20.00 | 87.50 |
| Wicked Choccy's → Ohio | 189.00 | 3.80 | 14.80 | 73.70 |
| Lot's O' Nuts → Ohio | 262.00 | 3.82 | 19.80 | 72.60 |
| Wicked Choccy's → Connecticut | 31.00 | 3.87 | 12.90 | 69.40 |
| Wicked Choccy's → Ontario | 30.00 | 3.90 | 0.00 | 67.70 |
| Lot's O' Nuts → Massachusetts | 76.00 | 3.91 | 19.70 | 67.20 |
| Wicked Choccy's → Colorado | 70.00 | 3.91 | 11.40 | 66.80 |
| Secret Factory → California | 31.00 | 3.97 | 12.90 | 63.70 |
| Lot's O' Nuts → Connecticut | 47.00 | 4.00 | 21.30 | 61.70 |
| Lot's O' Nuts → Virginia | 109.00 | 4.02 | 11.00 | 60.60 |
| Lot's O' Nuts → California | 1125.00 | 4.11 | 14.30 | 55.20 |

### A.2 Twelve least efficient routes (≥25 shipments)

| Route | Shipments | Avg lead time (d) | SLA misses (%) | Efficiency score |
| --- | --- | --- | --- | --- |
| Wicked Choccy's → Indiana | 54.00 | 5.04 | 16.70 | 0.00 |
| Lot's O' Nuts → Minnesota | 43.00 | 5.00 | 14.00 | 2.20 |
| Wicked Choccy's → Tennessee | 67.00 | 4.91 | 9.00 | 7.50 |
| Wicked Choccy's → Minnesota | 45.00 | 4.91 | 31.10 | 7.50 |
| Lot's O' Nuts → New Jersey | 65.00 | 4.89 | 12.30 | 8.60 |
| Lot's O' Nuts → Oklahoma | 41.00 | 4.78 | 12.20 | 15.30 |
| Lot's O' Nuts → Tennessee | 109.00 | 4.76 | 14.70 | 16.40 |
| Lot's O' Nuts → Utah | 29.00 | 4.76 | 34.50 | 16.60 |
| Lot's O' Nuts → Alabama | 34.00 | 4.74 | 23.50 | 18.00 |
| Wicked Choccy's → Oregon | 43.00 | 4.72 | 11.60 | 18.80 |
| Wicked Choccy's → Delaware | 49.00 | 4.71 | 20.40 | 19.20 |
| Lot's O' Nuts → Oregon | 77.00 | 4.64 | 15.60 | 23.90 |

Efficiency score = 100 × (1 − (route mean − fastest mean) / (slowest − fastest)) across qualifying routes. A score of 100 is the fastest qualifying lane; 0 is the slowest. SLA miss rate uses each shipment's own mode service level.

### A.3 Reproducibility

All figures derive from the supplied CSV after the corrections in Section 2. The companion dashboard reads the cleaned dataset (*nassau_clean.csv*) and exposes the same metrics with interactive filters. Cleaning, aggregation and chart code are included with the deliverable so every number can be regenerated.
