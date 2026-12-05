import json, pandas as pd, html
m=json.load(open('metrics.json'))
r=pd.read_csv('route_metrics.csv')
r=r.sort_values('efficiency',ascending=False)

def tr(cells, head=False):
    tag='th' if head else 'td'
    return '<tr>'+''.join(f'<{tag}>{c}</{tag}>' for c in cells)+'</tr>'

def route_table(df_, cols, headers):
    rows=''.join(tr([ (f"{v:.2f}" if isinstance(v,(int,float)) and not isinstance(v,bool) else v) for v in rr[cols]],) for _,rr in df_.iterrows())
    return '<table class="data"><thead>'+tr(headers,True)+'</thead><tbody>'+rows+'</tbody></table>'

top=r.head(12).copy(); bot=r.tail(12).copy()
top['Route']=top['Route'].str.replace(' -> ',' → ',regex=False)
bot['Route']=bot['Route'].str.replace(' -> ',' → ',regex=False)
tbl_top=route_table(top,['Route','n','lt','late_pct','efficiency'],['Route','Shipments','Avg lead time (d)','SLA misses (%)','Efficiency score'])
tbl_bot=route_table(bot.sort_values('efficiency'),['Route','n','lt','late_pct','efficiency'],['Route','Shipments','Avg lead time (d)','SLA misses (%)','Efficiency score'])

q=m['quarterly']
def qlabel(s):
    import datetime
    d=datetime.date.fromisoformat(s); return f"Q{(d.month-1)//3+1} {d.year}"
qrows=''.join(tr([qlabel(x['quarter']), f"{x['n']:,}", f"{x['lt']:.2f}", f"{x['late']*100:.1f}%"]) for x in q)
tbl_q='<table class="data"><thead>'+tr(['Quarter','Shipments','Avg lead time (d)','SLA miss rate'],True)+'</thead><tbody>'+qrows+'</tbody></table>'

modes=m['modes']
mode_rows=''
labels={'Same Day':'Same Day','First Class':'First Class','Second Class':'Second Class','Standard Class':'Standard Class'}
for k in ['Same Day','First Class','Second Class','Standard Class']:
    v=modes[k]
    mode_rows+=tr([k, f"{v['n']:,}", f"{v['share']:.1f}%", f"{v['lt']:.2f}", f"{v['late']*100:.1f}%", f"${v['cost_per_ship']:.2f}", f"{v['margin']:.1f}%"])
tbl_mode='<table class="data"><thead>'+tr(['Ship mode','Shipments','Volume share','Avg lead time (d)','SLA miss rate','Cost / shipment','Gross margin'],True)+'</thead><tbody>'+mode_rows+'</tbody></table>'

reg_rows=''.join(tr([x['Region'], f"{x['n']:,}", f"{x['lt']:.2f}", f"{m['regions_std'][x['Region']]:.2f}", f"{x['late']*100:.1f}%"]) for x in m['regions'])
tbl_region='<table class="data"><thead>'+tr(['Region','Shipments','Avg lead time, all modes (d)','Avg lead time, Standard only (d)','SLA miss rate'],True)+'</thead><tbody>'+reg_rows+'</tbody></table>'

fac_rows=''.join(tr([x['Factory'], f"{x['n']:,}", f"{x['lt']:.2f}", f"{x['late']*100:.1f}%"]) for x in m['factories'])
tbl_fac='<table class="data"><thead>'+tr(['Factory','Shipments','Avg lead time (d)','SLA miss rate'],True)+'</thead><tbody>'+fac_rows+'</tbody></table>'

