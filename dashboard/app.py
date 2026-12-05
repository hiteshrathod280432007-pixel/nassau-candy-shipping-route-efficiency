"""
Nassau Candy Distributor ‚Äî Factory-to-Customer Shipping Route Efficiency
Streamlit dashboard (single-file). Run:  streamlit run app.py
"""
import numpy as np
import pandas as pd
from pathlib import Path
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Nassau Candy ¬∑ Route Efficiency", page_icon="üöö",
                   layout="wide", initial_sidebar_state="expanded")

TEAL = "#0f766e"; TEAL_L = "#9fc9c4"; CLAY = "#e76f51"; INK = "#1f2933"; MUTED = "#6b7785"
SLA = {"Same Day": 1, "First Class": 2, "Second Class": 4, "Standard Class": 7}
MODES = ["Same Day", "First Class", "Second Class", "Standard Class"]
ABBR = {
 "Alabama":"AL","Arizona":"AZ","Arkansas":"AR","California":"CA","Colorado":"CO","Connecticut":"CT",
 "Delaware":"DE","District of Columbia":"DC","Florida":"FL","Georgia":"GA","Idaho":"ID","Illinois":"IL",
 "Indiana":"IN","Iowa":"IA","Kansas":"KS","Kentucky":"KY","Louisiana":"LA","Maine":"ME","Maryland":"MD",
 "Massachusetts":"MA","Michigan":"MI","Minnesota":"MN","Mississippi":"MS","Missouri":"MO","Montana":"MT",
 "Nebraska":"NE","Nevada":"NV","New Hampshire":"NH","New Jersey":"NJ","New Mexico":"NM","New York":"NY",
 "North Carolina":"NC","North Dakota":"ND","Ohio":"OH","Oklahoma":"OK","Oregon":"OR","Pennsylvania":"PA",
 "Rhode Island":"RI","South Carolina":"SC","South Dakota":"SD","Tennessee":"TN","Texas":"TX","Utah":"UT",
 "Vermont":"VT","Virginia":"VA","Washington":"WA","West Virginia":"WV","Wisconsin":"WI","Wyoming":"WY"}

@st.cache_data(show_spinner=False)
def load_data(path="data/nassau_clean.csv"):
    p = Path(path)
    if not p.exists():
        p = Path(__file__).resolve().parent / path
    df = pd.read_csv(p, parse_dates=["Order Date", "Ship Date"])
    df["SLA Days"] = df["Ship Mode"].map(SLA)
    df["Route"] = df["Factory"] + " ‚Üí " + df["State/Province"]
    return df

df = load_data()

# ---------------- Sidebar ----------------
st.sidebar.title("Filters")
min_d, max_d = df["Order Date"].min().date(), df["Order Date"].max().date()
dr = st.sidebar.date_input("Order date range", (min_d, max_d), min_value=min_d, max_value=max_d)
if isinstance(dr, (list, tuple)) and len(dr) == 2:
    d0, d1 = pd.Timestamp(dr[0]), pd.Timestamp(dr[1])
else:
    d0, d1 = pd.Timestamp(min_d), pd.Timestamp(max_d)

regions = st.sidebar.multiselect("Region", sorted(df["Region"].unique()), default=[])
states = st.sidebar.multiselect("State / Province", sorted(df["State/Province"].unique()), default=[])
modes = st.sidebar.multiselect("Ship mode", MODES, default=[])

st.sidebar.markdown("---")
st.sidebar.caption("Delay rule")
rule = st.sidebar.radio("How to flag a late shipment",
                        ["Mode-specific SLA", "Custom day threshold"], index=0,
                        label_visibility="collapsed")
if rule == "Mode-specific SLA":
    threshold = None
else:
    threshold = st.sidebar.slider("Flag as late when lead time exceeds (days)", 1, 15, 5)

