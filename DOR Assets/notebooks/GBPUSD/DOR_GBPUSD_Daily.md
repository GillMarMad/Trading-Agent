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
ASSET_NAME   = 'GBP/USD'                          # Nombre para títulos y gráficos
PAIR         = 'GBP-USD'                           # Par para Dukascopy API
SIDE         = 'BID'                               # BID o ASK
CSV_PATH     = '../../data/GBPUSD/GBPUSDDaily.csv' # Ruta al CSV daily
BIN_SIZE     = 0.25                                # Tamaño de bin para intervalos (% returns)
HIST_BINS    = 150                                 # Cantidad de bins para histogramas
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

    CSV existente: 1986-02-10 → 2026-02-09  (11,318 registros)
    https://jetta.dukascopy.com/v1/candles/day/GBP-USD/BID
    CSV ya está al día, sin registros nuevos.
    
    Período de análisis: 1986-02-10 → 2026-02-08
    Registros: 11,317
    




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
      <td>1986-02-10</td>
      <td>1.3940</td>
      <td>1.4125</td>
      <td>1.3880</td>
      <td>1.4060</td>
      <td>-0.212917</td>
      <td>1.765130</td>
    </tr>
    <tr>
      <th>1</th>
      <td>1986-02-11</td>
      <td>1.4075</td>
      <td>1.4140</td>
      <td>1.4020</td>
      <td>1.4090</td>
      <td>-0.106345</td>
      <td>0.855920</td>
    </tr>
    <tr>
      <th>2</th>
      <td>1986-02-12</td>
      <td>1.4095</td>
      <td>1.4190</td>
      <td>1.4075</td>
      <td>1.4105</td>
      <td>-0.458716</td>
      <td>0.817052</td>
    </tr>
    <tr>
      <th>3</th>
      <td>1986-02-13</td>
      <td>1.4100</td>
      <td>1.4195</td>
      <td>1.4075</td>
      <td>1.4170</td>
      <td>-0.140944</td>
      <td>0.852575</td>
    </tr>
    <tr>
      <th>4</th>
      <td>1986-02-14</td>
      <td>1.4170</td>
      <td>1.4220</td>
      <td>1.4120</td>
      <td>1.4190</td>
      <td>-0.140746</td>
      <td>0.708215</td>
    </tr>
    <tr>
      <th>5</th>
      <td>1986-02-17</td>
      <td>1.4200</td>
      <td>1.4220</td>
      <td>1.4155</td>
      <td>1.4210</td>
      <td>-1.694915</td>
      <td>0.459202</td>
    </tr>
    <tr>
      <th>6</th>
      <td>1986-02-18</td>
      <td>1.4215</td>
      <td>1.4485</td>
      <td>1.4095</td>
      <td>1.4455</td>
      <td>-0.550396</td>
      <td>2.766939</td>
    </tr>
    <tr>
      <th>7</th>
      <td>1986-02-19</td>
      <td>1.4465</td>
      <td>1.4675</td>
      <td>1.4410</td>
      <td>1.4535</td>
      <td>-0.103093</td>
      <td>1.839001</td>
    </tr>
    <tr>
      <th>8</th>
      <td>1986-02-20</td>
      <td>1.4540</td>
      <td>1.4625</td>
      <td>1.4485</td>
      <td>1.4550</td>
      <td>0.068776</td>
      <td>0.966517</td>
    </tr>
    <tr>
      <th>9</th>
      <td>1986-02-21</td>
      <td>1.4555</td>
      <td>1.4555</td>
      <td>1.4375</td>
      <td>1.4540</td>
      <td>-1.756757</td>
      <td>1.252174</td>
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

    === GBP/USD Daily ===
    




