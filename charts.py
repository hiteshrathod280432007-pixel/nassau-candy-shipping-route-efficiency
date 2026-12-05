import pandas as pd, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
import plotly.express as px
import json

df=pd.read_parquet('nassau_clean.parquet')

INK='#1f2933'; MUTED='#6b7785'; GRID='#e4e7eb'
ACCENT='#0f766e'; ACCENT2='#e76f51'; BLUES=['#cfe3e0','#9fc9c4','#6faea6','#3f8f86','#0f766e']
plt.rcParams.update({
 'figure.dpi':170,'savefig.dpi':170,'font.family':'Helvetica Neue','font.size':9,
 'axes.edgecolor':GRID,'axes.linewidth':0.8,'axes.labelcolor':INK,'text.color':INK,
 'xtick.color':MUTED,'ytick.color':MUTED,'axes.titlesize':10.5,'axes.titleweight':'bold',
 'axes.grid':True,'grid.color':GRID,'grid.linewidth':0.6,'axes.axisbelow':True,
 'figure.facecolor':'white','axes.facecolor':'white','legend.frameon':False})

def clean(ax, xlab=None, ylab=None, title=None, sub=None):
    for s in ['top','right']: ax.spines[s].set_visible(False)
    if xlab: ax.set_xlabel(xlab,fontsize=8.5,color=MUTED)
    if ylab: ax.set_ylabel(ylab,fontsize=8.5,color=MUTED)
    if title: ax.set_title(title,loc='left',pad=14 if sub else 8,fontsize=10.5,fontweight='bold',color=INK)
    if sub: ax.text(0,1.02,sub,transform=ax.transAxes,fontsize=8,color=MUTED)

# 1 lead time distribution by mode
fig,ax=plt.subplots(figsize=(7.2,3.2))
modes=['Same Day','First Class','Second Class','Standard Class']
colors=['#9fc9c4','#6faea6','#3f8f86','#0f766e']
bins=np.arange(-0.5,12.5,1)
for m,c in zip(modes,colors):
    d=df[df['Ship Mode']==m]['Lead Time']
    ax.hist(d,bins=bins,alpha=0.72,label=f"{m} (μ {d.mean():.1f} d)",color=c,edgecolor='white',linewidth=0.5)
ax.set_xlim(-0.5,11.5); ax.xaxis.set_major_locator(MaxNLocator(integer=True))
ax.legend(fontsize=7.5,loc='upper right',ncol=1)
clean(ax,'Shipping lead time (days)','Shipments','Lead time is set by ship mode, not geography','Distribution of order-to-ship duration, 10,194 shipments')
fig.tight_layout(); fig.savefig('charts/01_leadtime_dist.png',bbox_inches='tight'); plt.close(fig)

# 2 mode performance
g=df.groupby('Ship Mode').agg(lt=('Lead Time','mean'),late=('LateSLA','mean'),n=('Row ID','count')).loc[modes]
fig,ax=plt.subplots(figsize=(7.2,3.0))
bars=ax.bar(range(4),g['lt'],color=colors,width=0.6)
for i,(v,n) in enumerate(zip(g['lt'],g['n'])):
    ax.text(i,v+0.12,f'{v:.2f} d',ha='center',fontsize=9,fontweight='bold',color=INK)
ax.set_xticks(range(4)); ax.set_xticklabels([f'{m}\n{n/len(df)*100:.0f}% of orders' for m,n in zip(modes,g['n'])],fontsize=8.5)
sla=[1,2,4,7]
for i,s in enumerate(sla):
    ax.hlines(s,i-0.3,i+0.3,colors=ACCENT2,linestyles=(0,(2,2)),linewidth=1.2)
ax.set_ylim(0,6.6); ax.set_xlim(-0.6,3.6)
clean(ax,None,'Average lead time (days)','Expedited modes hit their promise; Standard Class defines the baseline','Average lead time by ship mode with contracted service level')
fig.tight_layout(); fig.savefig('charts/02_ship_mode.png',bbox_inches='tight'); plt.close(fig)

# 3 region raw vs standard-only
reg_order=df.groupby('Region')['Lead Time'].mean().sort_values().index.tolist()
raw=df.groupby('Region')['Lead Time'].mean().reindex(reg_order)
std=df[df['Ship Mode']=='Standard Class'].groupby('Region')['Lead Time'].mean().reindex(reg_order)
x=np.arange(len(reg_order)); w=0.36
fig,ax=plt.subplots(figsize=(7.2,3.1))
b1=ax.bar(x-w/2,raw,w,label='All shipments',color='#9fc9c4')
b2=ax.bar(x+w/2,std,w,label='Standard Class only',color=ACCENT)
for r in (b1,b2):
    ax.bar_label(r,fmt='%.2f',fontsize=7.5,color=INK,padding=1.5)