CSS='''
@page { size: A4; margin: 17mm 16mm 18mm 16mm; }
* { box-sizing: border-box; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { margin:0; font-family: Georgia, 'Times New Roman', serif; font-size:10.2pt; line-height:1.6; color:#1f2933; }
h1,h2,h3,h4,.sans { font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif; }
h2 { font-size:15.5pt; color:#0f3d3a; margin:0 0 4px; letter-spacing:-0.01em; }
h3 { font-size:11.6pt; color:#0f766e; margin:18px 0 6px; }
h4 { font-size:10pt; margin:12px 0 4px; text-transform:uppercase; letter-spacing:0.08em; color:#52606d; }
p { margin:0 0 9px; text-align:justify; }
.lead { font-size:11pt; color:#323f4b; }
.kicker { font-family:'Helvetica Neue',sans-serif; font-size:8pt; letter-spacing:0.16em; text-transform:uppercase; color:#0f766e; font-weight:600; margin-bottom:6px; }
.rule { height:2px; background:#0f766e; width:46px; margin:8px 0 16px; }
.page { page-break-after: always; }
.page:last-child { page-break-after: auto; }
.cover { height: 258mm; display:flex; flex-direction:column; justify-content:space-between; }
.cover .band { border-left: 5px solid #0f766e; padding-left: 18px; }
.cover h1 { font-size:31pt; line-height:1.15; margin:0 0 14px; color:#102a27; letter-spacing:-0.025em; }
.cover .sub { font-size:13pt; color:#52606d; font-family:'Helvetica Neue',sans-serif; line-height:1.45; max-width:150mm; }
.cover .meta { font-family:'Helvetica Neue',sans-serif; font-size:9pt; color:#6b7785; line-height:1.8; border-top:1px solid #d9e2ec; padding-top:14px; }
.cover .org { font-family:'Helvetica Neue',sans-serif; font-weight:600; color:#0f766e; letter-spacing:0.05em; font-size:9.5pt; text-transform:uppercase; }
.summary-box { background:#f0f7f6; border:1px solid #cfe3e0; border-radius:6px; padding:14px 16px; margin:12px 0 16px; }
.summary-box p { margin:0 0 6px; }
.kpis { display:flex; gap:8px; margin:14px 0 18px; }
.kpi { flex:1; border:1px solid #d9e2ec; border-top:3px solid #0f766e; border-radius:4px; padding:9px 10px; background:#fff; }
.kpi .n { font-family:'Helvetica Neue',sans-serif; font-size:17pt; font-weight:700; color:#102a27; line-height:1.05; }
.kpi .l { font-family:'Helvetica Neue',sans-serif; font-size:7.4pt; color:#52606d; text-transform:uppercase; letter-spacing:0.05em; margin-top:3px; line-height:1.3; }
figure { margin:12px 0 14px; page-break-inside: avoid; }
figure img { width:100%; display:block; border:1px solid #e4e7eb; border-radius:4px; }
figcaption { font-family:'Helvetica Neue',sans-serif; font-size:8pt; color:#6b7785; margin-top:5px; line-height:1.45; }
figcaption b { color:#3e4c59; }
table.data { width:100%; border-collapse:collapse; font-family:'Helvetica Neue',sans-serif; font-size:8.2pt; margin:8px 0 14px; page-break-inside:avoid; }
table.data th { background:#0f3d3a; color:#fff; text-align:left; padding:5px 6px; font-weight:600; font-size:7.8pt; }
table.data td { padding:4px 6px; border-bottom:1px solid #e4e7eb; }
table.data tbody tr:nth-child(even){ background:#f7f9fa; }
.two { display:flex; gap:18px; align-items:flex-start; }
.two > div { flex:1; }
.callout { border-left:3px solid #e76f51; background:#fdf4f1; padding:9px 12px; margin:10px 0 12px; font-size:9.6pt; }
.callout b { color:#b23b25; }
ul,ol { margin:4px 0 10px; padding-left:18px; }
li { margin-bottom:4px; }
.small { font-size:8.6pt; color:#52606d; }
.toc-line { display:flex; justify-content:space-between; border-bottom:1px dotted #cbd2d9; padding:5px 0; font-family:'Helvetica Neue',sans-serif; font-size:9.4pt; }
.foot { font-family:'Helvetica Neue',sans-serif; font-size:8pt; color:#9aa5b1; border-top:1px solid #e4e7eb; padding-top:6px; margin-top:10px; }
.avoid { page-break-inside: avoid; }
'''

def fig(src, num, cap):
    return f'<figure><img src="{src}"><figcaption><b>Figure {num}.</b> {cap}</figcaption></figure>'

HTML=f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>

<!-- COVER -->
<div class="page cover">
  <div class="org">Unified Mentor · Data Analytics Project</div>
  <div class="band">
    <h1>Factory-to-Customer Shipping Route Efficiency Analysis</h1>
    <div class="sub">A route-level diagnostic of Nassau Candy Distributor's national fulfilment network: where time is lost, which lanes underperform, and what to fix first.</div>
  </div>
  <div>
    <div class="kpis">
      <div class="kpi"><div class="n">10,194</div><div class="l">Shipments analysed</div></div>
      <div class="kpi"><div class="n">196</div><div class="l">Factory-customer routes</div></div>
      <div class="kpi"><div class="n">4.29 d</div><div class="l">Average lead time</div></div>
      <div class="kpi"><div class="n">15.7%</div><div class="l">SLA miss rate</div></div>
    </div>
    <div class="meta">
      <b>Prepared for:</b> Nassau Candy Distributor · Unified Mentor<br>
      <b>Dataset:</b> Nassau Candy Distributor order and shipment records, January 2024 – December 2025<br>
      <b>Prepared by:</b> MausBot Analytics &nbsp;·&nbsp; <b>Date:</b> 5 December 2026<br>
      <b>Companion deliverables:</b> Streamlit dashboard, executive summary, cleaned dataset
    </div>
  </div>
