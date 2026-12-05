import pandas as pd, numpy as np, plotly.express as px
df=pd.read_parquet('nassau_clean.parquet')
abbr={'Alabama':'AL','Arizona':'AZ','Arkansas':'AR','California':'CA','Colorado':'CO','Connecticut':'CT','Delaware':'DE','District of Columbia':'DC','Florida':'FL','Georgia':'GA','Idaho':'ID','Illinois':'IL','Indiana':'IN','Iowa':'IA','Kansas':'KS','Kentucky':'KY','Louisiana':'LA','Maine':'ME','Maryland':'MD','Massachusetts':'MA','Michigan':'MI','Minnesota':'MN','Mississippi':'MS','Missouri':'MO','Montana':'MT','Nebraska':'NE','Nevada':'NV','New Hampshire':'NH','New Jersey':'NJ','New Mexico':'NM','New York':'NY','North Carolina':'NC','North Dakota':'ND','Ohio':'OH','Oklahoma':'OK','Oregon':'OR','Pennsylvania':'PA','Rhode Island':'RI','South Carolina':'SC','South Dakota':'SD','Tennessee':'TN','Texas':'TX','Utah':'UT','Vermont':'VT','Virginia':'VA','Washington':'WA','West Virginia':'WV','Wisconsin':'WI','Wyoming':'WY'}
us=df[df['Country/Region']=='United States'].copy()
us['code']=us['State/Province'].map(abbr); us=us.dropna(subset=['code'])
us['Late']=us['LateSLA'].astype(float)*100
sm=us.groupby('code').agg(late=('Late','mean'),lt=('Lead Time','mean'),n=('Row ID','count')).reset_index()
sm=sm[sm.n>=10]
fig=px.choropleth(sm,locations='code',locationmode='USA-states',color='late',
    color_continuous_scale=['#e8f3f1','#9fc9c4','#3f8f86','#0f766e'],scope='usa',
    labels={'late':'SLA miss rate (%)','lt':'Avg lead time (d)','n':'Shipments'},
    hover_data={'lt':':.2f','n':True})
fig.update_layout(margin=dict(l=0,r=0,t=0,b=0),height=380,coloraxis_colorbar=dict(title='% late',thickness=12,len=0.7))
fig.update_geos(lakecolor='white')
fig.write_image('charts/09_map.png',scale=2)
print('map ok', len(sm))