ax.set_xticks(x); ax.set_xticklabels(reg_order)
ax.set_ylim(4.0,5.8); ax.legend(fontsize=7.5,loc='upper left',ncol=2)
clean(ax,None,'Average lead time (days)','Regional differences vanish once ship-mode mix is held constant','Lead time by customer region, raw and Standard-Class-normalised')
fig.tight_layout(); fig.savefig('charts/03_region.png',bbox_inches='tight'); plt.close(fig)

# 4 top/bottom routes
r=df.groupby('Route').agg(n=('Row ID','count'),lt=('Lead Time','mean'),late=('LateSLA','mean')).reset_index()
r=r[r.n>=25].sort_values('lt')
sel=pd.concat([r.head(10),r.tail(10)])
fig,ax=plt.subplots(figsize=(7.2,4.6))
y=np.arange(len(sel))
cols=[ACCENT if v<=r['lt'].median() else ACCENT2 for v in sel['lt']]
ax.barh(y,sel['lt'],color=cols,height=0.68)
ax.set_yticks(y); ax.set_yticklabels(sel['Route'].str.replace(" -> ","  to  ",regex=False),fontsize=7.5)
for i,(v,n) in enumerate(zip(sel['lt'],sel['n'])):
    ax.text(v+0.06,i,f'{v:.2f} d  ·  n={n}',va='center',fontsize=7,color=MUTED)
ax.axvline(r['lt'].median(),color=MUTED,linestyle=(0,(2,2)),linewidth=1)
ax.set_xlim(3.0,5.5)
clean(ax,'Average lead time (days)',None,'Ten fastest and ten slowest high-volume routes','Routes with at least 25 shipments; teal below median, clay above')
ax.grid(axis='y',visible=False)
fig.tight_layout(); fig.savefig('charts/04_routes.png',bbox_inches='tight'); plt.close(fig)

# 5 factory x region heatmap
pv=df.pivot_table(index='Factory',columns='Region',values='Lead Time',aggfunc='mean')
pv=pv.loc[pv.mean(axis=1).sort_values().index]
fig,ax=plt.subplots(figsize=(6.6,3.1))
im=ax.imshow(pv.values,cmap='YlOrBr',aspect='auto',vmin=pv.values.min()-0.05,vmax=pv.values.max()+0.05)
ax.set_xticks(range(pv.shape[1])); ax.set_xticklabels(pv.columns,fontsize=8)
ax.set_yticks(range(pv.shape[0])); ax.set_yticklabels(pv.index,fontsize=8)
for i in range(pv.shape[0]):
    for j in range(pv.shape[1]):
        ax.text(j,i,f'{pv.values[i,j]:.2f}',ha='center',va='center',fontsize=8,
                color='white' if pv.values[i,j]>pv.values.mean() else INK)
ax.grid(False)
clean(ax,None,None,'Factory-to-region lane averages','Mean lead time (days); darker is slower')
fig.tight_layout(); fig.savefig('charts/05_factory_region.png',bbox_inches='tight'); plt.close(fig)

# 6 state volume vs lead time bubble
st=df[df['Country/Region']=='United States'].groupby('State/Province').agg(n=('Row ID','count'),lt=('Lead Time','mean'),late=('LateSLA','mean')).reset_index()
st=st.sort_values('n',ascending=False).head(18)
fig,ax=plt.subplots(figsize=(7.2,3.6))
sc=ax.scatter(st['n'],st['lt'],s=st['n']/8+20,c=st['late']*100,cmap='OrRd',edgecolor='white',linewidth=1.2,vmin=5,vmax=25)
ax.axhline(df['Lead Time'].mean(),color=MUTED,linestyle=(0,(2,2)),linewidth=1)
for _,row in st.iterrows():
    if row['n']>350 or row['lt']>4.7:
        ax.annotate(row['State/Province'],(row['n'],row['lt']),fontsize=7,color=INK,xytext=(0,7),textcoords='offset points',ha='center')
ax.set_xlabel('Shipments'); ax.set_ylabel('Average lead time (days)')
sm=plt.cm.ScalarMappable(cmap='OrRd',norm=plt.Normalize(5,25)); sm.set_array([])
cb=fig.colorbar(sm,ax=ax,pad=0.01); cb.set_label('SLA misses (%)',fontsize=7.5); cb.ax.tick_params(labelsize=7)
clean(ax,'Shipments per state','Average lead time (days)','Volume does not predict slowness','Top 18 US states; bubble colour is the share of shipments late against their mode SLA')
fig.tight_layout(); fig.savefig('charts/06_states.png',bbox_inches='tight'); plt.close(fig)