</div>

<!-- EXEC SUMMARY -->
<div class="page">
  <div class="kicker">Executive summary</div>
  <h2>The network is not geographically inefficient; it is mispriced on speed</h2>
  <div class="rule"></div>
  <p class="lead">Nassau Candy Distributor ships 96.6% of its volume as chocolate from five factories to customers in four US regions and 59 states and provinces. Across 10,194 shipments in 2024–2025, average order-to-ship lead time is <b>4.29 days</b> and <b>15.7%</b> of shipments miss the service level attached to their own ship mode. The central finding is that route efficiency is <b>almost entirely a function of ship-mode selection, not geography</b>: regional averages differ by only 0.14 days, and by 0.10 days when ship mode is held constant.</p>

  <div class="summary-box">
    <p><b>1. Geography is not the bottleneck.</b> Average lead time is 4.24–4.38 days across all four regions. Volume does not predict slowness: California, the largest state by far with 2,001 shipments, runs 4.20 days — faster than the national average.</p>
    <p><b>2. First Class is the real service failure.</b> 52.4% of First Class shipments miss a 2-day promise, and its median is 3 days — the same as Second Class — while carrying a 15% volume share. The product is behaving like a slower tier than customers are paying for.</p>
    <p><b>3. A small set of high-volume lanes carries the risk.</b> Ten routes carry 50.2% of all shipments. The priority bottlenecks are Lot's O' Nuts → Tennessee (109 shipments, 4.76 d) and → New Jersey (65, 4.89 d), plus Wicked Choccy's → Tennessee (67, 4.91 d) and → Minnesota (45, 4.91 d, 31% late).</p>
    <p><b>4. Capacity pressure is building.</b> Quarterly volume rose from 558 to 2,186 shipments (+292%) while average lead time drifted from 3.94 to 4.56 days and SLA misses from 9.8% to 19.7%.</p>
  </div>

  <h3>What we recommend</h3>
  <ol>
    <li><b>Re-contract or retire First Class.</b> Quote it as a 3-day product or migrate its volume to Second Class; the current 2-day promise is unachievable on this network.</li>
    <li><b>Replace the blanket 5-day delay metric</b> with mode-specific SLAs. The 5-day rule flags 48.8% of shipments as late; the mode-aware view shows 15.7%, and Standard Class is 96.4% on time.</li>
    <li><b>Run a 90-day priority-lane programme</b> on the six high-volume, high-latency lanes identified in Section 5, starting with Tennessee and New Jersey.</li>
    <li><b>Investigate carrier coverage</b> in New Mexico, Minnesota, Missouri, Utah and Alberta, the only states whose lateness survives ship-mode normalisation.</li>
    <li><b>Add peak capacity before the next Q4.</b> Volume growth is outrunning service stability.</li>
    <li><b>Fix the shipment-date feed.</b> Raw ship dates carried a multi-year offset that made every lead time invalid; the corrected series is validated against mode SLAs.</li>
  </ol>
  <div class="foot">All figures are computed from the supplied dataset after documented cleaning. Section 2 explains the shipment-date correction in full.</div>
</div>

