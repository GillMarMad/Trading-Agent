# DOR Analysis — Daily
**Distribution of Returns (Distribución de Retornos)**

Two core analyses:
1. **Close-to-Close (C2C):** cambio diario en returns del cierre al cierre siguiente
2. **Low-to-High (L2H):** rango intradía en returns (high - low)

---


```python
# ============================================================
# CONFIGURACIÓN — Modificar solo esta celda para otro activo
# ============================================================
ASSET_NAME   = 'EUR/USD'                       # Nombre para títulos y gráficos
PAIR         = 'EUR-USD'                       # Par para Dukascopy API
SIDE         = 'BID'                           # BID o ASK
CSV_PATH     = '../../data/EURUSD/EURUSDDaily.csv'  # Ruta al CSV daily
BIN_SIZE     = 0.25                            # Tamaño de bin para intervalos (% returns)
HIST_BINS    = 150                             # Cantidad de bins para histogramas
# Rolling windows (en períodos del timeframe)
ROLLING_FAST   = 20
ROLLING_MED    = 60
ROLLING_SLOW   = 252
TIMEFRAME_LABEL = 'Daily'
```


```python
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join('..', '..')))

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
df_existing = pd.read_csv(CSV_PATH, parse_dates=['date'])
df_existing.sort_values('date', inplace=True)
last_date = df_existing['date'].max()
last_year = last_date.year
current_year = pd.Timestamp.now().year

print(f"CSV existente: {df_existing['date'].min().date()} → {last_date.date()}  ({len(df_existing):,} registros)")

dl = DukascopyDownloader()
df_new = dl.get_candles(PAIR, last_year, current_year, side=SIDE)
df_new = df_new[df_new['date'] > last_date]

if len(df_new) > 0:
    df_all = pd.concat([df_existing, df_new], ignore_index=True)
    df_all.sort_values('date', inplace=True)
    df_all.drop_duplicates(subset='date', keep='last', inplace=True)
    df_all.reset_index(drop=True, inplace=True)
    dl.to_csv(df_all, CSV_PATH)
    print(f"Actualizados {len(df_new)} registros nuevos.")
    print(f"CSV actualizado: {df_all['date'].min().date()} → {df_all['date'].max().date()}  ({len(df_all):,} registros)")
else:
    df_all = df_existing
    print("CSV ya está al día, sin registros nuevos.")

df = df_all.copy()
df['c2c_returns'] = 100*(df['close'] - df['close'].shift(-1)) / df['close'].shift(-1)
df['l2h_returns'] = 100*(df['high'] - df['low']) / df['low']
df.dropna(subset=['c2c_returns'], inplace=True)

print(f"\nPeríodo de análisis: {df['date'].min().date()} → {df['date'].max().date()}")
print(f"Registros: {len(df):,}")
df[['date','open','high','low','close','c2c_returns','l2h_returns']].head(10)
```

    CSV existente: 2015-01-01 → 2026-02-10  (3,475 registros)
    https://jetta.dukascopy.com/v1/candles/day/EUR-USD/BID
    CSV ya está al día, sin registros nuevos.
    
    Período de análisis: 2015-01-01 → 2026-02-09
    Registros: 3,474
    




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
      <td>2015-01-01</td>
      <td>1.21038</td>
      <td>1.21073</td>
      <td>1.20783</td>
      <td>1.20869</td>
      <td>0.709899</td>
      <td>0.240100</td>
    </tr>
    <tr>
      <th>1</th>
      <td>2015-01-02</td>
      <td>1.20871</td>
      <td>1.20890</td>
      <td>1.20004</td>
      <td>1.20017</td>
      <td>0.458696</td>
      <td>0.738309</td>
    </tr>
    <tr>
      <th>2</th>
      <td>2015-01-04</td>
      <td>1.19495</td>
      <td>1.19537</td>
      <td>1.18677</td>
      <td>1.19469</td>
      <td>0.079582</td>
      <td>0.724656</td>
    </tr>
    <tr>
      <th>3</th>
      <td>2015-01-05</td>
      <td>1.19469</td>
      <td>1.19762</td>
      <td>1.18872</td>
      <td>1.19374</td>
      <td>0.549182</td>
      <td>0.748704</td>
    </tr>
    <tr>
      <th>4</th>
      <td>2015-01-06</td>
      <td>1.19374</td>
      <td>1.19687</td>
      <td>1.18461</td>
      <td>1.18722</td>
      <td>0.325342</td>
      <td>1.034940</td>
    </tr>
    <tr>
      <th>5</th>
      <td>2015-01-07</td>
      <td>1.18722</td>
      <td>1.18966</td>
      <td>1.18022</td>
      <td>1.18337</td>
      <td>0.353630</td>
      <td>0.799851</td>
    </tr>
    <tr>
      <th>6</th>
      <td>2015-01-08</td>
      <td>1.18337</td>
      <td>1.18475</td>
      <td>1.17543</td>
      <td>1.17920</td>
      <td>-0.410452</td>
      <td>0.792901</td>
    </tr>
    <tr>
      <th>7</th>
      <td>2015-01-09</td>
      <td>1.17920</td>
      <td>1.18460</td>
      <td>1.17629</td>
      <td>1.18406</td>
      <td>-0.245162</td>
      <td>0.706458</td>
    </tr>
    <tr>
      <th>8</th>
      <td>2015-01-11</td>
      <td>1.18452</td>
      <td>1.18699</td>
      <td>1.18450</td>
      <td>1.18697</td>
      <td>0.320323</td>
      <td>0.210215</td>
    </tr>
    <tr>
      <th>9</th>
      <td>2015-01-12</td>
      <td>1.18697</td>
      <td>1.18708</td>
      <td>1.17861</td>
      <td>1.18318</td>
      <td>0.465314</td>
      <td>0.718643</td>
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

    === EUR/USD Daily ===
    




