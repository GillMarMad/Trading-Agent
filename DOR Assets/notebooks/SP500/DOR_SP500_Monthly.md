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
DAILY_CSV    = '../../data/SP500/SP500Daily.csv'     # Ruta al CSV daily (fuente)
CSV_PATH     = '../../data/SP500/SP500Monthly.csv'   # Ruta al CSV monthly (destino)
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
    Monthly CSV actualizado: 554 registros
    
    Período: 1980-01-31 → 2026-01-31
    Registros: 553
    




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
      <td>1980-01-31</td>
      <td>106.50</td>
      <td>115.85</td>
      <td>103.26</td>
      <td>115.12</td>
      <td>1.284533</td>
      <td>12.192524</td>
    </tr>
    <tr>
      <th>1</th>
      <td>1980-02-29</td>
      <td>114.59</td>
      <td>120.22</td>
      <td>111.33</td>
      <td>113.66</td>
      <td>11.333137</td>
      <td>7.985269</td>
    </tr>
    <tr>
      <th>2</th>
      <td>1980-03-31</td>
      <td>112.95</td>
      <td>114.34</td>
      <td>94.23</td>
      <td>102.09</td>
      <td>-3.951454</td>
      <td>21.341399</td>
    </tr>
    <tr>
      <th>3</th>
      <td>1980-04-30</td>
      <td>102.10</td>
      <td>106.79</td>
      <td>98.95</td>
      <td>106.29</td>
      <td>-4.449838</td>
      <td>7.923194</td>
    </tr>
    <tr>
      <th>4</th>
      <td>1980-05-31</td>
      <td>105.68</td>
      <td>113.69</td>
      <td>103.50</td>
      <td>111.24</td>
      <td>-2.626050</td>
      <td>9.845411</td>
    </tr>
    <tr>
      <th>5</th>
      <td>1980-06-30</td>
      <td>110.99</td>
      <td>118.02</td>
      <td>110.06</td>
      <td>114.24</td>
      <td>-6.106682</td>
      <td>7.232419</td>
    </tr>
    <tr>
      <th>6</th>
      <td>1980-07-31</td>
      <td>114.64</td>
      <td>123.93</td>
      <td>113.54</td>
      <td>121.67</td>
      <td>-0.580160</td>
      <td>9.150960</td>
    </tr>
    <tr>
      <th>7</th>
      <td>1980-08-31</td>
      <td>121.22</td>
      <td>127.78</td>
      <td>119.42</td>
      <td>122.38</td>
      <td>-2.470513</td>
      <td>7.000502</td>
    </tr>
    <tr>
      <th>8</th>
      <td>1980-09-30</td>
      <td>123.29</td>
      <td>132.17</td>
      <td>121.79</td>
      <td>125.48</td>
      <td>-1.561152</td>
      <td>8.522867</td>
    </tr>
    <tr>
      <th>9</th>
      <td>1980-10-31</td>
      <td>126.55</td>
      <td>135.88</td>
      <td>124.66</td>
      <td>127.47</td>
      <td>-9.286934</td>
      <td>9.000481</td>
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
<table id="T_b8231">
  <thead>
    <tr>
      <th class="blank level0" >&nbsp;</th>
      <th id="T_b8231_level0_col0" class="col_heading level0 col0" >Close-to-Close (returns)</th>
      <th id="T_b8231_level0_col1" class="col_heading level0 col1" >Low-to-High (returns)</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th id="T_b8231_level0_row0" class="row_heading level0 row0" >Mean</th>
      <td id="T_b8231_row0_col0" class="data row0 col0" >-0.6416</td>
      <td id="T_b8231_row0_col1" class="data row0 col1" >7.3192</td>
    </tr>
    <tr>
      <th id="T_b8231_level0_row1" class="row_heading level0 row1" >Standard Error</th>
      <td id="T_b8231_row1_col0" class="data row1 col0" >0.1899</td>
      <td id="T_b8231_row1_col1" class="data row1 col1" >0.2075</td>
    </tr>
    <tr>
      <th id="T_b8231_level0_row2" class="row_heading level0 row2" >Median</th>
      <td id="T_b8231_row2_col0" class="data row2 col0" >-1.1939</td>
      <td id="T_b8231_row2_col1" class="data row2 col1" >6.0761</td>
    </tr>
    <tr>
      <th id="T_b8231_level0_row3" class="row_heading level0 row3" >Mode</th>
      <td id="T_b8231_row3_col0" class="data row3 col0" >-3.5000</td>
      <td id="T_b8231_row3_col1" class="data row3 col1" >4.7000</td>
    </tr>
    <tr>
      <th id="T_b8231_level0_row4" class="row_heading level0 row4" >Standard Deviation</th>
      <td id="T_b8231_row4_col0" class="data row4 col0" >4.4663</td>
      <td id="T_b8231_row4_col1" class="data row4 col1" >4.8797</td>
    </tr>
    <tr>
      <th id="T_b8231_level0_row5" class="row_heading level0 row5" >Sample Variance</th>
      <td id="T_b8231_row5_col0" class="data row5 col0" >19.9479</td>
      <td id="T_b8231_row5_col1" class="data row5 col1" >23.8114</td>
    </tr>
    <tr>
      <th id="T_b8231_level0_row6" class="row_heading level0 row6" >Kurtosis</th>
      <td id="T_b8231_row6_col0" class="data row6 col0" >4.1305</td>
      <td id="T_b8231_row6_col1" class="data row6 col1" >23.4021</td>
    </tr>
    <tr>
      <th id="T_b8231_level0_row7" class="row_heading level0 row7" >Skew</th>
      <td id="T_b8231_row7_col0" class="data row7 col0" >1.1515</td>
      <td id="T_b8231_row7_col1" class="data row7 col1" >3.7680</td>
    </tr>
    <tr>
      <th id="T_b8231_level0_row8" class="row_heading level0 row8" >Range</th>
      <td id="T_b8231_row8_col0" class="data row8 col0" >39.4594</td>
      <td id="T_b8231_row8_col1" class="data row8 col1" >49.9101</td>
    </tr>
    <tr>
      <th id="T_b8231_level0_row9" class="row_heading level0 row9" >Min</th>
      <td id="T_b8231_row9_col0" class="data row9 col0" >-11.6426</td>
      <td id="T_b8231_row9_col1" class="data row9 col1" >2.0533</td>
    </tr>
    <tr>
      <th id="T_b8231_level0_row10" class="row_heading level0 row10" >Max</th>
      <td id="T_b8231_row10_col0" class="data row10 col0" >27.8168</td>
      <td id="T_b8231_row10_col1" class="data row10 col1" >51.9634</td>
    </tr>
    <tr>
      <th id="T_b8231_level0_row11" class="row_heading level0 row11" >Sum</th>
      <td id="T_b8231_row11_col0" class="data row11 col0" >-354.8316</td>
      <td id="T_b8231_row11_col1" class="data row11 col1" >4,047.5283</td>
    </tr>
    <tr>
      <th id="T_b8231_level0_row12" class="row_heading level0 row12" >Count</th>
      <td id="T_b8231_row12_col0" class="data row12 col0" >553.0000</td>
      <td id="T_b8231_row12_col1" class="data row12 col1" >553.0000</td>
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


    
![png](DOR_SP500_Monthly_files/DOR_SP500_Monthly_8_0.png)
    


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
      <td>[-12.0, -11.0)</td>
      <td>2</td>
      <td>0.361664</td>
      <td>0.361664</td>
    </tr>
    <tr>
      <th>1</th>
      <td>[-11.0, -10.0)</td>
      <td>2</td>
      <td>0.361664</td>
      <td>0.723327</td>
    </tr>
    <tr>
      <th>2</th>
      <td>[-10.0, -9.0)</td>
      <td>5</td>
      <td>0.904159</td>
      <td>1.627486</td>
    </tr>
    <tr>
      <th>3</th>
      <td>[-9.0, -8.0)</td>
      <td>6</td>
      <td>1.084991</td>
      <td>2.712477</td>
    </tr>
    <tr>
      <th>4</th>
      <td>[-8.0, -7.0)</td>
      <td>11</td>
      <td>1.989150</td>
      <td>4.701627</td>
    </tr>
    <tr>
      <th>5</th>
      <td>[-7.0, -6.0)</td>
      <td>18</td>
      <td>3.254973</td>
      <td>7.956600</td>
    </tr>
    <tr>
      <th>6</th>
      <td>[-6.0, -5.0)</td>
      <td>30</td>
      <td>5.424955</td>
      <td>13.381555</td>
    </tr>
    <tr>
      <th>7</th>
      <td>[-5.0, -4.0)</td>
      <td>29</td>
      <td>5.244123</td>
      <td>18.625678</td>
    </tr>
    <tr>
      <th>8</th>
      <td>[-4.0, -3.0)</td>
      <td>62</td>
      <td>11.211573</td>
      <td>29.837251</td>
    </tr>
    <tr>
      <th>9</th>
      <td>[-3.0, -2.0)</td>
      <td>54</td>
      <td>9.764919</td>
      <td>39.602170</td>
    </tr>
    <tr>
      <th>10</th>
      <td>[-2.0, -1.0)</td>
      <td>73</td>
      <td>13.200723</td>
      <td>52.802893</td>
    </tr>
    <tr>
      <th>11</th>
      <td>[-1.0, 0.0)</td>
      <td>59</td>
      <td>10.669078</td>
      <td>63.471971</td>
    </tr>
    <tr>
      <th>12</th>
      <td>[0.0, 1.0)</td>
      <td>38</td>
      <td>6.871609</td>
      <td>70.343580</td>
    </tr>
    <tr>
      <th>13</th>
      <td>[1.0, 2.0)</td>
      <td>42</td>
      <td>7.594937</td>
      <td>77.938517</td>
    </tr>
    <tr>
      <th>14</th>
      <td>[2.0, 3.0)</td>
      <td>35</td>
      <td>6.329114</td>
      <td>84.267631</td>
    </tr>
    <tr>
      <th>15</th>
      <td>[3.0, 4.0)</td>
      <td>19</td>
      <td>3.435805</td>
      <td>87.703436</td>
    </tr>
    <tr>
      <th>16</th>
      <td>[4.0, 5.0)</td>
      <td>15</td>
      <td>2.712477</td>
      <td>90.415913</td>
    </tr>
    <tr>
      <th>17</th>
      <td>[5.0, 6.0)</td>
      <td>8</td>
      <td>1.446655</td>
      <td>91.862568</td>
    </tr>
    <tr>
      <th>18</th>
      <td>[6.0, 7.0)</td>
      <td>16</td>
      <td>2.893309</td>
      <td>94.755877</td>
    </tr>
    <tr>
      <th>19</th>
      <td>[7.0, 8.0)</td>
      <td>5</td>
      <td>0.904159</td>
      <td>95.660036</td>
    </tr>
    <tr>
      <th>20</th>
      <td>[8.0, 9.0)</td>
      <td>6</td>
      <td>1.084991</td>
      <td>96.745027</td>
    </tr>
    <tr>
      <th>21</th>
      <td>[9.0, 10.0)</td>
      <td>7</td>
      <td>1.265823</td>
      <td>98.010850</td>
    </tr>
    <tr>
      <th>22</th>
      <td>[10.0, 11.0)</td>
      <td>4</td>
      <td>0.723327</td>
      <td>98.734177</td>
    </tr>
    <tr>
      <th>23</th>
      <td>[11.0, 12.0)</td>
      <td>1</td>
      <td>0.180832</td>
      <td>98.915009</td>
    </tr>
    <tr>
      <th>24</th>
      <td>[12.0, 13.0)</td>
      <td>2</td>
      <td>0.361664</td>
      <td>99.276673</td>
    </tr>
    <tr>
      <th>25</th>
      <td>[13.0, 14.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.276673</td>
    </tr>
    <tr>
      <th>26</th>
      <td>[14.0, 15.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.276673</td>
    </tr>
    <tr>
      <th>27</th>
      <td>[15.0, 16.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.276673</td>
    </tr>
    <tr>
      <th>28</th>
      <td>[16.0, 17.0)</td>
      <td>1</td>
      <td>0.180832</td>
      <td>99.457505</td>
    </tr>
    <tr>
      <th>29</th>
      <td>[17.0, 18.0)</td>
      <td>1</td>
      <td>0.180832</td>
      <td>99.638336</td>
    </tr>
    <tr>
      <th>30</th>
      <td>[18.0, 19.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.638336</td>
    </tr>
    <tr>
      <th>31</th>
      <td>[19.0, 20.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.638336</td>
    </tr>
    <tr>
      <th>32</th>
      <td>[20.0, 21.0)</td>
      <td>1</td>
      <td>0.180832</td>
      <td>99.819168</td>
    </tr>
    <tr>
      <th>33</th>
      <td>[21.0, 22.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.819168</td>
    </tr>
    <tr>
      <th>34</th>
      <td>[22.0, 23.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.819168</td>
    </tr>
    <tr>
      <th>35</th>
      <td>[23.0, 24.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.819168</td>
    </tr>
    <tr>
      <th>36</th>
      <td>[24.0, 25.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.819168</td>
    </tr>
    <tr>
      <th>37</th>
      <td>[25.0, 26.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.819168</td>
    </tr>
    <tr>
      <th>38</th>
      <td>[26.0, 27.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.819168</td>
    </tr>
    <tr>
      <th>39</th>
      <td>[27.0, 28.0)</td>
      <td>1</td>
      <td>0.180832</td>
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
      <td>27</td>
      <td>4.882459</td>
      <td>4.882459</td>
    </tr>
    <tr>
      <th>1</th>
      <td>[3.0, 4.0)</td>
      <td>72</td>
      <td>13.019892</td>
      <td>17.902351</td>
    </tr>
    <tr>
      <th>2</th>
      <td>[4.0, 5.0)</td>
      <td>82</td>
      <td>14.828210</td>
      <td>32.730561</td>
    </tr>
    <tr>
      <th>3</th>
      <td>[5.0, 6.0)</td>
      <td>91</td>
      <td>16.455696</td>
      <td>49.186257</td>
    </tr>
    <tr>
      <th>4</th>
      <td>[6.0, 7.0)</td>
      <td>66</td>
      <td>11.934901</td>
      <td>61.121157</td>
    </tr>
    <tr>
      <th>5</th>
      <td>[7.0, 8.0)</td>
      <td>56</td>
      <td>10.126582</td>
      <td>71.247740</td>
    </tr>
    <tr>
      <th>6</th>
      <td>[8.0, 9.0)</td>
      <td>40</td>
      <td>7.233273</td>
      <td>78.481013</td>
    </tr>
    <tr>
      <th>7</th>
      <td>[9.0, 10.0)</td>
      <td>28</td>
      <td>5.063291</td>
      <td>83.544304</td>
    </tr>
    <tr>
      <th>8</th>
      <td>[10.0, 11.0)</td>
      <td>17</td>
      <td>3.074141</td>
      <td>86.618445</td>
    </tr>
    <tr>
      <th>9</th>
      <td>[11.0, 12.0)</td>
      <td>18</td>
      <td>3.254973</td>
      <td>89.873418</td>
    </tr>
    <tr>
      <th>10</th>
      <td>[12.0, 13.0)</td>
      <td>10</td>
      <td>1.808318</td>
      <td>91.681736</td>
    </tr>
    <tr>
      <th>11</th>
      <td>[13.0, 14.0)</td>
      <td>7</td>
      <td>1.265823</td>
      <td>92.947559</td>
    </tr>
    <tr>
      <th>12</th>
      <td>[14.0, 15.0)</td>
      <td>6</td>
      <td>1.084991</td>
      <td>94.032550</td>
    </tr>
    <tr>
      <th>13</th>
      <td>[15.0, 16.0)</td>
      <td>7</td>
      <td>1.265823</td>
      <td>95.298373</td>
    </tr>
    <tr>
      <th>14</th>
      <td>[16.0, 17.0)</td>
      <td>4</td>
      <td>0.723327</td>
      <td>96.021700</td>
    </tr>
    <tr>
      <th>15</th>
      <td>[17.0, 18.0)</td>
      <td>5</td>
      <td>0.904159</td>
      <td>96.925859</td>
    </tr>
    <tr>
      <th>16</th>
      <td>[18.0, 19.0)</td>
      <td>3</td>
      <td>0.542495</td>
      <td>97.468354</td>
    </tr>
    <tr>
      <th>17</th>
      <td>[19.0, 20.0)</td>
      <td>3</td>
      <td>0.542495</td>
      <td>98.010850</td>
    </tr>
    <tr>
      <th>18</th>
      <td>[20.0, 21.0)</td>
      <td>1</td>
      <td>0.180832</td>
      <td>98.191682</td>
    </tr>
    <tr>
      <th>19</th>
      <td>[21.0, 22.0)</td>
      <td>3</td>
      <td>0.542495</td>
      <td>98.734177</td>
    </tr>
    <tr>
      <th>20</th>
      <td>[22.0, 23.0)</td>
      <td>1</td>
      <td>0.180832</td>
      <td>98.915009</td>
    </tr>
    <tr>
      <th>21</th>
      <td>[23.0, 24.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>98.915009</td>
    </tr>
    <tr>
      <th>22</th>
      <td>[24.0, 25.0)</td>
      <td>1</td>
      <td>0.180832</td>
      <td>99.095841</td>
    </tr>
    <tr>
      <th>23</th>
      <td>[25.0, 26.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.095841</td>
    </tr>
    <tr>
      <th>24</th>
      <td>[26.0, 27.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.095841</td>
    </tr>
    <tr>
      <th>25</th>
      <td>[27.0, 28.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.095841</td>
    </tr>
    <tr>
      <th>26</th>
      <td>[28.0, 29.0)</td>
      <td>1</td>
      <td>0.180832</td>
      <td>99.276673</td>
    </tr>
    <tr>
      <th>27</th>
      <td>[29.0, 30.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.276673</td>
    </tr>
    <tr>
      <th>28</th>
      <td>[30.0, 31.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.276673</td>
    </tr>
    <tr>
      <th>29</th>
      <td>[31.0, 32.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.276673</td>
    </tr>
    <tr>
      <th>30</th>
      <td>[32.0, 33.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.276673</td>
    </tr>
    <tr>
      <th>31</th>
      <td>[33.0, 34.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.276673</td>
    </tr>
    <tr>
      <th>32</th>
      <td>[34.0, 35.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.276673</td>
    </tr>
    <tr>
      <th>33</th>
      <td>[35.0, 36.0)</td>
      <td>1</td>
      <td>0.180832</td>
      <td>99.457505</td>
    </tr>
    <tr>
      <th>34</th>
      <td>[36.0, 37.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.457505</td>
    </tr>
    <tr>
      <th>35</th>
      <td>[37.0, 38.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.457505</td>
    </tr>
    <tr>
      <th>36</th>
      <td>[38.0, 39.0)</td>
      <td>1</td>
      <td>0.180832</td>
      <td>99.638336</td>
    </tr>
    <tr>
      <th>37</th>
      <td>[39.0, 40.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.638336</td>
    </tr>
    <tr>
      <th>38</th>
      <td>[40.0, 41.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.638336</td>
    </tr>
    <tr>
      <th>39</th>
      <td>[41.0, 42.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.638336</td>
    </tr>
    <tr>
      <th>40</th>
      <td>[42.0, 43.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.638336</td>
    </tr>
    <tr>
      <th>41</th>
      <td>[43.0, 44.0)</td>
      <td>1</td>
      <td>0.180832</td>
      <td>99.819168</td>
    </tr>
    <tr>
      <th>42</th>
      <td>[44.0, 45.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.819168</td>
    </tr>
    <tr>
      <th>43</th>
      <td>[45.0, 46.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.819168</td>
    </tr>
    <tr>
      <th>44</th>
      <td>[46.0, 47.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.819168</td>
    </tr>
    <tr>
      <th>45</th>
      <td>[47.0, 48.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.819168</td>
    </tr>
    <tr>
      <th>46</th>
      <td>[48.0, 49.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.819168</td>
    </tr>
    <tr>
      <th>47</th>
      <td>[49.0, 50.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.819168</td>
    </tr>
    <tr>
      <th>48</th>
      <td>[50.0, 51.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.819168</td>
    </tr>
    <tr>
      <th>49</th>
      <td>[51.0, 52.0)</td>
      <td>1</td>
      <td>0.180832</td>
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
      <td>-2.8748</td>
      <td>1.5915</td>
      <td>241</td>
      <td>43.58</td>
      <td>38.29</td>
      <td>5.29</td>
    </tr>
    <tr>
      <th>1</th>
      <td>±1.0σ</td>
      <td>-5.1080</td>
      <td>3.8247</td>
      <td>415</td>
      <td>75.05</td>
      <td>68.27</td>
      <td>6.78</td>
    </tr>
    <tr>
      <th>2</th>
      <td>±1.5σ</td>
      <td>-7.3411</td>
      <td>6.0578</td>
      <td>488</td>
      <td>88.25</td>
      <td>86.64</td>
      <td>1.61</td>
    </tr>
    <tr>
      <th>3</th>
      <td>±2.0σ</td>
      <td>-9.5743</td>
      <td>8.2910</td>
      <td>522</td>
      <td>94.39</td>
      <td>95.45</td>
      <td>-1.06</td>
    </tr>
    <tr>
      <th>4</th>
      <td>±2.5σ</td>
      <td>-11.8074</td>
      <td>10.5241</td>
      <td>546</td>
      <td>98.73</td>
      <td>98.76</td>
      <td>-0.02</td>
    </tr>
    <tr>
      <th>5</th>
      <td>±3.0σ</td>
      <td>-14.0406</td>
      <td>12.7573</td>
      <td>549</td>
      <td>99.28</td>
      <td>99.73</td>
      <td>-0.45</td>
    </tr>
    <tr>
      <th>6</th>
      <td>±3.5σ</td>
      <td>-16.2737</td>
      <td>14.9904</td>
      <td>549</td>
      <td>99.28</td>
      <td>99.95</td>
      <td>-0.68</td>
    </tr>
    <tr>
      <th>7</th>
      <td>±4.0σ</td>
      <td>-18.5069</td>
      <td>17.2236</td>
      <td>551</td>
      <td>99.64</td>
      <td>99.99</td>
      <td>-0.36</td>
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
      <td>4.8794</td>
      <td>9.7591</td>
      <td>280</td>
      <td>50.63</td>
      <td>38.29</td>
      <td>12.34</td>
    </tr>
    <tr>
      <th>1</th>
      <td>±1.0σ</td>
      <td>2.4395</td>
      <td>12.1989</td>
      <td>492</td>
      <td>88.97</td>
      <td>68.27</td>
      <td>20.70</td>
    </tr>
    <tr>
      <th>2</th>
      <td>±1.5σ</td>
      <td>-0.0003</td>
      <td>14.6388</td>
      <td>518</td>
      <td>93.67</td>
      <td>86.64</td>
      <td>7.03</td>
    </tr>
    <tr>
      <th>3</th>
      <td>±2.0σ</td>
      <td>-2.4402</td>
      <td>17.0786</td>
      <td>531</td>
      <td>96.02</td>
      <td>95.45</td>
      <td>0.57</td>
    </tr>
    <tr>
      <th>4</th>
      <td>±2.5σ</td>
      <td>-4.8800</td>
      <td>19.5184</td>
      <td>541</td>
      <td>97.83</td>
      <td>98.76</td>
      <td>-0.93</td>
    </tr>
    <tr>
      <th>5</th>
      <td>±3.0σ</td>
      <td>-7.3199</td>
      <td>21.9583</td>
      <td>545</td>
      <td>98.55</td>
      <td>99.73</td>
      <td>-1.18</td>
    </tr>
    <tr>
      <th>6</th>
      <td>±3.5σ</td>
      <td>-9.7597</td>
      <td>24.3981</td>
      <td>547</td>
      <td>98.92</td>
      <td>99.95</td>
      <td>-1.04</td>
    </tr>
    <tr>
      <th>7</th>
      <td>±4.0σ</td>
      <td>-12.1995</td>
      <td>26.8380</td>
      <td>548</td>
      <td>99.10</td>
      <td>99.99</td>
      <td>-0.90</td>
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


    
![png](DOR_SP500_Monthly_files/DOR_SP500_Monthly_13_0.png)
    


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
<table id="T_12372">
  <thead>
    <tr>
      <th class="blank level0" >&nbsp;</th>
      <th id="T_12372_level0_col0" class="col_heading level0 col0" >Percentile</th>
      <th id="T_12372_level0_col1" class="col_heading level0 col1" >Close-to-Close (%)</th>
      <th id="T_12372_level0_col2" class="col_heading level0 col2" >Low-to-High (%)</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th id="T_12372_level0_row0" class="row_heading level0 row0" >0</th>
      <td id="T_12372_row0_col0" class="data row0 col0" >P1</td>
      <td id="T_12372_row0_col1" class="data row0 col1" >-9.8079</td>
      <td id="T_12372_row0_col2" class="data row0 col2" >2.3068</td>
    </tr>
    <tr>
      <th id="T_12372_level0_row1" class="row_heading level0 row1" >1</th>
      <td id="T_12372_row1_col0" class="data row1 col0" >P5</td>
      <td id="T_12372_row1_col1" class="data row1 col1" >-6.9317</td>
      <td id="T_12372_row1_col2" class="data row1 col2" >3.0058</td>
    </tr>
    <tr>
      <th id="T_12372_level0_row2" class="row_heading level0 row2" >2</th>
      <td id="T_12372_row2_col0" class="data row2 col0" >P10</td>
      <td id="T_12372_row2_col1" class="data row2 col1" >-5.4561</td>
      <td id="T_12372_row2_col2" class="data row2 col2" >3.5155</td>
    </tr>
    <tr>
      <th id="T_12372_level0_row3" class="row_heading level0 row3" >3</th>
      <td id="T_12372_row3_col0" class="data row3 col0" >P15</td>
      <td id="T_12372_row3_col1" class="data row3 col1" >-4.7421</td>
      <td id="T_12372_row3_col2" class="data row3 col2" >3.8539</td>
    </tr>
    <tr>
      <th id="T_12372_level0_row4" class="row_heading level0 row4" >4</th>
      <td id="T_12372_row4_col0" class="data row4 col0" >P20</td>
      <td id="T_12372_row4_col1" class="data row4 col1" >-3.8521</td>
      <td id="T_12372_row4_col2" class="data row4 col2" >4.1943</td>
    </tr>
    <tr>
      <th id="T_12372_level0_row5" class="row_heading level0 row5" >5</th>
      <td id="T_12372_row5_col0" class="data row5 col0" >P25</td>
      <td id="T_12372_row5_col1" class="data row5 col1" >-3.4535</td>
      <td id="T_12372_row5_col2" class="data row5 col2" >4.5535</td>
    </tr>
    <tr>
      <th id="T_12372_level0_row6" class="row_heading level0 row6" >6</th>
      <td id="T_12372_row6_col0" class="data row6 col0" >P30</td>
      <td id="T_12372_row6_col1" class="data row6 col1" >-2.9275</td>
      <td id="T_12372_row6_col2" class="data row6 col2" >4.7675</td>
    </tr>
    <tr>
      <th id="T_12372_level0_row7" class="row_heading level0 row7" >7</th>
      <td id="T_12372_row7_col0" class="data row7 col0" >P40</td>
      <td id="T_12372_row7_col1" class="data row7 col1" >-1.9292</td>
      <td id="T_12372_row7_col2" class="data row7 col2" >5.4936</td>
    </tr>
    <tr>
      <th id="T_12372_level0_row8" class="row_heading level0 row8" >8</th>
      <td id="T_12372_row8_col0" class="data row8 col0" >P50</td>
      <td id="T_12372_row8_col1" class="data row8 col1" >-1.1939</td>
      <td id="T_12372_row8_col2" class="data row8 col2" >6.0761</td>
    </tr>
    <tr>
      <th id="T_12372_level0_row9" class="row_heading level0 row9" >9</th>
      <td id="T_12372_row9_col0" class="data row9 col0" >P60</td>
      <td id="T_12372_row9_col1" class="data row9 col1" >-0.3137</td>
      <td id="T_12372_row9_col2" class="data row9 col2" >6.9491</td>
    </tr>
    <tr>
      <th id="T_12372_level0_row10" class="row_heading level0 row10" >10</th>
      <td id="T_12372_row10_col0" class="data row10 col0" >P70</td>
      <td id="T_12372_row10_col1" class="data row10 col1" >0.9195</td>
      <td id="T_12372_row10_col2" class="data row10 col2" >7.9155</td>
    </tr>
    <tr>
      <th id="T_12372_level0_row11" class="row_heading level0 row11" >11</th>
      <td id="T_12372_row11_col0" class="data row11 col0" >P75</td>
      <td id="T_12372_row11_col1" class="data row11 col1" >1.6726</td>
      <td id="T_12372_row11_col2" class="data row11 col2" >8.4711</td>
    </tr>
    <tr>
      <th id="T_12372_level0_row12" class="row_heading level0 row12" >12</th>
      <td id="T_12372_row12_col0" class="data row12 col0" >P80</td>
      <td id="T_12372_row12_col1" class="data row12 col1" >2.2417</td>
      <td id="T_12372_row12_col2" class="data row12 col2" >9.1042</td>
    </tr>
    <tr>
      <th id="T_12372_level0_row13" class="row_heading level0 row13" >13</th>
      <td id="T_12372_row13_col0" class="data row13 col0" >P85</td>
      <td id="T_12372_row13_col1" class="data row13 col1" >3.2130</td>
      <td id="T_12372_row13_col2" class="data row13 col2" >10.3263</td>
    </tr>
    <tr>
      <th id="T_12372_level0_row14" class="row_heading level0 row14" >14</th>
      <td id="T_12372_row14_col0" class="data row14 col0" >P90</td>
      <td id="T_12372_row14_col1" class="data row14 col1" >4.9075</td>
      <td id="T_12372_row14_col2" class="data row14 col2" >12.0225</td>
    </tr>
    <tr>
      <th id="T_12372_level0_row15" class="row_heading level0 row15" >15</th>
      <td id="T_12372_row15_col0" class="data row15 col0" >P95</td>
      <td id="T_12372_row15_col1" class="data row15 col1" >7.3346</td>
      <td id="T_12372_row15_col2" class="data row15 col2" >15.8278</td>
    </tr>
    <tr>
      <th id="T_12372_level0_row16" class="row_heading level0 row16" >16</th>
      <td id="T_12372_row16_col0" class="data row16 col0" >P99</td>
      <td id="T_12372_row16_col1" class="data row16 col1" >11.8216</td>
      <td id="T_12372_row16_col2" class="data row16 col2" >23.5579</td>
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


    
![png](DOR_SP500_Monthly_files/DOR_SP500_Monthly_16_0.png)
    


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


    
![png](DOR_SP500_Monthly_files/DOR_SP500_Monthly_18_0.png)
    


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


    
![png](DOR_SP500_Monthly_files/DOR_SP500_Monthly_20_0.png)
    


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


    
![png](DOR_SP500_Monthly_files/DOR_SP500_Monthly_22_0.png)
    


    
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
      <td>-0.0436</td>
      <td>4.1851</td>
      <td>-0.8467</td>
    </tr>
    <tr>
      <th>Feb</th>
      <td>-0.6128</td>
      <td>4.6427</td>
      <td>-1.5836</td>
    </tr>
    <tr>
      <th>Mar</th>
      <td>-1.3758</td>
      <td>3.9068</td>
      <td>-1.0379</td>
    </tr>
    <tr>
      <th>Apr</th>
      <td>-0.9078</td>
      <td>3.6873</td>
      <td>-1.1573</td>
    </tr>
    <tr>
      <th>May</th>
      <td>-0.3567</td>
      <td>3.6899</td>
      <td>-0.4539</td>
    </tr>
    <tr>
      <th>Jun</th>
      <td>-1.0996</td>
      <td>3.8137</td>
      <td>-1.3701</td>
    </tr>
    <tr>
      <th>Jul</th>
      <td>0.0941</td>
      <td>5.0054</td>
      <td>-0.8497</td>
    </tr>
    <tr>
      <th>Aug</th>
      <td>1.0289</td>
      <td>4.6791</td>
      <td>0.2202</td>
    </tr>
    <tr>
      <th>Sep</th>
      <td>-0.8438</td>
      <td>6.5820</td>
      <td>-1.7961</td>
    </tr>
    <tr>
      <th>Oct</th>
      <td>-1.8604</td>
      <td>4.3551</td>
      <td>-2.3643</td>
    </tr>
    <tr>
      <th>Nov</th>
      <td>-1.0683</td>
      <td>3.5518</td>
      <td>-1.3467</td>
    </tr>
    <tr>
      <th>Dec</th>
      <td>-0.6669</td>
      <td>4.4625</td>
      <td>-1.5268</td>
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
      <td>7.6945</td>
      <td>3.7221</td>
      <td>7.3592</td>
    </tr>
    <tr>
      <th>Feb</th>
      <td>6.8283</td>
      <td>3.5552</td>
      <td>5.9205</td>
    </tr>
    <tr>
      <th>Mar</th>
      <td>8.3146</td>
      <td>7.0085</td>
      <td>6.7392</td>
    </tr>
    <tr>
      <th>Apr</th>
      <td>7.0250</td>
      <td>4.1732</td>
      <td>5.7139</td>
    </tr>
    <tr>
      <th>May</th>
      <td>6.5443</td>
      <td>2.6466</td>
      <td>6.4954</td>
    </tr>
    <tr>
      <th>Jun</th>
      <td>6.0589</td>
      <td>2.6150</td>
      <td>5.6697</td>
    </tr>
    <tr>
      <th>Jul</th>
      <td>6.6301</td>
      <td>4.0897</td>
      <td>5.6290</td>
    </tr>
    <tr>
      <th>Aug</th>
      <td>7.6289</td>
      <td>4.3100</td>
      <td>6.1530</td>
    </tr>
    <tr>
      <th>Sep</th>
      <td>7.3996</td>
      <td>4.3875</td>
      <td>6.8530</td>
    </tr>
    <tr>
      <th>Oct</th>
      <td>9.7788</td>
      <td>8.9266</td>
      <td>7.0675</td>
    </tr>
    <tr>
      <th>Nov</th>
      <td>7.5356</td>
      <td>5.0678</td>
      <td>6.6232</td>
    </tr>
    <tr>
      <th>Dec</th>
      <td>6.3839</td>
      <td>3.6797</td>
      <td>5.5937</td>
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


    
![png](DOR_SP500_Monthly_files/DOR_SP500_Monthly_24_0.png)
    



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
      <th>1980</th>
      <td>-0.8430</td>
      <td>5.4902</td>
      <td>10.3344</td>
      <td>9.0757</td>
      <td>12</td>
    </tr>
    <tr>
      <th>1981</th>
      <td>0.6695</td>
      <td>3.5496</td>
      <td>7.0764</td>
      <td>6.2426</td>
      <td>12</td>
    </tr>
    <tr>
      <th>1982</th>
      <td>-1.4272</td>
      <td>5.1892</td>
      <td>9.4545</td>
      <td>8.2498</td>
      <td>12</td>
    </tr>
    <tr>
      <th>1983</th>
      <td>-0.9381</td>
      <td>2.7937</td>
      <td>5.7592</td>
      <td>5.3525</td>
      <td>12</td>
    </tr>
    <tr>
      <th>1984</th>
      <td>-0.6973</td>
      <td>4.3204</td>
      <td>6.3023</td>
      <td>5.7522</td>
      <td>12</td>
    </tr>
    <tr>
      <th>1985</th>
      <td>-1.3224</td>
      <td>2.9403</td>
      <td>5.3308</td>
      <td>4.7734</td>
      <td>12</td>
    </tr>
    <tr>
      <th>1986</th>
      <td>-1.9599</td>
      <td>6.0009</td>
      <td>7.5324</td>
      <td>7.6796</td>
      <td>12</td>
    </tr>
    <tr>
      <th>1987</th>
      <td>0.9019</td>
      <td>9.5008</td>
      <td>12.9592</td>
      <td>7.9804</td>
      <td>12</td>
    </tr>
    <tr>
      <th>1988</th>
      <td>-1.1596</td>
      <td>3.2661</td>
      <td>6.4222</td>
      <td>6.5681</td>
      <td>12</td>
    </tr>
    <tr>
      <th>1989</th>
      <td>-0.7636</td>
      <td>4.0225</td>
      <td>5.9031</td>
      <td>4.8611</td>
      <td>12</td>
    </tr>
    <tr>
      <th>1990</th>
      <td>-0.2529</td>
      <td>5.0178</td>
      <td>7.8036</td>
      <td>6.5301</td>
      <td>12</td>
    </tr>
    <tr>
      <th>1991</th>
      <td>-1.3372</td>
      <td>4.4258</td>
      <td>6.8102</td>
      <td>6.0042</td>
      <td>12</td>
    </tr>
    <tr>
      <th>1992</th>
      <td>-0.5701</td>
      <td>1.9966</td>
      <td>3.8619</td>
      <td>3.6050</td>
      <td>12</td>
    </tr>
    <tr>
      <th>1993</th>
      <td>-0.7579</td>
      <td>1.8190</td>
      <td>3.4155</td>
      <td>3.4018</td>
      <td>12</td>
    </tr>
    <tr>
      <th>1994</th>
      <td>0.2377</td>
      <td>3.0242</td>
      <td>4.7778</td>
      <td>4.2296</td>
      <td>12</td>
    </tr>
    <tr>
      <th>1995</th>
      <td>-2.4723</td>
      <td>1.4438</td>
      <td>3.9341</td>
      <td>4.0940</td>
      <td>12</td>
    </tr>
    <tr>
      <th>1996</th>
      <td>-1.7010</td>
      <td>3.2668</td>
      <td>6.3235</td>
      <td>5.7504</td>
      <td>12</td>
    </tr>
    <tr>
      <th>1997</th>
      <td>-1.7337</td>
      <td>4.3902</td>
      <td>8.2216</td>
      <td>7.6576</td>
      <td>12</td>
    </tr>
    <tr>
      <th>1998</th>
      <td>-2.0028</td>
      <td>6.7034</td>
      <td>9.6747</td>
      <td>8.2814</td>
      <td>12</td>
    </tr>
    <tr>
      <th>1999</th>
      <td>-0.6365</td>
      <td>4.0845</td>
      <td>7.5710</td>
      <td>7.2059</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2000</th>
      <td>0.2794</td>
      <td>4.8283</td>
      <td>9.7388</td>
      <td>9.2492</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2001</th>
      <td>1.7377</td>
      <td>5.6758</td>
      <td>10.8742</td>
      <td>8.7732</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2002</th>
      <td>2.5156</td>
      <td>6.1355</td>
      <td>11.7407</td>
      <td>9.2841</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2003</th>
      <td>-2.2625</td>
      <td>2.7655</td>
      <td>6.9609</td>
      <td>5.6492</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2004</th>
      <td>-0.3374</td>
      <td>2.2598</td>
      <td>4.4564</td>
      <td>4.5837</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2005</th>
      <td>-0.6463</td>
      <td>2.1256</td>
      <td>4.2430</td>
      <td>4.6551</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2006</th>
      <td>-0.9546</td>
      <td>1.5859</td>
      <td>4.1295</td>
      <td>3.7127</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2007</th>
      <td>0.4056</td>
      <td>3.3773</td>
      <td>6.0314</td>
      <td>5.7869</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2008</th>
      <td>4.5712</td>
      <td>7.0136</td>
      <td>14.1381</td>
      <td>9.2758</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2009</th>
      <td>-2.0065</td>
      <td>5.9287</td>
      <td>11.6558</td>
      <td>8.5399</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2010</th>
      <td>-1.3607</td>
      <td>5.3665</td>
      <td>8.0913</td>
      <td>7.0871</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2011</th>
      <td>-0.0688</td>
      <td>4.6356</td>
      <td>8.4827</td>
      <td>6.2011</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2012</th>
      <td>-1.0517</td>
      <td>3.1550</td>
      <td>5.8488</td>
      <td>5.4342</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2013</th>
      <td>-1.4017</td>
      <td>2.8235</td>
      <td>5.3603</td>
      <td>5.4441</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2014</th>
      <td>-0.9119</td>
      <td>2.3463</td>
      <td>4.9285</td>
      <td>4.1325</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2015</th>
      <td>0.3232</td>
      <td>4.2111</td>
      <td>6.2977</td>
      <td>5.0142</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2016</th>
      <td>-1.3129</td>
      <td>2.1957</td>
      <td>5.7012</td>
      <td>4.6778</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2017</th>
      <td>-1.7643</td>
      <td>1.5445</td>
      <td>3.1728</td>
      <td>3.0890</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2018</th>
      <td>0.4707</td>
      <td>4.9413</td>
      <td>8.1922</td>
      <td>6.8866</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2019</th>
      <td>-1.4080</td>
      <td>3.5350</td>
      <td>6.1633</td>
      <td>5.5110</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2020</th>
      <td>-0.8046</td>
      <td>8.0021</td>
      <td>13.7337</td>
      <td>10.5387</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2021</th>
      <td>-1.5914</td>
      <td>3.8203</td>
      <td>5.8338</td>
      <td>5.7080</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2022</th>
      <td>1.0613</td>
      <td>6.8048</td>
      <td>12.3042</td>
      <td>11.9006</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2023</th>
      <td>-1.3911</td>
      <td>3.9385</td>
      <td>6.4968</td>
      <td>6.6635</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2024</th>
      <td>-1.7564</td>
      <td>3.1002</td>
      <td>6.0837</td>
      <td>5.6524</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2025</th>
      <td>-1.1111</td>
      <td>3.0255</td>
      <td>6.8805</td>
      <td>5.8331</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2026</th>
      <td>-0.3073</td>
      <td>NaN</td>
      <td>3.4205</td>
      <td>3.4205</td>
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


    
![png](DOR_SP500_Monthly_files/DOR_SP500_Monthly_26_0.png)
    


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

    Períodos más allá de ±2σ:  31  (esperado Normal: 25)
    Períodos más allá de ±3σ:  4  (esperado Normal: 1)
    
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
      <td>1987-09-30</td>
      <td>321.830</td>
      <td>27.816831</td>
    </tr>
    <tr>
      <th>1</th>
      <td>2008-09-30</td>
      <td>1164.740</td>
      <td>20.231226</td>
    </tr>
    <tr>
      <th>2</th>
      <td>1998-07-31</td>
      <td>1120.670</td>
      <td>17.068151</td>
    </tr>
    <tr>
      <th>3</th>
      <td>2020-02-29</td>
      <td>2972.052</td>
      <td>16.503133</td>
    </tr>
    <tr>
      <th>4</th>
      <td>2002-08-31</td>
      <td>916.070</td>
      <td>12.362624</td>
    </tr>
    <tr>
      <th>5</th>
      <td>2009-01-31</td>
      <td>825.880</td>
      <td>12.350869</td>
    </tr>
    <tr>
      <th>6</th>
      <td>1980-02-29</td>
      <td>113.660</td>
      <td>11.333137</td>
    </tr>
    <tr>
      <th>7</th>
      <td>1990-07-31</td>
      <td>356.150</td>
      <td>10.413566</td>
    </tr>
    <tr>
      <th>8</th>
      <td>2018-11-30</td>
      <td>2763.070</td>
      <td>10.189147</td>
    </tr>
    <tr>
      <th>9</th>
      <td>2001-01-31</td>
      <td>1366.010</td>
      <td>10.167427</td>
    </tr>
    <tr>
      <th>10</th>
      <td>2008-08-31</td>
      <td>1282.830</td>
      <td>10.138743</td>
    </tr>
    <tr>
      <th>11</th>
      <td>2022-03-31</td>
      <td>4547.636</td>
      <td>9.686281</td>
    </tr>
    <tr>
      <th>12</th>
      <td>2022-05-31</td>
      <td>4149.245</td>
      <td>9.555767</td>
    </tr>
    <tr>
      <th>13</th>
      <td>2008-05-31</td>
      <td>1400.380</td>
      <td>9.404688</td>
    </tr>
    <tr>
      <th>14</th>
      <td>2008-12-31</td>
      <td>903.250</td>
      <td>9.368189</td>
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
      <td>1986-12-31</td>
      <td>242.170</td>
      <td>-11.642586</td>
    </tr>
    <tr>
      <th>1</th>
      <td>2020-03-31</td>
      <td>2551.049</td>
      <td>-11.494282</td>
    </tr>
    <tr>
      <th>2</th>
      <td>1982-07-31</td>
      <td>107.090</td>
      <td>-10.392436</td>
    </tr>
    <tr>
      <th>3</th>
      <td>1991-11-30</td>
      <td>375.220</td>
      <td>-10.038601</td>
    </tr>
    <tr>
      <th>4</th>
      <td>1982-09-30</td>
      <td>120.420</td>
      <td>-9.946156</td>
    </tr>
    <tr>
      <th>5</th>
      <td>2020-10-31</td>
      <td>3279.754</td>
      <td>-9.897908</td>
    </tr>
    <tr>
      <th>6</th>
      <td>2011-09-30</td>
      <td>1131.420</td>
      <td>-9.724727</td>
    </tr>
    <tr>
      <th>7</th>
      <td>1984-07-31</td>
      <td>150.660</td>
      <td>-9.611231</td>
    </tr>
    <tr>
      <th>8</th>
      <td>1980-10-31</td>
      <td>127.470</td>
      <td>-9.286934</td>
    </tr>
    <tr>
      <th>9</th>
      <td>2000-02-29</td>
      <td>1366.420</td>
      <td>-8.819015</td>
    </tr>
    <tr>
      <th>10</th>
      <td>2009-03-31</td>
      <td>797.870</td>
      <td>-8.586061</td>
    </tr>
    <tr>
      <th>11</th>
      <td>1990-04-30</td>
      <td>330.800</td>
      <td>-8.423996</td>
    </tr>
    <tr>
      <th>12</th>
      <td>2023-10-31</td>
      <td>4182.707</td>
      <td>-8.354179</td>
    </tr>
    <tr>
      <th>13</th>
      <td>1989-06-30</td>
      <td>317.980</td>
      <td>-8.119510</td>
    </tr>
    <tr>
      <th>14</th>
      <td>2010-08-31</td>
      <td>1049.330</td>
      <td>-8.050298</td>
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
      <td>1987-10-31</td>
      <td>328.940</td>
      <td>216.460</td>
      <td>51.963411</td>
    </tr>
    <tr>
      <th>1</th>
      <td>2020-03-31</td>
      <td>3137.546</td>
      <td>2184.237</td>
      <td>43.644943</td>
    </tr>
    <tr>
      <th>2</th>
      <td>2008-10-31</td>
      <td>1167.030</td>
      <td>839.800</td>
      <td>38.965230</td>
    </tr>
    <tr>
      <th>3</th>
      <td>2008-11-30</td>
      <td>1007.510</td>
      <td>741.020</td>
      <td>35.962592</td>
    </tr>
    <tr>
      <th>4</th>
      <td>2002-07-31</td>
      <td>994.460</td>
      <td>775.680</td>
      <td>28.204930</td>
    </tr>
    <tr>
      <th>5</th>
      <td>2009-03-31</td>
      <td>832.980</td>
      <td>666.790</td>
      <td>24.923889</td>
    </tr>
    <tr>
      <th>6</th>
      <td>2001-09-30</td>
      <td>1155.400</td>
      <td>944.750</td>
      <td>22.296904</td>
    </tr>
    <tr>
      <th>7</th>
      <td>2020-04-30</td>
      <td>2972.355</td>
      <td>2436.500</td>
      <td>21.992818</td>
    </tr>
    <tr>
      <th>8</th>
      <td>2018-12-31</td>
      <td>2812.870</td>
      <td>2314.769</td>
      <td>21.518389</td>
    </tr>
    <tr>
      <th>9</th>
      <td>1980-03-31</td>
      <td>114.340</td>
      <td>94.230</td>
      <td>21.341399</td>
    </tr>
    <tr>
      <th>10</th>
      <td>2011-10-31</td>
      <td>1292.660</td>
      <td>1074.770</td>
      <td>20.273175</td>
    </tr>
    <tr>
      <th>11</th>
      <td>1998-10-31</td>
      <td>1103.780</td>
      <td>923.320</td>
      <td>19.544687</td>
    </tr>
    <tr>
      <th>12</th>
      <td>2009-02-28</td>
      <td>875.010</td>
      <td>734.520</td>
      <td>19.126777</td>
    </tr>
    <tr>
      <th>13</th>
      <td>2020-02-29</td>
      <td>3396.855</td>
      <td>2853.437</td>
      <td>19.044331</td>
    </tr>
    <tr>
      <th>14</th>
      <td>2025-04-30</td>
      <td>5717.169</td>
      <td>4805.763</td>
      <td>18.964855</td>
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


    
![png](DOR_SP500_Monthly_files/DOR_SP500_Monthly_30_0.png)
    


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
    ║  Período:  1980-01-31 → 2026-01-31
    ║  Total velas:  553
    ╠══════════════════════════════════════════════════════════════╣
    ║  Close-to-Close:  μ = -0.6416%  |  σ = 4.4663%
    ║    ±1σ range: [-5.11%, 3.82%]
    ║    ±2σ range: [-9.57%, 8.29%]
    ║    Kurtosis: 4.13  (>0 = fat tails)
    ║    Skew:     1.1515
    ╠══════════════════════════════════════════════════════════════╣
    ║  Low-to-High:  μ = 7.3192%  |  σ = 4.8797%
    ║    Median:  6.0761%
    ║    P90:     12.0225%
    ║    P95:     15.8278%
    ║    P99:     23.5579%
    ╚══════════════════════════════════════════════════════════════╝
    