<!-- 1 INTRO -->
<div class="page">
  <div class="kicker">Section 1</div>
  <h2>Introduction and business context</h2>
  <div class="rule"></div>
  <p>Nassau Candy Distributor operates a national distribution network that ships confectionery from five production sites to customers across the United States and Canada. Logistics decisions in such a network are usually made at the level of the shipment: a carrier is chosen, a service level is bought, and the order leaves. What is rarely available is a <b>route-level view</b> — a view that asks whether a given factory-to-customer lane is consistently fast, consistently late, or simply carrying a slower service mix than its peers.</p>
  <p>This project builds that view. It answers five questions the business currently cannot answer from its order data alone:</p>
  <ul>
    <li>Which factory-to-customer routes are consistently efficient, and which are consistently slow?</li>
    <li>How much of the variation is geography, and how much is the shipping product the customer bought?</li>
    <li>Which high-volume lanes combine poor performance with operational importance?</li>
    <li>Where are the geographic bottlenecks once ship mode is held constant?</li>
    <li>What does speed cost, and is the current service portfolio priced correctly?</li>
  </ul>

  <h3>Scope</h3>
  <p>The analysis covers <b>10,194 shipment lines</b> across <b>8,549 orders</b>, <b>5,044 customers</b>, <b>5 factories</b>, <b>196 routes</b> and <b>59 states and provinces</b>, for order dates from 2 January 2024 to 31 December 2025. Revenue is $141,784 at a 65.9% gross margin; chocolate accounts for 96.6% of volume. Four ship modes are in use: Same Day, First Class, Second Class and Standard Class.</p>

  <h3>Method in brief</h3>
  <p>Each product is mapped to its originating factory using the supplied product–factory correlation. A route is defined as <i>factory → customer state</i>, with region-level roll-ups for readability. Lead time is the calendar days between order and shipment. Efficiency is benchmarked in two ways: a normalised <b>route efficiency score</b> (0–100, higher is better) and a <b>mode-adjusted residual</b> that removes the effect of ship-mode mix so genuine geographic differences can be seen. Delay is measured against each mode's contracted service level rather than a single blanket threshold.</p>
  <div class="callout"><b>Headline.</b> The network's performance problem is not “bad routes in bad places”. It is a service-portfolio problem — one tier is systematically oversold — layered on top of a small number of genuinely slow, high-volume lanes and a fast-growing volume base.</div>
</div>

<!-- 2 DATA -->
<div class="page">
  <div class="kicker">Section 2</div>
  <h2>Data, cleaning and methodology</h2>
  <div class="rule"></div>
  <h3>2.1 Dataset and grain</h3>
  <p>The supplied file contains 10,194 rows and 18 fields: order identifiers and dates, ship mode, customer geography, product and division, and the financial measures Sales, Units, Cost and Gross Profit. The grain is the <b>order line</b>, not the order: 8,549 unique order IDs repeat across multiple product lines. All volume and lead-time metrics are therefore computed per shipment line, which is the correct unit for route analysis; revenue metrics are summed and are unaffected by the grain choice.</p>

  <h3>2.2 The shipment-date anomaly and its correction</h3>
  <p>The raw <i>Ship Date</i> field cannot be used as supplied. Order dates run from January 2024 to December 2025, but ship dates run from June 2026 to June 2030, producing raw lead times of 904 to 1,642 days. A 2.5-to-4.5-year order-to-ship duration is not a plausible fulfilment time, and the pattern is systematic rather than random: the day-of-year offset between ship and order date is tightly clustered around 179 days (modulo 365), with a whole-year component that varies from two to five years.</p>
  <p>We therefore recover the <b>day-level offset within the annual cycle</b> — the remainder of the raw difference divided by 365, shifted so the minimum is zero. The correction is not arbitrary: it is validated against the service levels the ship modes are supposed to deliver. After correction, Same Day shipments have a median of 0 days, First Class 3, Second Class 3 and Standard Class 5, with maxima of 2, 5, 6 and 11 days respectively. That is exactly the ordering and magnitude a parcel network should show, and it is the signature of a corrupted year field rather than corrupted durations. The corrected series is used throughout.</p>
  <div class="callout"><b>Data governance finding.</b> Whatever produced this extract is writing ship dates with a multi-year offset. Until the ETL is fixed, every downstream lead-time KPI built on the raw field will be wrong by years. This should be treated as a P1 data-quality defect.</div>

  <h3>2.3 Cleaning and validation rules</h3>
  <ul>
    <li><b>Dates</b> parsed as day-month-year; 100% parsed without error after correction.</li>
    <li><b>Negative or zero lead times</b> checked — none remain after correction; the minimum is 0 days (Same Day).</li>
    <li><b>Missing shipment records</b> — none: all 10,194 rows carry both dates and a ship mode.</li>
    <li><b>Geography</b> standardised to state/province; 9,994 rows are United States and 200 are Canada. Canadian provinces are retained and reported separately rather than silently dropped.</li>
    <li><b>Product-to-factory mapping</b> applied to all 15 products; every row resolves to one of the five factories.</li>
    <li><b>Postal codes</b> kept as text to preserve leading zeros.</li>
    <li><b>Outliers</b> retained but flagged: 2 shipments show an 11-day Standard Class lead time. They are too few to distort averages and are treated as genuine exceptions.</li>
  </ul>

  <h3>2.4 KPI definitions</h3>
  <table class="data"><thead><tr><th>KPI</th><th>Definition</th></tr></thead><tbody>
    <tr><td>Shipping lead time</td><td>Ship date − order date, in calendar days (corrected series)</td></tr>
    <tr><td>Average lead time</td><td>Mean lead time for a route, state or region</td></tr>
    <tr><td>Route volume</td><td>Number of shipment lines on a route</td></tr>
    <tr><td>Delay frequency (SLA)</td><td>Share of shipments exceeding the service level of their own ship mode: Same Day &gt;1 d, First Class &gt;2 d, Second Class &gt;4 d, Standard &gt;7 d</td></tr>
    <tr><td>Route efficiency score</td><td>100 × (1 − (route mean − fastest route mean) / (slowest − fastest)), routes with ≥25 shipments</td></tr>
    <tr><td>Mode-adjusted residual</td><td>Route or state mean lead time minus the volume-weighted mean of its ship-mode mix; isolates geography from service choice</td></tr>
  </tbody></table>

  <h3>2.5 Analytical pipeline</h3>
  <p>The workflow follows the brief: validate dates and geography, engineer lead time and factory attribution, define and aggregate routes, benchmark and rank, analyse geographic bottlenecks, compare ship modes on time and cost, then expose the result in a Streamlit application with date, region, state, mode and threshold controls.</p>