# 7 route quadrant bottleneck
rr=df.groupby('Route').agg(n=('Row ID','count'),lt=('Lead Time','mean'),late=('LateSLA','mean')).reset_index()
rr=rr[rr.n>=20]
fig,ax=plt.subplots(figsize=(7.2,3.7))
ax.scatter(rr['n'],rr['lt'],s=28,c=np.where(rr['late']>rr['late'].median(),ACCENT2,ACCENT),alpha=0.7,edgecolor='white',linewidth=0.6)
mv=rr['n'].median(); ml=rr['lt'].median()
ax.axvline(mv,color=GRID,linewidth=1); ax.axhline(ml,color=GRID,linewidth=1)
ax.text(mv*1.05,rr['lt'].max()-0.05,'High volume · slow  (priority)',fontsize=7.5,color=ACCENT2,va='top')
ax.set_xscale('log')
clean(ax,'Shipments on route (log scale)','Average lead time (days)','Bottleneck quadrant: high volume, high lead time','Each dot is one route with at least 20 shipments; clay marks above-median SLA misses')
fig.tight_layout(); fig.savefig('charts/07_quadrant.png',bbox_inches='tight'); plt.close(fig)

# 8 quarterly trend two panels
q=df.set_index('Order Date').resample('QE').agg(n=('Row ID','count'),lt=('Lead Time','mean'),late=('LateSLA','mean'))
q.index=q.index.to_period('Q').astype(str)
fig,axes=plt.subplots(1,2,figsize=(7.2,2.7))
axes[0].bar(range(len(q)),q['n'],color='#9fc9c4',width=0.7)
axes[0].set_xticks(range(len(q))); axes[0].set_xticklabels(q.index,rotation=45,ha='right',fontsize=7)
clean(axes[0],None,'Shipments','Order volume is rising','')
axes[1].plot(range(len(q)),q['lt'],color=ACCENT,marker='o',markersize=3.5,linewidth=1.6)
axes[1].fill_between(range(len(q)),q['lt'],color=ACCENT,alpha=0.12)
axes[1].set_xticks(range(len(q))); axes[1].set_xticklabels(q.index,rotation=45,ha='right',fontsize=7)
clean(axes[1],None,'Mean lead time (days)','Lead time is creeping up','')
fig.tight_layout(); fig.savefig('charts/08_trend.png',bbox_inches='tight'); plt.close(fig)

# 9 choropleth map (plotly)
abbr={'Alabama':'AL','Arizona':'AZ','Arkansas':'AR','California':'CA','Colorado':'CO','Connecticut':'CT','Delaware':'DE','District of Columbia':'DC','Florida':'FL','Georgia':'GA','Idaho':'ID','Illinois':'IL','Indiana':'IN','Iowa':'IA','Kansas':'KS','Kentucky':'KY','Louisiana':'LA','Maine':'ME','Maryland':'MD','Massachusetts':'MA','Michigan':'MI','Minnesota':'MN','Mississippi':'MS','Missouri':'MO','Montana':'MT','Nebraska':'NE','Nevada':'NV','New Hampshire':'NH','New Jersey':'NJ','New Mexico':'NM','New York':'NY','North Carolina':'NC','North Dakota':'ND','Ohio':'OH','Oklahoma':'OK','Oregon':'OR','Pennsylvania':'PA','Rhode Island':'RI','South Carolina':'SC','South Dakota':'SD','Tennessee':'TN','Texas':'TX','Utah':'UT','Vermont':'VT','Virginia':'VA','Washington':'WA','West Virginia':'WV','Wisconsin':'WI','Wyoming':'WY'}
us=df[(df['Country/Region']=='United States')].copy()
us['code']=us['State/Province'].map(abbr)
us=us.dropna(subset=['code'])
sm2=us.groupby('code').agg(lt=('Lead Time','mean'),n=('Row ID','count')).reset_index()
fig=px.choropleth(sm2,locations='code',locationmode='USA-states',color='lt',
    color_continuous_scale=['#e8f3f1','#9fc9c4','#3f8f86','#0f766e'],scope='usa',
    labels={'lt':'Avg lead time (d)'},hover_data={'n':True})
fig.update_layout(margin=dict(l=0,r=0,t=0,b=0),height=380,coloraxis_colorbar=dict(title='Days',thickness=12,len=0.7))
fig.update_geos(lakecolor='white')
fig.write_image('charts/09_map.png',scale=2)

print('charts done')
