# DOR Analysis — Monthly
**Distribution of Returns (Distribución de Retornos)**

Two core analyses:
1. **Close-to-Close (C2C):** cambio mensual en returns del cierre al cierre siguiente
2. **Low-to-High (L2H):** rango mensual en returns (high - low)

---


```python
# ============================================================
# CONFIGURACIÓN — Modificar solo esta celda para otro activo
# ============================================================
ASSET_NAME   = 'EUR/USD'                            # Nombre para títulos y gráficos
PAIR         = 'EUR-USD'                            # Par para Dukascopy API
SIDE         = 'BID'                                # BID o ASK
DAILY_CSV    = '../../data/NASDAQ100/NASDAQ100Daily.csv'     # Ruta al CSV daily (fuente)
CSV_PATH     = '../../data/NASDAQ100/NASDAQ100Monthly.csv'   # Ruta al CSV monthly (destino)
RESAMPLE_TF  = 'ME'                                 # Timeframe de resample
BIN_SIZE     = 1.0                                  # Tamaño de bin para intervalos (% returns)
HIST_BINS    = 60                                   # Cantidad de bins para histogramas
ROLLING_FAST   = 3
ROLLING_MED    = 6
ROLLING_SLOW   = 12
TIMEFRAME_LABEL = 'Monthly'
```


```python
import sys, os
sys.path.insert(0, os.path.abspath('..'))

import pandas as pd
import numpy as np
from scipy import stats
import matplotlib.pyplot as plt
import warnings
warnings.filterwarnings('ignore')

from dukascopy_download import DukascopyDownloader

plt.rcParams.update({
    'figure.figsize': (14, 5),
    'axes.grid': True,
    'grid.alpha': 0.3,
    'font.size': 11,
})
```

## 1. Descarga de datos actualizados y preparación


```python
# --- Update daily CSV first ---
df_daily = pd.read_csv(DAILY_CSV, parse_dates=['date'])
df_daily.sort_values('date', inplace=True)
last_date = df_daily['date'].max()
last_year = last_date.year
current_year = pd.Timestamp.now().year

dl = DukascopyDownloader()
df_new = dl.get_candles(PAIR, last_year, current_year, side=SIDE)
df_new = df_new[df_new['date'] > last_date]

if len(df_new) > 0:
    df_daily = pd.concat([df_daily, df_new], ignore_index=True)
    df_daily.sort_values('date', inplace=True)
    df_daily.drop_duplicates(subset='date', keep='last', inplace=True)
    df_daily.reset_index(drop=True, inplace=True)
    dl.to_csv(df_daily, DAILY_CSV)
    print(f'Daily CSV actualizado: +{len(df_new)} registros nuevos.')
else:
    print('Daily CSV ya está al día.')

# --- Resample daily → target timeframe ---
df_daily['date'] = pd.to_datetime(df_daily['date'])
df_resampled = dl.resample(df_daily, RESAMPLE_TF)
dl.to_csv(df_resampled, CSV_PATH)
print(f'{TIMEFRAME_LABEL} CSV actualizado: {len(df_resampled):,} registros')

# --- Prepare analysis columns ---
df = df_resampled.copy()
df['c2c_returns'] = 100*(df['close'] - df['close'].shift(-1)) / df['close'].shift(-1)
df['l2h_returns'] = 100*(df['high'] - df['low']) / df['low']
df.dropna(subset=['c2c_returns'], inplace=True)

print(f"\nPeríodo: {df['date'].min().date()} → {df['date'].max().date()}")
print(f"Registros: {len(df):,}")
df[['date','open','high','low','close','c2c_returns','l2h_returns']].head(10)
```

    https://jetta.dukascopy.com/v1/candles/day/EUR-USD/BID
    Daily CSV ya está al día.
    Monthly CSV actualizado: 424 registros
    
    Período: 1990-11-30 → 2026-01-31
    Registros: 423
    




<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>date</th>
      <th>open</th>
      <th>high</th>
      <th>low</th>
      <th>close</th>
      <th>c2c_returns</th>
      <th>l2h_returns</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>0</th>
      <td>1990-11-30</td>
      <td>180.26</td>
      <td>193.05</td>
      <td>176.19</td>
      <td>192.65</td>
      <td>-3.929587</td>
      <td>9.569215</td>
    </tr>
    <tr>
      <th>1</th>
      <td>1990-12-31</td>
      <td>192.65</td>
      <td>203.48</td>
      <td>192.65</td>
      <td>200.53</td>
      <td>-13.720850</td>
      <td>5.621594</td>
    </tr>
    <tr>
      <th>2</th>
      <td>1991-01-31</td>
      <td>200.53</td>
      <td>232.67</td>
      <td>190.89</td>
      <td>232.42</td>
      <td>-7.035719</td>
      <td>21.886951</td>
    </tr>
    <tr>
      <th>3</th>
      <td>1991-02-28</td>
      <td>232.42</td>
      <td>252.85</td>
      <td>231.27</td>
      <td>250.01</td>
      <td>-5.620989</td>
      <td>9.331085</td>
    </tr>
    <tr>
      <th>4</th>
      <td>1991-03-31</td>
      <td>250.11</td>
      <td>267.93</td>
      <td>247.79</td>
      <td>264.90</td>
      <td>0.474113</td>
      <td>8.127850</td>
    </tr>
    <tr>
      <th>5</th>
      <td>1991-04-30</td>
      <td>264.90</td>
      <td>286.05</td>
      <td>259.35</td>
      <td>263.65</td>
      <td>-5.501792</td>
      <td>10.294968</td>
    </tr>
    <tr>
      <th>6</th>
      <td>1991-05-31</td>
      <td>263.65</td>
      <td>279.00</td>
      <td>256.54</td>
      <td>279.00</td>
      <td>9.704310</td>
      <td>8.754970</td>
    </tr>
    <tr>
      <th>7</th>
      <td>1991-06-30</td>
      <td>279.00</td>
      <td>281.42</td>
      <td>249.78</td>
      <td>254.32</td>
      <td>-6.551534</td>
      <td>12.667147</td>
    </tr>
    <tr>
      <th>8</th>
      <td>1991-07-31</td>
      <td>254.19</td>
      <td>272.34</td>
      <td>249.99</td>
      <td>272.15</td>
      <td>-5.306193</td>
      <td>8.940358</td>
    </tr>
    <tr>
      <th>9</th>
      <td>1991-08-31</td>
      <td>272.15</td>
      <td>290.91</td>
      <td>263.55</td>
      <td>287.40</td>
      <td>-0.045213</td>
      <td>10.381332</td>
    </tr>
  </tbody>
</table>
</div>



## 2. Estadísticas descriptivas


```python
def descriptive_stats(series, name):
    mode_val = series.round(1).mode()
    return pd.DataFrame({
        name: {
            'Mean': series.mean(),
            'Standard Error': series.sem(),
            'Median': series.median(),
            'Mode': mode_val.iloc[0] if len(mode_val) > 0 else np.nan,
            'Standard Deviation': series.std(),
            'Sample Variance': series.var(),
            'Kurtosis': series.kurtosis(),
            'Skew': series.skew(),
            'Range': series.max() - series.min(),
            'Min': series.min(),
            'Max': series.max(),
            'Sum': series.sum(),
            'Count': series.count(),
        }
    })

stats_c2c = descriptive_stats(df['c2c_returns'], 'Close-to-Close (returns)')
stats_l2h = descriptive_stats(df['l2h_returns'], 'Low-to-High (returns)')

print(f'=== {ASSET_NAME} {TIMEFRAME_LABEL} ===')
stats_all = pd.concat([stats_c2c, stats_l2h], axis=1)
stats_all.style.format('{:,.4f}')
```

    === EUR/USD Monthly ===
    