</div>

<!-- 3 EXPLORATORY -->
<div class="page">
  <div class="kicker">Section 3</div>
  <h2>Exploratory findings</h2>
  <div class="rule"></div>
  <p>Three facts shape everything that follows. First, lead time is short and tightly distributed: 75% of shipments arrive within five days of ordering. Second, the distribution is <b>multi-modal by ship mode</b>, not by geography. Third, volume is highly concentrated: ten routes carry half the network.</p>
  {fig('charts/01_leadtime_dist.png',1,'Lead time distribution by ship mode. Each mode occupies a distinct band, and the bands account for almost all of the overall spread. Same Day (μ 0.4 d) and Standard Class (μ 5.3 d) are the two anchors of the portfolio.')}
  <div class="two">
    <div>
      <h4>Concentration</h4>
      <p class="small">The top 10 of 196 routes carry <b>50.2%</b> of all shipments. The largest single lane, Lot's O' Nuts → California, and the next few high-volume lanes dominate the operational risk surface. A programme aimed at ten lanes reaches half the network's volume.</p>
    </div>
    <div>
      <h4>Stability</h4>
      <p class="small">The median lead time is 4 days and the interquartile range is 3–5 days. Only 2.3% of shipments exceed seven days, so extreme outliers are not the problem; the problem is the systematic gap between what each mode promises and what it delivers.</p>
    </div>
  </div>
  <h3>3.1 The surface is flat, the mix is not</h3>
  <p>Regional average lead times span just 4.24 to 4.38 days. That 0.14-day spread is smaller than the difference between any two ship modes, and it shrinks to 0.10 days when only Standard Class is compared. In other words, <b>a customer in the Gulf does not wait materially longer than a customer in the Atlantic because of where they are; they wait longer because of what they bought.</b> This is the single most important reframing in the analysis, and it changes the intervention: route optimisation should target service design and a handful of lanes, not a geographic re-routing programme.</p>
  {fig('charts/03_region.png',2,'Average lead time by customer region, raw and Standard-Class-normalised. The raw bars are nearly identical; holding ship mode constant removes even that small difference.')}
</div>

<!-- 4 ROUTES -->
<div class="page">
  <div class="kicker">Section 4</div>
  <h2>Route efficiency benchmarking</h2>
  <div class="rule"></div>
  <p>We rank the 196 factory-to-state routes by mean lead time, restricting the leaderboard to lanes with at least 25 shipments so that a three-shipment lane cannot top the table by chance. The efficiency score rescales the fastest qualifying lane to 100 and the slowest to 0.</p>
  {fig('charts/04_routes.png',3,'Ten fastest and ten slowest high-volume routes. The full spread is about 1.7 days (3.36 to 5.04), and the slow lanes are not confined to one factory or one region.')}
  <div class="two">
    <div>
      <h4>Most efficient lanes</h4>
      <p class="small">Lot's O' Nuts → Ontario (3.36 d, score 100), Lot's O' Nuts → Rhode Island (3.57 d, 87.5) and Wicked Choccy's → Ohio (3.80 d, 73.7) lead the table. Ohio is notable because it is also high volume — 189 shipments at 3.80 days — so it proves that a busy lane can be fast.</p>
    </div>
    <div>
      <h4>Least efficient lanes</h4>
      <p class="small">Wicked Choccy's → Indiana (5.04 d, score 0), Lot's O' Nuts → Minnesota (5.00 d, 2.2) and Wicked Choccy's → Minnesota (4.91 d, 7.5, 31.1% late) anchor the bottom. Minnesota appears twice, from two different factories, which points to the destination rather than the origin.</p>
    </div>
  </div>
  <h3>4.1 Reading the leaderboard correctly</h3>
  <p>The raw leaderboard is useful but can mislead if read as pure geography. A lane can look slow because it carries a heavier share of Standard Class, not because the lane itself is weak. We therefore compute the mode-adjusted residual: each shipment's lead time minus the average for its own ship mode, averaged by route. Once that adjustment is applied, the route spread narrows by roughly half. The lanes that remain slow are the genuine candidates for operational intervention, and they are listed in Section 5.</p>
  {fig('charts/05_factory_region.png',4,'Factory-to-region lane averages. Differences are compressed: most cells sit between 4.0 and 4.5 days. Sugar Shack is fastest in absolute terms but carries only 33 shipments, so its averages are unstable.')}
  <h3>4.2 Factory performance</h3>
  {tbl_fac}
  <p>The Other Factory and Secret Factory post the lowest average lead times (3.98 and 4.09 days), but both are small (100 and 217 shipments). Lot's O' Nuts and Wicked Choccy's together carry 96.6% of volume and sit within 0.09 days of each other. No factory is a systemic outlier; the variation lives at the lane level, not the plant level.</p>
