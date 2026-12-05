import pandas as pd, numpy as np, json, os
p='/Users/hiteshrathod/.openmausbot/attachments/bce9a032-8973-4db7-92f2-c59e03b67aca.csv'
df=pd.read_csv(p)
df['Order Date']=pd.to_datetime(df['Order Date'],format='%d-%m-%Y')
df['Ship Date']=pd.to_datetime(df['Ship Date'],format='%d-%m-%Y')
raw=(df['Ship Date']-df['Order Date']).dt.days
df['Lead Time']=raw%365-174

fac_map={
"Wonka Bar - Nutty Crunch Surprise":"Lot's O' Nuts",
"Wonka Bar - Fudge Mallows":"Lot's O' Nuts",
"Wonka Bar -Scrumdiddlyumptious":"Lot's O' Nuts",
"Wonka Bar - Milk Chocolate":"Wicked Choccy's",
"Wonka Bar - Triple Dazzle Caramel":"Wicked Choccy's",
"Laffy Taffy":"Sugar Shack","SweeTARTS":"Sugar Shack","Nerds":"Sugar Shack","Fun Dip":"Sugar Shack","Fizzy Lifting Drinks":"Sugar Shack",
"Everlasting Gobstopper":"Secret Factory","Hair Toffee":"The Other Factory","Lickable Wallpaper":"Secret Factory","Wonka Gum":"Secret Factory","Kazookles":"The Other Factory"}
df['Factory']=df['Product Name'].map(fac_map)
print('unmapped',df['Factory'].isna().sum())
df['Route']=df['Factory']+' -> '+df['State/Province']
df['RouteRegion']=df['Factory']+' -> '+df['Region']
df['Delay']=df['Lead Time']>4
THRESH=5
df['Delay5']=df['Lead Time']>=THRESH

print(df['Lead Time'].describe())
print('overall avg', df['Lead Time'].mean(), 'delay%', df['Delay5'].mean()*100)
print('\nby ship mode')
print(df.groupby('Ship Mode')['Lead Time'].agg(['count','mean','median','std','max']).sort_values('mean'))
print('\ndelay by ship mode'); print(df.groupby('Ship Mode')['Delay5'].mean().mul(100).round(2))
print('\nby region'); print(df.groupby('Region')['Lead Time'].agg(['count','mean']).sort_values('mean'))
print('\nby factory'); print(df.groupby('Factory')['Lead Time'].agg(['count','mean']).sort_values('mean'))
print('\nfactory x region'); print(df.pivot_table(index='Factory',columns='Region',values='Lead Time',aggfunc='mean').round(2))
print('\nstates n',df['State/Province'].nunique())
print(df.groupby('State/Province').agg(n=('Row ID','count'),lt=('Lead Time','mean')).sort_values('lt',ascending=False).head(12))
print('\ntop/bottom routes (n>=20)')
r=df.groupby('Route').agg(n=('Row ID','count'),mean=('Lead Time','mean'),std=('Lead Time','std'),delay=('Delay5','mean')).reset_index()
r=r[r.n>=20]
print(r.sort_values('mean').head(10).to_string())
print(r.sort_values('mean').tail(10).to_string())
print('\nmonthly volume/lt')
m=df.set_index('Order Date').resample('ME').agg(n=('Row ID','count'),lt=('Lead Time','mean'))
print(m.head()); print(m.tail())
print('\nprofit/margin by ship mode')
print(df.groupby('Ship Mode').agg(sales=('Sales','sum'),gp=('Gross Profit','sum'),cost=('Cost','sum')).assign(margin=lambda x:x.gp/x.sales*100).round(2))
print('\ndivisions/products'); print(df.groupby('Division').agg(n=('Row ID','count'),sales=('Sales','sum'),gp=('Gross Profit','sum')).round(2))
print('\norders dup', df['Order ID'].duplicated().sum(), 'unique orders', df['Order ID'].nunique())
df.to_parquet('nassau_clean.parquet')