<style type="text/css">
</style>
<table id="T_f2d0c">
  <thead>
    <tr>
      <th class="blank level0" >&nbsp;</th>
      <th id="T_f2d0c_level0_col0" class="col_heading level0 col0" >Close-to-Close (returns)</th>
      <th id="T_f2d0c_level0_col1" class="col_heading level0 col1" >Low-to-High (returns)</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th id="T_f2d0c_level0_row0" class="row_heading level0 row0" >Mean</th>
      <td id="T_f2d0c_row0_col0" class="data row0 col0" >-0.9198</td>
      <td id="T_f2d0c_row0_col1" class="data row0 col1" >11.0155</td>
    </tr>
    <tr>
      <th id="T_f2d0c_level0_row1" class="row_heading level0 row1" >Standard Error</th>
      <td id="T_f2d0c_row1_col0" class="data row1 col0" >0.3321</td>
      <td id="T_f2d0c_row1_col1" class="data row1 col1" >0.3383</td>
    </tr>
    <tr>
      <th id="T_f2d0c_level0_row2" class="row_heading level0 row2" >Median</th>
      <td id="T_f2d0c_row2_col0" class="data row2 col0" >-1.9246</td>
      <td id="T_f2d0c_row2_col1" class="data row2 col1" >8.8747</td>
    </tr>
    <tr>
      <th id="T_f2d0c_level0_row3" class="row_heading level0 row3" >Mode</th>
      <td id="T_f2d0c_row3_col0" class="data row3 col0" >-2.1000</td>
      <td id="T_f2d0c_row3_col1" class="data row3 col1" >8.5000</td>
    </tr>
    <tr>
      <th id="T_f2d0c_level0_row4" class="row_heading level0 row4" >Standard Deviation</th>
      <td id="T_f2d0c_row4_col0" class="data row4 col0" >6.8303</td>
      <td id="T_f2d0c_row4_col1" class="data row4 col1" >6.9583</td>
    </tr>
    <tr>
      <th id="T_f2d0c_level0_row5" class="row_heading level0 row5" >Sample Variance</th>
      <td id="T_f2d0c_row5_col0" class="data row5 col0" >46.6534</td>
      <td id="T_f2d0c_row5_col1" class="data row5 col1" >48.4178</td>
    </tr>
    <tr>
      <th id="T_f2d0c_level0_row6" class="row_heading level0 row6" >Kurtosis</th>
      <td id="T_f2d0c_row6_col0" class="data row6 col0" >3.5176</td>
      <td id="T_f2d0c_row6_col1" class="data row6 col1" >5.1310</td>
    </tr>
    <tr>
      <th id="T_f2d0c_level0_row7" class="row_heading level0 row7" >Skew</th>
      <td id="T_f2d0c_row7_col0" class="data row7 col0" >1.0625</td>
      <td id="T_f2d0c_row7_col1" class="data row7 col1" >2.0342</td>
    </tr>
    <tr>
      <th id="T_f2d0c_level0_row8" class="row_heading level0 row8" >Range</th>
      <td id="T_f2d0c_row8_col0" class="data row8 col0" >55.8667</td>
      <td id="T_f2d0c_row8_col1" class="data row8 col1" >44.4022</td>
    </tr>
    <tr>
      <th id="T_f2d0c_level0_row9" class="row_heading level0 row9" >Min</th>
      <td id="T_f2d0c_row9_col0" class="data row9 col0" >-19.9880</td>
      <td id="T_f2d0c_row9_col1" class="data row9 col1" >2.5663</td>
    </tr>
    <tr>
      <th id="T_f2d0c_level0_row10" class="row_heading level0 row10" >Max</th>
      <td id="T_f2d0c_row10_col0" class="data row10 col0" >35.8787</td>
      <td id="T_f2d0c_row10_col1" class="data row10 col1" >46.9685</td>
    </tr>
    <tr>
      <th id="T_f2d0c_level0_row11" class="row_heading level0 row11" >Sum</th>
      <td id="T_f2d0c_row11_col0" class="data row11 col0" >-389.0816</td>
      <td id="T_f2d0c_row11_col1" class="data row11 col1" >4,659.5495</td>
    </tr>
    <tr>
      <th id="T_f2d0c_level0_row12" class="row_heading level0 row12" >Count</th>
      <td id="T_f2d0c_row12_col0" class="data row12 col0" >423.0000</td>
      <td id="T_f2d0c_row12_col1" class="data row12 col1" >423.0000</td>
    </tr>
  </tbody>
</table>




## 3. Histogramas de distribución


```python
fig, axes = plt.subplots(1, 2, figsize=(16, 6))

c2c = df['c2c_returns']
mu_c, sigma_c = c2c.mean(), c2c.std()
axes[0].hist(c2c, bins=HIST_BINS, density=True, alpha=0.65, color='steelblue', edgecolor='white', linewidth=0.3)
x = np.linspace(c2c.min(), c2c.max(), 500)
axes[0].plot(x, stats.norm.pdf(x, mu_c, sigma_c), 'r-', lw=2, label=f'Normal μ={mu_c:.4f}, σ={sigma_c:.4f}')
axes[0].axvline(mu_c, color='black', ls='--', lw=1, label='Mean')
axes[0].set_title(f'{ASSET_NAME} {TIMEFRAME_LABEL} — Close-to-Close (returns)')
axes[0].set_xlabel('% Returns')
axes[0].legend()

l2h = df['l2h_returns']
mu_l, sigma_l = l2h.mean(), l2h.std()
axes[1].hist(l2h, bins=HIST_BINS, density=True, alpha=0.65, color='darkorange', edgecolor='white', linewidth=0.3)
axes[1].axvline(mu_l, color='black', ls='--', lw=1, label=f'Mean = {mu_l:.4f}')
axes[1].axvline(l2h.median(), color='green', ls='--', lw=1, label=f'Median = {l2h.median():.4f}')
axes[1].set_title(f'{ASSET_NAME} {TIMEFRAME_LABEL} — Low-to-High (returns)')
axes[1].set_xlabel('% Returns')
axes[1].legend()

plt.tight_layout()
plt.show()
```


    
![png](DOR_NASDAQ100_Monthly_files/DOR_NASDAQ100_Monthly_8_0.png)
    


## 4. Conteo por intervalos (bins)


```python
def interval_table(series, bin_size):
    lo = (series.min() // bin_size) * bin_size
    hi = ((series.max() // bin_size) + 1) * bin_size
    bins = np.arange(lo, hi + bin_size, bin_size)
    cuts = pd.cut(series, bins=bins, right=False)
    freq = cuts.value_counts().sort_index()
    return pd.DataFrame({
        'Interval': freq.index.astype(str),
        'Count': freq.values,
        'Frequency %': (freq.values / freq.values.sum() * 100),
        'Cumulative %': (freq.values / freq.values.sum() * 100).cumsum(),
    })

print(f'=== Close-to-Close — Intervalos de {BIN_SIZE}% returns ===')
display(interval_table(df['c2c_returns'], BIN_SIZE))

print(f'\n=== Low-to-High — Intervalos de {BIN_SIZE}% returns ===')
display(interval_table(df['l2h_returns'], BIN_SIZE))
```

    === Close-to-Close — Intervalos de 1.0% returns ===
    