<style type="text/css">
</style>
<table id="T_727a0">
  <thead>
    <tr>
      <th class="blank level0" >&nbsp;</th>
      <th id="T_727a0_level0_col0" class="col_heading level0 col0" >Close-to-Close (returns)</th>
      <th id="T_727a0_level0_col1" class="col_heading level0 col1" >Low-to-High (returns)</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th id="T_727a0_level0_row0" class="row_heading level0 row0" >Mean</th>
      <td id="T_727a0_row0_col0" class="data row0 col0" >0.0015</td>
      <td id="T_727a0_row0_col1" class="data row0 col1" >0.6383</td>
    </tr>
    <tr>
      <th id="T_727a0_level0_row1" class="row_heading level0 row1" >Standard Error</th>
      <td id="T_727a0_row1_col0" class="data row1 col0" >0.0077</td>
      <td id="T_727a0_row1_col1" class="data row1 col1" >0.0072</td>
    </tr>
    <tr>
      <th id="T_727a0_level0_row2" class="row_heading level0 row2" >Median</th>
      <td id="T_727a0_row2_col0" class="data row2 col0" >-0.0031</td>
      <td id="T_727a0_row2_col1" class="data row2 col1" >0.5822</td>
    </tr>
    <tr>
      <th id="T_727a0_level0_row3" class="row_heading level0 row3" >Mode</th>
      <td id="T_727a0_row3_col0" class="data row3 col0" >0.0000</td>
      <td id="T_727a0_row3_col1" class="data row3 col1" >0.5000</td>
    </tr>
    <tr>
      <th id="T_727a0_level0_row4" class="row_heading level0 row4" >Standard Deviation</th>
      <td id="T_727a0_row4_col0" class="data row4 col0" >0.4519</td>
      <td id="T_727a0_row4_col1" class="data row4 col1" >0.4239</td>
    </tr>
    <tr>
      <th id="T_727a0_level0_row5" class="row_heading level0 row5" >Sample Variance</th>
      <td id="T_727a0_row5_col0" class="data row5 col0" >0.2042</td>
      <td id="T_727a0_row5_col1" class="data row5 col1" >0.1797</td>
    </tr>
    <tr>
      <th id="T_727a0_level0_row6" class="row_heading level0 row6" >Kurtosis</th>
      <td id="T_727a0_row6_col0" class="data row6 col0" >3.5269</td>
      <td id="T_727a0_row6_col1" class="data row6 col1" >8.2154</td>
    </tr>
    <tr>
      <th id="T_727a0_level0_row7" class="row_heading level0 row7" >Skew</th>
      <td id="T_727a0_row7_col0" class="data row7 col0" >-0.0666</td>
      <td id="T_727a0_row7_col1" class="data row7 col1" >1.8876</td>
    </tr>
    <tr>
      <th id="T_727a0_level0_row8" class="row_heading level0 row8" >Range</th>
      <td id="T_727a0_row8_col0" class="data row8 col0" >5.5347</td>
      <td id="T_727a0_row8_col1" class="data row8 col1" >4.3279</td>
    </tr>
    <tr>
      <th id="T_727a0_level0_row9" class="row_heading level0 row9" >Min</th>
      <td id="T_727a0_row9_col0" class="data row9 col0" >-2.8147</td>
      <td id="T_727a0_row9_col1" class="data row9 col1" >0.0363</td>
    </tr>
    <tr>
      <th id="T_727a0_level0_row10" class="row_heading level0 row10" >Max</th>
      <td id="T_727a0_row10_col0" class="data row10 col0" >2.7200</td>
      <td id="T_727a0_row10_col1" class="data row10 col1" >4.3642</td>
    </tr>
    <tr>
      <th id="T_727a0_level0_row11" class="row_heading level0 row11" >Sum</th>
      <td id="T_727a0_row11_col0" class="data row11 col0" >5.2094</td>
      <td id="T_727a0_row11_col1" class="data row11 col1" >2,217.5550</td>
    </tr>
    <tr>
      <th id="T_727a0_level0_row12" class="row_heading level0 row12" >Count</th>
      <td id="T_727a0_row12_col0" class="data row12 col0" >3,474.0000</td>
      <td id="T_727a0_row12_col1" class="data row12 col1" >3,474.0000</td>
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


    
![png](DOR_EURUSD_Daily_files/DOR_EURUSD_Daily_8_0.png)
    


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

    === Close-to-Close — Intervalos de 0.25% returns ===
    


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
      <td>[-3.0, -2.75)</td>
      <td>1</td>
      <td>0.028785</td>
      <td>0.028785</td>
    </tr>
    <tr>
      <th>1</th>
      <td>[-2.75, -2.5)</td>
      <td>1</td>
      <td>0.028785</td>
      <td>0.057571</td>
    </tr>
    <tr>
      <th>2</th>
      <td>[-2.5, -2.25)</td>
      <td>1</td>
      <td>0.028785</td>
      <td>0.086356</td>
    </tr>
    <tr>
      <th>3</th>
      <td>[-2.25, -2.0)</td>
      <td>3</td>
      <td>0.086356</td>
      <td>0.172712</td>
    </tr>
    <tr>
      <th>4</th>
      <td>[-2.0, -1.75)</td>
      <td>3</td>
      <td>0.086356</td>
      <td>0.259067</td>
    </tr>
    <tr>
      <th>5</th>
      <td>[-1.75, -1.5)</td>
      <td>9</td>
      <td>0.259067</td>
      <td>0.518135</td>
    </tr>
    <tr>
      <th>6</th>
      <td>[-1.5, -1.25)</td>
      <td>19</td>
      <td>0.546920</td>
      <td>1.065055</td>
    </tr>
    <tr>
      <th>7</th>
      <td>[-1.25, -1.0)</td>
      <td>37</td>
      <td>1.065055</td>
      <td>2.130109</td>
    </tr>
    <tr>
      <th>8</th>
      <td>[-1.0, -0.75)</td>
      <td>90</td>
      <td>2.590674</td>
      <td>4.720783</td>
    </tr>
    <tr>
      <th>9</th>
      <td>[-0.75, -0.5)</td>
      <td>198</td>
      <td>5.699482</td>
      <td>10.420265</td>
    </tr>
    <tr>
      <th>10</th>
      <td>[-0.5, -0.25)</td>
      <td>432</td>
      <td>12.435233</td>
      <td>22.855498</td>
    </tr>
    <tr>
      <th>11</th>
      <td>[-0.25, 0.0)</td>
      <td>961</td>
      <td>27.662637</td>
      <td>50.518135</td>
    </tr>
    <tr>
      <th>12</th>
      <td>[0.0, 0.25)</td>
      <td>889</td>
      <td>25.590098</td>
      <td>76.108233</td>
    </tr>
    <tr>
      <th>13</th>
      <td>[0.25, 0.5)</td>
      <td>454</td>
      <td>13.068509</td>
      <td>89.176742</td>
    </tr>
    <tr>
      <th>14</th>
      <td>[0.5, 0.75)</td>
      <td>226</td>
      <td>6.505469</td>
      <td>95.682211</td>
    </tr>
    <tr>
      <th>15</th>
      <td>[0.75, 1.0)</td>
      <td>92</td>
      <td>2.648244</td>
      <td>98.330455</td>
    </tr>
    <tr>
      <th>16</th>
      <td>[1.0, 1.25)</td>
      <td>22</td>
      <td>0.633276</td>
      <td>98.963731</td>
    </tr>
    <tr>
      <th>17</th>
      <td>[1.25, 1.5)</td>
      <td>19</td>
      <td>0.546920</td>
      <td>99.510651</td>
    </tr>
    <tr>
      <th>18</th>
      <td>[1.5, 1.75)</td>
      <td>10</td>
      <td>0.287853</td>
      <td>99.798503</td>
    </tr>
    <tr>
      <th>19</th>
      <td>[1.75, 2.0)</td>
      <td>2</td>
      <td>0.057571</td>
      <td>99.856074</td>
    </tr>
    <tr>
      <th>20</th>
      <td>[2.0, 2.25)</td>
      <td>2</td>
      <td>0.057571</td>
      <td>99.913644</td>
    </tr>
    <tr>
      <th>21</th>
      <td>[2.25, 2.5)</td>
      <td>2</td>
      <td>0.057571</td>
      <td>99.971215</td>
    </tr>
    <tr>
      <th>22</th>
      <td>[2.5, 2.75)</td>
      <td>1</td>
      <td>0.028785</td>
      <td>100.000000</td>
    </tr>
  </tbody>
