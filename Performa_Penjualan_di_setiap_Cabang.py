import pandas as pd
import matplotlib.pyplot as plt

#load data
df1 = pd.read_csv('retail_data_from_1_until_3_reduce.csv')
df2 = pd.read_csv('retail_data_from_4_until_6_reduce.csv')
df3 = pd.read_csv('retail_data_from_7_until_9_reduce.csv')
df4 = pd.read_csv('retail_data_from_10_until_12_reduce.csv')

# print(df1.columns)
# print(df2.columns)
# print(df3.columns)
# print(df4.columns)

#Concat dfs
df = pd.concat([df1,df2,df3,df4])
# print(df.info())

#Memastikan data yang memiliki item_price < 0 atau total_price < 0
cek = df.loc[(df['item_price'] < 0) | (df['total_price'] < 0)]
#print(cek)

if cek.shape[0] != 0:
    df = df.loc[(df['item_price'] > 0) & (df['total_price'] > 0)]

#Cek apakah masih ada order_id yang bernilai undefined dan delete row tersebut
cek1 = df.loc[df['order_id'] == 'undefined']
#print(cek1)

if cek1.shape[0] != 'undefined':
    df = df.loc[df['order_id'] != 'undefined']

#Transform tipe data
df['order_id'] = df['order_id'].astype('int64')
df['order_date'] = pd.to_datetime(df['order_date'])
# print(df.head())
# print(df.info())

#Filter province yang hanya termasuk 5 provinsi besar di Jawa (DKI Jakarta, Jawa Barat, Jawa Tengah, Jawa Timur, dan Yogyakarta)

jawa = ['DKI Jakarta', 'Jawa Barat', 'Jawa Tengah', 'Jawa Timur', 'Yogyakarta']
df = df.loc[df['province'].isin(jawa)]
#print(df['province'].unique())

#Grouping sesuai dengan order_date dan province kemudian aggregasi
df_group = df.groupby(['order_date', 'province']).agg({
    'order_id' : 'nunique',
    'customer_id': 'nunique',
    'product_id': 'nunique',
    'brand': 'nunique',
    'total_price': 'sum'
})

#Ubah nama kolomnya menjadi 'order','customer','product','brand','GMV'
df_group = df_group.rename(columns = {'order_id' : 'order', 'customer_id' : 'customer', 'product_id': 'product', 'total_price' : 'GMV'})

#print(df_group.head())

#Unstack untuk mendapatkan order_date di bagian baris dan province di bagian column
df_unstack = df_group.unstack(['province']).fillna(0)
print('\nunstack_city_province (5 data teratas):\n', df_unstack.head(10))
print(df_unstack.columns)

fig, axes = plt.subplots(5, 1, figsize=(10, 8))
#Slicing data untuk masing-masing measurement, misal: order
idx = pd.IndexSlice

for i, measurement in enumerate(df_unstack.columns.levels[0]):
    # Slicing data untuk masing-masing measurement
    by_measurement = df_unstack.loc[:, idx[measurement]]

    #resampling pada data tersebut untuk dilakukan perhitungan rata-rata bulanan 
    by_measurement_monthly_mean = by_measurement.resample('M').mean()
    print(by_measurement_monthly_mean.head())

    #visualisasi
    by_measurement_monthly_mean.plot(
        title='Average Daily ' + measurement + ' Size in Month View for all Province', ax = axes[i])
    axes[i].set_ylabel('avg ' + measurement +' size')
    axes[i].set_xlabel('month')
    axes[i].legend(title='Province', bbox_to_anchor=(1.05, 1), loc='upper left')  # legend di luar grafik

# Tambahkan jarak antar subplot dan atur margin
plt.subplots_adjust(hspace=1, right=0.8)
# Adjust the layout and show the plot
plt.tight_layout()
plt.show()
