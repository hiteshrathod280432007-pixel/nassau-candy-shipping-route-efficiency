import json
m=json.load(open('metrics.json'))
CSS='''
@page { size:A4; margin:16mm 16mm 16mm 16mm; }
*{box-sizing:border-box}
html{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{margin:0;font-family:'Helvetica Neue',Helvetica,Arial,sans-serif;color:#1f2933;font-size:10pt;line-height:1.55}
h1{font-size:25pt;line-height:1.12;margin:0 0 8px;letter-spacing:-0.03em;color:#102a27}
h2{font-size:12.5pt;margin:16px 0 6px;color:#0f3d3a}
.kicker{font-size:8pt;letter-spacing:0.16em;text-transform:uppercase;color:#0f766e;font-weight:700;margin-bottom:6px}
.sub{font-size:11.5pt;color:#52606d;line-height:1.45;max-width:165mm}
.rule{height:3px;background:#0f766e;width:52px;margin:10px 0 14px}
.kpis{display:flex;gap:8px;margin:12px 0}
.kpi{flex:1;border:1px solid #d9e2ec;border-top:3px solid #0f766e;border-radius:4px;padding:8px 9px}
.kpi .n{font-size:16pt;font-weight:700;color:#102a27;line-height:1.05}
.kpi .l{font-size:7pt;color:#52606d;text-transform:uppercase;letter-spacing:0.05em;margin-top:2px}
.box{background:#f0f7f6;border:1px solid #cfe3e0;border-radius:6px;padding:11px 14px;margin:10px 0}
.box p{margin:0 0 5px}
.grid2{display:flex;gap:16px}
.grid2>div{flex:1}
.find{border-left:3px solid #0f766e;padding:2px 0 2px 10px;margin:8px 0}
.find b{color:#0f3d3a}
.act{display:flex;gap:10px;border-bottom:1px solid #e4e7eb;padding:7px 0}
.act .num{font-size:14pt;font-weight:700;color:#0f766e;width:22px;flex:none}
.act .t{font-size:9.5pt}
.act .t b{font-size:10pt}
.tag{display:inline-block;font-size:7.5pt;background:#e8f3f1;color:#0f766e;border-radius:3px;padding:1px 6px;margin-left:6px;vertical-align:1px}
img{width:100%;border:1px solid #e4e7eb;border-radius:4px}
.cap{font-size:7.8pt;color:#6b7785;margin:3px 0 10px}
table{width:100%;border-collapse:collapse;font-size:8.6pt;margin:6px 0}
th{background:#0f3d3a;color:#fff;text-align:left;padding:4px 6px;font-weight:600}
td{padding:3.5px 6px;border-bottom:1px solid #e4e7eb}
tr:nth-child(even) td{background:#f7f9fa}
.foot{font-size:7.8pt;color:#9aa5b1;border-top:1px solid #e4e7eb;padding-top:5px;margin-top:8px}
.page{page-break-after:always}.page:last-child{page-break-after:auto}
ul{margin:4px 0 8px;padding-left:16px}li{margin-bottom:3px}
'''
modes=m['modes']
rows=''.join(f"<tr><td>{k}</td><td>{int(v['n']):,}</td><td>{v['lt']:.2f} d</td><td>{v['late']*100:.1f}%</td><td>${v['cost_per_ship']:.2f}</td></tr>" for k,v in modes.items() for k in [k] for v in [modes[k]])
p1=f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div class="page">
<div class="kicker">Nassau Candy Distributor · Unified Mentor</div>
<h1>Shipping Route Efficiency:<br>what to fix first</h1>
<div class="sub">Executive summary for leadership and government stakeholders. Ten thousand shipments, five factories, 196 routes, two years of data — and one clear conclusion.</div>
<div class="rule"></div>
<div class="kpis">
<div class="kpi"><div class="n">10,194</div><div class="l">Shipments</div></div>
<div class="kpi"><div class="n">4.29 d</div><div class="l">Avg lead time</div></div>
<div class="kpi"><div class="n">15.7%</div><div class="l">Miss their SLA</div></div>
<div class="kpi"><div class="n">50%</div><div class="l">Volume on 10 routes</div></div>
</div>

<h2>The finding in one paragraph</h2>
<p>Nassau Candy's fulfilment network is <b>not inefficient because of where it ships</b>. Regional averages differ by only 0.14 days, and by 0.10 days once ship mode is held constant. The network's real problem is <b>service design</b>: First Class promises two days but delivers a median of three on 52% of orders that miss. Add a small set of genuinely slow, high-volume lanes and a fast-growing volume base, and you have a focused, fixable agenda.</p>