</table>
</div>


    
    === Low-to-High — Intervalos de 0.25% returns ===
    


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
      <td>[0.0, 0.25)</td>
      <td>555</td>
      <td>15.975820</td>
      <td>15.975820</td>
    </tr>
    <tr>
      <th>1</th>
      <td>[0.25, 0.5)</td>
      <td>829</td>
      <td>23.862982</td>
      <td>39.838803</td>
    </tr>
    <tr>
      <th>2</th>
      <td>[0.5, 0.75)</td>
      <td>1004</td>
      <td>28.900403</td>
      <td>68.739206</td>
    </tr>
    <tr>
      <th>3</th>
      <td>[0.75, 1.0)</td>
      <td>583</td>
      <td>16.781808</td>
      <td>85.521013</td>
    </tr>
    <tr>
      <th>4</th>
      <td>[1.0, 1.25)</td>
      <td>260</td>
      <td>7.484168</td>
      <td>93.005181</td>
    </tr>
    <tr>
      <th>5</th>
      <td>[1.25, 1.5)</td>
      <td>112</td>
      <td>3.223949</td>
      <td>96.229131</td>
    </tr>
    <tr>
      <th>6</th>
      <td>[1.5, 1.75)</td>
      <td>57</td>
      <td>1.640760</td>
      <td>97.869891</td>
    </tr>
    <tr>
      <th>7</th>
      <td>[1.75, 2.0)</td>
      <td>34</td>
      <td>0.978699</td>
      <td>98.848590</td>
    </tr>
    <tr>
      <th>8</th>
      <td>[2.0, 2.25)</td>
      <td>13</td>
      <td>0.374208</td>
      <td>99.222798</td>
    </tr>
    <tr>
      <th>9</th>
      <td>[2.25, 2.5)</td>
      <td>10</td>
      <td>0.287853</td>
      <td>99.510651</td>
    </tr>
    <tr>
      <th>10</th>
      <td>[2.5, 2.75)</td>
      <td>5</td>
      <td>0.143926</td>
      <td>99.654577</td>
    </tr>
    <tr>
      <th>11</th>
      <td>[2.75, 3.0)</td>
      <td>6</td>
      <td>0.172712</td>
      <td>99.827288</td>
    </tr>
    <tr>
      <th>12</th>
      <td>[3.0, 3.25)</td>
      <td>1</td>
      <td>0.028785</td>
      <td>99.856074</td>
    </tr>
    <tr>
      <th>13</th>
      <td>[3.25, 3.5)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.856074</td>
    </tr>
    <tr>
      <th>14</th>
      <td>[3.5, 3.75)</td>
      <td>2</td>
      <td>0.057571</td>
      <td>99.913644</td>
    </tr>
    <tr>
      <th>15</th>
      <td>[3.75, 4.0)</td>
      <td>1</td>
      <td>0.028785</td>
      <td>99.942429</td>
    </tr>
    <tr>
      <th>16</th>
      <td>[4.0, 4.25)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.942429</td>
    </tr>
    <tr>
      <th>17</th>
      <td>[4.25, 4.5)</td>
      <td>2</td>
      <td>0.057571</td>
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

    === EUR/USD Daily — Close-to-Close ===
    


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
      <td>-0.2244</td>
      <td>0.2274</td>
      <td>1735</td>
      <td>49.94</td>
      <td>38.29</td>
      <td>11.65</td>
    </tr>
    <tr>
      <th>1</th>
      <td>±1.0σ</td>
      <td>-0.4504</td>
      <td>0.4534</td>
      <td>2617</td>
      <td>75.33</td>
      <td>68.27</td>
      <td>7.06</td>
    </tr>
    <tr>
      <th>2</th>
      <td>±1.5σ</td>
      <td>-0.6763</td>
      <td>0.6793</td>
      <td>3068</td>
      <td>88.31</td>
      <td>86.64</td>
      <td>1.67</td>
    </tr>
    <tr>
      <th>3</th>
      <td>±2.0σ</td>
      <td>-0.9023</td>
      <td>0.9053</td>
      <td>3295</td>
      <td>94.85</td>
      <td>95.45</td>
      <td>-0.60</td>
    </tr>
    <tr>
      <th>4</th>
      <td>±2.5σ</td>
      <td>-1.1282</td>
      <td>1.1312</td>
      <td>3386</td>
      <td>97.47</td>
      <td>98.76</td>
      <td>-1.29</td>
    </tr>
    <tr>
      <th>5</th>
      <td>±3.0σ</td>
      <td>-1.3542</td>
      <td>1.3572</td>
      <td>3422</td>
      <td>98.50</td>
      <td>99.73</td>
      <td>-1.23</td>
    </tr>
    <tr>
      <th>6</th>
      <td>±3.5σ</td>
      <td>-1.5801</td>
      <td>1.5831</td>
      <td>3448</td>
      <td>99.25</td>
      <td>99.95</td>
      <td>-0.70</td>
    </tr>
    <tr>
      <th>7</th>
      <td>±4.0σ</td>
      <td>-1.8060</td>
      <td>1.8090</td>
      <td>3460</td>
      <td>99.60</td>
      <td>99.99</td>
      <td>-0.40</td>
    </tr>
  </tbody>
