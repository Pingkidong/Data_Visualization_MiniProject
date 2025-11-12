import pandas as pd
import matplotlib.pyplot as plt
from datetime import date

df = pd.read_csv("global_air_quality_4000rows.csv")
df['timestamp'] = pd.to_datetime(df['timestamp'])
df = df.set_index('timestamp')
print(df.index)

# [1] Membuat pivot table yang menunjukkan waktu di baris nya dan masing-masing value dari pollutant nya dalam kolom
df_viz = df[['pollutant', 'value']].reset_index().set_index(['timestamp','pollutant'])
df_viz = df_viz.pivot_table(index='timestamp', columns ='pollutant', aggfunc='mean').fillna(0)
df_viz.columns = df_viz.columns.droplevel(0)
print('Data (5 teratas):\n', df_viz.head())

# [2] Membuat fungsi yang memberikan default value 0 ketika value nya di bawah 0 dan apply ke setiap elemen dari dat
def default_val(val):
    if val < 0:
        return 0
    else:
        return val

#resampling monthly, apply fungsi default_val untuk mendapatkan nilai %
line1 = df_viz.resample('M').mean().ffill().applymap(lambda x : default_val(x)).apply(lambda x: x/x.max())

line1.plot(title = 'Average value of each pollutant over month', figsize=(10,10), ylim=(0,1.25),subplots=True)

plt.ylabel('Average pollutant (%)')
plt.xlabel('Month')
plt.show()