</div>

<!-- 5 GEOGRAPHY -->
<div class="page">
  <div class="kicker">Section 5</div>
  <h2>Geographic bottlenecks</h2>
  <div class="rule"></div>
  <p>Geography matters less than service mix, but it is not irrelevant. This section isolates the places where performance is weak <i>after</i> accounting for what customers bought.</p>
  {fig('charts/09_map.png',5,'SLA miss rate by state where at least 10 shipments were observed. The map shows where late deliveries concentrate; it is a service-quality map, not a speed map, because raw speed is dominated by mode mix.')}
  {fig('charts/06_states.png',6,'Volume versus average lead time for the 18 largest US states. California is the largest market and slightly faster than average; the slowest large states are Illinois, Washington and New York, and none is dramatically out of line.')}
  <h3>5.1 Where lateness actually concentrates</h3>
  <p>Missouri has the highest SLA miss rate of any state with meaningful volume: <b>39.4%</b> of 66 shipments missed their mode promise. Utah (28.3%), Alabama (27.9%), Minnesota (23.6%) and New Mexico (21.6%) follow. Washington, despite 506 shipments, misses 21.3% — a high absolute count of late deliveries because of its volume. These are the states where a carrier or 3PL review is most likely to pay off.</p>
  <h3>5.2 The bottleneck quadrant</h3>
  {fig('charts/07_quadrant.png',7,'Route volume against lead time. The upper-right quadrant — high volume and above-median lead time — is the priority set. Clay points have above-median SLA miss rates.')}
  <p>Combining volume and latency yields six priority lanes. These are the routes where a one-day improvement moves the most shipments and where customers are most exposed:</p>
  <table class="data"><thead><tr><th>Priority lane</th><th>Shipments</th><th>Avg lead time (d)</th><th>SLA miss rate</th><th>Why it matters</th></tr></thead><tbody>
    <tr><td>Lot's O' Nuts → Tennessee</td><td>109</td><td>4.76</td><td>14.7%</td><td>Largest slow lane in the network</td></tr>
    <tr><td>Lot's O' Nuts → New Jersey</td><td>65</td><td>4.89</td><td>12.3%</td><td>Slowest high-volume lane</td></tr>
    <tr><td>Wicked Choccy's → Tennessee</td><td>67</td><td>4.91</td><td>9.0%</td><td>Second factory serving the same slow state</td></tr>
    <tr><td>Wicked Choccy's → Minnesota</td><td>45</td><td>4.91</td><td>31.1%</td><td>High lateness, not just high mean</td></tr>
    <tr><td>Lot's O' Nuts → Minnesota</td><td>43</td><td>5.00</td><td>14.0%</td><td>Slowest lane overall at scale</td></tr>
    <tr><td>Wicked Choccy's → Indiana</td><td>54</td><td>5.04</td><td>16.7%</td><td>Highest mean among qualifying lanes</td></tr>
  </tbody></table>
  <p>Two patterns stand out. Tennessee is served poorly from both factories, which suggests a destination-side carrier issue rather than a plant issue. Minnesota likewise appears from both origins, and its Wicked Choccy's lane has the worst lateness rate of the group. These are the lanes to put under a 90-day improvement plan.</p>
</div>