</table>
</div>


    
    === EUR/USD Daily — Low-to-High ===
    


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
      <td>0.4264</td>
      <td>0.8503</td>
      <td>1576</td>
      <td>45.37</td>
      <td>38.29</td>
      <td>7.07</td>
    </tr>
    <tr>
      <th>1</th>
      <td>±1.0σ</td>
      <td>0.2144</td>
      <td>1.0622</td>
      <td>2554</td>
      <td>73.52</td>
      <td>68.27</td>
      <td>5.25</td>
    </tr>
    <tr>
      <th>2</th>
      <td>±1.5σ</td>
      <td>0.0025</td>
      <td>1.2742</td>
      <td>3239</td>
      <td>93.24</td>
      <td>86.64</td>
      <td>6.60</td>
    </tr>
    <tr>
      <th>3</th>
      <td>±2.0σ</td>
      <td>-0.2095</td>
      <td>1.4862</td>
      <td>3342</td>
      <td>96.20</td>
      <td>95.45</td>
      <td>0.75</td>
    </tr>
    <tr>
      <th>4</th>
      <td>±2.5σ</td>
      <td>-0.4215</td>
      <td>1.6981</td>
      <td>3397</td>
      <td>97.78</td>
      <td>98.76</td>
      <td>-0.97</td>
    </tr>
    <tr>
      <th>5</th>
      <td>±3.0σ</td>
      <td>-0.6334</td>
      <td>1.9101</td>
      <td>3426</td>
      <td>98.62</td>
      <td>99.73</td>
      <td>-1.11</td>
    </tr>
    <tr>
      <th>6</th>
      <td>±3.5σ</td>
      <td>-0.8454</td>
      <td>2.1220</td>
      <td>3441</td>
      <td>99.05</td>
      <td>99.95</td>
      <td>-0.90</td>
    </tr>
    <tr>
      <th>7</th>
      <td>±4.0σ</td>
      <td>-1.0573</td>
      <td>2.3340</td>
      <td>3453</td>
      <td>99.40</td>
      <td>99.99</td>
      <td>-0.60</td>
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


    
![png](DOR_EURUSD_Daily_files/DOR_EURUSD_Daily_13_0.png)
    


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
<table id="T_8edab">
  <thead>
    <tr>
      <th class="blank level0" >&nbsp;</th>
      <th id="T_8edab_level0_col0" class="col_heading level0 col0" >Percentile</th>
      <th id="T_8edab_level0_col1" class="col_heading level0 col1" >Close-to-Close (%)</th>
      <th id="T_8edab_level0_col2" class="col_heading level0 col2" >Low-to-High (%)</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th id="T_8edab_level0_row0" class="row_heading level0 row0" >0</th>
      <td id="T_8edab_row0_col0" class="data row0 col0" >P1</td>
      <td id="T_8edab_row0_col1" class="data row0 col1" >-1.2778</td>
      <td id="T_8edab_row0_col2" class="data row0 col2" >0.0652</td>
    </tr>
    <tr>
      <th id="T_8edab_level0_row1" class="row_heading level0 row1" >1</th>
      <td id="T_8edab_row1_col0" class="data row1 col0" >P5</td>
      <td id="T_8edab_row1_col1" class="data row1 col1" >-0.7237</td>
      <td id="T_8edab_row1_col2" class="data row1 col2" >0.1008</td>
    </tr>
    <tr>
      <th id="T_8edab_level0_row2" class="row_heading level0 row2" >2</th>
      <td id="T_8edab_row2_col0" class="data row2 col0" >P10</td>
      <td id="T_8edab_row2_col1" class="data row2 col1" >-0.5115</td>
      <td id="T_8edab_row2_col2" class="data row2 col2" >0.1473</td>
    </tr>
    <tr>
      <th id="T_8edab_level0_row3" class="row_heading level0 row3" >3</th>
      <td id="T_8edab_row3_col0" class="data row3 col0" >P15</td>
      <td id="T_8edab_row3_col1" class="data row3 col1" >-0.3868</td>
      <td id="T_8edab_row3_col2" class="data row3 col2" >0.2330</td>
    </tr>
    <tr>
      <th id="T_8edab_level0_row4" class="row_heading level0 row4" >4</th>
      <td id="T_8edab_row4_col0" class="data row4 col0" >P20</td>
      <td id="T_8edab_row4_col1" class="data row4 col1" >-0.2918</td>
      <td id="T_8edab_row4_col2" class="data row4 col2" >0.3120</td>
    </tr>
    <tr>
      <th id="T_8edab_level0_row5" class="row_heading level0 row5" >5</th>
      <td id="T_8edab_row5_col0" class="data row5 col0" >P25</td>
      <td id="T_8edab_row5_col1" class="data row5 col1" >-0.2187</td>
      <td id="T_8edab_row5_col2" class="data row5 col2" >0.3661</td>
    </tr>
    <tr>
      <th id="T_8edab_level0_row6" class="row_heading level0 row6" >6</th>
      <td id="T_8edab_row6_col0" class="data row6 col0" >P30</td>
      <td id="T_8edab_row6_col1" class="data row6 col1" >-0.1496</td>
      <td id="T_8edab_row6_col2" class="data row6 col2" >0.4121</td>
    </tr>
    <tr>
      <th id="T_8edab_level0_row7" class="row_heading level0 row7" >7</th>
      <td id="T_8edab_row7_col0" class="data row7 col0" >P40</td>
      <td id="T_8edab_row7_col1" class="data row7 col1" >-0.0667</td>
      <td id="T_8edab_row7_col2" class="data row7 col2" >0.5016</td>
    </tr>
    <tr>
      <th id="T_8edab_level0_row8" class="row_heading level0 row8" >8</th>
      <td id="T_8edab_row8_col0" class="data row8 col0" >P50</td>
      <td id="T_8edab_row8_col1" class="data row8 col1" >-0.0031</td>
      <td id="T_8edab_row8_col2" class="data row8 col2" >0.5822</td>
    </tr>
    <tr>
      <th id="T_8edab_level0_row9" class="row_heading level0 row9" >9</th>
      <td id="T_8edab_row9_col0" class="data row9 col0" >P60</td>
      <td id="T_8edab_row9_col1" class="data row9 col1" >0.0655</td>
      <td id="T_8edab_row9_col2" class="data row9 col2" >0.6650</td>
    </tr>
    <tr>
      <th id="T_8edab_level0_row10" class="row_heading level0 row10" >10</th>
      <td id="T_8edab_row10_col0" class="data row10 col0" >P70</td>
      <td id="T_8edab_row10_col1" class="data row10 col1" >0.1603</td>
      <td id="T_8edab_row10_col2" class="data row10 col2" >0.7648</td>
    </tr>
    <tr>
      <th id="T_8edab_level0_row11" class="row_heading level0 row11" >11</th>
      <td id="T_8edab_row11_col0" class="data row11 col0" >P75</td>
      <td id="T_8edab_row11_col1" class="data row11 col1" >0.2337</td>
      <td id="T_8edab_row11_col2" class="data row11 col2" >0.8279</td>
    </tr>
    <tr>
      <th id="T_8edab_level0_row12" class="row_heading level0 row12" >12</th>
      <td id="T_8edab_row12_col0" class="data row12 col0" >P80</td>
      <td id="T_8edab_row12_col1" class="data row12 col1" >0.3093</td>
      <td id="T_8edab_row12_col2" class="data row12 col2" >0.8955</td>
    </tr>
    <tr>
      <th id="T_8edab_level0_row13" class="row_heading level0 row13" >13</th>
      <td id="T_8edab_row13_col0" class="data row13 col0" >P85</td>
      <td id="T_8edab_row13_col1" class="data row13 col1" >0.3957</td>
      <td id="T_8edab_row13_col2" class="data row13 col2" >0.9882</td>
    </tr>
    <tr>
      <th id="T_8edab_level0_row14" class="row_heading level0 row14" >14</th>
      <td id="T_8edab_row14_col0" class="data row14 col0" >P90</td>
      <td id="T_8edab_row14_col1" class="data row14 col1" >0.5348</td>
      <td id="T_8edab_row14_col2" class="data row14 col2" >1.1234</td>
    </tr>
    <tr>
      <th id="T_8edab_level0_row15" class="row_heading level0 row15" >15</th>
      <td id="T_8edab_row15_col0" class="data row15 col0" >P95</td>
      <td id="T_8edab_row15_col1" class="data row15 col1" >0.7207</td>
      <td id="T_8edab_row15_col2" class="data row15 col2" >1.3787</td>
    </tr>
    <tr>
      <th id="T_8edab_level0_row16" class="row_heading level0 row16" >16</th>
      <td id="T_8edab_row16_col0" class="data row16 col0" >P99</td>
      <td id="T_8edab_row16_col1" class="data row16 col1" >1.2557</td>
      <td id="T_8edab_row16_col2" class="data row16 col2" >2.0949</td>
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


    
![png](DOR_EURUSD_Daily_files/DOR_EURUSD_Daily_16_0.png)
    