<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>Interval</th>
      <th>Count</th>
      <th>Frequency %</th>
      <th>Cumulative %</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>0</th>
      <td>[-20.0, -19.0)</td>
      <td>1</td>
      <td>0.236407</td>
      <td>0.236407</td>
    </tr>
    <tr>
      <th>1</th>
      <td>[-19.0, -18.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>0.236407</td>
    </tr>
    <tr>
      <th>2</th>
      <td>[-18.0, -17.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>0.236407</td>
    </tr>
    <tr>
      <th>3</th>
      <td>[-17.0, -16.0)</td>
      <td>1</td>
      <td>0.236407</td>
      <td>0.472813</td>
    </tr>
    <tr>
      <th>4</th>
      <td>[-16.0, -15.0)</td>
      <td>4</td>
      <td>0.945626</td>
      <td>1.418440</td>
    </tr>
    <tr>
      <th>5</th>
      <td>[-15.0, -14.0)</td>
      <td>2</td>
      <td>0.472813</td>
      <td>1.891253</td>
    </tr>
    <tr>
      <th>6</th>
      <td>[-14.0, -13.0)</td>
      <td>4</td>
      <td>0.945626</td>
      <td>2.836879</td>
    </tr>
    <tr>
      <th>7</th>
      <td>[-13.0, -12.0)</td>
      <td>1</td>
      <td>0.236407</td>
      <td>3.073286</td>
    </tr>
    <tr>
      <th>8</th>
      <td>[-12.0, -11.0)</td>
      <td>6</td>
      <td>1.418440</td>
      <td>4.491726</td>
    </tr>
    <tr>
      <th>9</th>
      <td>[-11.0, -10.0)</td>
      <td>8</td>
      <td>1.891253</td>
      <td>6.382979</td>
    </tr>
    <tr>
      <th>10</th>
      <td>[-10.0, -9.0)</td>
      <td>10</td>
      <td>2.364066</td>
      <td>8.747045</td>
    </tr>
    <tr>
      <th>11</th>
      <td>[-9.0, -8.0)</td>
      <td>6</td>
      <td>1.418440</td>
      <td>10.165485</td>
    </tr>
    <tr>
      <th>12</th>
      <td>[-8.0, -7.0)</td>
      <td>17</td>
      <td>4.018913</td>
      <td>14.184397</td>
    </tr>
    <tr>
      <th>13</th>
      <td>[-7.0, -6.0)</td>
      <td>16</td>
      <td>3.782506</td>
      <td>17.966903</td>
    </tr>
    <tr>
      <th>14</th>
      <td>[-6.0, -5.0)</td>
      <td>24</td>
      <td>5.673759</td>
      <td>23.640662</td>
    </tr>
    <tr>
      <th>15</th>
      <td>[-5.0, -4.0)</td>
      <td>34</td>
      <td>8.037825</td>
      <td>31.678487</td>
    </tr>
    <tr>
      <th>16</th>
      <td>[-4.0, -3.0)</td>
      <td>29</td>
      <td>6.855792</td>
      <td>38.534279</td>
    </tr>
    <tr>
      <th>17</th>
      <td>[-3.0, -2.0)</td>
      <td>45</td>
      <td>10.638298</td>
      <td>49.172577</td>
    </tr>
    <tr>
      <th>18</th>
      <td>[-2.0, -1.0)</td>
      <td>27</td>
      <td>6.382979</td>
      <td>55.555556</td>
    </tr>
    <tr>
      <th>19</th>
      <td>[-1.0, 0.0)</td>
      <td>23</td>
      <td>5.437352</td>
      <td>60.992908</td>
    </tr>
    <tr>
      <th>20</th>
      <td>[0.0, 1.0)</td>
      <td>28</td>
      <td>6.619385</td>
      <td>67.612293</td>
    </tr>
    <tr>
      <th>21</th>
      <td>[1.0, 2.0)</td>
      <td>25</td>
      <td>5.910165</td>
      <td>73.522459</td>
    </tr>
    <tr>
      <th>22</th>
      <td>[2.0, 3.0)</td>
      <td>24</td>
      <td>5.673759</td>
      <td>79.196217</td>
    </tr>
    <tr>
      <th>23</th>
      <td>[3.0, 4.0)</td>
      <td>12</td>
      <td>2.836879</td>
      <td>82.033097</td>
    </tr>
    <tr>
      <th>24</th>
      <td>[4.0, 5.0)</td>
      <td>9</td>
      <td>2.127660</td>
      <td>84.160757</td>
    </tr>
    <tr>
      <th>25</th>
      <td>[5.0, 6.0)</td>
      <td>13</td>
      <td>3.073286</td>
      <td>87.234043</td>
    </tr>
    <tr>
      <th>26</th>
      <td>[6.0, 7.0)</td>
      <td>8</td>
      <td>1.891253</td>
      <td>89.125296</td>
    </tr>
    <tr>
      <th>27</th>
      <td>[7.0, 8.0)</td>
      <td>8</td>
      <td>1.891253</td>
      <td>91.016548</td>
    </tr>
    <tr>
      <th>28</th>
      <td>[8.0, 9.0)</td>
      <td>7</td>
      <td>1.654846</td>
      <td>92.671395</td>
    </tr>
    <tr>
      <th>29</th>
      <td>[9.0, 10.0)</td>
      <td>8</td>
      <td>1.891253</td>
      <td>94.562648</td>
    </tr>
    <tr>
      <th>30</th>
      <td>[10.0, 11.0)</td>
      <td>4</td>
      <td>0.945626</td>
      <td>95.508274</td>
    </tr>
    <tr>
      <th>31</th>
      <td>[11.0, 12.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>95.508274</td>
    </tr>
    <tr>
      <th>32</th>
      <td>[12.0, 13.0)</td>
      <td>1</td>
      <td>0.236407</td>
      <td>95.744681</td>
    </tr>
    <tr>
      <th>33</th>
      <td>[13.0, 14.0)</td>
      <td>5</td>
      <td>1.182033</td>
      <td>96.926714</td>
    </tr>
    <tr>
      <th>34</th>
      <td>[14.0, 15.0)</td>
      <td>4</td>
      <td>0.945626</td>
      <td>97.872340</td>
    </tr>
    <tr>
      <th>35</th>
      <td>[15.0, 16.0)</td>
      <td>1</td>
      <td>0.236407</td>
      <td>98.108747</td>
    </tr>
    <tr>
      <th>36</th>
      <td>[16.0, 17.0)</td>
      <td>1</td>
      <td>0.236407</td>
      <td>98.345154</td>
    </tr>
    <tr>
      <th>37</th>
      <td>[17.0, 18.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>98.345154</td>
    </tr>
    <tr>
      <th>38</th>
      <td>[18.0, 19.0)</td>
      <td>2</td>
      <td>0.472813</td>
      <td>98.817967</td>
    </tr>
    <tr>
      <th>39</th>
      <td>[19.0, 20.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>98.817967</td>
    </tr>
    <tr>
      <th>40</th>
      <td>[20.0, 21.0)</td>
      <td>1</td>
      <td>0.236407</td>
      <td>99.054374</td>
    </tr>
    <tr>
      <th>41</th>
      <td>[21.0, 22.0)</td>
      <td>1</td>
      <td>0.236407</td>
      <td>99.290780</td>
    </tr>
    <tr>
      <th>42</th>
      <td>[22.0, 23.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.290780</td>
    </tr>
    <tr>
      <th>43</th>
      <td>[23.0, 24.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.290780</td>
    </tr>
    <tr>
      <th>44</th>
      <td>[24.0, 25.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.290780</td>
    </tr>
    <tr>
      <th>45</th>
      <td>[25.0, 26.0)</td>
      <td>1</td>
      <td>0.236407</td>
      <td>99.527187</td>
    </tr>
    <tr>
      <th>46</th>
      <td>[26.0, 27.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.527187</td>
    </tr>
    <tr>
      <th>47</th>
      <td>[27.0, 28.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.527187</td>
    </tr>
    <tr>
      <th>48</th>
      <td>[28.0, 29.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.527187</td>
    </tr>
    <tr>
      <th>49</th>
      <td>[29.0, 30.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.527187</td>
    </tr>
    <tr>
      <th>50</th>
      <td>[30.0, 31.0)</td>
      <td>1</td>
      <td>0.236407</td>
      <td>99.763593</td>
    </tr>
    <tr>
      <th>51</th>
      <td>[31.0, 32.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.763593</td>
    </tr>
    <tr>
      <th>52</th>
      <td>[32.0, 33.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.763593</td>
    </tr>
    <tr>
      <th>53</th>
      <td>[33.0, 34.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.763593</td>
    </tr>
    <tr>
      <th>54</th>
      <td>[34.0, 35.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.763593</td>
    </tr>
    <tr>
      <th>55</th>
      <td>[35.0, 36.0)</td>
      <td>1</td>
      <td>0.236407</td>
      <td>100.000000</td>
    </tr>
  </tbody>
</table>
</div>


    
    === Low-to-High — Intervalos de 1.0% returns ===
    


<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>Interval</th>
      <th>Count</th>
      <th>Frequency %</th>
      <th>Cumulative %</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>0</th>
      <td>[2.0, 3.0)</td>
      <td>2</td>
      <td>0.472813</td>
      <td>0.472813</td>
    </tr>
    <tr>
      <th>1</th>
      <td>[3.0, 4.0)</td>
      <td>12</td>
      <td>2.836879</td>
      <td>3.309693</td>
    </tr>
    <tr>
      <th>2</th>
      <td>[4.0, 5.0)</td>
      <td>30</td>
      <td>7.092199</td>
      <td>10.401891</td>
    </tr>
    <tr>
      <th>3</th>
      <td>[5.0, 6.0)</td>
      <td>45</td>
      <td>10.638298</td>
      <td>21.040189</td>
    </tr>
    <tr>
      <th>4</th>
      <td>[6.0, 7.0)</td>
      <td>40</td>
      <td>9.456265</td>
      <td>30.496454</td>
    </tr>
    <tr>
      <th>5</th>
      <td>[7.0, 8.0)</td>
      <td>45</td>
      <td>10.638298</td>
      <td>41.134752</td>
    </tr>
    <tr>
      <th>6</th>
      <td>[8.0, 9.0)</td>
      <td>46</td>
      <td>10.874704</td>
      <td>52.009456</td>
    </tr>
    <tr>
      <th>7</th>
      <td>[9.0, 10.0)</td>
      <td>32</td>
      <td>7.565012</td>
      <td>59.574468</td>
    </tr>
    <tr>
      <th>8</th>
      <td>[10.0, 11.0)</td>
      <td>23</td>
      <td>5.437352</td>
      <td>65.011820</td>
    </tr>
    <tr>
      <th>9</th>
      <td>[11.0, 12.0)</td>
      <td>19</td>
      <td>4.491726</td>
      <td>69.503546</td>
    </tr>
    <tr>
      <th>10</th>
      <td>[12.0, 13.0)</td>
      <td>22</td>
      <td>5.200946</td>
      <td>74.704492</td>
    </tr>
    <tr>
      <th>11</th>
      <td>[13.0, 14.0)</td>
      <td>12</td>
      <td>2.836879</td>
      <td>77.541371</td>
    </tr>
    <tr>
      <th>12</th>
      <td>[14.0, 15.0)</td>
      <td>8</td>
      <td>1.891253</td>
      <td>79.432624</td>
    </tr>
    <tr>
      <th>13</th>
      <td>[15.0, 16.0)</td>
      <td>8</td>
      <td>1.891253</td>
      <td>81.323877</td>
    </tr>
    <tr>
      <th>14</th>
      <td>[16.0, 17.0)</td>
      <td>12</td>
      <td>2.836879</td>
      <td>84.160757</td>
    </tr>
    <tr>
      <th>15</th>
      <td>[17.0, 18.0)</td>
      <td>16</td>
      <td>3.782506</td>
      <td>87.943262</td>
    </tr>
    <tr>
      <th>16</th>
      <td>[18.0, 19.0)</td>
      <td>10</td>
      <td>2.364066</td>
      <td>90.307329</td>
    </tr>
    <tr>
      <th>17</th>
      <td>[19.0, 20.0)</td>
      <td>1</td>
      <td>0.236407</td>
      <td>90.543735</td>
    </tr>
    <tr>
      <th>18</th>
      <td>[20.0, 21.0)</td>
      <td>6</td>
      <td>1.418440</td>
      <td>91.962175</td>
    </tr>
    <tr>
      <th>19</th>
      <td>[21.0, 22.0)</td>
      <td>4</td>
      <td>0.945626</td>
      <td>92.907801</td>
    </tr>
    <tr>
      <th>20</th>
      <td>[22.0, 23.0)</td>
      <td>6</td>
      <td>1.418440</td>
      <td>94.326241</td>
    </tr>
    <tr>
      <th>21</th>
      <td>[23.0, 24.0)</td>
      <td>4</td>
      <td>0.945626</td>
      <td>95.271868</td>
    </tr>
    <tr>
      <th>22</th>
      <td>[24.0, 25.0)</td>
      <td>2</td>
      <td>0.472813</td>
      <td>95.744681</td>
    </tr>
    <tr>
      <th>23</th>
      <td>[25.0, 26.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>95.744681</td>
    </tr>
    <tr>
      <th>24</th>
      <td>[26.0, 27.0)</td>
      <td>3</td>
      <td>0.709220</td>
      <td>96.453901</td>
    </tr>
    <tr>
      <th>25</th>
      <td>[27.0, 28.0)</td>
      <td>1</td>
      <td>0.236407</td>
      <td>96.690307</td>
    </tr>
    <tr>
      <th>26</th>
      <td>[28.0, 29.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>96.690307</td>
    </tr>
    <tr>
      <th>27</th>
      <td>[29.0, 30.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>96.690307</td>
    </tr>
    <tr>
      <th>28</th>
      <td>[30.0, 31.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>96.690307</td>
    </tr>
    <tr>
      <th>29</th>
      <td>[31.0, 32.0)</td>
      <td>1</td>
      <td>0.236407</td>
      <td>96.926714</td>
    </tr>
    <tr>
      <th>30</th>
      <td>[32.0, 33.0)</td>
      <td>2</td>
      <td>0.472813</td>
      <td>97.399527</td>
    </tr>
    <tr>
      <th>31</th>
      <td>[33.0, 34.0)</td>
      <td>2</td>
      <td>0.472813</td>
      <td>97.872340</td>
    </tr>
    <tr>
      <th>32</th>
      <td>[34.0, 35.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>97.872340</td>
    </tr>
    <tr>
      <th>33</th>
      <td>[35.0, 36.0)</td>
      <td>2</td>
      <td>0.472813</td>
      <td>98.345154</td>
    </tr>
    <tr>
      <th>34</th>
      <td>[36.0, 37.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>98.345154</td>
    </tr>
    <tr>
      <th>35</th>
      <td>[37.0, 38.0)</td>
      <td>3</td>
      <td>0.709220</td>
      <td>99.054374</td>
    </tr>
    <tr>
      <th>36</th>
      <td>[38.0, 39.0)</td>
      <td>1</td>
      <td>0.236407</td>
      <td>99.290780</td>
    </tr>
    <tr>
      <th>37</th>
      <td>[39.0, 40.0)</td>
      <td>1</td>
      <td>0.236407</td>
      <td>99.527187</td>
    </tr>
    <tr>
      <th>38</th>
      <td>[40.0, 41.0)</td>
      <td>1</td>
      <td>0.236407</td>
      <td>99.763593</td>
    </tr>
    <tr>
      <th>39</th>
      <td>[41.0, 42.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.763593</td>
    </tr>
    <tr>
      <th>40</th>
      <td>[42.0, 43.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.763593</td>
    </tr>
    <tr>
      <th>41</th>
      <td>[43.0, 44.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.763593</td>
    </tr>
    <tr>
      <th>42</th>
      <td>[44.0, 45.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.763593</td>
    </tr>
    <tr>
      <th>43</th>
      <td>[45.0, 46.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.763593</td>
    </tr>
    <tr>
      <th>44</th>
      <td>[46.0, 47.0)</td>
      <td>1</td>
      <td>0.236407</td>
      <td>100.000000</td>
    </tr>
  </tbody>
</table>
</div>


## 5. Probabilidades por desviaciones estándar


```python
def sigma_probability_table(series):
    mu, sigma, n = series.mean(), series.std(), len(series)
    rows = []
    for k in [0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0]:
        lo, hi = mu - k * sigma, mu + k * sigma
        count = ((series >= lo) & (series <= hi)).sum()
        empirical = count / n * 100
        theoretical = (stats.norm.cdf(k) - stats.norm.cdf(-k)) * 100
        rows.append({
            'Band': f'±{k}σ', 'Lower (%)': round(lo, 4), 'Upper (%)': round(hi, 4),
            'Count': count, 'Empirical %': round(empirical, 2),
            'Normal Theoretical %': round(theoretical, 2), 'Difference': round(empirical - theoretical, 2),
        })
    return pd.DataFrame(rows)

print(f'=== {ASSET_NAME} {TIMEFRAME_LABEL} — Close-to-Close ===')
display(sigma_probability_table(df['c2c_returns']))

print(f'\n=== {ASSET_NAME} {TIMEFRAME_LABEL} — Low-to-High ===')
display(sigma_probability_table(df['l2h_returns']))
```

    === EUR/USD Monthly — Close-to-Close ===
    


<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>Band</th>
      <th>Lower (%)</th>
      <th>Upper (%)</th>
      <th>Count</th>
      <th>Empirical %</th>
      <th>Normal Theoretical %</th>
      <th>Difference</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>0</th>
      <td>±0.5σ</td>
      <td>-4.3350</td>
      <td>2.4954</td>
      <td>196</td>
      <td>46.34</td>
      <td>38.29</td>
      <td>8.04</td>
    </tr>
    <tr>
      <th>1</th>
      <td>±1.0σ</td>
      <td>-7.7501</td>
      <td>5.9105</td>
      <td>319</td>
      <td>75.41</td>
      <td>68.27</td>
      <td>7.14</td>
    </tr>
    <tr>
      <th>2</th>
      <td>±1.5σ</td>
      <td>-11.1653</td>
      <td>9.3257</td>
      <td>375</td>
      <td>88.65</td>
      <td>86.64</td>
      <td>2.01</td>
    </tr>
    <tr>
      <th>3</th>
      <td>±2.0σ</td>
      <td>-14.5805</td>
      <td>12.7408</td>
      <td>399</td>
      <td>94.33</td>
      <td>95.45</td>
      <td>-1.12</td>
    </tr>
    <tr>
      <th>4</th>
      <td>±2.5σ</td>
      <td>-17.9956</td>
      <td>16.1560</td>
      <td>414</td>
      <td>97.87</td>
      <td>98.76</td>
      <td>-0.89</td>
    </tr>
    <tr>
      <th>5</th>
      <td>±3.0σ</td>
      <td>-21.4108</td>
      <td>19.5712</td>
      <td>418</td>
      <td>98.82</td>
      <td>99.73</td>
      <td>-0.91</td>
    </tr>
    <tr>
      <th>6</th>
      <td>±3.5σ</td>
      <td>-24.8260</td>
      <td>22.9863</td>
      <td>420</td>
      <td>99.29</td>
      <td>99.95</td>
      <td>-0.66</td>
    </tr>
    <tr>
      <th>7</th>
      <td>±4.0σ</td>
      <td>-28.2411</td>
      <td>26.4015</td>
      <td>421</td>
      <td>99.53</td>
      <td>99.99</td>
      <td>-0.47</td>
    </tr>
  </tbody>
</table>
</div>


    
    === EUR/USD Monthly — Low-to-High ===
    


<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>Band</th>
      <th>Lower (%)</th>
      <th>Upper (%)</th>
      <th>Count</th>
      <th>Empirical %</th>
      <th>Normal Theoretical %</th>
      <th>Difference</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>0</th>
      <td>±0.5σ</td>
      <td>7.5363</td>
      <td>14.4946</td>
      <td>183</td>
      <td>43.26</td>
      <td>38.29</td>
      <td>4.97</td>
    </tr>
    <tr>
      <th>1</th>
      <td>±1.0σ</td>
      <td>4.0572</td>
      <td>17.9738</td>
      <td>356</td>
      <td>84.16</td>
      <td>68.27</td>
      <td>15.89</td>
    </tr>
    <tr>
      <th>2</th>
      <td>±1.5σ</td>
      <td>0.5781</td>
      <td>21.4529</td>
      <td>391</td>
      <td>92.43</td>
      <td>86.64</td>
      <td>5.80</td>
    </tr>
    <tr>
      <th>3</th>
      <td>±2.0σ</td>
      <td>-2.9011</td>
      <td>24.9321</td>
      <td>405</td>
      <td>95.74</td>
      <td>95.45</td>
      <td>0.29</td>
    </tr>
    <tr>
      <th>4</th>
      <td>±2.5σ</td>
      <td>-6.3802</td>
      <td>28.4112</td>
      <td>409</td>
      <td>96.69</td>
      <td>98.76</td>
      <td>-2.07</td>
    </tr>
    <tr>
      <th>5</th>
      <td>±3.0σ</td>
      <td>-9.8594</td>
      <td>31.8903</td>
      <td>410</td>
      <td>96.93</td>
      <td>99.73</td>
      <td>-2.80</td>
    </tr>
    <tr>
      <th>6</th>
      <td>±3.5σ</td>
      <td>-13.3385</td>
      <td>35.3695</td>
      <td>414</td>
      <td>97.87</td>
      <td>99.95</td>
      <td>-2.08</td>
    </tr>
    <tr>
      <th>7</th>
      <td>±4.0σ</td>
      <td>-16.8177</td>
      <td>38.8486</td>
      <td>419</td>
      <td>99.05</td>
      <td>99.99</td>
      <td>-0.94</td>
    </tr>
  </tbody>
</table>
</div>



```python
fig, ax = plt.subplots(figsize=(16, 6))
mu, sigma = c2c.mean(), c2c.std()

ax.hist(c2c, bins=HIST_BINS, density=True, alpha=0.5, color='steelblue', edgecolor='white', linewidth=0.3)
colors = ['green', 'orange', 'red', 'purple']
for i, k in enumerate([1, 2, 3, 4]):
    ax.axvline(mu - k*sigma, color=colors[i], ls='--', lw=1.2, label=f'-{k}σ = {mu - k*sigma:.2f}%')
    ax.axvline(mu + k*sigma, color=colors[i], ls='--', lw=1.2, label=f'+{k}σ = {mu + k*sigma:.2f}%')
ax.axvline(mu, color='black', ls='-', lw=1.5, label=f'Mean = {mu:.4f}%')
ax.set_title(f'{ASSET_NAME} {TIMEFRAME_LABEL} — C2C Bandas de Desviación Estándar')
ax.set_xlabel('% Returns')
ax.legend(fontsize=9, ncol=3)
plt.tight_layout()
plt.show()
```


    
![png](DOR_NASDAQ100_Monthly_files/DOR_NASDAQ100_Monthly_13_0.png)
    


## 6. Análisis de percentiles


```python
percentiles = [1, 5, 10, 15, 20, 25, 30, 40, 50, 60, 70, 75, 80, 85, 90, 95, 99]

pct_df = pd.DataFrame({
    'Percentile': [f'P{p}' for p in percentiles],
    'Close-to-Close (%)': [np.percentile(df['c2c_returns'], p) for p in percentiles],
    'Low-to-High (%)': [np.percentile(df['l2h_returns'], p) for p in percentiles],
})
display(pct_df.style.format({'Close-to-Close (%)': '{:.4f}', 'Low-to-High (%)': '{:.4f}'}))
```


<style type="text/css">
</style>
<table id="T_803b1">
  <thead>
    <tr>
      <th class="blank level0" >&nbsp;</th>
      <th id="T_803b1_level0_col0" class="col_heading level0 col0" >Percentile</th>
      <th id="T_803b1_level0_col1" class="col_heading level0 col1" >Close-to-Close (%)</th>
      <th id="T_803b1_level0_col2" class="col_heading level0 col2" >Low-to-High (%)</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th id="T_803b1_level0_row0" class="row_heading level0 row0" >0</th>
      <td id="T_803b1_row0_col0" class="data row0 col0" >P1</td>
      <td id="T_803b1_row0_col1" class="data row0 col1" >-15.1780</td>
      <td id="T_803b1_row0_col2" class="data row0 col2" >3.1942</td>
    </tr>
    <tr>
      <th id="T_803b1_level0_row1" class="row_heading level0 row1" >1</th>
      <td id="T_803b1_row1_col0" class="data row1 col0" >P5</td>
      <td id="T_803b1_row1_col1" class="data row1 col1" >-10.6799</td>
      <td id="T_803b1_row1_col2" class="data row1 col2" >4.2464</td>
    </tr>
    <tr>
      <th id="T_803b1_level0_row2" class="row_heading level0 row2" >2</th>
      <td id="T_803b1_row2_col0" class="data row2 col0" >P10</td>
      <td id="T_803b1_row2_col1" class="data row2 col1" >-8.2376</td>
      <td id="T_803b1_row2_col2" class="data row2 col2" >4.9739</td>
    </tr>
    <tr>
      <th id="T_803b1_level0_row3" class="row_heading level0 row3" >3</th>
      <td id="T_803b1_row3_col0" class="data row3 col0" >P15</td>
      <td id="T_803b1_row3_col1" class="data row3 col1" >-6.7212</td>
      <td id="T_803b1_row3_col2" class="data row3 col2" >5.4862</td>
    </tr>
    <tr>
      <th id="T_803b1_level0_row4" class="row_heading level0 row4" >4</th>
      <td id="T_803b1_row4_col0" class="data row4 col0" >P20</td>
      <td id="T_803b1_row4_col1" class="data row4 col1" >-5.6058</td>
      <td id="T_803b1_row4_col2" class="data row4 col2" >5.9299</td>
    </tr>
    <tr>
      <th id="T_803b1_level0_row5" class="row_heading level0 row5" >5</th>
      <td id="T_803b1_row5_col0" class="data row5 col0" >P25</td>
      <td id="T_803b1_row5_col1" class="data row5 col1" >-4.8228</td>
      <td id="T_803b1_row5_col2" class="data row5 col2" >6.6075</td>
    </tr>
    <tr>
      <th id="T_803b1_level0_row6" class="row_heading level0 row6" >6</th>
      <td id="T_803b1_row6_col0" class="data row6 col0" >P30</td>
      <td id="T_803b1_row6_col1" class="data row6 col1" >-4.3631</td>
      <td id="T_803b1_row6_col2" class="data row6 col2" >6.9505</td>
    </tr>
    <tr>
      <th id="T_803b1_level0_row7" class="row_heading level0 row7" >7</th>
      <td id="T_803b1_row7_col0" class="data row7 col0" >P40</td>
      <td id="T_803b1_row7_col1" class="data row7 col1" >-2.8833</td>
      <td id="T_803b1_row7_col2" class="data row7 col2" >7.8718</td>
    </tr>
    <tr>
      <th id="T_803b1_level0_row8" class="row_heading level0 row8" >8</th>
      <td id="T_803b1_row8_col0" class="data row8 col0" >P50</td>
      <td id="T_803b1_row8_col1" class="data row8 col1" >-1.9246</td>
      <td id="T_803b1_row8_col2" class="data row8 col2" >8.8747</td>
    </tr>
    <tr>
      <th id="T_803b1_level0_row9" class="row_heading level0 row9" >9</th>
      <td id="T_803b1_row9_col0" class="data row9 col0" >P60</td>
      <td id="T_803b1_row9_col1" class="data row9 col1" >-0.2968</td>
      <td id="T_803b1_row9_col2" class="data row9 col2" >10.2318</td>
    </tr>
    <tr>
      <th id="T_803b1_level0_row10" class="row_heading level0 row10" >10</th>
      <td id="T_803b1_row10_col0" class="data row10 col0" >P70</td>
      <td id="T_803b1_row10_col1" class="data row10 col1" >1.4050</td>
      <td id="T_803b1_row10_col2" class="data row10 col2" >12.0667</td>
    </tr>
    <tr>
      <th id="T_803b1_level0_row11" class="row_heading level0 row11" >11</th>
      <td id="T_803b1_row11_col0" class="data row11 col0" >P75</td>
      <td id="T_803b1_row11_col1" class="data row11 col1" >2.2253</td>
      <td id="T_803b1_row11_col2" class="data row11 col2" >13.0850</td>
    </tr>
    <tr>
      <th id="T_803b1_level0_row12" class="row_heading level0 row12" >12</th>
      <td id="T_803b1_row12_col0" class="data row12 col0" >P80</td>
      <td id="T_803b1_row12_col1" class="data row12 col1" >3.0496</td>
      <td id="T_803b1_row12_col2" class="data row12 col2" >15.3982</td>
    </tr>
    <tr>
      <th id="T_803b1_level0_row13" class="row_heading level0 row13" >13</th>
      <td id="T_803b1_row13_col0" class="data row13 col0" >P85</td>
      <td id="T_803b1_row13_col1" class="data row13 col1" >5.4552</td>
      <td id="T_803b1_row13_col2" class="data row13 col2" >17.1360</td>
    </tr>
    <tr>
      <th id="T_803b1_level0_row14" class="row_heading level0 row14" >14</th>
      <td id="T_803b1_row14_col0" class="data row14 col0" >P90</td>
      <td id="T_803b1_row14_col1" class="data row14 col1" >7.4544</td>
      <td id="T_803b1_row14_col2" class="data row14 col2" >18.8666</td>
    </tr>
    <tr>
      <th id="T_803b1_level0_row15" class="row_heading level0 row15" >15</th>
      <td id="T_803b1_row15_col0" class="data row15 col0" >P95</td>
      <td id="T_803b1_row15_col1" class="data row15 col1" >10.3764</td>
      <td id="T_803b1_row15_col2" class="data row15 col2" >23.7987</td>
    </tr>
    <tr>
      <th id="T_803b1_level0_row16" class="row_heading level0 row16" >16</th>
      <td id="T_803b1_row16_col0" class="data row16 col0" >P99</td>
      <td id="T_803b1_row16_col1" class="data row16 col1" >20.3230</td>
      <td id="T_803b1_row16_col2" class="data row16 col2" >37.9640</td>
    </tr>
  </tbody>
</table>




```python
fig, axes = plt.subplots(1, 2, figsize=(16, 6))

axes[0].barh([f'P{p}' for p in percentiles], pct_df['Close-to-Close (%)'], color='steelblue', edgecolor='white')
axes[0].axvline(0, color='black', lw=0.8)
axes[0].set_title(f'{ASSET_NAME} {TIMEFRAME_LABEL} — Percentiles C2C')
axes[0].set_xlabel('% Returns')

axes[1].barh([f'P{p}' for p in percentiles], pct_df['Low-to-High (%)'], color='darkorange', edgecolor='white')
axes[1].set_title(f'{ASSET_NAME} {TIMEFRAME_LABEL} — Percentiles L2H')
axes[1].set_xlabel('% Returns')

plt.tight_layout()
plt.show()
```


    
![png](DOR_NASDAQ100_Monthly_files/DOR_NASDAQ100_Monthly_16_0.png)
    


## 7. Box Plot comparativo


```python
fig, axes = plt.subplots(1, 2, figsize=(14, 6))

axes[0].boxplot(df['c2c_returns'], vert=True, patch_artist=True,
                boxprops=dict(facecolor='steelblue', alpha=0.6),
                flierprops=dict(marker='.', markersize=3, alpha=0.4))
axes[0].set_title(f'{ASSET_NAME} {TIMEFRAME_LABEL} — C2C (% returns)')
axes[0].set_ylabel('% Returns')

axes[1].boxplot(df['l2h_returns'], vert=True, patch_artist=True,
                boxprops=dict(facecolor='darkorange', alpha=0.6),
                flierprops=dict(marker='.', markersize=3, alpha=0.4))
axes[1].set_title(f'{ASSET_NAME} {TIMEFRAME_LABEL} — L2H (% returns)')
axes[1].set_ylabel('% Returns')

plt.tight_layout()
plt.show()
```


    
![png](DOR_NASDAQ100_Monthly_files/DOR_NASDAQ100_Monthly_18_0.png)
    


## 8. Volatilidad rolling


```python
fig, axes = plt.subplots(2, 1, figsize=(16, 10), sharex=True)

for w, c in [(ROLLING_FAST, 'steelblue'), (ROLLING_MED, 'navy'), (ROLLING_SLOW, 'red')]:
    axes[0].plot(df['date'], df['c2c_returns'].rolling(w).std(), color=c, lw=1, label=f'{w} rolling σ', alpha=0.8)
axes[0].set_title(f'{ASSET_NAME} {TIMEFRAME_LABEL} — Rolling Std Dev C2C')
axes[0].set_ylabel('σ (%)')
axes[0].legend()

for w, c in [(ROLLING_FAST, 'darkorange'), (ROLLING_MED, 'brown'), (ROLLING_SLOW, 'red')]:
    axes[1].plot(df['date'], df['l2h_returns'].rolling(w).mean(), color=c, lw=1, label=f'{w} rolling avg', alpha=0.8)
axes[1].set_title(f'{ASSET_NAME} {TIMEFRAME_LABEL} — Rolling Avg L2H')
axes[1].set_ylabel('% Returns')
axes[1].legend()

plt.tight_layout()
plt.show()
```


    
![png](DOR_NASDAQ100_Monthly_files/DOR_NASDAQ100_Monthly_20_0.png)
    


## 9. Análisis por mes del año (estacionalidad)


```python
df['month'] = df['date'].dt.month
month_names = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']

fig, axes = plt.subplots(1, 2, figsize=(16, 6))

c2c_month = df.groupby('month')['c2c_returns'].agg(['mean', 'std', 'median'])
c2c_month.index = month_names
c2c_month[['mean', 'median']].plot(kind='bar', ax=axes[0], color=['steelblue', 'lightblue'], edgecolor='white')
axes[0].set_title(f'{ASSET_NAME} {TIMEFRAME_LABEL} — C2C por mes')
axes[0].set_ylabel('% Returns')
axes[0].tick_params(axis='x', rotation=0)

l2h_month = df.groupby('month')['l2h_returns'].agg(['mean', 'std', 'median'])
l2h_month.index = month_names
l2h_month[['mean', 'median']].plot(kind='bar', ax=axes[1], color=['darkorange', 'moccasin'], edgecolor='white')
axes[1].set_title(f'{ASSET_NAME} {TIMEFRAME_LABEL} — L2H por mes')
axes[1].set_ylabel('% Returns')
axes[1].tick_params(axis='x', rotation=0)

plt.tight_layout()
plt.show()

print('\nEstadísticas por mes — Close-to-Close:')
display(c2c_month.round(4))
print('\nEstadísticas por mes — Low-to-High:')
display(l2h_month.round(4))
```


    
![png](DOR_NASDAQ100_Monthly_files/DOR_NASDAQ100_Monthly_22_0.png)
    


    
    Estadísticas por mes — Close-to-Close:
    


<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>mean</th>
      <th>std</th>
      <th>median</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>Jan</th>
      <td>0.6145</td>
      <td>8.4571</td>
      <td>0.4397</td>
    </tr>
    <tr>
      <th>Feb</th>
      <td>-0.3475</td>
      <td>6.3118</td>
      <td>-1.9423</td>
    </tr>
    <tr>
      <th>Mar</th>
      <td>-0.9775</td>
      <td>7.1533</td>
      <td>-1.9026</td>
    </tr>
    <tr>
      <th>Apr</th>
      <td>-1.3495</td>
      <td>5.7924</td>
      <td>-3.1345</td>
    </tr>
    <tr>
      <th>May</th>
      <td>-0.4345</td>
      <td>6.3765</td>
      <td>-0.3056</td>
    </tr>
    <tr>
      <th>Jun</th>
      <td>-1.9829</td>
      <td>5.3758</td>
      <td>-2.7456</td>
    </tr>
    <tr>
      <th>Jul</th>
      <td>-0.2955</td>
      <td>6.3396</td>
      <td>-1.3432</td>
    </tr>
    <tr>
      <th>Aug</th>
      <td>0.8045</td>
      <td>8.0977</td>
      <td>-0.8703</td>
    </tr>
    <tr>
      <th>Sep</th>
      <td>-2.2345</td>
      <td>6.8940</td>
      <td>-3.9300</td>
    </tr>
    <tr>
      <th>Oct</th>
      <td>-2.0194</td>
      <td>7.9681</td>
      <td>-2.9405</td>
    </tr>
    <tr>
      <th>Nov</th>
      <td>-0.9715</td>
      <td>6.4098</td>
      <td>-0.5289</td>
    </tr>
    <tr>
      <th>Dec</th>
      <td>-1.8594</td>
      <td>6.2629</td>
      <td>-2.1503</td>
    </tr>
  </tbody>
</table>
</div>


    
    Estadísticas por mes — Low-to-High:
    


<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>mean</th>
      <th>std</th>
      <th>median</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>Jan</th>
      <td>11.5477</td>
      <td>6.3033</td>
      <td>9.6428</td>
    </tr>
    <tr>
      <th>Feb</th>
      <td>10.4977</td>
      <td>6.8818</td>
      <td>8.8760</td>
    </tr>
    <tr>
      <th>Mar</th>
      <td>11.2337</td>
      <td>7.3308</td>
      <td>8.9847</td>
    </tr>
    <tr>
      <th>Apr</th>
      <td>12.1998</td>
      <td>9.3546</td>
      <td>8.9563</td>
    </tr>
    <tr>
      <th>May</th>
      <td>10.3396</td>
      <td>5.5477</td>
      <td>9.5733</td>
    </tr>
    <tr>
      <th>Jun</th>
      <td>9.9609</td>
      <td>4.8316</td>
      <td>8.5001</td>
    </tr>
    <tr>
      <th>Jul</th>
      <td>10.1506</td>
      <td>4.8874</td>
      <td>8.9404</td>
    </tr>
    <tr>
      <th>Aug</th>
      <td>10.9307</td>
      <td>5.7422</td>
      <td>9.5151</td>
    </tr>
    <tr>
      <th>Sep</th>
      <td>10.7299</td>
      <td>7.6941</td>
      <td>8.3173</td>
    </tr>
    <tr>
      <th>Oct</th>
      <td>13.1661</td>
      <td>8.5139</td>
      <td>10.2302</td>
    </tr>
    <tr>
      <th>Nov</th>
      <td>11.3628</td>
      <td>7.6399</td>
      <td>9.5795</td>
    </tr>
    <tr>
      <th>Dec</th>
      <td>10.0682</td>
      <td>7.5259</td>
      <td>6.9696</td>
    </tr>
  </tbody>
</table>
</div>


## 10. Análisis por año — Evolución de la volatilidad


```python
df['year'] = df['date'].dt.year

yearly = df.groupby('year').agg(
    c2c_mean=('c2c_returns', 'mean'), c2c_std=('c2c_returns', 'std'),
    l2h_mean=('l2h_returns', 'mean'), l2h_median=('l2h_returns', 'median'),
    count=('c2c_returns', 'count'),
).round(4)

fig, axes = plt.subplots(2, 1, figsize=(16, 10), sharex=True)

axes[0].bar(yearly.index, yearly['c2c_std'], color='steelblue', alpha=0.7, edgecolor='white')
axes[0].set_title(f'{ASSET_NAME} {TIMEFRAME_LABEL} — Volatilidad anual (σ C2C)')
axes[0].set_ylabel('σ (%)')

axes[1].bar(yearly.index, yearly['l2h_mean'], color='darkorange', alpha=0.7, edgecolor='white')
axes[1].plot(yearly.index, yearly['l2h_median'], 'k.-', lw=1.5, label='Median')
axes[1].set_title(f'{ASSET_NAME} {TIMEFRAME_LABEL} — Rango promedio anual (L2H)')
axes[1].set_ylabel('% Returns')
axes[1].legend()

plt.tight_layout()
plt.show()
display(yearly)
```


    
![png](DOR_NASDAQ100_Monthly_files/DOR_NASDAQ100_Monthly_24_0.png)
    



<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>c2c_mean</th>
      <th>c2c_std</th>
      <th>l2h_mean</th>
      <th>l2h_median</th>
      <th>count</th>
    </tr>
    <tr>
      <th>year</th>
      <th></th>
      <th></th>
      <th></th>
      <th></th>
      <th></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>1990</th>
      <td>-8.8252</td>
      <td>6.9235</td>
      <td>7.5954</td>
      <td>7.5954</td>
      <td>2</td>
    </tr>
    <tr>
      <th>1991</th>
      <td>-2.9168</td>
      <td>5.9057</td>
      <td>10.9237</td>
      <td>9.4604</td>
      <td>12</td>
    </tr>
    <tr>
      <th>1992</th>
      <td>-0.6641</td>
      <td>4.4944</td>
      <td>8.9141</td>
      <td>8.8703</td>
      <td>12</td>
    </tr>
    <tr>
      <th>1993</th>
      <td>-0.8369</td>
      <td>4.2332</td>
      <td>7.7997</td>
      <td>7.1633</td>
      <td>12</td>
    </tr>
    <tr>
      <th>1994</th>
      <td>0.2494</td>
      <td>3.9962</td>
      <td>8.2770</td>
      <td>7.4113</td>
      <td>12</td>
    </tr>
    <tr>
      <th>1995</th>
      <td>-3.0546</td>
      <td>3.2609</td>
      <td>10.3322</td>
      <td>10.4063</td>
      <td>12</td>
    </tr>
    <tr>
      <th>1996</th>
      <td>-3.4696</td>
      <td>5.7041</td>
      <td>11.1633</td>
      <td>9.6419</td>
      <td>12</td>
    </tr>
    <tr>
      <th>1997</th>
      <td>-0.9835</td>
      <td>7.4756</td>
      <td>12.9763</td>
      <td>12.0581</td>
      <td>12</td>
    </tr>
    <tr>
      <th>1998</th>
      <td>-5.0893</td>
      <td>10.2323</td>
      <td>17.4159</td>
      <td>16.1743</td>
      <td>12</td>
    </tr>
    <tr>
      <th>1999</th>
      <td>-3.9001</td>
      <td>8.1580</td>
      <td>16.1496</td>
      <td>16.0134</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2000</th>
      <td>3.5958</td>
      <td>14.2823</td>
      <td>25.7951</td>
      <td>21.6658</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2001</th>
      <td>5.5433</td>
      <td>16.4943</td>
      <td>27.5485</td>
      <td>27.1234</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2002</th>
      <td>4.4052</td>
      <td>10.7647</td>
      <td>19.6636</td>
      <td>18.3607</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2003</th>
      <td>-3.3649</td>
      <td>3.4960</td>
      <td>10.2233</td>
      <td>9.9958</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2004</th>
      <td>-0.0493</td>
      <td>4.6392</td>
      <td>6.9791</td>
      <td>6.9865</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2005</th>
      <td>-0.9016</td>
      <td>4.1460</td>
      <td>6.8882</td>
      <td>6.6092</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2006</th>
      <td>-0.3192</td>
      <td>3.8757</td>
      <td>6.9716</td>
      <td>7.5249</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2007</th>
      <td>-0.0882</td>
      <td>5.5711</td>
      <td>7.1826</td>
      <td>6.9455</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2008</th>
      <td>4.1199</td>
      <td>8.9355</td>
      <td>16.9535</td>
      <td>11.1726</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2009</th>
      <td>-3.0323</td>
      <td>5.7727</td>
      <td>11.8315</td>
      <td>10.2248</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2010</th>
      <td>-2.0608</td>
      <td>6.0371</td>
      <td>9.3303</td>
      <td>9.1348</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2011</th>
      <td>-0.5531</td>
      <td>4.5604</td>
      <td>9.0608</td>
      <td>7.8352</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2012</th>
      <td>-0.7631</td>
      <td>4.1770</td>
      <td>7.2763</td>
      <td>7.5360</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2013</th>
      <td>-2.0626</td>
      <td>2.6620</td>
      <td>5.3970</td>
      <td>5.3721</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2014</th>
      <td>-1.3146</td>
      <td>2.9006</td>
      <td>6.3726</td>
      <td>5.8581</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2015</th>
      <td>-0.1116</td>
      <td>5.4235</td>
      <td>8.1102</td>
      <td>6.4606</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2016</th>
      <td>-1.4369</td>
      <td>3.4034</td>
      <td>7.3178</td>
      <td>6.7126</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2017</th>
      <td>-2.4871</td>
      <td>2.6341</td>
      <td>4.7289</td>
      <td>4.6817</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2018</th>
      <td>0.2190</td>
      <td>5.5611</td>
      <td>10.7099</td>
      <td>9.4077</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2019</th>
      <td>-2.1257</td>
      <td>4.5295</td>
      <td>8.0603</td>
      <td>8.1530</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2020</th>
      <td>-2.6242</td>
      <td>7.4965</td>
      <td>14.8426</td>
      <td>12.1002</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2021</th>
      <td>-1.1383</td>
      <td>4.9322</td>
      <td>7.8547</td>
      <td>7.7604</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2022</th>
      <td>2.1116</td>
      <td>8.5949</td>
      <td>16.2521</td>
      <td>17.2422</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2023</th>
      <td>-2.8068</td>
      <td>4.8019</td>
      <td>9.4942</td>
      <td>8.4449</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2024</th>
      <td>-1.7802</td>
      <td>3.4015</td>
      <td>8.5518</td>
      <td>8.7989</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2025</th>
      <td>-1.3511</td>
      <td>4.3908</td>
      <td>9.2339</td>
      <td>8.1590</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2026</th>
      <td>1.0788</td>
      <td>NaN</td>
      <td>5.3730</td>
      <td>5.3730</td>
      <td>1</td>
    </tr>
  </tbody>
</table>
</div>


## 11. QQ-Plot — Normalidad de los retornos


```python
fig, axes = plt.subplots(1, 2, figsize=(14, 6))

stats.probplot(df['c2c_returns'], dist='norm', plot=axes[0])
axes[0].set_title(f'{ASSET_NAME} {TIMEFRAME_LABEL} — QQ-Plot C2C')

stats.probplot(df['l2h_returns'], dist='norm', plot=axes[1])
axes[1].set_title(f'{ASSET_NAME} {TIMEFRAME_LABEL} — QQ-Plot L2H')

plt.tight_layout()
plt.show()

sample = df.sample(min(5000, len(df)), random_state=42)
_, p_c2c = stats.shapiro(sample['c2c_returns'])
_, p_l2h = stats.shapiro(sample['l2h_returns'])
print(f'Shapiro-Wilk p-value — C2C: {p_c2c:.6f}  |  L2H: {p_l2h:.6f}')
print('(p < 0.05 → se rechaza normalidad)')
```


    
![png](DOR_NASDAQ100_Monthly_files/DOR_NASDAQ100_Monthly_26_0.png)
    


    Shapiro-Wilk p-value — C2C: 0.000000  |  L2H: 0.000000
    (p < 0.05 → se rechaza normalidad)
    

## 12. Tail risk — Períodos extremos


```python
mu_c = df['c2c_returns'].mean()
sigma_c = df['c2c_returns'].std()

for k in [2, 3]:
    beyond = df[(df['c2c_returns'] < mu_c - k*sigma_c) | (df['c2c_returns'] > mu_c + k*sigma_c)]
    expected = (1 - (stats.norm.cdf(k) - stats.norm.cdf(-k))) * len(df)
    print(f'Períodos más allá de ±{k}σ:  {len(beyond):,}  (esperado Normal: {expected:.0f})')

print(f'\n--- Top 15 movimientos C2C más alcistas ({ASSET_NAME} {TIMEFRAME_LABEL}) ---')
display(df.nlargest(15, 'c2c_returns')[['date','close','c2c_returns']].rename(columns={'c2c_returns': 'returns %'}).reset_index(drop=True))

print(f'\n--- Top 15 caídas C2C más bajistas ({ASSET_NAME} {TIMEFRAME_LABEL}) ---')
display(df.nsmallest(15, 'c2c_returns')[['date','close','c2c_returns']].rename(columns={'c2c_returns': 'returns %'}).reset_index(drop=True))

print(f'\n--- Top 15 rangos L2H más grandes ({ASSET_NAME} {TIMEFRAME_LABEL}) ---')
display(df.nlargest(15, 'l2h_returns')[['date','high','low','l2h_returns']].rename(columns={'l2h_returns': 'range %'}).reset_index(drop=True))
```

    Períodos más allá de ±2σ:  24  (esperado Normal: 19)
    Períodos más allá de ±3σ:  5  (esperado Normal: 1)
    
    --- Top 15 movimientos C2C más alcistas (EUR/USD Monthly) ---
    


<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>date</th>
      <th>close</th>
      <th>returns %</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>0</th>
      <td>2001-01-31</td>
      <td>2593.000</td>
      <td>35.878679</td>
    </tr>
    <tr>
      <th>1</th>
      <td>2000-10-31</td>
      <td>3282.300</td>
      <td>30.949436</td>
    </tr>
    <tr>
      <th>2</th>
      <td>2001-08-31</td>
      <td>1469.700</td>
      <td>25.790631</td>
    </tr>
    <tr>
      <th>3</th>
      <td>2001-02-28</td>
      <td>1908.320</td>
      <td>21.297950</td>
    </tr>
    <tr>
      <th>4</th>
      <td>1998-07-31</td>
      <td>1377.260</td>
      <td>20.776260</td>
    </tr>
    <tr>
      <th>5</th>
      <td>2008-09-30</td>
      <td>1584.600</td>
      <td>18.716193</td>
    </tr>
    <tr>
      <th>6</th>
      <td>2008-08-31</td>
      <td>1872.540</td>
      <td>18.171147</td>
    </tr>
    <tr>
      <th>7</th>
      <td>2000-03-31</td>
      <td>4397.840</td>
      <td>16.555266</td>
    </tr>
    <tr>
      <th>8</th>
      <td>2022-03-31</td>
      <td>14907.729</td>
      <td>15.520099</td>
    </tr>
    <tr>
      <th>9</th>
      <td>2002-05-31</td>
      <td>1208.340</td>
      <td>14.925671</td>
    </tr>
    <tr>
      <th>10</th>
      <td>2001-07-31</td>
      <td>1683.610</td>
      <td>14.554671</td>
    </tr>
    <tr>
      <th>11</th>
      <td>2000-08-31</td>
      <td>4077.590</td>
      <td>14.198694</td>
    </tr>
    <tr>
      <th>12</th>
      <td>2002-01-31</td>
      <td>1550.170</td>
      <td>14.048498</td>
    </tr>
    <tr>
      <th>13</th>
      <td>2002-03-31</td>
      <td>1452.810</td>
      <td>13.761188</td>
    </tr>
    <tr>
      <th>14</th>
      <td>2000-04-30</td>
      <td>3773.180</td>
      <td>13.510505</td>
    </tr>
  </tbody>
</table>
</div>


    
    --- Top 15 caídas C2C más bajistas (EUR/USD Monthly) ---
    


<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>date</th>
      <th>close</th>
      <th>returns %</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>0</th>
      <td>1999-11-30</td>
      <td>2966.71</td>
      <td>-19.987971</td>
    </tr>
    <tr>
      <th>1</th>
      <td>2000-01-31</td>
      <td>3570.05</td>
      <td>-16.332313</td>
    </tr>
    <tr>
      <th>2</th>
      <td>2002-09-30</td>
      <td>832.52</td>
      <td>-15.867979</td>
    </tr>
    <tr>
      <th>3</th>
      <td>1998-08-31</td>
      <td>1140.34</td>
      <td>-15.246603</td>
    </tr>
    <tr>
      <th>4</th>
      <td>2001-03-31</td>
      <td>1573.25</td>
      <td>-15.195537</td>
    </tr>
    <tr>
      <th>5</th>
      <td>1998-11-30</td>
      <td>1557.90</td>
      <td>-15.115620</td>
    </tr>
    <tr>
      <th>6</th>
      <td>2001-10-31</td>
      <td>1364.78</td>
      <td>-14.490148</td>
    </tr>
    <tr>
      <th>7</th>
      <td>2001-09-30</td>
      <td>1168.37</td>
      <td>-14.391330</td>
    </tr>
    <tr>
      <th>8</th>
      <td>1991-11-30</td>
      <td>284.79</td>
      <td>-13.921717</td>
    </tr>
    <tr>
      <th>9</th>
      <td>1998-12-31</td>
      <td>1835.32</td>
      <td>-13.720918</td>
    </tr>
    <tr>
      <th>10</th>
      <td>1990-12-31</td>
      <td>200.53</td>
      <td>-13.720850</td>
    </tr>
    <tr>
      <th>11</th>
      <td>1997-06-30</td>
      <td>957.30</td>
      <td>-13.525379</td>
    </tr>
    <tr>
      <th>12</th>
      <td>2020-03-31</td>
      <td>7728.41</td>
      <td>-12.656457</td>
    </tr>
    <tr>
      <th>13</th>
      <td>2000-05-31</td>
      <td>3324.08</td>
      <td>-11.682639</td>
    </tr>
    <tr>
      <th>14</th>
      <td>2010-08-31</td>
      <td>1767.43</td>
      <td>-11.541811</td>
    </tr>
  </tbody>
</table>
</div>


    
    --- Top 15 rangos L2H más grandes (EUR/USD Monthly) ---
    


<div>
<style scoped>
    .dataframe tbody tr th:only-of-type {
        vertical-align: middle;
    }

    .dataframe tbody tr th {
        vertical-align: top;
    }

    .dataframe thead th {
        text-align: right;
    }
</style>
<table border="1" class="dataframe">
  <thead>
    <tr style="text-align: right;">
      <th></th>
      <th>date</th>
      <th>high</th>
      <th>low</th>
      <th>range %</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>0</th>
      <td>2001-04-30</td>
      <td>1981.90</td>
      <td>1348.52</td>
      <td>46.968528</td>
    </tr>
    <tr>
      <th>1</th>
      <td>2000-04-30</td>
      <td>4355.70</td>
      <td>3107.42</td>
      <td>40.170946</td>
    </tr>
    <tr>
      <th>2</th>
      <td>2001-02-28</td>
      <td>2627.39</td>
      <td>1880.47</td>
      <td>39.719857</td>
    </tr>
    <tr>
      <th>3</th>
      <td>2000-11-30</td>
      <td>3369.47</td>
      <td>2426.41</td>
      <td>38.866474</td>
    </tr>
    <tr>
      <th>4</th>
      <td>2001-09-30</td>
      <td>1502.67</td>
      <td>1088.96</td>
      <td>37.991294</td>
    </tr>
    <tr>
      <th>5</th>
      <td>2008-10-31</td>
      <td>1584.26</td>
      <td>1149.12</td>
      <td>37.867238</td>
    </tr>
    <tr>
      <th>6</th>
      <td>2000-12-31</td>
      <td>2990.83</td>
      <td>2174.76</td>
      <td>37.524600</td>
    </tr>
    <tr>
      <th>7</th>
      <td>2008-11-30</td>
      <td>1382.65</td>
      <td>1018.86</td>
      <td>35.705593</td>
    </tr>
    <tr>
      <th>8</th>
      <td>2020-03-31</td>
      <td>9002.02</td>
      <td>6635.80</td>
      <td>35.658398</td>
    </tr>
    <tr>
      <th>9</th>
      <td>2000-05-31</td>
      <td>3871.93</td>
      <td>2897.27</td>
      <td>33.640634</td>
    </tr>
    <tr>
      <th>10</th>
      <td>1998-10-31</td>
      <td>1414.60</td>
      <td>1063.27</td>
      <td>33.042407</td>
    </tr>
    <tr>
      <th>11</th>
      <td>2001-01-31</td>
      <td>2771.63</td>
      <td>2087.32</td>
      <td>32.784144</td>
    </tr>
    <tr>
      <th>12</th>
      <td>2001-03-31</td>
      <td>2029.01</td>
      <td>1530.14</td>
      <td>32.602899</td>
    </tr>
    <tr>
      <th>13</th>
      <td>2001-10-31</td>
      <td>1487.40</td>
      <td>1131.32</td>
      <td>31.474737</td>
    </tr>
    <tr>
      <th>14</th>
      <td>2008-09-30</td>
      <td>1912.72</td>
      <td>1496.15</td>
      <td>27.842797</td>
    </tr>
  </tbody>
</table>
</div>


## 13. CDF empírica — Probabilidad acumulada


```python
fig, axes = plt.subplots(1, 2, figsize=(16, 6))

sorted_c2c = np.sort(df['c2c_returns'])
cdf_c2c = np.arange(1, len(sorted_c2c) + 1) / len(sorted_c2c)
axes[0].plot(sorted_c2c, cdf_c2c, color='steelblue', lw=1.5)
axes[0].axhline(0.5, color='gray', ls=':', lw=0.8)
axes[0].axvline(0, color='gray', ls=':', lw=0.8)
axes[0].set_title(f'{ASSET_NAME} {TIMEFRAME_LABEL} — CDF C2C')
axes[0].set_xlabel('% Returns')
axes[0].set_ylabel('Probabilidad acumulada')

sorted_l2h = np.sort(df['l2h_returns'])
cdf_l2h = np.arange(1, len(sorted_l2h) + 1) / len(sorted_l2h)
axes[1].plot(sorted_l2h, cdf_l2h, color='darkorange', lw=1.5)
axes[1].axhline(0.5, color='gray', ls=':', lw=0.8)
axes[1].set_title(f'{ASSET_NAME} {TIMEFRAME_LABEL} — CDF L2H')
axes[1].set_xlabel('% Returns')
axes[1].set_ylabel('Probabilidad acumulada')

plt.tight_layout()
plt.show()
```


    
![png](DOR_NASDAQ100_Monthly_files/DOR_NASDAQ100_Monthly_30_0.png)
    


## 14. Resumen ejecutivo


```python
mu_c = df['c2c_returns'].mean()
sigma_c = df['c2c_returns'].std()
mu_l = df['l2h_returns'].mean()

title = f'RESUMEN DOR — {ASSET_NAME} {TIMEFRAME_LABEL.upper()}'
w = max(len(title) + 6, 62)
print('╔' + '═'*w + '╗')
print(f'║  {title:^{w-2}}  ║')
print('╠' + '═'*w + '╣')
print(f'║  Período:  {df["date"].min().date()} → {df["date"].max().date()}')
print(f'║  Total velas:  {len(df):,}')
print('╠' + '═'*w + '╣')
print(f'║  Close-to-Close:  μ = {mu_c:+.4f}%  |  σ = {sigma_c:.4f}%')
print(f'║    ±1σ range: [{mu_c - sigma_c:.2f}%, {mu_c + sigma_c:.2f}%]')
print(f'║    ±2σ range: [{mu_c - 2*sigma_c:.2f}%, {mu_c + 2*sigma_c:.2f}%]')
print(f'║    Kurtosis: {df["c2c_returns"].kurtosis():.2f}  (>0 = fat tails)')
print(f'║    Skew:     {df["c2c_returns"].skew():.4f}')
print('╠' + '═'*w + '╣')
print(f'║  Low-to-High:  μ = {mu_l:.4f}%  |  σ = {df["l2h_returns"].std():.4f}%')
print(f'║    Median:  {df["l2h_returns"].median():.4f}%')
print(f'║    P90:     {np.percentile(df["l2h_returns"], 90):.4f}%')
print(f'║    P95:     {np.percentile(df["l2h_returns"], 95):.4f}%')
print(f'║    P99:     {np.percentile(df["l2h_returns"], 99):.4f}%')
print('╚' + '═'*w + '╝')
```

    ╔══════════════════════════════════════════════════════════════╗
    ║                 RESUMEN DOR — EUR/USD MONTHLY                  ║
    ╠══════════════════════════════════════════════════════════════╣
    ║  Período:  1990-11-30 → 2026-01-31
    ║  Total velas:  423
    ╠══════════════════════════════════════════════════════════════╣
    ║  Close-to-Close:  μ = -0.9198%  |  σ = 6.8303%
    ║    ±1σ range: [-7.75%, 5.91%]
    ║    ±2σ range: [-14.58%, 12.74%]
    ║    Kurtosis: 3.52  (>0 = fat tails)
    ║    Skew:     1.0625
    ╠══════════════════════════════════════════════════════════════╣
    ║  Low-to-High:  μ = 11.0155%  |  σ = 6.9583%
    ║    Median:  8.8747%
    ║    P90:     18.8666%
    ║    P95:     23.7987%
    ║    P99:     37.9640%
    ╚══════════════════════════════════════════════════════════════╝
    
