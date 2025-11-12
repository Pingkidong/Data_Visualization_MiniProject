import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# load data
df = pd.read_csv('https://storage.googleapis.com/dqlab-dataset/datacovid19.csv', low_memory=False)

# Standardize dtypes & parsing tanggal
df['date'] = pd.to_datetime(df['date'], errors='coerce')

for k_num in ['latitude', 'longitude', 'fips']:
    if k_num in df.columns:
        df[k_num] = pd.to_numeric(df[k_num], errors='coerce').fillna(0)

for inte in ['confirmed', 'deaths', 'recovered', 'active']:
    if inte in df.columns:
        df[inte] = df[inte].fillna(0).astype('int64')

for k_str in ['province_state', 'admin2', 'country_region']:
    if k_str in df.columns:
        df[k_str] = df[k_str].fillna('unknown').astype(str)

df.dropna(axis = 1, how = 'all', inplace = True)

# Data US
covid = df.loc[df['country_region'] == 'US'].copy()

# Aggregate dasar — total per province
covid_group = covid.groupby('province_state').agg({
    'confirmed' : np.sum,
    'active' : np.sum,
    'recovered' : np.sum,
    'deaths' : np.sum
}).sort_values('confirmed', ascending = False)

# Time series prep: make DateTime index
date_prov = covid.groupby(['date', 'province_state']).agg({
    'confirmed' : np.sum,
    'active' : np.sum,
    'recovered' : np.sum,
    'deaths' : np.sum})

print(date_prov)
print(date_prov.info())

# Resample monthly
unstack_conf = date_prov['confirmed'].unstack('province_state').fillna(0)
resample_conf = unstack_conf.resample('ME').sum()

unstack_death = date_prov['deaths'].unstack('province_state').fillna(0)
resample_death = unstack_death.resample('ME').sum()

# Calculate monthly growth (%)
monthly_growth_conf = resample_conf.pct_change() * 100
monthly_growth_conf = monthly_growth_conf.round(2).fillna(0)
monthly_growth_deaths = resample_death.pct_change() * 100
monthly_growth_deaths = monthly_growth_deaths.round(2).fillna(0)
print(monthly_growth_conf)
print(monthly_growth_deaths)
print(resample_death)

# Visualisasi
# Bar chart: total kasus per province
unstack_aktif = date_prov['active'].unstack('province_state').fillna(0)
resample_aktif = unstack_aktif.resample('ME').sum()
total_kasus = resample_aktif.plot(
    kind = 'bar',
    stacked = False,
    figsize = (14,6)
)
plt.title('Total kasus aktif per province')
plt.xlabel('month')
plt.ylabel('Total kasus')
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

# Total kasus terkonfirmasi dan meninggal 
fig, axes = plt.subplots(nrows=2, ncols=1, figsize=(6,6))
total_terkonfirmasi = resample_conf.plot(kind = 'line', ax= axes[0], title='Total kasus terkonfimasi per Province', xlabel='month', ylabel = 'Total kasus')
total_meninggal = resample_death.plot(kind = 'line', ax= axes[1], title='Total kasus meninggal per Province', xlabel='month', ylabel = 'Total kasus')
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

#Geographical scatter
latest_date = covid['date'].max()
snapshot = covid[covid['date'] == latest_date]
geo = plt.scatter(snapshot['longitude'], snapshot['latitude'], c=snapshot['confirmed'])
plt.colorbar(label='Jumlah Kasus Terkonfirmasi')
plt.title('Sebaran Kasus COVID-19 US')
plt.xlabel('Longitude')
plt.ylabel('Latitude')
plt.tight_layout()
plt.show()

# cek data
# print(covid_group.info())
# print(covid_group.shape)
# print(covid_group.columns)
# print(covid_group.head())
# mv= covid_group.isna().sum()
# print(mv)