## 7. Box Plot comparativo


```python
fig, axes = plt.subplots(1, 2, figsize=(14, 6))

axes[0].boxplot(df['c2c_returns'], vert=True, patch_artist=True,
                boxprops=dict(facecolor='steelblue', alpha=0.6),
                flierprops=dict(marker='.', markersize=2, alpha=0.3))
axes[0].set_title(f'{ASSET_NAME} {TIMEFRAME_LABEL} — C2C (% returns)')
axes[0].set_ylabel('% Returns')

axes[1].boxplot(df['l2h_returns'], vert=True, patch_artist=True,
                boxprops=dict(facecolor='darkorange', alpha=0.6),
                flierprops=dict(marker='.', markersize=2, alpha=0.3))
axes[1].set_title(f'{ASSET_NAME} {TIMEFRAME_LABEL} — L2H (% returns)')
axes[1].set_ylabel('% Returns')

plt.tight_layout()
plt.show()
```


    
![png](DOR_EURUSD_Daily_files/DOR_EURUSD_Daily_18_0.png)
    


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


    
![png](DOR_EURUSD_Daily_files/DOR_EURUSD_Daily_20_0.png)
    


## 9. Análisis por día de la semana


```python
df['weekday'] = df['date'].dt.day_name()
day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']
df_week = df[df['weekday'].isin(day_order)].copy()

fig, axes = plt.subplots(1, 2, figsize=(16, 6))

c2c_day = df_week.groupby('weekday')['c2c_returns'].agg(['mean', 'std', 'median']).reindex(day_order)
c2c_day[['mean', 'median']].plot(kind='bar', ax=axes[0], color=['steelblue', 'lightblue'], edgecolor='white')
axes[0].set_title(f'{ASSET_NAME} {TIMEFRAME_LABEL} — C2C por día')
axes[0].set_ylabel('% Returns')
axes[0].tick_params(axis='x', rotation=0)

l2h_day = df_week.groupby('weekday')['l2h_returns'].agg(['mean', 'std', 'median']).reindex(day_order)
l2h_day[['mean', 'median']].plot(kind='bar', ax=axes[1], color=['darkorange', 'moccasin'], edgecolor='white')
axes[1].set_title(f'{ASSET_NAME} {TIMEFRAME_LABEL} — L2H por día')
axes[1].set_ylabel('% Returns')
axes[1].tick_params(axis='x', rotation=0)

plt.tight_layout()
plt.show()

print('\nEstadísticas por día — Close-to-Close:')
display(c2c_day.round(4))
print('\nEstadísticas por día — Low-to-High:')
display(l2h_day.round(4))
```


    
![png](DOR_EURUSD_Daily_files/DOR_EURUSD_Daily_22_0.png)
    


    
    Estadísticas por día — Close-to-Close:
    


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
    <tr>
      <th>weekday</th>
      <th></th>
      <th></th>
      <th></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>Monday</th>
      <td>0.0123</td>
      <td>0.4594</td>
      <td>0.0344</td>
    </tr>
    <tr>
      <th>Tuesday</th>
      <td>-0.0149</td>
      <td>0.5051</td>
      <td>-0.0230</td>
    </tr>
    <tr>
      <th>Wednesday</th>
      <td>0.0081</td>
      <td>0.5628</td>
      <td>0.0327</td>
    </tr>
    <tr>
      <th>Thursday</th>
      <td>0.0383</td>
      <td>0.4844</td>
      <td>0.0147</td>
    </tr>
    <tr>
      <th>Friday</th>
      <td>-0.0036</td>
      <td>0.1839</td>
      <td>-0.0142</td>
    </tr>
  </tbody>