st.sidebar.markdown("---")
st.sidebar.caption("Data note: ship dates in the source carried a multi-year offset. Lead time here is the "
                   "day-level offset, validated against mode SLAs. See the research paper, Section 2.")

# ---------------- Filter ----------------
f = df[(df["Order Date"] >= d0) & (df["Order Date"] <= d1)]
if regions: f = f[f["Region"].isin(regions)]
if states:  f = f[f["State/Province"].isin(states)]
if modes:   f = f[f["Ship Mode"].isin(modes)]
if f.empty:
    st.warning("No shipments match these filters. Widen the date range or clear a filter.")
    st.stop()

f = f.copy()
f["SLA Miss"] = (f["Lead Time"] > f["SLA Days"]) if threshold is None else (f["Lead Time"] > threshold)

def kpi(col, label, value, sub=""):
    col.markdown(
        f"""<div style="border:1px solid #e4e7eb;border-top:3px solid {TEAL};border-radius:6px;
        padding:12px 14px;background:#fff;height:100%">
        <div style="font-size:11px;letter-spacing:.08em;text-transform:uppercase;color:{MUTED}">{label}</div>
        <div style="font-size:30px;font-weight:700;color:{INK};line-height:1.15;margin-top:2px">{value}</div>
        <div style="font-size:11px;color:{MUTED}">{sub}</div></div>""",
        unsafe_allow_html=True)

def style_fig(fig, height=340):
    fig.update_layout(template="plotly_white", height=height, margin=dict(l=10, r=10, t=18, b=10),
                      paper_bgcolor="#ffffff", plot_bgcolor="#ffffff",
                      font=dict(family="Helvetica Neue, Helvetica, Arial", color=INK, size=12),
                      title=dict(font=dict(size=15, color=INK), x=0, xanchor="left"),
                      legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0))
    fig.update_xaxes(showgrid=True, gridcolor="#eef1f3", zeroline=False)
    fig.update_yaxes(showgrid=True, gridcolor="#eef1f3", zeroline=False)
    return fig

def show(fig, height=340):
    t = fig.layout.title.text
    if t:
        fig.update_layout(title_text="")
        st.markdown(f"<div style='font-family:Helvetica Neue,Helvetica,Arial;font-size:15px;"
                    f"font-weight:600;color:{INK};margin:2px 0 4px 2px'>{t}</div>",
                    unsafe_allow_html=True)
    st.plotly_chart(style_fig(fig, height), width="stretch")

st.title("Factory-to-Customer Shipping Route Efficiency")
st.caption("Nassau Candy Distributor ¬∑ order lines, corrected lead time ¬∑ built from the supplied dataset")

# ---------------- KPI row ----------------
c1, c2, c3, c4, c5 = st.columns(5)
kpi(c1, "Shipments", f"{len(f):,}", f"{f['Order ID'].nunique():,} orders")
kpi(c2, "Avg lead time", f"{f['Lead Time'].mean():.2f} d", f"median {f['Lead Time'].median():.0f} d")
kpi(c3, "SLA miss rate", f"{f['SLA Miss'].mean()*100:.1f}%",
    ("mode-specific" if threshold is None else f">{threshold} d rule"))
kpi(c4, "Routes", f"{f['Route'].nunique()}", "factory ‚Üí state")
kpi(c5, "Gross margin", f"{f['Gross Profit'].sum()/f['Sales'].sum()*100:.1f}%",
    f"${f['Sales'].sum():,.0f} sales")

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(
    ["Overview", "Route efficiency", "Geographic", "Ship mode", "Drill-down", "Data"])