<style type="text/css">
</style>
<table id="T_c1eea">
  <thead>
    <tr>
      <th class="blank level0" >&nbsp;</th>
      <th id="T_c1eea_level0_col0" class="col_heading level0 col0" >Close-to-Close (returns)</th>
      <th id="T_c1eea_level0_col1" class="col_heading level0 col1" >Low-to-High (returns)</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th id="T_c1eea_level0_row0" class="row_heading level0 row0" >Mean</th>
      <td id="T_c1eea_row0_col0" class="data row0 col0" >0.0019</td>
      <td id="T_c1eea_row0_col1" class="data row0 col1" >0.8030</td>
    </tr>
    <tr>
      <th id="T_c1eea_level0_row1" class="row_heading level0 row1" >Standard Error</th>
      <td id="T_c1eea_row1_col0" class="data row1 col0" >0.0054</td>
      <td id="T_c1eea_row1_col1" class="data row1 col1" >0.0049</td>
    </tr>
    <tr>
      <th id="T_c1eea_level0_row2" class="row_heading level0 row2" >Median</th>
      <td id="T_c1eea_row2_col0" class="data row2 col0" >-0.0055</td>
      <td id="T_c1eea_row2_col1" class="data row2 col1" >0.7086</td>
    </tr>
    <tr>
      <th id="T_c1eea_level0_row3" class="row_heading level0 row3" >Mode</th>
      <td id="T_c1eea_row3_col0" class="data row3 col0" >-0.0000</td>
      <td id="T_c1eea_row3_col1" class="data row3 col1" >0.6000</td>
    </tr>
    <tr>
      <th id="T_c1eea_level0_row4" class="row_heading level0 row4" >Standard Deviation</th>
      <td id="T_c1eea_row4_col0" class="data row4 col0" >0.5727</td>
      <td id="T_c1eea_row4_col1" class="data row4 col1" >0.5186</td>
    </tr>
    <tr>
      <th id="T_c1eea_level0_row5" class="row_heading level0 row5" >Sample Variance</th>
      <td id="T_c1eea_row5_col0" class="data row5 col0" >0.3280</td>
      <td id="T_c1eea_row5_col1" class="data row5 col1" >0.2690</td>
    </tr>
    <tr>
      <th id="T_c1eea_level0_row6" class="row_heading level0 row6" >Kurtosis</th>
      <td id="T_c1eea_row6_col0" class="data row6 col0" >5.8018</td>
      <td id="T_c1eea_row6_col1" class="data row6 col1" >22.4040</td>
    </tr>
    <tr>
      <th id="T_c1eea_level0_row7" class="row_heading level0 row7" >Skew</th>
      <td id="T_c1eea_row7_col0" class="data row7 col0" >0.4160</td>
      <td id="T_c1eea_row7_col1" class="data row7 col1" >2.7286</td>
    </tr>
    <tr>
      <th id="T_c1eea_level0_row8" class="row_heading level0 row8" >Range</th>
      <td id="T_c1eea_row8_col0" class="data row8 col0" >10.7306</td>
      <td id="T_c1eea_row8_col1" class="data row8 col1" >10.7605</td>
    </tr>
    <tr>
      <th id="T_c1eea_level0_row9" class="row_heading level0 row9" >Min</th>
      <td id="T_c1eea_row9_col0" class="data row9 col0" >-4.1462</td>
      <td id="T_c1eea_row9_col1" class="data row9 col1" >0.0000</td>
    </tr>
    <tr>
      <th id="T_c1eea_level0_row10" class="row_heading level0 row10" >Max</th>
      <td id="T_c1eea_row10_col0" class="data row10 col0" >6.5844</td>
      <td id="T_c1eea_row10_col1" class="data row10 col1" >10.7605</td>
    </tr>
    <tr>
      <th id="T_c1eea_level0_row11" class="row_heading level0 row11" >Sum</th>
      <td id="T_c1eea_row11_col0" class="data row11 col0" >21.2535</td>
      <td id="T_c1eea_row11_col1" class="data row11 col1" >9,087.0884</td>
    </tr>
    <tr>
      <th id="T_c1eea_level0_row12" class="row_heading level0 row12" >Count</th>
      <td id="T_c1eea_row12_col0" class="data row12 col0" >11,317.0000</td>
      <td id="T_c1eea_row12_col1" class="data row12 col1" >11,317.0000</td>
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


    
![png](DOR_GBPUSD_Daily_files/DOR_GBPUSD_Daily_8_0.png)
    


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
      <td>[-4.25, -4.0)</td>
      <td>1</td>
      <td>0.008836</td>
      <td>0.008836</td>
    </tr>
    <tr>
      <th>1</th>
      <td>[-4.0, -3.75)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>0.008836</td>
    </tr>
    <tr>
      <th>2</th>
      <td>[-3.75, -3.5)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>0.008836</td>
    </tr>
    <tr>
      <th>3</th>
      <td>[-3.5, -3.25)</td>
      <td>1</td>
      <td>0.008836</td>
      <td>0.017673</td>
    </tr>
    <tr>
      <th>4</th>
      <td>[-3.25, -3.0)</td>
      <td>3</td>
      <td>0.026509</td>
      <td>0.044181</td>
    </tr>
    <tr>
      <th>5</th>
      <td>[-3.0, -2.75)</td>
      <td>4</td>
      <td>0.035345</td>
      <td>0.079526</td>
    </tr>
    <tr>
      <th>6</th>
      <td>[-2.75, -2.5)</td>
      <td>2</td>
      <td>0.017673</td>
      <td>0.097199</td>
    </tr>
    <tr>
      <th>7</th>
      <td>[-2.5, -2.25)</td>
      <td>5</td>
      <td>0.044181</td>
      <td>0.141380</td>
    </tr>
    <tr>
      <th>8</th>
      <td>[-2.25, -2.0)</td>
      <td>17</td>
      <td>0.150216</td>
      <td>0.291597</td>
    </tr>
    <tr>
      <th>9</th>
      <td>[-2.0, -1.75)</td>
      <td>30</td>
      <td>0.265088</td>
      <td>0.556685</td>
    </tr>
    <tr>
      <th>10</th>
      <td>[-1.75, -1.5)</td>
      <td>47</td>
      <td>0.415304</td>
      <td>0.971989</td>
    </tr>
    <tr>
      <th>11</th>
      <td>[-1.5, -1.25)</td>
      <td>105</td>
      <td>0.927808</td>
      <td>1.899797</td>
    </tr>
    <tr>
      <th>12</th>
      <td>[-1.25, -1.0)</td>
      <td>214</td>
      <td>1.890961</td>
      <td>3.790757</td>
    </tr>
    <tr>
      <th>13</th>
      <td>[-1.0, -0.75)</td>
      <td>399</td>
      <td>3.525669</td>
      <td>7.316427</td>
    </tr>
    <tr>
      <th>14</th>
      <td>[-0.75, -0.5)</td>
      <td>806</td>
      <td>7.122029</td>
      <td>14.438455</td>
    </tr>
    <tr>
      <th>15</th>
      <td>[-0.5, -0.25)</td>
      <td>1489</td>
      <td>13.157197</td>
      <td>27.595653</td>
    </tr>
    <tr>
      <th>16</th>
      <td>[-0.25, 0.0)</td>
      <td>2589</td>
      <td>22.877088</td>
      <td>50.472740</td>
    </tr>
    <tr>
      <th>17</th>
      <td>[0.0, 0.25)</td>
      <td>2563</td>
      <td>22.647345</td>
      <td>73.120085</td>
    </tr>
    <tr>
      <th>18</th>
      <td>[0.25, 0.5)</td>
      <td>1402</td>
      <td>12.388442</td>
      <td>85.508527</td>
    </tr>
    <tr>
      <th>19</th>
      <td>[0.5, 0.75)</td>
      <td>787</td>
      <td>6.954140</td>
      <td>92.462667</td>
    </tr>
    <tr>
      <th>20</th>
      <td>[0.75, 1.0)</td>
      <td>393</td>
      <td>3.472652</td>
      <td>95.935319</td>
    </tr>
    <tr>
      <th>21</th>
      <td>[1.0, 1.25)</td>
      <td>215</td>
      <td>1.899797</td>
      <td>97.835115</td>
    </tr>
    <tr>
      <th>22</th>
      <td>[1.25, 1.5)</td>
      <td>100</td>
      <td>0.883626</td>
      <td>98.718742</td>
    </tr>
    <tr>
      <th>23</th>
      <td>[1.5, 1.75)</td>
      <td>63</td>
      <td>0.556685</td>
      <td>99.275426</td>
    </tr>
    <tr>
      <th>24</th>
      <td>[1.75, 2.0)</td>
      <td>30</td>
      <td>0.265088</td>
      <td>99.540514</td>
    </tr>
    <tr>
      <th>25</th>
      <td>[2.0, 2.25)</td>
      <td>21</td>
      <td>0.185562</td>
      <td>99.726076</td>
    </tr>
    <tr>
      <th>26</th>
      <td>[2.25, 2.5)</td>
      <td>8</td>
      <td>0.070690</td>
      <td>99.796766</td>
    </tr>
    <tr>
      <th>27</th>
      <td>[2.5, 2.75)</td>
      <td>6</td>
      <td>0.053018</td>
      <td>99.849784</td>
    </tr>
    <tr>
      <th>28</th>
      <td>[2.75, 3.0)</td>
      <td>4</td>
      <td>0.035345</td>
      <td>99.885129</td>
    </tr>
    <tr>
      <th>29</th>
      <td>[3.0, 3.25)</td>
      <td>4</td>
      <td>0.035345</td>
      <td>99.920474</td>
    </tr>
    <tr>
      <th>30</th>
      <td>[3.25, 3.5)</td>
      <td>3</td>
      <td>0.026509</td>
      <td>99.946982</td>
    </tr>
    <tr>
      <th>31</th>
      <td>[3.5, 3.75)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.946982</td>
    </tr>
    <tr>
      <th>32</th>
      <td>[3.75, 4.0)</td>
      <td>3</td>
      <td>0.026509</td>
      <td>99.973491</td>
    </tr>
    <tr>
      <th>33</th>
      <td>[4.0, 4.25)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.973491</td>
    </tr>
    <tr>
      <th>34</th>
      <td>[4.25, 4.5)</td>
      <td>1</td>
      <td>0.008836</td>
      <td>99.982327</td>
    </tr>
    <tr>
      <th>35</th>
      <td>[4.5, 4.75)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.982327</td>
    </tr>
    <tr>
      <th>36</th>
      <td>[4.75, 5.0)</td>
      <td>1</td>
      <td>0.008836</td>
      <td>99.991164</td>
    </tr>
    <tr>
      <th>37</th>
      <td>[5.0, 5.25)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.991164</td>
    </tr>
    <tr>
      <th>38</th>
      <td>[5.25, 5.5)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.991164</td>
    </tr>
    <tr>
      <th>39</th>
      <td>[5.5, 5.75)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.991164</td>
    </tr>
    <tr>
      <th>40</th>
      <td>[5.75, 6.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.991164</td>
    </tr>
    <tr>
      <th>41</th>
      <td>[6.0, 6.25)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.991164</td>
    </tr>
    <tr>
      <th>42</th>
      <td>[6.25, 6.5)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.991164</td>
    </tr>
    <tr>
      <th>43</th>
      <td>[6.5, 6.75)</td>
      <td>1</td>
      <td>0.008836</td>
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
      <td>1004</td>
      <td>8.871609</td>
      <td>8.871609</td>
    </tr>
    <tr>
      <th>1</th>
      <td>[0.25, 0.5)</td>
      <td>1956</td>
      <td>17.283732</td>
      <td>26.155342</td>
    </tr>
    <tr>
      <th>2</th>
      <td>[0.5, 0.75)</td>
      <td>3201</td>
      <td>28.284881</td>
      <td>54.440223</td>
    </tr>
    <tr>
      <th>3</th>
      <td>[0.75, 1.0)</td>
      <td>2245</td>
      <td>19.837413</td>
      <td>74.277635</td>
    </tr>
    <tr>
      <th>4</th>
      <td>[1.0, 1.25)</td>
      <td>1362</td>
      <td>12.034992</td>
      <td>86.312627</td>
    </tr>
    <tr>
      <th>5</th>
      <td>[1.25, 1.5)</td>
      <td>684</td>
      <td>6.044005</td>
      <td>92.356632</td>
    </tr>
    <tr>
      <th>6</th>
      <td>[1.5, 1.75)</td>
      <td>339</td>
      <td>2.995494</td>
      <td>95.352125</td>
    </tr>
    <tr>
      <th>7</th>
      <td>[1.75, 2.0)</td>
      <td>205</td>
      <td>1.811434</td>
      <td>97.163559</td>
    </tr>
    <tr>
      <th>8</th>
      <td>[2.0, 2.25)</td>
      <td>117</td>
      <td>1.033843</td>
      <td>98.197402</td>
    </tr>
    <tr>
      <th>9</th>
      <td>[2.25, 2.5)</td>
      <td>70</td>
      <td>0.618538</td>
      <td>98.815941</td>
    </tr>
    <tr>
      <th>10</th>
      <td>[2.5, 2.75)</td>
      <td>34</td>
      <td>0.300433</td>
      <td>99.116374</td>
    </tr>
    <tr>
      <th>11</th>
      <td>[2.75, 3.0)</td>
      <td>40</td>
      <td>0.353451</td>
      <td>99.469824</td>
    </tr>
    <tr>
      <th>12</th>
      <td>[3.0, 3.25)</td>
      <td>21</td>
      <td>0.185562</td>
      <td>99.655386</td>
    </tr>
    <tr>
      <th>13</th>
      <td>[3.25, 3.5)</td>
      <td>6</td>
      <td>0.053018</td>
      <td>99.708403</td>
    </tr>
    <tr>
      <th>14</th>
      <td>[3.5, 3.75)</td>
      <td>11</td>
      <td>0.097199</td>
      <td>99.805602</td>
    </tr>
    <tr>
      <th>15</th>
      <td>[3.75, 4.0)</td>
      <td>6</td>
      <td>0.053018</td>
      <td>99.858620</td>
    </tr>
    <tr>
      <th>16</th>
      <td>[4.0, 4.25)</td>
      <td>3</td>
      <td>0.026509</td>
      <td>99.885129</td>
    </tr>
    <tr>
      <th>17</th>
      <td>[4.25, 4.5)</td>
      <td>3</td>
      <td>0.026509</td>
      <td>99.911637</td>
    </tr>
    <tr>
      <th>18</th>
      <td>[4.5, 4.75)</td>
      <td>2</td>
      <td>0.017673</td>
      <td>99.929310</td>
    </tr>
    <tr>
      <th>19</th>
      <td>[4.75, 5.0)</td>
      <td>1</td>
      <td>0.008836</td>
      <td>99.938146</td>
    </tr>
    <tr>
      <th>20</th>
      <td>[5.0, 5.25)</td>
      <td>1</td>
      <td>0.008836</td>
      <td>99.946982</td>
    </tr>
    <tr>
      <th>21</th>
      <td>[5.25, 5.5)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.946982</td>
    </tr>
    <tr>
      <th>22</th>
      <td>[5.5, 5.75)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.946982</td>
    </tr>
    <tr>
      <th>23</th>
      <td>[5.75, 6.0)</td>
      <td>3</td>
      <td>0.026509</td>
      <td>99.973491</td>
    </tr>
    <tr>
      <th>24</th>
      <td>[6.0, 6.25)</td>
      <td>1</td>
      <td>0.008836</td>
      <td>99.982327</td>
    </tr>
    <tr>
      <th>25</th>
      <td>[6.25, 6.5)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.982327</td>
    </tr>
    <tr>
      <th>26</th>
      <td>[6.5, 6.75)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.982327</td>
    </tr>
    <tr>
      <th>27</th>
      <td>[6.75, 7.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.982327</td>
    </tr>
    <tr>
      <th>28</th>
      <td>[7.0, 7.25)</td>
      <td>1</td>
      <td>0.008836</td>
      <td>99.991164</td>
    </tr>
    <tr>
      <th>29</th>
      <td>[7.25, 7.5)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.991164</td>
    </tr>
    <tr>
      <th>30</th>
      <td>[7.5, 7.75)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.991164</td>
    </tr>
    <tr>
      <th>31</th>
      <td>[7.75, 8.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.991164</td>
    </tr>
    <tr>
      <th>32</th>
      <td>[8.0, 8.25)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.991164</td>
    </tr>
    <tr>
      <th>33</th>
      <td>[8.25, 8.5)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.991164</td>
    </tr>
    <tr>
      <th>34</th>
      <td>[8.5, 8.75)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.991164</td>
    </tr>
    <tr>
      <th>35</th>
      <td>[8.75, 9.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.991164</td>
    </tr>
    <tr>
      <th>36</th>
      <td>[9.0, 9.25)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.991164</td>
    </tr>
    <tr>
      <th>37</th>
      <td>[9.25, 9.5)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.991164</td>
    </tr>
    <tr>
      <th>38</th>
      <td>[9.5, 9.75)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.991164</td>
    </tr>
    <tr>
      <th>39</th>
      <td>[9.75, 10.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.991164</td>
    </tr>
    <tr>
      <th>40</th>
      <td>[10.0, 10.25)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.991164</td>
    </tr>
    <tr>
      <th>41</th>
      <td>[10.25, 10.5)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.991164</td>
    </tr>
    <tr>
      <th>42</th>
      <td>[10.5, 10.75)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.991164</td>
    </tr>
    <tr>
      <th>43</th>
      <td>[10.75, 11.0)</td>
      <td>1</td>
      <td>0.008836</td>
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

    === GBP/USD Daily — Close-to-Close ===
    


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
      <td>-0.2845</td>
      <td>0.2882</td>
      <td>5675</td>
      <td>50.15</td>
      <td>38.29</td>
      <td>11.85</td>
    </tr>
    <tr>
      <th>1</th>
      <td>±1.0σ</td>
      <td>-0.5708</td>
      <td>0.5746</td>
      <td>8625</td>
      <td>76.21</td>
      <td>68.27</td>
      <td>7.94</td>
    </tr>
    <tr>
      <th>2</th>
      <td>±1.5σ</td>
      <td>-0.8571</td>
      <td>0.8609</td>
      <td>10049</td>
      <td>88.80</td>
      <td>86.64</td>
      <td>2.16</td>
    </tr>
    <tr>
      <th>3</th>
      <td>±2.0σ</td>
      <td>-1.1435</td>
      <td>1.1472</td>
      <td>10725</td>
      <td>94.77</td>
      <td>95.45</td>
      <td>-0.68</td>
    </tr>
    <tr>
      <th>4</th>
      <td>±2.5σ</td>
      <td>-1.4298</td>
      <td>1.4336</td>
      <td>11029</td>
      <td>97.46</td>
      <td>98.76</td>
      <td>-1.30</td>
    </tr>
    <tr>
      <th>5</th>
      <td>±3.0σ</td>
      <td>-1.7162</td>
      <td>1.7199</td>
      <td>11166</td>
      <td>98.67</td>
      <td>99.73</td>
      <td>-1.06</td>
    </tr>
    <tr>
      <th>6</th>
      <td>±3.5σ</td>
      <td>-2.0025</td>
      <td>2.0063</td>
      <td>11232</td>
      <td>99.25</td>
      <td>99.95</td>
      <td>-0.70</td>
    </tr>
    <tr>
      <th>7</th>
      <td>±4.0σ</td>
      <td>-2.2889</td>
      <td>2.2926</td>
      <td>11272</td>
      <td>99.60</td>
      <td>99.99</td>
      <td>-0.39</td>
    </tr>
  </tbody>
</table>
</div>


    
    === GBP/USD Daily — Low-to-High ===
    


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
      <td>0.5437</td>
      <td>1.0623</td>
      <td>5328</td>
      <td>47.08</td>
      <td>38.29</td>
      <td>8.79</td>
    </tr>
    <tr>
      <th>1</th>
      <td>±1.0σ</td>
      <td>0.2843</td>
      <td>1.3216</td>
      <td>8846</td>
      <td>78.17</td>
      <td>68.27</td>
      <td>9.90</td>
    </tr>
    <tr>
      <th>2</th>
      <td>±1.5σ</td>
      <td>0.0250</td>
      <td>1.5809</td>
      <td>10567</td>
      <td>93.37</td>
      <td>86.64</td>
      <td>6.73</td>
    </tr>
    <tr>
      <th>3</th>
      <td>±2.0σ</td>
      <td>-0.2343</td>
      <td>1.8402</td>
      <td>10889</td>
      <td>96.22</td>
      <td>95.45</td>
      <td>0.77</td>
    </tr>
    <tr>
      <th>4</th>
      <td>±2.5σ</td>
      <td>-0.4936</td>
      <td>2.0995</td>
      <td>11050</td>
      <td>97.64</td>
      <td>98.76</td>
      <td>-1.12</td>
    </tr>
    <tr>
      <th>5</th>
      <td>±3.0σ</td>
      <td>-0.7529</td>
      <td>2.3588</td>
      <td>11147</td>
      <td>98.50</td>
      <td>99.73</td>
      <td>-1.23</td>
    </tr>
    <tr>
      <th>6</th>
      <td>±3.5σ</td>
      <td>-1.0122</td>
      <td>2.6181</td>
      <td>11201</td>
      <td>98.97</td>
      <td>99.95</td>
      <td>-0.98</td>
    </tr>
    <tr>
      <th>7</th>
      <td>±4.0σ</td>
      <td>-1.2715</td>
      <td>2.8774</td>
      <td>11237</td>
      <td>99.29</td>
      <td>99.99</td>
      <td>-0.70</td>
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


    
![png](DOR_GBPUSD_Daily_files/DOR_GBPUSD_Daily_13_0.png)
    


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
<table id="T_be218">
  <thead>
    <tr>
      <th class="blank level0" >&nbsp;</th>
      <th id="T_be218_level0_col0" class="col_heading level0 col0" >Percentile</th>
      <th id="T_be218_level0_col1" class="col_heading level0 col1" >Close-to-Close (%)</th>
      <th id="T_be218_level0_col2" class="col_heading level0 col2" >Low-to-High (%)</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th id="T_be218_level0_row0" class="row_heading level0 row0" >0</th>
      <td id="T_be218_row0_col0" class="data row0 col0" >P1</td>
      <td id="T_be218_row0_col1" class="data row0 col1" >-1.4915</td>
      <td id="T_be218_row0_col2" class="data row0 col2" >0.0800</td>
    </tr>
    <tr>
      <th id="T_be218_level0_row1" class="row_heading level0 row1" >1</th>
      <td id="T_be218_row1_col0" class="data row1 col0" >P5</td>
      <td id="T_be218_row1_col1" class="data row1 col1" >-0.9002</td>
      <td id="T_be218_row1_col2" class="data row1 col2" >0.1558</td>
    </tr>
    <tr>
      <th id="T_be218_level0_row2" class="row_heading level0 row2" >2</th>
      <td id="T_be218_row2_col0" class="data row2 col0" >P10</td>
      <td id="T_be218_row2_col1" class="data row2 col1" >-0.6350</td>
      <td id="T_be218_row2_col2" class="data row2 col2" >0.2789</td>
    </tr>
    <tr>
      <th id="T_be218_level0_row3" class="row_heading level0 row3" >3</th>
      <td id="T_be218_row3_col0" class="data row3 col0" >P15</td>
      <td id="T_be218_row3_col1" class="data row3 col1" >-0.4838</td>
      <td id="T_be218_row3_col2" class="data row3 col2" >0.3709</td>
    </tr>
    <tr>
      <th id="T_be218_level0_row4" class="row_heading level0 row4" >4</th>
      <td id="T_be218_row4_col0" class="data row4 col0" >P20</td>
      <td id="T_be218_row4_col1" class="data row4 col1" >-0.3786</td>
      <td id="T_be218_row4_col2" class="data row4 col2" >0.4354</td>
    </tr>
    <tr>
      <th id="T_be218_level0_row5" class="row_heading level0 row5" >5</th>
      <td id="T_be218_row5_col0" class="data row5 col0" >P25</td>
      <td id="T_be218_row5_col1" class="data row5 col1" >-0.2895</td>
      <td id="T_be218_row5_col2" class="data row5 col2" >0.4891</td>
    </tr>
    <tr>
      <th id="T_be218_level0_row6" class="row_heading level0 row6" >6</th>
      <td id="T_be218_row6_col0" class="data row6 col0" >P30</td>
      <td id="T_be218_row6_col1" class="data row6 col1" >-0.2146</td>
      <td id="T_be218_row6_col2" class="data row6 col2" >0.5346</td>
    </tr>
    <tr>
      <th id="T_be218_level0_row7" class="row_heading level0 row7" >7</th>
      <td id="T_be218_row7_col0" class="data row7 col0" >P40</td>
      <td id="T_be218_row7_col1" class="data row7 col1" >-0.0936</td>
      <td id="T_be218_row7_col2" class="data row7 col2" >0.6199</td>
    </tr>
    <tr>
      <th id="T_be218_level0_row8" class="row_heading level0 row8" >8</th>
      <td id="T_be218_row8_col0" class="data row8 col0" >P50</td>
      <td id="T_be218_row8_col1" class="data row8 col1" >-0.0055</td>
      <td id="T_be218_row8_col2" class="data row8 col2" >0.7086</td>
    </tr>
    <tr>
      <th id="T_be218_level0_row9" class="row_heading level0 row9" >9</th>
      <td id="T_be218_row9_col0" class="data row9 col0" >P60</td>
      <td id="T_be218_row9_col1" class="data row9 col1" >0.0829</td>
      <td id="T_be218_row9_col2" class="data row9 col2" >0.8076</td>
    </tr>
    <tr>
      <th id="T_be218_level0_row10" class="row_heading level0 row10" >10</th>
      <td id="T_be218_row10_col0" class="data row10 col0" >P70</td>
      <td id="T_be218_row10_col1" class="data row10 col1" >0.2051</td>
      <td id="T_be218_row10_col2" class="data row10 col2" >0.9312</td>
    </tr>
    <tr>
      <th id="T_be218_level0_row11" class="row_heading level0 row11" >11</th>
      <td id="T_be218_row11_col0" class="data row11 col0" >P75</td>
      <td id="T_be218_row11_col1" class="data row11 col1" >0.2790</td>
      <td id="T_be218_row11_col2" class="data row11 col2" >1.0110</td>
    </tr>
    <tr>
      <th id="T_be218_level0_row12" class="row_heading level0 row12" >12</th>
      <td id="T_be218_row12_col0" class="data row12 col0" >P80</td>
      <td id="T_be218_row12_col1" class="data row12 col1" >0.3710</td>
      <td id="T_be218_row12_col2" class="data row12 col2" >1.0999</td>
    </tr>
    <tr>
      <th id="T_be218_level0_row13" class="row_heading level0 row13" >13</th>
      <td id="T_be218_row13_col0" class="data row13 col0" >P85</td>
      <td id="T_be218_row13_col1" class="data row13 col1" >0.4890</td>
      <td id="T_be218_row13_col2" class="data row13 col2" >1.2159</td>
    </tr>
    <tr>
      <th id="T_be218_level0_row14" class="row_heading level0 row14" >14</th>
      <td id="T_be218_row14_col0" class="data row14 col0" >P90</td>
      <td id="T_be218_row14_col1" class="data row14 col1" >0.6420</td>
      <td id="T_be218_row14_col2" class="data row14 col2" >1.3777</td>
    </tr>
    <tr>
      <th id="T_be218_level0_row15" class="row_heading level0 row15" >15</th>
      <td id="T_be218_row15_col0" class="data row15 col0" >P95</td>
      <td id="T_be218_row15_col1" class="data row15 col1" >0.9161</td>
      <td id="T_be218_row15_col2" class="data row15 col2" >1.7049</td>
    </tr>
    <tr>
      <th id="T_be218_level0_row16" class="row_heading level0 row16" >16</th>
      <td id="T_be218_row16_col0" class="data row16 col0" >P99</td>
      <td id="T_be218_row16_col1" class="data row16 col1" >1.5900</td>
      <td id="T_be218_row16_col2" class="data row16 col2" >2.6262</td>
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


    
![png](DOR_GBPUSD_Daily_files/DOR_GBPUSD_Daily_16_0.png)
    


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


    
![png](DOR_GBPUSD_Daily_files/DOR_GBPUSD_Daily_18_0.png)
    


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


    
![png](DOR_GBPUSD_Daily_files/DOR_GBPUSD_Daily_20_0.png)
    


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


    
![png](DOR_GBPUSD_Daily_files/DOR_GBPUSD_Daily_22_0.png)
    


    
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
      <td>-0.0193</td>
      <td>0.6081</td>
      <td>-0.0140</td>
    </tr>
    <tr>
      <th>Tuesday</th>
      <td>-0.0080</td>
      <td>0.5841</td>
      <td>-0.0157</td>
    </tr>
    <tr>
      <th>Wednesday</th>
      <td>-0.0131</td>
      <td>0.5942</td>
      <td>0.0000</td>
    </tr>
    <tr>
      <th>Thursday</th>
      <td>0.0511</td>
      <td>0.6277</td>
      <td>0.0258</td>
    </tr>
    <tr>
      <th>Friday</th>
      <td>-0.0050</td>
      <td>0.4563</td>
      <td>-0.0167</td>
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
      <td>0.8114</td>
      <td>0.4960</td>
      <td>0.6963</td>
    </tr>
    <tr>
      <th>Tuesday</th>
      <td>0.8686</td>
      <td>0.4721</td>
      <td>0.7634</td>
    </tr>
    <tr>
      <th>Wednesday</th>
      <td>0.8723</td>
      <td>0.4840</td>
      <td>0.7675</td>
    </tr>
    <tr>
      <th>Thursday</th>
      <td>0.8906</td>
      <td>0.5232</td>
      <td>0.7724</td>
    </tr>
    <tr>
      <th>Friday</th>
      <td>0.9059</td>
      <td>0.5372</td>
      <td>0.7923</td>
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


    
![png](DOR_GBPUSD_Daily_files/DOR_GBPUSD_Daily_24_0.png)
    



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
      <th>1986</th>
      <td>-0.0224</td>
      <td>0.6809</td>
      <td>1.0368</td>
      <td>0.9850</td>
      <td>232</td>
    </tr>
    <tr>
      <th>1987</th>
      <td>-0.0869</td>
      <td>0.6445</td>
      <td>0.9130</td>
      <td>0.8216</td>
      <td>258</td>
    </tr>
    <tr>
      <th>1988</th>
      <td>0.0157</td>
      <td>0.6953</td>
      <td>0.9301</td>
      <td>0.8058</td>
      <td>259</td>
    </tr>
    <tr>
      <th>1989</th>
      <td>0.0476</td>
      <td>0.7460</td>
      <td>1.0407</td>
      <td>0.9617</td>
      <td>258</td>
    </tr>
    <tr>
      <th>1990</th>
      <td>-0.0705</td>
      <td>0.6312</td>
      <td>0.8929</td>
      <td>0.7651</td>
      <td>258</td>
    </tr>
    <tr>
      <th>1991</th>
      <td>0.0189</td>
      <td>0.7561</td>
      <td>1.1697</td>
      <td>1.0514</td>
      <td>257</td>
    </tr>
    <tr>
      <th>1992</th>
      <td>0.0879</td>
      <td>0.9302</td>
      <td>1.2430</td>
      <td>1.0807</td>
      <td>260</td>
    </tr>
    <tr>
      <th>1993</th>
      <td>0.0100</td>
      <td>0.7942</td>
      <td>1.1472</td>
      <td>1.0410</td>
      <td>259</td>
    </tr>
    <tr>
      <th>1994</th>
      <td>-0.0215</td>
      <td>0.4645</td>
      <td>0.7403</td>
      <td>0.6714</td>
      <td>259</td>
    </tr>
    <tr>
      <th>1995</th>
      <td>0.0039</td>
      <td>0.5653</td>
      <td>0.8795</td>
      <td>0.7490</td>
      <td>258</td>
    </tr>
    <tr>
      <th>1996</th>
      <td>-0.0323</td>
      <td>0.3858</td>
      <td>0.6145</td>
      <td>0.5406</td>
      <td>260</td>
    </tr>
    <tr>
      <th>1997</th>
      <td>0.0131</td>
      <td>0.5381</td>
      <td>0.8757</td>
      <td>0.7726</td>
      <td>252</td>
    </tr>
    <tr>
      <th>1998</th>
      <td>-0.0151</td>
      <td>0.9940</td>
      <td>0.2350</td>
      <td>0.1535</td>
      <td>40</td>
    </tr>
    <tr>
      <th>1999</th>
      <td>0.0070</td>
      <td>0.4735</td>
      <td>0.5048</td>
      <td>0.5150</td>
      <td>231</td>
    </tr>
    <tr>
      <th>2000</th>
      <td>0.0352</td>
      <td>0.5679</td>
      <td>0.8758</td>
      <td>0.7902</td>
      <td>252</td>
    </tr>
    <tr>
      <th>2001</th>
      <td>0.0163</td>
      <td>0.5155</td>
      <td>0.8026</td>
      <td>0.7518</td>
      <td>253</td>
    </tr>
    <tr>
      <th>2002</th>
      <td>-0.0403</td>
      <td>0.4155</td>
      <td>0.6749</td>
      <td>0.6299</td>
      <td>260</td>
    </tr>
    <tr>
      <th>2003</th>
      <td>-0.0336</td>
      <td>0.4767</td>
      <td>0.7460</td>
      <td>0.7378</td>
      <td>296</td>
    </tr>
    <tr>
      <th>2004</th>
      <td>-0.0215</td>
      <td>0.5866</td>
      <td>0.8255</td>
      <td>0.7862</td>
      <td>313</td>
    </tr>
    <tr>
      <th>2005</th>
      <td>0.0357</td>
      <td>0.4673</td>
      <td>0.6847</td>
      <td>0.6539</td>
      <td>312</td>
    </tr>
    <tr>
      <th>2006</th>
      <td>-0.0408</td>
      <td>0.4387</td>
      <td>0.6427</td>
      <td>0.6269</td>
      <td>313</td>
    </tr>
    <tr>
      <th>2007</th>
      <td>-0.0031</td>
      <td>0.3961</td>
      <td>0.5814</td>
      <td>0.5482</td>
      <td>313</td>
    </tr>
    <tr>
      <th>2008</th>
      <td>0.0987</td>
      <td>0.8099</td>
      <td>1.1651</td>
      <td>0.8899</td>
      <td>314</td>
    </tr>
    <tr>
      <th>2009</th>
      <td>-0.0262</td>
      <td>0.8472</td>
      <td>1.3005</td>
      <td>1.2014</td>
      <td>313</td>
    </tr>
    <tr>
      <th>2010</th>
      <td>0.0137</td>
      <td>0.5800</td>
      <td>0.9372</td>
      <td>0.9015</td>
      <td>313</td>
    </tr>
    <tr>
      <th>2011</th>
      <td>0.0026</td>
      <td>0.4895</td>
      <td>0.7771</td>
      <td>0.7663</td>
      <td>312</td>
    </tr>
    <tr>
      <th>2012</th>
      <td>-0.0143</td>
      <td>0.3547</td>
      <td>0.5420</td>
      <td>0.5123</td>
      <td>314</td>
    </tr>
    <tr>
      <th>2013</th>
      <td>-0.0055</td>
      <td>0.4447</td>
      <td>0.6186</td>
      <td>0.5852</td>
      <td>313</td>
    </tr>
    <tr>
      <th>2014</th>
      <td>0.0204</td>
      <td>0.3291</td>
      <td>0.4687</td>
      <td>0.4182</td>
      <td>313</td>
    </tr>
    <tr>
      <th>2015</th>
      <td>0.0189</td>
      <td>0.4782</td>
      <td>0.7010</td>
      <td>0.6611</td>
      <td>313</td>
    </tr>
    <tr>
      <th>2016</th>
      <td>0.0594</td>
      <td>0.7307</td>
      <td>0.9723</td>
      <td>0.8365</td>
      <td>312</td>
    </tr>
    <tr>
      <th>2017</th>
      <td>-0.0277</td>
      <td>0.4960</td>
      <td>0.6940</td>
      <td>0.6368</td>
      <td>312</td>
    </tr>
    <tr>
      <th>2018</th>
      <td>0.0195</td>
      <td>0.4690</td>
      <td>0.7039</td>
      <td>0.6709</td>
      <td>313</td>
    </tr>
    <tr>
      <th>2019</th>
      <td>-0.0110</td>
      <td>0.4886</td>
      <td>0.6892</td>
      <td>0.5927</td>
      <td>313</td>
    </tr>
    <tr>
      <th>2020</th>
      <td>-0.0081</td>
      <td>0.6415</td>
      <td>0.8884</td>
      <td>0.8071</td>
      <td>314</td>
    </tr>
    <tr>
      <th>2021</th>
      <td>0.0044</td>
      <td>0.3771</td>
      <td>0.5762</td>
      <td>0.5569</td>
      <td>312</td>
    </tr>
    <tr>
      <th>2022</th>
      <td>0.0382</td>
      <td>0.6984</td>
      <td>0.9649</td>
      <td>0.8277</td>
      <td>312</td>
    </tr>
    <tr>
      <th>2023</th>
      <td>-0.0154</td>
      <td>0.4656</td>
      <td>0.7001</td>
      <td>0.6704</td>
      <td>311</td>
    </tr>
    <tr>
      <th>2024</th>
      <td>0.0059</td>
      <td>0.3637</td>
      <td>0.5351</td>
      <td>0.5124</td>
      <td>314</td>
    </tr>
    <tr>
      <th>2025</th>
      <td>-0.0226</td>
      <td>0.4228</td>
      <td>0.6109</td>
      <td>0.5736</td>
      <td>313</td>
    </tr>
    <tr>
      <th>2026</th>
      <td>-0.0455</td>
      <td>0.4543</td>
      <td>0.5687</td>
      <td>0.5153</td>
      <td>33</td>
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


    
![png](DOR_GBPUSD_Daily_files/DOR_GBPUSD_Daily_26_0.png)
    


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

    Períodos más allá de ±2σ:  592  (esperado Normal: 515)
    Períodos más allá de ±3σ:  151  (esperado Normal: 31)
    
    --- Top 15 movimientos C2C más alcistas (GBP/USD Daily) ---
    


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
      <td>2016-06-23</td>
      <td>1.45589</td>
      <td>6.584428</td>
    </tr>
    <tr>
      <th>1</th>
      <td>1992-09-15</td>
      <td>1.85970</td>
      <td>4.919605</td>
    </tr>
    <tr>
      <th>2</th>
      <td>2020-03-17</td>
      <td>1.21152</td>
      <td>4.369400</td>
    </tr>
    <tr>
      <th>3</th>
      <td>2009-01-19</td>
      <td>1.44225</td>
      <td>3.983417</td>
    </tr>
    <tr>
      <th>4</th>
      <td>2008-10-20</td>
      <td>1.71615</td>
      <td>3.858025</td>
    </tr>
    <tr>
      <th>5</th>
      <td>2022-09-22</td>
      <td>1.12621</td>
      <td>3.823036</td>
    </tr>
    <tr>
      <th>6</th>
      <td>1992-09-17</td>
      <td>1.79210</td>
      <td>3.338715</td>
    </tr>
    <tr>
      <th>7</th>
      <td>2008-11-11</td>
      <td>1.53785</td>
      <td>3.325831</td>
    </tr>
    <tr>
      <th>8</th>
      <td>2008-11-30</td>
      <td>1.53420</td>
      <td>3.254030</td>
    </tr>
    <tr>
      <th>9</th>
      <td>1988-01-14</td>
      <td>1.82750</td>
      <td>3.248588</td>
    </tr>
    <tr>
      <th>10</th>
      <td>1992-01-08</td>
      <td>1.87670</td>
      <td>3.245860</td>
    </tr>
    <tr>
      <th>11</th>
      <td>1998-09-29</td>
      <td>1.71000</td>
      <td>3.154974</td>
    </tr>
    <tr>
      <th>12</th>
      <td>2009-01-18</td>
      <td>1.48730</td>
      <td>3.123592</td>
    </tr>
    <tr>
      <th>13</th>
      <td>2008-12-17</td>
      <td>1.55025</td>
      <td>2.999801</td>
    </tr>
    <tr>
      <th>14</th>
      <td>1986-03-21</td>
      <td>1.51500</td>
      <td>2.956167</td>
    </tr>
  </tbody>
</table>
</div>


    
    --- Top 15 caídas C2C más bajistas (GBP/USD Daily) ---
    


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
      <td>1998-06-01</td>
      <td>1.63910</td>
      <td>-4.146199</td>
    </tr>
    <tr>
      <th>1</th>
      <td>2008-10-27</td>
      <td>1.55310</td>
      <td>-3.450205</td>
    </tr>
    <tr>
      <th>2</th>
      <td>1992-09-28</td>
      <td>1.72970</td>
      <td>-3.222738</td>
    </tr>
    <tr>
      <th>3</th>
      <td>1993-01-04</td>
      <td>1.50110</td>
      <td>-3.117336</td>
    </tr>
    <tr>
      <th>4</th>
      <td>2022-09-28</td>
      <td>1.08303</td>
      <td>-3.047258</td>
    </tr>
    <tr>
      <th>5</th>
      <td>2020-03-25</td>
      <td>1.18466</td>
      <td>-2.828223</td>
    </tr>
    <tr>
      <th>6</th>
      <td>2017-01-16</td>
      <td>1.20393</td>
      <td>-2.810898</td>
    </tr>
    <tr>
      <th>7</th>
      <td>2022-11-09</td>
      <td>1.13676</td>
      <td>-2.789512</td>
    </tr>
    <tr>
      <th>8</th>
      <td>1989-09-22</td>
      <td>1.57150</td>
      <td>-2.783792</td>
    </tr>
    <tr>
      <th>9</th>
      <td>1995-09-20</td>
      <td>1.55050</td>
      <td>-2.655701</td>
    </tr>
    <tr>
      <th>10</th>
      <td>2009-01-25</td>
      <td>1.36120</td>
      <td>-2.531238</td>
    </tr>
    <tr>
      <th>11</th>
      <td>1991-08-20</td>
      <td>1.64050</td>
      <td>-2.496285</td>
    </tr>
    <tr>
      <th>12</th>
      <td>1991-07-11</td>
      <td>1.60580</td>
      <td>-2.471910</td>
    </tr>
    <tr>
      <th>13</th>
      <td>1989-07-04</td>
      <td>1.58750</td>
      <td>-2.427781</td>
    </tr>
    <tr>
      <th>14</th>
      <td>1988-03-04</td>
      <td>1.77450</td>
      <td>-2.419577</td>
    </tr>
  </tbody>
</table>
</div>


    
    --- Top 15 rangos L2H más grandes (GBP/USD Daily) ---
    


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
      <td>2016-06-24</td>
      <td>1.46504</td>
      <td>1.32271</td>
      <td>10.760484</td>
    </tr>
    <tr>
      <th>1</th>
      <td>2016-10-06</td>
      <td>1.27543</td>
      <td>1.19198</td>
      <td>7.000956</td>
    </tr>
    <tr>
      <th>2</th>
      <td>2008-10-24</td>
      <td>1.61845</td>
      <td>1.52590</td>
      <td>6.065273</td>
    </tr>
    <tr>
      <th>3</th>
      <td>2020-03-18</td>
      <td>1.21294</td>
      <td>1.14497</td>
      <td>5.936400</td>
    </tr>
    <tr>
      <th>4</th>
      <td>1992-09-16</td>
      <td>1.87550</td>
      <td>1.77050</td>
      <td>5.930528</td>
    </tr>
    <tr>
      <th>5</th>
      <td>2022-09-26</td>
      <td>1.09298</td>
      <td>1.03261</td>
      <td>5.846351</td>
    </tr>
    <tr>
      <th>6</th>
      <td>2016-06-23</td>
      <td>1.50177</td>
      <td>1.42848</td>
      <td>5.130628</td>
    </tr>
    <tr>
      <th>7</th>
      <td>2008-12-18</td>
      <td>1.56140</td>
      <td>1.48830</td>
      <td>4.911644</td>
    </tr>
    <tr>
      <th>8</th>
      <td>2008-10-28</td>
      <td>1.61110</td>
      <td>1.54010</td>
      <td>4.610090</td>
    </tr>
    <tr>
      <th>9</th>
      <td>2009-01-20</td>
      <td>1.44285</td>
      <td>1.38065</td>
      <td>4.505124</td>
    </tr>
    <tr>
      <th>10</th>
      <td>1992-01-09</td>
      <td>1.87800</td>
      <td>1.79720</td>
      <td>4.495882</td>
    </tr>
    <tr>
      <th>11</th>
      <td>2008-11-12</td>
      <td>1.54810</td>
      <td>1.48310</td>
      <td>4.382712</td>
    </tr>
    <tr>
      <th>12</th>
      <td>2008-11-03</td>
      <td>1.63980</td>
      <td>1.57175</td>
      <td>4.329569</td>
    </tr>
    <tr>
      <th>13</th>
      <td>2008-10-21</td>
      <td>1.71960</td>
      <td>1.65080</td>
      <td>4.167676</td>
    </tr>
    <tr>
      <th>14</th>
      <td>2022-09-29</td>
      <td>1.12038</td>
      <td>1.07615</td>
      <td>4.110022</td>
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


    
![png](DOR_GBPUSD_Daily_files/DOR_GBPUSD_Daily_30_0.png)
    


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
    ║                  RESUMEN DOR — GBP/USD DAILY                   ║
    ╠══════════════════════════════════════════════════════════════╣
    ║  Período:  1986-02-10 → 2026-02-08
    ║  Total velas:  11,317
    ╠══════════════════════════════════════════════════════════════╣
    ║  Close-to-Close:  μ = +0.0019%  |  σ = 0.5727%
    ║    ±1σ range: [-0.57%, 0.57%]
    ║    ±2σ range: [-1.14%, 1.15%]
    ║    Kurtosis: 5.80  (>0 = fat tails)
    ║    Skew:     0.4160
    ╠══════════════════════════════════════════════════════════════╣
    ║  Low-to-High:  μ = 0.8030%  |  σ = 0.5186%
    ║    Median:  0.7086%
    ║    P90:     1.3777%
    ║    P95:     1.7049%
    ║    P99:     2.6262%
    ╚══════════════════════════════════════════════════════════════╝
    