</table>
</div>


    
    Estadísticas por día — Low-to-High:
    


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
    <tr>
      <th>weekday</th>
      <th></th>
      <th></th>
      <th></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th>Monday</th>
      <td>0.6413</td>
      <td>0.3379</td>
      <td>0.5789</td>
    </tr>
    <tr>
      <th>Tuesday</th>
      <td>0.7109</td>
      <td>0.3505</td>
      <td>0.6382</td>
    </tr>
    <tr>
      <th>Wednesday</th>
      <td>0.7561</td>
      <td>0.4155</td>
      <td>0.6740</td>
    </tr>
    <tr>
      <th>Thursday</th>
      <td>0.8058</td>
      <td>0.4722</td>
      <td>0.6937</td>
    </tr>
    <tr>
      <th>Friday</th>
      <td>0.7481</td>
      <td>0.3848</td>
      <td>0.6718</td>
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


    
![png](DOR_EURUSD_Daily_files/DOR_EURUSD_Daily_24_0.png)
    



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
      <th>2015</th>
      <td>0.0369</td>
      <td>0.6948</td>
      <td>0.9749</td>
      <td>0.8726</td>
      <td>313</td>
    </tr>
    <tr>
      <th>2016</th>
      <td>0.0110</td>
      <td>0.4759</td>
      <td>0.7188</td>
      <td>0.6494</td>
      <td>312</td>
    </tr>
    <tr>
      <th>2017</th>
      <td>-0.0415</td>
      <td>0.4088</td>
      <td>0.5963</td>
      <td>0.5842</td>
      <td>312</td>
    </tr>
    <tr>
      <th>2018</th>
      <td>0.0158</td>
      <td>0.4138</td>
      <td>0.6210</td>
      <td>0.6304</td>
      <td>313</td>
    </tr>
    <tr>
      <th>2019</th>
      <td>0.0073</td>
      <td>0.2923</td>
      <td>0.4227</td>
      <td>0.3849</td>
      <td>313</td>
    </tr>
    <tr>
      <th>2020</th>
      <td>-0.0271</td>
      <td>0.4293</td>
      <td>0.6426</td>
      <td>0.5958</td>
      <td>314</td>
    </tr>
    <tr>
      <th>2021</th>
      <td>0.0243</td>
      <td>0.3196</td>
      <td>0.4608</td>
      <td>0.4517</td>
      <td>312</td>
    </tr>
    <tr>
      <th>2022</th>
      <td>0.0211</td>
      <td>0.5671</td>
      <td>0.8506</td>
      <td>0.7949</td>
      <td>312</td>
    </tr>
    <tr>
      <th>2023</th>
      <td>-0.0090</td>
      <td>0.4290</td>
      <td>0.6164</td>
      <td>0.5887</td>
      <td>312</td>
    </tr>
    <tr>
      <th>2024</th>
      <td>0.0210</td>
      <td>0.3411</td>
      <td>0.4918</td>
      <td>0.4592</td>
      <td>314</td>
    </tr>
    <tr>
      <th>2025</th>
      <td>-0.0395</td>
      <td>0.4559</td>
      <td>0.6353</td>
      <td>0.5801</td>
      <td>313</td>
    </tr>
    <tr>
      <th>2026</th>
      <td>-0.0332</td>
      <td>0.4179</td>
      <td>0.5561</td>
      <td>0.4327</td>
      <td>34</td>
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


    
![png](DOR_EURUSD_Daily_files/DOR_EURUSD_Daily_26_0.png)
    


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

    Períodos más allá de ±2σ:  179  (esperado Normal: 158)
    Períodos más allá de ±3σ:  52  (esperado Normal: 9)
    
    --- Top 15 movimientos C2C más alcistas (EUR/USD Daily) ---
    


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
      <td>2020-03-18</td>
      <td>1.09442</td>
      <td>2.720003</td>
    </tr>
    <tr>
      <th>1</th>
      <td>2015-10-21</td>
      <td>1.13459</td>
      <td>2.383187</td>
    </tr>
    <tr>
      <th>2</th>
      <td>2015-01-21</td>
      <td>1.16147</td>
      <td>2.361920</td>
    </tr>
    <tr>
      <th>3</th>
      <td>2016-06-23</td>
      <td>1.13328</td>
      <td>2.177382</td>
    </tr>
    <tr>
      <th>4</th>
      <td>2018-06-13</td>
      <td>1.18032</td>
      <td>2.074667</td>
    </tr>
    <tr>
      <th>5</th>
      <td>2015-08-25</td>
      <td>1.15530</td>
      <td>1.889089</td>
    </tr>
    <tr>
      <th>6</th>
      <td>2024-11-05</td>
      <td>1.09339</td>
      <td>1.886036</td>
    </tr>
    <tr>
      <th>7</th>
      <td>2015-03-05</td>
      <td>1.10316</td>
      <td>1.729989</td>
    </tr>
    <tr>
      <th>8</th>
      <td>2022-07-04</td>
      <td>1.04326</td>
      <td>1.716960</td>
    </tr>
    <tr>
      <th>9</th>
      <td>2015-06-26</td>
      <td>1.11625</td>
      <td>1.714916</td>
    </tr>
    <tr>
      <th>10</th>
      <td>2015-03-18</td>
      <td>1.08485</td>
      <td>1.684351</td>
    </tr>
    <tr>
      <th>11</th>
      <td>2015-05-18</td>
      <td>1.13241</td>
      <td>1.629796</td>
    </tr>
    <tr>
      <th>12</th>
      <td>2017-10-25</td>
      <td>1.18195</td>
      <td>1.562164</td>
    </tr>
    <tr>
      <th>13</th>
      <td>2022-09-22</td>
      <td>0.98383</td>
      <td>1.546163</td>
    </tr>
    <tr>
      <th>14</th>
      <td>2015-06-22</td>
      <td>1.13451</td>
      <td>1.526690</td>
    </tr>
  </tbody>