# ================= OVERVIEW =================
with tab1:
    left, right = st.columns([1.15, 1])
    with left:
        fig = px.histogram(f, x="Lead Time", color="Ship Mode", nbins=12, barmode="group",
                           category_orders={"Ship Mode": MODES},
                           color_discrete_sequence=[TEAL_L, "#6faea6", "#3f8f86", TEAL],
                           labels={"Lead Time": "Lead time (days)", "count": "Shipments"},
                           title="Lead time distribution by ship mode")
        show(fig)
    with right:
        q = (f.set_index("Order Date").resample("QE")
             .agg(Shipments=("Row ID", "count"), Lead=("Lead Time", "mean")).reset_index())
        q["Quarter"] = q["Order Date"].dt.to_period("Q").astype(str)
        fig = go.Figure()
        fig.add_bar(x=q["Quarter"], y=q["Shipments"], name="Shipments", marker_color=TEAL_L)
        fig.add_scatter(x=q["Quarter"], y=q["Lead"], name="Avg lead time", yaxis="y2",
                        line=dict(color=CLAY, width=2.5), mode="lines+markers")
        fig.update_layout(title="Quarterly volume and lead time",
                          yaxis=dict(title="Shipments"), yaxis2=dict(title="Days", overlaying="y", side="right",
                          showgrid=False))
        show(fig)

    st.subheader("Priority lanes ‚Äî high volume and slow")
    g = (f.groupby("Route").agg(Shipments=("Row ID", "count"), Lead=("Lead Time", "mean"),
                                Miss=("SLA Miss", "mean")).reset_index())
    if len(g) >= 4:
        vm = max(25, g["Shipments"].quantile(0.75))
        lm = g["Lead"].median()
        pri = g[(g["Shipments"] >= vm) & (g["Lead"] >= lm)].sort_values("Shipments", ascending=False)
        pri["SLA miss %"] = (pri["Miss"] * 100).round(1)
        pri = pri.rename(columns={"Lead": "Avg lead time (d)"})[["Route", "Shipments", "Avg lead time (d)", "SLA miss %"]]
        st.dataframe(pri.head(12), width="stretch", hide_index=True,
                     column_config={"Avg lead time (d)": st.column_config.NumberColumn(format="%.2f")})
        st.caption(f"Quadrant cut: ‚â•{vm:.0f} shipments and ‚â•{lm:.2f} days average.")
    else:
        st.info("Not enough routes under the current filters for a quadrant view.")

# ================= ROUTE EFFICIENCY =================
with tab2:
    min_n = st.slider("Minimum shipments per route", 5, 100, 25, step=5, key="minn")
    r = (f.groupby(["Factory", "State/Province", "Route"])
         .agg(Shipments=("Row ID", "count"), Lead=("Lead Time", "mean"),
              SD=("Lead Time", "std"), Miss=("SLA Miss", "mean"),
              Sales=("Sales", "sum"), Profit=("Gross Profit", "sum")).reset_index())
    r = r[r["Shipments"] >= min_n].copy()
    if len(r) < 2:
        st.warning("Too few routes at this threshold. Lower the minimum.")
    else:
        lo, hi = r["Lead"].min(), r["Lead"].max()
        r["Efficiency"] = (100 * (1 - (r["Lead"] - lo) / (hi - lo))).round(1)
        r["SLA miss %"] = (r["Miss"] * 100).round(1)
        r = r.sort_values("Efficiency", ascending=False)
        a, b = st.columns([1, 1])
        with a:
            top = r.head(10).sort_values("Efficiency")
            fig = px.bar(top, x="Efficiency", y="Route", orientation="h",
                         color="Efficiency", color_continuous_scale=["#cfe3e0", TEAL],
                         text=top["Lead"].map(lambda v: f"{v:.2f} d"),
                         title="Ten most efficient routes")
            fig.update_coloraxes(showscale=False)
            show(fig, 380)
        with b:
            bot = r.tail(10).sort_values("Efficiency")
            fig = px.bar(bot, x="Efficiency", y="Route", orientation="h",
                         color="Efficiency", color_continuous_scale=["#f2c6ba", CLAY],
                         text=bot["Lead"].map(lambda v: f"{v:.2f} d"),
                         title="Ten least efficient routes")
            fig.update_coloraxes(showscale=False)
            show(fig, 380)

        fig = px.scatter(r, x="Shipments", y="Lead", size="Shipments", color="SLA miss %",
                         hover_name="Route", color_continuous_scale=["#cfe3e0", "#3f8f86", CLAY],
                         log_x=True, title="Route volume vs lead time ‚Äî the bottleneck quadrant",
                         labels={"Shipments": "Shipments (log)", "Lead": "Avg lead time (d)"})
        fig.add_vline(x=r["Shipments"].median(), line_dash="dot", line_color=MUTED)
        fig.add_hline(y=r["Lead"].median(), line_dash="dot", line_color=MUTED)
        ticks = [t for t in (25, 50, 100, 250, 500, 1000, 2500) if t <= r["Shipments"].max() * 1.05]
        fig.update_xaxes(tickmode="array", tickvals=ticks, ticktext=[f"{t:,}" for t in ticks])
        show(fig, 430)

        st.subheader("Full route benchmark")
        bench = r.rename(columns={"Lead": "Avg lead time (d)", "SD": "Std dev (d)"})
        st.dataframe(bench[["Route", "Shipments", "Avg lead time (d)", "Std dev (d)", "SLA miss %",
                           "Efficiency", "Sales", "Profit"]],
                     width="stretch", hide_index=True,
                     column_config={"Avg lead time (d)": st.column_config.NumberColumn(format="%.2f"),
                                    "Std dev (d)": st.column_config.NumberColumn(format="%.2f"),
                                    "Sales": st.column_config.NumberColumn(format="$%.0f"),
                                    "Profit": st.column_config.NumberColumn(format="$%.0f")})