<!-- 6 SHIP MODE -->
<div class="page">
  <div class="kicker">Section 6</div>
  <h2>Ship mode performance and the cost of speed</h2>
  <div class="rule"></div>
  <p>Ship mode is the dominant explanatory variable in the entire dataset. It determines the median lead time, the shape of the distribution and, as Section 1 showed, almost all of the apparent geographic variation.</p>
  {fig('charts/02_ship_mode.png',8,'Average lead time by ship mode against the contracted service level. Same Day and Standard Class sit comfortably inside their promises; First Class does not.')}
  {tbl_mode}
  <h3>6.1 First Class is the service failure</h3>
  <p>First Class has a median lead time of 3 days against a 2-day promise, and 52.4% of its shipments miss that promise. It carries 15.2% of volume — about 1,548 shipments — so the miss is not a tail event; it is the normal outcome. The mode's distribution overlaps almost entirely with Second Class, whose median is also 3 days. Customers buying First Class are paying for a distinction the network does not deliver.</p>
  <p>Standard Class, by contrast, misses only 3.6% of its 7-day promise across 6,120 shipments, and Same Day misses 2.4%. Second Class misses 27.8% of a 4-day promise. The service portfolio is therefore split: the two anchor modes are reliable, the two middle tiers are not, and the premium middle tier is the weakest.</p>
  <h3>6.2 What speed costs</h3>
  <p>Cost per shipment is remarkably flat: $4.41 for Same Day, $4.72 for First Class, $4.83 for Second Class and $4.75 for Standard. Gross margin is flat too, at 65.7–66.1%, and the correlation between lead time and order margin is effectively zero (r = 0.01). In this data, <b>buying speed does not visibly cost margin</b>; the premium tiers are not priced at a premium per unit, and the slow tier is not cheaper to serve. That has two implications: the First Class upgrade is poor value for the customer, and the pricing architecture does not reflect the service differences the network actually delivers.</p>
  <div class="callout"><b>Recommendation.</b> Either re-contract First Class as a genuine 2-day product with a carrier that can hit it, or retire the tier and migrate its 1,548 shipments to Second Class with an honest 3–4 day promise. The second option is cheaper and removes a structural source of customer disappointment.</div>
</div>

<!-- 7 TREND -->
<div class="page">
  <div class="kicker">Section 7</div>
  <h2>Volume growth and service drift</h2>
  <div class="rule"></div>
  <p>The network is growing quickly, and service is drifting as it grows. Quarterly shipments rose from 558 in Q1 2024 to 2,186 in Q4 2025 — a 292% increase — while average lead time moved from 3.94 days in Q4 2024 to 4.56 days in Q4 2025. The SLA miss rate roughly doubled over the same period, from 9.8% to 19.7%.</p>
  {fig('charts/08_trend.png',9,'Quarterly shipment volume and average lead time. Volume growth is steep and persistent; lead time rises with it, which is the signature of capacity strain rather than a one-off disruption.')}
  {tbl_q}
  <p>The relationship is not proof of causation — the dataset has no capacity, carrier or staffing variables — but the direction and timing are consistent with a network running closer to its limit each quarter. The practical implication is that service-level fixes applied now will erode unless capacity is added ahead of the next peak. A useful leading indicator is the SLA miss rate: it rose before average lead time did, so it should be monitored weekly rather than quarterly.</p>
</div>

<!-- 8 RECOMMENDATIONS -->
<div class="page">
  <div class="kicker">Section 8</div>
  <h2>Recommendations</h2>
  <div class="rule"></div>
  <h3>R1 · Fix the First Class promise <span class="small">(0–30 days)</span></h3>
  <p>First Class misses a 2-day SLA on 52.4% of shipments and has the same median as Second Class. Re-contract it as a 3-day product or retire it and move its 1,548 shipments to Second Class. Either way, stop selling a 2-day promise the network cannot keep.</p>
  <h3>R2 · Replace the blanket delay metric <span class="small">(0–30 days)</span></h3>
  <p>The common “more than 5 days = late” rule flags 48.8% of shipments, almost all of them Standard Class, and tells operations nothing useful. Adopt the mode-specific SLA used here: Same Day 1 day, First Class 2, Second Class 4, Standard 7. The true miss rate is 15.7%.</p>
  <h3>R3 · Run a 90-day priority-lane programme <span class="small">(30–120 days)</span></h3>
  <p>Target the six lanes in Section 5.2, starting with Tennessee (both origins) and New Jersey. Set a lane-level target of 4.4 days and a 10% SLA miss ceiling, and review weekly. These lanes are high volume, so a one-day gain is worth more here than anywhere else.</p>
  <h3>R4 · Review carrier coverage in five states <span class="small">(30–90 days)</span></h3>
  <p>New Mexico (+0.45 d residual), Minnesota (+0.43), Missouri (+0.41, 39.4% late), Utah (+0.36) and Alberta (+0.70) are slow even after ship-mode adjustment. Audit the last-mile carrier and 3PL options for these destinations; the problem is local, not network-wide.</p>
  <h3>R5 · Add capacity before the next Q4 <span class="small">(60–180 days)</span></h3>
  <p>Volume is up 292% since Q1 2024 and lead time is rising with it. Size peak capacity against the Q4 2025 run-rate plus a growth buffer, and track the SLA miss rate weekly as the early-warning signal.</p>
  <h3>R6 · Fix the shipment-date feed <span class="small">(0–14 days, data team)</span></h3>
  <p>The raw Ship Date field carries a multi-year offset that invalidates every lead-time calculation built on it. Correct the ETL, add a validation rule that ship date must fall within 0–30 days of order date, and alert on violations. Also separate US and Canadian records explicitly, since 200 Canadian rows are currently mixed into a US-scope file.</p>
  <h3>Expected impact</h3>
  <p>R1 and R2 remove the largest source of avoidable customer disappointment and make the delay metric trustworthy. R3 focuses operational effort where half the volume sits. R4 addresses the only genuinely geographic weakness. R5 protects the gains. R6 makes all of it measurable. None of the recommendations requires new data collection; each can be tracked with the dashboard delivered alongside this paper.</p>
