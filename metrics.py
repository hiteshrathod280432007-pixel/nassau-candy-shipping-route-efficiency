import pandas as pd, numpy as np, json
df=pd.read_parquet('nassau_clean.parquet')
modes=['Same Day','First Class','Second Class','Standard Class']
out={}
out['rows']=len(df); out['orders']=int(df['Order ID'].nunique()); out['customers']=int(df['Customer ID'].nunique())
out['date_min']=str(df['Order Date'].min().date()); out['date_max']=str(df['Order Date'].max().date())
out['avg_lt']=round(df['Lead Time'].mean(),2)
out['late_sla']=round(df['LateSLA'].mean()*100,1)
out['delay5']=round((df['Lead Time']>=5).mean()*100,1)
out['routes']=int(df['Route'].nunique()); out['states']=int(df['State/Province'].nunique())
out['sales']=round(df['Sales'].sum(),2); out['gp']=round(df['Gross Profit'].sum(),2); out['margin']=round(df['Gross Profit'].sum()/df['Sales'].sum()*100,1)
m=df.groupby('Ship Mode').agg(n=('Row ID','count'),lt=('Lead Time','mean'),late=('LateSLA','mean'),
    sales=('Sales','sum'),gp=('Gross Profit','sum'),cost=('Cost','sum'),units=('Units','sum')).loc[modes]
m['share']=m.n/len(df)*100; m['cost_per_ship']=m.cost/m.n; m['sales_per_ship']=m.sales/m.n
m['margin']=m.gp/m.sales*100
out['modes']={k:{kk:round(float(vv),3) for kk,vv in v.items()} for k,v in m.iterrows()}
reg=df.groupby('Region').agg(n=('Row ID','count'),lt=('Lead Time','mean'),late=('LateSLA','mean')).round(3)
out['regions']=reg.reset_index().to_dict('records')
regs=df[df['Ship Mode']=='Standard Class'].groupby('Region').agg(st=('Lead Time','mean')).round(3)
out['regions_std']={k:float(v) for k,v in regs['st'].items()}
# routes
r=df.groupby('Route').agg(n=('Row ID','count'),lt=('Lead Time','mean'),sd=('Lead Time','std'),
   late=('LateSLA','mean'),sales=('Sales','sum'),gp=('Gross Profit','sum')).reset_index()
r['efficiency']=np.nan
rr=r[r.n>=25].copy()
mn,mx=rr['lt'].min(),rr['lt'].max()
rr['efficiency']=(100*(1-(rr['lt']-mn)/(mx-mn))).round(1)
rr['late_pct']=(rr.late*100).round(1)
rr=rr.sort_values('efficiency',ascending=False)
out['route_min']=round(float(mn),2); out['route_max']=round(float(mx),2)
out['top_routes']=rr.head(10)[['Route','n','lt','sd','late_pct','efficiency']].round(2).to_dict('records')
out['bottom_routes']=rr.tail(10)[['Route','n','lt','sd','late_pct','efficiency']].round(2).to_dict('records')
rr.to_csv('route_metrics.csv',index=False)
# mode-adjusted residual by region-state route
mode_mean=df.groupby('Ship Mode')['Lead Time'].mean()
df['Expected']=df['Ship Mode'].map(mode_mean)
df['Resid']=df['Lead Time']-df['Expected']
res=df.groupby('State/Province').agg(n=('Row ID','count'),resid=('Resid','mean'),lt=('Lead Time','mean'),late=('LateSLA','mean')).reset_index()
res=res[res.n>=20].sort_values('resid')
out['fastest_states']=res.head(8).round(2).to_dict('records')
out['slowest_states']=res.tail(8).round(2).to_dict('records')
# factory
f=df.groupby('Factory').agg(n=('Row ID','count'),lt=('Lead Time','mean'),late=('LateSLA','mean')).sort_values('lt')
out['factories']=f.round(2).reset_index().to_dict('records')
# quarterly
q=df.set_index('Order Date').resample('QE').agg(n=('Row ID','count'),lt=('Lead Time','mean'),late=('LateSLA','mean'))
q.index=q.index.astype(str)
out['quarterly']=q.round(3).reset_index().rename(columns={'Order Date':'quarter'}).to_dict('records')
# volume concentration
v=df.groupby('Route').size().sort_values(ascending=False)
out['top10_route_share']=round(v.head(10).sum()/len(df)*100,1)
# late by state top
st=df[df['Country/Region']=='United States'].groupby('State/Province').agg(n=('Row ID','count'),late=('LateSLA','mean'),lt=('Lead Time','mean'))
st=st[st.n>=25].sort_values('late',ascending=False)
out['worst_states_late']=st.head(10).round(3).reset_index().to_dict('records')
# cost/time correlation
out['corr_lt_margin']=round(float(df['Lead Time'].corr(df['Gross Profit']/df['Sales'])),3)
out['canada_rows']=int((df['Country/Region']=='Canada').sum())
out['chocolate_share']=round((df['Division']=='Chocolate').mean()*100,1)
json.dump(out,open('metrics.json','w'),indent=1)
print(json.dumps({k:out[k] for k in ['rows','orders','avg_lt','late_sla','delay5','routes','top10_route_share','corr_lt_margin']},indent=1))
print('\nMODES'); print(m[['n','share','lt','late','cost_per_ship','sales_per_ship','margin']].round(2))
print('\nTOP'); print(pd.DataFrame(out['top_routes']).to_string())
print('\nBOTTOM'); print(pd.DataFrame(out['bottom_routes']).to_string())
print('\nFACTORIES'); print(f.round(2).to_string())
print('\nWORST STATES LATE'); print(st.head(10).round(3).to_string())
print('\nSLOWEST STATES RESID'); print(res.tail(8).round(2).to_string())