</table>
</div>


    
    --- Top 15 caídas C2C más bajistas (EUR/USD Daily) ---
    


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
      <td>2015-12-02</td>
      <td>1.06104</td>
      <td>-2.814695</td>
    </tr>
    <tr>
      <th>1</th>
      <td>2025-04-09</td>
      <td>1.09507</td>
      <td>-2.726158</td>
    </tr>
    <tr>
      <th>2</th>
      <td>2015-03-17</td>
      <td>1.05950</td>
      <td>-2.336729</td>
    </tr>
    <tr>
      <th>3</th>
      <td>2015-06-28</td>
      <td>1.09743</td>
      <td>-2.173274</td>
    </tr>
    <tr>
      <th>4</th>
      <td>2022-11-03</td>
      <td>0.97488</td>
      <td>-2.081157</td>
    </tr>
    <tr>
      <th>5</th>
      <td>2015-06-01</td>
      <td>1.09215</td>
      <td>-2.028239</td>
    </tr>
    <tr>
      <th>6</th>
      <td>2016-06-02</td>
      <td>1.11515</td>
      <td>-1.885481</td>
    </tr>
    <tr>
      <th>7</th>
      <td>2015-08-23</td>
      <td>1.13761</td>
      <td>-1.764188</td>
    </tr>
    <tr>
      <th>8</th>
      <td>2016-12-04</td>
      <td>1.05675</td>
      <td>-1.756164</td>
    </tr>
    <tr>
      <th>9</th>
      <td>2016-03-09</td>
      <td>1.09858</td>
      <td>-1.704500</td>
    </tr>
    <tr>
      <th>10</th>
      <td>2022-11-09</td>
      <td>1.00190</td>
      <td>-1.691622</td>
    </tr>
    <tr>
      <th>11</th>
      <td>2023-11-13</td>
      <td>1.07012</td>
      <td>-1.622586</td>
    </tr>
    <tr>
      <th>12</th>
      <td>2025-03-04</td>
      <td>1.06230</td>
      <td>-1.585125</td>
    </tr>
    <tr>
      <th>13</th>
      <td>2022-03-08</td>
      <td>1.08978</td>
      <td>-1.584893</td>
    </tr>
    <tr>
      <th>14</th>
      <td>2015-06-07</td>
      <td>1.11023</td>
      <td>-1.575355</td>
    </tr>
  </tbody>