# ================= GEOGRAPHIC =================
with tab3:
    us = f[f["Country/Region"] == "United States"].copy()
    us["code"] = us["State/Province"].map(ABBR)
    us = us.dropna(subset=["code"])
    a, b = st.columns([1.25, 1])
    with a:
        if len(us):
            sm = (us.groupby("code").agg(Late=("SLA Miss", "mean"), Lead=("Lead Time", "mean"),
                                         n=("Row ID", "count")).reset_index())
            sm = sm[sm["n"] >= 5]
            if len(sm):
                sm["Late"] = (sm["Late"] * 100).round(1)
                fig = px.choropleth(sm, locations="code", locationmode="USA-states", color="Late",
                                    scope="usa", color_continuous_scale=["#e8f3f1", "#9fc9c4", "#3f8f86", TEAL],
                                    hover_data={"Lead": ":.2f", "n": True},
                                    labels={"Late": "SLA miss %"}, title="SLA miss rate by state")
                fig.update_layout(coloraxis_colorbar=dict(title="% late", thickness=12))
                show(fig, 420)
            else:
                st.info("No US states with at least 5 shipments under these filters.")
        else:
            st.info("No US shipments under these filters.")
    with b:
        reg = (f.groupby("Region").agg(Shipments=("Row ID", "count"), Lead=("Lead Time", "mean"),
                                       Miss=("SLA Miss", "mean")).reset_index().sort_values("Lead"))
        fig = px.bar(reg, x="Region", y="Lead", color="Lead", text=reg["Lead"].map(lambda v: f"{v:.2f} d"),
                     color_continuous_scale=["#cfe3e0", TEAL], title="Average lead time by region",
                     labels={"Lead": "Days"})
        fig.update_coloraxes(showscale=False)
        fig.update_traces(textposition="outside")
        show(fig, 320)

        st.subheader("States to investigate")
        stt = (f.groupby("State/Province").agg(n=("Row ID", "count"), Lead=("Lead Time", "mean"),
                                               Miss=("SLA Miss", "mean")).reset_index())
        stt = stt[stt["n"] >= 20].sort_values("Miss", ascending=False).head(10)
        stt["SLA miss %"] = (stt["Miss"] * 100).round(1)
        stt["Avg lead time (d)"] = stt["Lead"].round(2)
        st.dataframe(stt[["State/Province", "n", "Avg lead time (d)", "SLA miss %"]],
                     width="stretch", hide_index=True)