<div class="box">
<p><b>What is working.</b> Standard Class — 60% of all volume — misses its 7-day promise on only 3.6% of shipments. Same Day misses 2.4%. The core network is reliable.</p>
<p><b>What is broken.</b> First Class misses a 2-day promise on 52.4% of shipments and has the same median as Second Class. Customers are paying for speed the network does not deliver.</p>
<p><b>What is at risk.</b> Quarterly volume grew 292% in two years while lead time rose 0.6 days and SLA misses doubled, from 9.8% to 19.7%.</p>
</div>

<h2>Performance by ship mode</h2>
<table><thead><tr><th>Ship mode</th><th>Shipments</th><th>Avg lead time</th><th>SLA miss rate</th><th>Cost / shipment</th></tr></thead><tbody>{rows}</tbody></table>
<div class="cap">Service level: Same Day 1 day, First Class 2, Second Class 4, Standard 7. Cost per shipment varies by less than $0.45 across all modes.</div>
<img src="charts/02_ship_mode.png" style="width:72%;display:block;margin:0 auto">
<div class="cap">First Class sits above its 2-day promise while Standard Class sits comfortably inside its 7-day promise.</div>
</div>

<div class="page">
<h2 style="margin-top:10px">What to do, in order</h2>
<div class="act"><div class="num">1</div><div class="t"><b>Fix or retire First Class.</b><span class="tag">0–30 days</span><br>Re-contract it as a 3-day product, or move its 1,548 shipments to Second Class with an honest 3–4 day promise. Stop selling a 2-day guarantee the network cannot meet.</div></div>
<div class="act"><div class="num">2</div><div class="t"><b>Replace the delay metric.</b><span class="tag">0–30 days</span><br>The common “over 5 days = late” rule flags 48.8% of shipments and is dominated by Standard Class. Use mode-specific SLAs; the true miss rate is 15.7%.</div></div>
<div class="act"><div class="num">3</div><div class="t"><b>Run a 90-day priority-lane programme.</b><span class="tag">30–120 days</span><br>Six lanes carry the risk: Lot's O' Nuts → Tennessee (109 shipments, 4.76 d) and → New Jersey (65, 4.89 d), Wicked Choccy's → Tennessee (67, 4.91 d) and → Minnesota (45, 4.91 d, 31% late), Lot's O' Nuts → Minnesota (43, 5.00 d) and Wicked Choccy's → Indiana (54, 5.04 d).</div></div>
<div class="act"><div class="num">4</div><div class="t"><b>Review carrier coverage in five states.</b><span class="tag">30–90 days</span><br>New Mexico, Minnesota, Missouri (39.4% late), Utah and Alberta are slow even after adjusting for ship mode. The problem is local.</div></div>
<div class="act"><div class="num">5</div><div class="t"><b>Add peak capacity before next Q4.</b><span class="tag">60–180 days</span><br>Size capacity to the Q4 2025 run-rate plus a growth buffer; track SLA misses weekly as the early-warning signal.</div></div>
<div class="act"><div class="num">6</div><div class="t"><b>Fix the shipment-date feed.</b><span class="tag">0–14 days · data team</span><br>The raw Ship Date field carries a multi-year offset that invalidates every lead-time calculation. Add a 0–30 day validation rule and alert on violations.</div></div>

<h2 style="margin-top:16px">Where the money and risk sit</h2>
<div class="grid2">
<div>
<p><b>Volume concentration.</b> Ten of 196 routes carry 50.2% of shipments. A programme aimed at ten lanes reaches half the network. California alone is 2,001 shipments and runs slightly faster than average (4.20 days).</p>
<p><b>Geography is flat.</b> Atlantic 4.24 d, Pacific 4.27, Gulf 4.30, Interior 4.38. The 0.14-day spread is smaller than the gap between any two ship modes, so re-routing by region would not pay.</p>
</div>
<div>
<p><b>Cost of speed is flat.</b> Cost per shipment is $4.41–$4.83 across modes and gross margin is 65.7–66.1%. Speed is not visibly costing margin, and premium tiers are not priced at a premium.</p>
<p><b>Growth is the multiplier.</b> Volume rose from 558 to 2,186 shipments per quarter. Service fixes applied now will erode without capacity, so the two must move together.</p>
</div>
</div>
<img src="charts/08_trend.png" style="width:58%;display:block;margin:2px auto">
<div class="cap">Quarterly volume and lead time. Volume is up 292%; lead time and SLA misses rise with it.</div>
<div class="foot">Prepared by MausBot Analytics · 5 December 2026 · Companion to the full research paper and Streamlit dashboard.</div>
</div>
</body></html>'''
open('exec.html','w').write(p1)
print('ok')