</table>
</div>


    
    --- Top 15 rangos L2H más grandes (EUR/USD Daily) ---
    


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
      <td>2015-12-03</td>
      <td>1.09812</td>
      <td>1.05220</td>
      <td>4.364189</td>
    </tr>
    <tr>
      <th>1</th>
      <td>2015-03-18</td>
      <td>1.10351</td>
      <td>1.05799</td>
      <td>4.302498</td>
    </tr>
    <tr>
      <th>2</th>
      <td>2016-06-24</td>
      <td>1.13372</td>
      <td>1.09116</td>
      <td>3.900436</td>
    </tr>
    <tr>
      <th>3</th>
      <td>2016-03-10</td>
      <td>1.12179</td>
      <td>1.08222</td>
      <td>3.656373</td>
    </tr>
    <tr>
      <th>4</th>
      <td>2016-11-09</td>
      <td>1.12995</td>
      <td>1.09070</td>
      <td>3.598606</td>
    </tr>
    <tr>
      <th>5</th>
      <td>2015-08-24</td>
      <td>1.17139</td>
      <td>1.13692</td>
      <td>3.031876</td>
    </tr>
    <tr>
      <th>6</th>
      <td>2015-01-22</td>
      <td>1.16505</td>
      <td>1.13160</td>
      <td>2.955992</td>
    </tr>
    <tr>
      <th>7</th>
      <td>2015-03-19</td>
      <td>1.09193</td>
      <td>1.06128</td>
      <td>2.888022</td>
    </tr>
    <tr>
      <th>8</th>
      <td>2022-11-10</td>
      <td>1.02218</td>
      <td>0.99354</td>
      <td>2.882622</td>
    </tr>
    <tr>
      <th>9</th>
      <td>2025-04-10</td>
      <td>1.12623</td>
      <td>1.09499</td>
      <td>2.852994</td>
    </tr>
    <tr>
      <th>10</th>
      <td>2015-06-29</td>
      <td>1.12783</td>
      <td>1.09742</td>
      <td>2.771045</td>
    </tr>
    <tr>
      <th>11</th>
      <td>2020-03-19</td>
      <td>1.09490</td>
      <td>1.06542</td>
      <td>2.766984</td>
    </tr>
    <tr>
      <th>12</th>
      <td>2016-12-08</td>
      <td>1.08734</td>
      <td>1.05973</td>
      <td>2.605381</td>
    </tr>
    <tr>
      <th>13</th>
      <td>2015-06-02</td>
      <td>1.11942</td>
      <td>1.09159</td>
      <td>2.549492</td>
    </tr>
    <tr>
      <th>14</th>
      <td>2020-03-12</td>
      <td>1.13336</td>
      <td>1.10550</td>
      <td>2.520127</td>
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


    
![png](DOR_EURUSD_Daily_files/DOR_EURUSD_Daily_30_0.png)
    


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
    ║                  RESUMEN DOR — EUR/USD DAILY                   ║
    ╠══════════════════════════════════════════════════════════════╣
    ║  Período:  2015-01-01 → 2026-02-09
    ║  Total velas:  3,474
    ╠══════════════════════════════════════════════════════════════╣
    ║  Close-to-Close:  μ = +0.0015%  |  σ = 0.4519%
    ║    ±1σ range: [-0.45%, 0.45%]
    ║    ±2σ range: [-0.90%, 0.91%]
    ║    Kurtosis: 3.53  (>0 = fat tails)
    ║    Skew:     -0.0666
    ╠══════════════════════════════════════════════════════════════╣
    ║  Low-to-High:  μ = 0.6383%  |  σ = 0.4239%
    ║    Median:  0.5822%
    ║    P90:     1.1234%
    ║    P95:     1.3787%
    ║    P99:     2.0949%
    ╚══════════════════════════════════════════════════════════════╝
    