# ================= SHIP MODE =================
with tab4:
    m = (f.groupby("Ship Mode").agg(Shipments=("Row ID", "count"), Lead=("Lead Time", "mean"),
                                    Median=("Lead Time", "median"), Miss=("SLA Miss", "mean"),
                                    Sales=("Sales", "sum"), Profit=("Gross Profit", "sum"),
                                    Cost=("Cost", "sum")).reindex(MODES).dropna(how="all").reset_index())
    m["Share"] = m["Shipments"] / m["Shipments"].sum() * 100
    m["Cost/shipment"] = m["Cost"] / m["Shipments"]
    m["Margin %"] = m["Profit"] / m["Sales"] * 100
    a, b = st.columns([1, 1])
    with a:
        mm = m.melt(id_vars="Ship Mode", value_vars=["Lead", "Median"], var_name="Measure", value_name="Days")
        mm["Measure"] = mm["Measure"].map({"Lead": "Average", "Median": "Median"})
        fig = px.bar(mm, x="Ship Mode", y="Days", color="Measure", barmode="group",
                     color_discrete_sequence=[TEAL, TEAL_L], title="Lead time by ship mode",
                     category_orders={"Ship Mode": MODES})
        fig.add_scatter(x=list(SLA.keys()), y=list(SLA.values()), mode="markers",
                        marker=dict(symbol="line-ew", size=30, color=CLAY,
                                    line=dict(width=2.5, color=CLAY)),
                        name="SLA promise (days)")
        fig.update_yaxes(range=[0, 7.6])
        show(fig, 360)
    with b:
        fig = px.scatter(m, x="Lead", y="Cost/shipment", size="Shipments", color="Ship Mode",
                         symbol="Ship Mode", color_discrete_sequence=[TEAL_L, "#6faea6", "#3f8f86", TEAL],
                         symbol_sequence=["diamond", "circle", "square", "triangle-up"],
                         hover_data={"Shipments": True, "Median": ":.0f", "Miss": ":.1%"},
                         title="What speed costs per shipment",
                         labels={"Lead": "Avg lead time (d)", "Cost/shipment": "Cost per shipment ($)",
                                 "Miss": "SLA miss"})
        fig.update_xaxes(range=[-0.6, 6.6])
        fig.update_yaxes(range=[0, m["Cost/shipment"].max() * 1.35])
        show(fig, 360)

    disp = m.rename(columns={"Lead": "Avg lead (d)", "Miss": "SLA miss"})
    disp["SLA miss"] = (disp["SLA miss"] * 100).round(1)
    disp["Share"] = disp["Share"].round(1)
    disp["Cost/shipment"] = disp["Cost/shipment"].round(2)
    disp["Margin %"] = disp["Margin %"].round(1)
    st.dataframe(disp[["Ship Mode", "Shipments", "Share", "Avg lead (d)", "SLA miss",
                       "Cost/shipment", "Margin %"]],
                 width="stretch", hide_index=True,
                 column_config={"Share": st.column_config.NumberColumn(format="%.1f%%"),
                                "SLA miss": st.column_config.NumberColumn(format="%.1f%%"),
                                "Margin %": st.column_config.NumberColumn(format="%.1f%%"),
                                "Avg lead (d)": st.column_config.NumberColumn(format="%.2f"),
                                "Cost/shipment": st.column_config.NumberColumn(format="$%.2f")})
    st.info("First Class promises 2 days but has a median of 3 ‚Äî the same as Second Class. "
            "Cost per shipment and margin are nearly flat across modes.")