</div>

<!-- 9 LIMITATIONS -->
<div class="page">
  <div class="kicker">Section 9</div>
  <h2>Limitations and next steps</h2>
  <div class="rule"></div>
  <ul>
    <li><b>Corrected ship dates.</b> The lead-time series is derived from a documented correction to a corrupted year field. It is validated against mode SLAs and is internally consistent, but it is not the raw field. The ETL fix in R6 should be treated as urgent so future analyses can use the source directly.</li>
    <li><b>No carrier, distance or promised-date fields.</b> The dataset cannot attribute lateness to a carrier, a mileage band or a specific promise date. The state-level findings are therefore diagnostic, not causal.</li>
    <li><b>Flat cost allocation.</b> Cost per shipment and margin are nearly identical across modes, which suggests the cost field does not carry a mode-specific premium. A true cost-to-serve analysis would need carrier invoices and fuel surcharges.</li>
    <li><b>Canadian records.</b> 200 rows are Canadian and are included in network totals but excluded from the US choropleth. Alberta is flagged as a slow destination but rests on 26 shipments.</li>
    <li><b>Small lanes.</b> Routes below 25 shipments are excluded from the leaderboard to avoid unstable rankings; they remain in the underlying data and the dashboard.</li>
    <li><b>Time window.</b> Two calendar years are enough to see a trend but not to separate seasonality from structural growth. A third year would sharpen the capacity recommendation.</li>
  </ul>
  <h3>Next steps</h3>
  <ol>
    <li>Instrument the dashboard as a weekly operations review: SLA miss rate by mode, the six priority lanes, and the five slow states.</li>
    <li>Add carrier and promised-date fields to the extract so lateness can be attributed.</li>
    <li>Re-run the mode-adjusted residual quarterly to confirm that the geographic findings persist.</li>
    <li>Pilot the First Class re-contract on one region before rolling it out nationally.</li>
  </ol>
  <div class="foot">Prepared by MausBot Analytics for Unified Mentor. The companion Streamlit application reproduces every figure in this paper with live filters for date range, region, state, ship mode and lead-time threshold.</div>
</div>

<!-- APPENDIX -->
<div class="page">
  <div class="kicker">Appendix</div>
  <h2>Route benchmark tables</h2>
  <div class="rule"></div>
  <h3>A.1 Twelve most efficient routes (≥25 shipments)</h3>
  {tbl_top}
  <h3>A.2 Twelve least efficient routes (≥25 shipments)</h3>
  {tbl_bot}
  <p class="small">Efficiency score = 100 × (1 − (route mean − fastest mean) / (slowest − fastest)) across qualifying routes. A score of 100 is the fastest qualifying lane; 0 is the slowest. SLA miss rate uses each shipment's own mode service level.</p>
  <h3>A.3 Reproducibility</h3>
  <p class="small">All figures derive from the supplied CSV after the corrections in Section 2. The companion dashboard reads the cleaned dataset (<i>nassau_clean.csv</i>) and exposes the same metrics with interactive filters. Cleaning, aggregation and chart code are included with the deliverable so every number can be regenerated.</p>
</div>

</body></html>'''
open('paper.html','w').write(HTML)
print('written', len(HTML))