# ================= DRILL-DOWN =================
with tab5:
    a, b = st.columns(2)
    fac = a.selectbox("Factory", ["All"] + sorted(f["Factory"].unique()))
    stsel = b.selectbox("State / Province", ["All"] + sorted(f["State/Province"].unique()))
    d = f.copy()
    if fac != "All": d = d[d["Factory"] == fac]
    if stsel != "All": d = d[d["State/Province"] == stsel]
    if d.empty:
        st.warning("No shipments for that factory/state combination.")
    else:
        x1, x2, x3 = st.columns(3)
        kpi(x1, "Shipments", f"{len(d):,}", "")
        kpi(x2, "Avg lead time", f"{d['Lead Time'].mean():.2f} d", f"max {d['Lead Time'].max():.0f} d")
        kpi(x3, "SLA miss", f"{d['SLA Miss'].mean()*100:.1f}%", "")
        st.subheader("Order-level shipment timeline")
        tl = d.sort_values("Order Date").tail(300).copy()
        tl["Ship"] = tl["Order Date"] + pd.to_timedelta(tl["Lead Time"], unit="D")
        fig = px.timeline(tl, x_start="Order Date", x_end="Ship", y="Order ID",
                          color="Ship Mode", color_discrete_sequence=[TEAL_L, "#6faea6", "#3f8f86", TEAL],
                          category_orders={"Ship Mode": MODES},
                          hover_data={"Lead Time": True, "Product Name": True, "Route": True})
        fig.update_yaxes(showticklabels=False, title="Orders (most recent 300)")
        fig.update_layout(title="Order-to-ship timeline")
        show(fig, 420)
        od = d.copy()
        od["Ship date (corrected)"] = od["Order Date"] + pd.to_timedelta(od["Lead Time"], unit="D")
        st.dataframe(
            od.sort_values("Order Date", ascending=False)
             [["Order ID", "Order Date", "Ship date (corrected)", "Ship Mode", "Lead Time", "Factory",
               "State/Province", "Product Name", "Sales", "Gross Profit"]].head(500),
            width="stretch", hide_index=True,
            column_config={"Order Date": st.column_config.DateColumn(format="YYYY-MM-DD"),
                           "Ship date (corrected)": st.column_config.DateColumn(format="YYYY-MM-DD"),
                           "Sales": st.column_config.NumberColumn(format="$%.2f"),
                           "Gross Profit": st.column_config.NumberColumn(format="$%.2f")})

# ================= DATA =================
with tab6:
    st.caption(f"{len(f):,} of {len(df):,} rows after filters ¬∑ {f['Order ID'].nunique():,} unique orders. "
               "Ship date is rebuilt from order date plus corrected lead time; the source feed carries a multi-year offset.")
    dd = f.copy()
    dd["Ship Date"] = dd["Order Date"] + pd.to_timedelta(dd["Lead Time"], unit="D")
    dd = dd.drop(columns=["SLA Days", "SLA Miss", "Route"], errors="ignore")
    st.dataframe(dd, width="stretch", hide_index=True, height=460,
                 column_config={"Order Date": st.column_config.DateColumn(format="YYYY-MM-DD"),
                                "Ship Date": st.column_config.DateColumn(format="YYYY-MM-DD"),
                                "Sales": st.column_config.NumberColumn(format="$%.2f"),
                                "Cost": st.column_config.NumberColumn(format="$%.2f"),
                                "Gross Profit": st.column_config.NumberColumn(format="$%.2f")})
    st.download_button("Download filtered CSV",
                       f.to_csv(index=False).encode("utf-8"),
                       file_name="nassau_filtered.csv", mime="text/csv")

st.markdown("---")
st.caption("Nassau Candy Distributor ¬∑ Unified Mentor ¬∑ Route efficiency analysis. "
           "Lead time is the corrected order-to-ship duration; SLA miss uses each shipment's own mode promise "
           "(Same Day 1 d, First Class 2 d, Second Class 4 d, Standard 7 d).")
