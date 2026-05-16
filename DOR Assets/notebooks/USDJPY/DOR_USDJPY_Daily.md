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
CSV_PATH     = '../../data/USDJPY/USDJPYDaily.csv'  # Ruta al CSV daily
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

    CSV existente: 1986-02-10 → 2026-02-09  (11,575 registros)
    https://jetta.dukascopy.com/v1/candles/day/EUR-USD/BID
    CSV ya está al día, sin registros nuevos.
    
    Período de análisis: 1986-02-10 → 2026-02-08
    Registros: 11,574
    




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
      <td>190.65</td>
      <td>190.70</td>
      <td>187.30</td>
      <td>187.60</td>
      <td>0.053333</td>
      <td>1.815270</td>
    </tr>
    <tr>
      <th>1</th>
      <td>1986-02-11</td>
      <td>187.50</td>
      <td>188.40</td>
      <td>187.20</td>
      <td>187.50</td>
      <td>0.590129</td>
      <td>0.641026</td>
    </tr>
    <tr>
      <th>2</th>
      <td>1986-02-12</td>
      <td>187.60</td>
      <td>187.80</td>
      <td>185.80</td>
      <td>186.40</td>
      <td>2.361340</td>
      <td>1.076426</td>
    </tr>
    <tr>
      <th>3</th>
      <td>1986-02-13</td>
      <td>186.45</td>
      <td>186.65</td>
      <td>181.90</td>
      <td>182.10</td>
      <td>0.441258</td>
      <td>2.611325</td>
    </tr>
    <tr>
      <th>4</th>
      <td>1986-02-14</td>
      <td>182.15</td>
      <td>182.95</td>
      <td>179.90</td>
      <td>181.30</td>
      <td>0.666297</td>
      <td>1.695386</td>
    </tr>
    <tr>
      <th>5</th>
      <td>1986-02-17</td>
      <td>181.30</td>
      <td>181.40</td>
      <td>179.75</td>
      <td>180.10</td>
      <td>0.502232</td>
      <td>0.917942</td>
    </tr>
    <tr>
      <th>6</th>
      <td>1986-02-18</td>
      <td>180.20</td>
      <td>182.60</td>
      <td>179.00</td>
      <td>179.20</td>
      <td>-0.939746</td>
      <td>2.011173</td>
    </tr>
    <tr>
      <th>7</th>
      <td>1986-02-19</td>
      <td>179.30</td>
      <td>182.20</td>
      <td>177.45</td>
      <td>180.90</td>
      <td>0.444198</td>
      <td>2.676810</td>
    </tr>
    <tr>
      <th>8</th>
      <td>1986-02-20</td>
      <td>181.05</td>
      <td>181.50</td>
      <td>178.70</td>
      <td>180.10</td>
      <td>-1.179698</td>
      <td>1.566872</td>
    </tr>
    <tr>
      <th>9</th>
      <td>1986-02-21</td>
      <td>180.10</td>
      <td>184.50</td>
      <td>180.00</td>
      <td>182.25</td>
      <td>0.357930</td>
      <td>2.500000</td>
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
<table id="T_d3c3b">
  <thead>
    <tr>
      <th class="blank level0" >&nbsp;</th>
      <th id="T_d3c3b_level0_col0" class="col_heading level0 col0" >Close-to-Close (returns)</th>
      <th id="T_d3c3b_level0_col1" class="col_heading level0 col1" >Low-to-High (returns)</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th id="T_d3c3b_level0_row0" class="row_heading level0 row0" >Mean</th>
      <td id="T_d3c3b_row0_col0" class="data row0 col0" >1.1362</td>
      <td id="T_d3c3b_row0_col1" class="data row0 col1" >0.8822</td>
    </tr>
    <tr>
      <th id="T_d3c3b_level0_row1" class="row_heading level0 row1" >Standard Error</th>
      <td id="T_d3c3b_row1_col0" class="data row1 col0" >1.1327</td>
      <td id="T_d3c3b_row1_col1" class="data row1 col1" >0.0055</td>
    </tr>
    <tr>
      <th id="T_d3c3b_level0_row2" class="row_heading level0 row2" >Median</th>
      <td id="T_d3c3b_row2_col0" class="data row2 col0" >-0.0181</td>
      <td id="T_d3c3b_row2_col1" class="data row2 col1" >0.7634</td>
    </tr>
    <tr>
      <th id="T_d3c3b_level0_row3" class="row_heading level0 row3" >Mode</th>
      <td id="T_d3c3b_row3_col0" class="data row3 col0" >-0.1000</td>
      <td id="T_d3c3b_row3_col1" class="data row3 col1" >0.6000</td>
    </tr>
    <tr>
      <th id="T_d3c3b_level0_row4" class="row_heading level0 row4" >Standard Deviation</th>
      <td id="T_d3c3b_row4_col0" class="data row4 col0" >121.8619</td>
      <td id="T_d3c3b_row4_col1" class="data row4 col1" >0.5951</td>
    </tr>
    <tr>
      <th id="T_d3c3b_level0_row5" class="row_heading level0 row5" >Sample Variance</th>
      <td id="T_d3c3b_row5_col0" class="data row5 col0" >14,850.3189</td>
      <td id="T_d3c3b_row5_col1" class="data row5 col1" >0.3541</td>
    </tr>
    <tr>
      <th id="T_d3c3b_level0_row6" class="row_heading level0 row6" >Kurtosis</th>
      <td id="T_d3c3b_row6_col0" class="data row6 col0" >11,573.3796</td>
      <td id="T_d3c3b_row6_col1" class="data row6 col1" >22.1242</td>
    </tr>
    <tr>
      <th id="T_d3c3b_level0_row7" class="row_heading level0 row7" >Skew</th>
      <td id="T_d3c3b_row7_col0" class="data row7 col0" >107.5782</td>
      <td id="T_d3c3b_row7_col1" class="data row7 col1" >2.9504</td>
    </tr>
    <tr>
      <th id="T_d3c3b_level0_row8" class="row_heading level0 row8" >Range</th>
      <td id="T_d3c3b_row8_col0" class="data row8 col0" >13,115.1241</td>
      <td id="T_d3c3b_row8_col1" class="data row8 col1" >10.5636</td>
    </tr>
    <tr>
      <th id="T_d3c3b_level0_row9" class="row_heading level0 row9" >Min</th>
      <td id="T_d3c3b_row9_col0" class="data row9 col0" >-5.0868</td>
      <td id="T_d3c3b_row9_col1" class="data row9 col1" >0.0297</td>
    </tr>
    <tr>
      <th id="T_d3c3b_level0_row10" class="row_heading level0 row10" >Max</th>
      <td id="T_d3c3b_row10_col0" class="data row10 col0" >13,110.0373</td>
      <td id="T_d3c3b_row10_col1" class="data row10 col1" >10.5933</td>
    </tr>
    <tr>
      <th id="T_d3c3b_level0_row11" class="row_heading level0 row11" >Sum</th>
      <td id="T_d3c3b_row11_col0" class="data row11 col0" >13,150.6781</td>
      <td id="T_d3c3b_row11_col1" class="data row11 col1" >10,210.8213</td>
    </tr>
    <tr>
      <th id="T_d3c3b_level0_row12" class="row_heading level0 row12" >Count</th>
      <td id="T_d3c3b_row12_col0" class="data row12 col0" >11,574.0000</td>
      <td id="T_d3c3b_row12_col1" class="data row12 col1" >11,574.0000</td>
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


    
![png](DOR_USDJPY_Daily_files/DOR_USDJPY_Daily_8_0.png)
    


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
      <td>[-5.25, -5.0)</td>
      <td>1</td>
      <td>0.00864</td>
      <td>0.00864</td>
    </tr>
    <tr>
      <th>1</th>
      <td>[-5.0, -4.75)</td>
      <td>0</td>
      <td>0.00000</td>
      <td>0.00864</td>
    </tr>
    <tr>
      <th>2</th>
      <td>[-4.75, -4.5)</td>
      <td>0</td>
      <td>0.00000</td>
      <td>0.00864</td>
    </tr>
    <tr>
      <th>3</th>
      <td>[-4.5, -4.25)</td>
      <td>0</td>
      <td>0.00000</td>
      <td>0.00864</td>
    </tr>
    <tr>
      <th>4</th>
      <td>[-4.25, -4.0)</td>
      <td>0</td>
      <td>0.00000</td>
      <td>0.00864</td>
    </tr>
    <tr>
      <th>...</th>
      <td>...</td>
      <td>...</td>
      <td>...</td>
      <td>...</td>
    </tr>
    <tr>
      <th>52457</th>
      <td>[13109.0, 13109.25)</td>
      <td>0</td>
      <td>0.00000</td>
      <td>99.99136</td>
    </tr>
    <tr>
      <th>52458</th>
      <td>[13109.25, 13109.5)</td>
      <td>0</td>
      <td>0.00000</td>
      <td>99.99136</td>
    </tr>
    <tr>
      <th>52459</th>
      <td>[13109.5, 13109.75)</td>
      <td>0</td>
      <td>0.00000</td>
      <td>99.99136</td>
    </tr>
    <tr>
      <th>52460</th>
      <td>[13109.75, 13110.0)</td>
      <td>0</td>
      <td>0.00000</td>
      <td>99.99136</td>
    </tr>
    <tr>
      <th>52461</th>
      <td>[13110.0, 13110.25)</td>
      <td>1</td>
      <td>0.00864</td>
      <td>100.00000</td>
    </tr>
  </tbody>
</table>
<p>52462 rows × 4 columns</p>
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
      <td>781</td>
      <td>6.747883</td>
      <td>6.747883</td>
    </tr>
    <tr>
      <th>1</th>
      <td>[0.25, 0.5)</td>
      <td>2047</td>
      <td>17.686193</td>
      <td>24.434076</td>
    </tr>
    <tr>
      <th>2</th>
      <td>[0.5, 0.75)</td>
      <td>2792</td>
      <td>24.123034</td>
      <td>48.557111</td>
    </tr>
    <tr>
      <th>3</th>
      <td>[0.75, 1.0)</td>
      <td>2357</td>
      <td>20.364610</td>
      <td>68.921721</td>
    </tr>
    <tr>
      <th>4</th>
      <td>[1.0, 1.25)</td>
      <td>1446</td>
      <td>12.493520</td>
      <td>81.415241</td>
    </tr>
    <tr>
      <th>5</th>
      <td>[1.25, 1.5)</td>
      <td>872</td>
      <td>7.534128</td>
      <td>88.949369</td>
    </tr>
    <tr>
      <th>6</th>
      <td>[1.5, 1.75)</td>
      <td>501</td>
      <td>4.328668</td>
      <td>93.278037</td>
    </tr>
    <tr>
      <th>7</th>
      <td>[1.75, 2.0)</td>
      <td>282</td>
      <td>2.436496</td>
      <td>95.714533</td>
    </tr>
    <tr>
      <th>8</th>
      <td>[2.0, 2.25)</td>
      <td>160</td>
      <td>1.382409</td>
      <td>97.096941</td>
    </tr>
    <tr>
      <th>9</th>
      <td>[2.25, 2.5)</td>
      <td>111</td>
      <td>0.959046</td>
      <td>98.055988</td>
    </tr>
    <tr>
      <th>10</th>
      <td>[2.5, 2.75)</td>
      <td>64</td>
      <td>0.552964</td>
      <td>98.608951</td>
    </tr>
    <tr>
      <th>11</th>
      <td>[2.75, 3.0)</td>
      <td>49</td>
      <td>0.423363</td>
      <td>99.032314</td>
    </tr>
    <tr>
      <th>12</th>
      <td>[3.0, 3.25)</td>
      <td>29</td>
      <td>0.250562</td>
      <td>99.282875</td>
    </tr>
    <tr>
      <th>13</th>
      <td>[3.25, 3.5)</td>
      <td>21</td>
      <td>0.181441</td>
      <td>99.464317</td>
    </tr>
    <tr>
      <th>14</th>
      <td>[3.5, 3.75)</td>
      <td>18</td>
      <td>0.155521</td>
      <td>99.619838</td>
    </tr>
    <tr>
      <th>15</th>
      <td>[3.75, 4.0)</td>
      <td>10</td>
      <td>0.086401</td>
      <td>99.706238</td>
    </tr>
    <tr>
      <th>16</th>
      <td>[4.0, 4.25)</td>
      <td>10</td>
      <td>0.086401</td>
      <td>99.792639</td>
    </tr>
    <tr>
      <th>17</th>
      <td>[4.25, 4.5)</td>
      <td>3</td>
      <td>0.025920</td>
      <td>99.818559</td>
    </tr>
    <tr>
      <th>18</th>
      <td>[4.5, 4.75)</td>
      <td>5</td>
      <td>0.043200</td>
      <td>99.861759</td>
    </tr>
    <tr>
      <th>19</th>
      <td>[4.75, 5.0)</td>
      <td>1</td>
      <td>0.008640</td>
      <td>99.870399</td>
    </tr>
    <tr>
      <th>20</th>
      <td>[5.0, 5.25)</td>
      <td>2</td>
      <td>0.017280</td>
      <td>99.887679</td>
    </tr>
    <tr>
      <th>21</th>
      <td>[5.25, 5.5)</td>
      <td>1</td>
      <td>0.008640</td>
      <td>99.896319</td>
    </tr>
    <tr>
      <th>22</th>
      <td>[5.5, 5.75)</td>
      <td>1</td>
      <td>0.008640</td>
      <td>99.904959</td>
    </tr>
    <tr>
      <th>23</th>
      <td>[5.75, 6.0)</td>
      <td>3</td>
      <td>0.025920</td>
      <td>99.930880</td>
    </tr>
    <tr>
      <th>24</th>
      <td>[6.0, 6.25)</td>
      <td>1</td>
      <td>0.008640</td>
      <td>99.939520</td>
    </tr>
    <tr>
      <th>25</th>
      <td>[6.25, 6.5)</td>
      <td>1</td>
      <td>0.008640</td>
      <td>99.948160</td>
    </tr>
    <tr>
      <th>26</th>
      <td>[6.5, 6.75)</td>
      <td>1</td>
      <td>0.008640</td>
      <td>99.956800</td>
    </tr>
    <tr>
      <th>27</th>
      <td>[6.75, 7.0)</td>
      <td>1</td>
      <td>0.008640</td>
      <td>99.965440</td>
    </tr>
    <tr>
      <th>28</th>
      <td>[7.0, 7.25)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.965440</td>
    </tr>
    <tr>
      <th>29</th>
      <td>[7.25, 7.5)</td>
      <td>1</td>
      <td>0.008640</td>
      <td>99.974080</td>
    </tr>
    <tr>
      <th>30</th>
      <td>[7.5, 7.75)</td>
      <td>1</td>
      <td>0.008640</td>
      <td>99.982720</td>
    </tr>
    <tr>
      <th>31</th>
      <td>[7.75, 8.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.982720</td>
    </tr>
    <tr>
      <th>32</th>
      <td>[8.0, 8.25)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.982720</td>
    </tr>
    <tr>
      <th>33</th>
      <td>[8.25, 8.5)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.982720</td>
    </tr>
    <tr>
      <th>34</th>
      <td>[8.5, 8.75)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.982720</td>
    </tr>
    <tr>
      <th>35</th>
      <td>[8.75, 9.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.982720</td>
    </tr>
    <tr>
      <th>36</th>
      <td>[9.0, 9.25)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.982720</td>
    </tr>
    <tr>
      <th>37</th>
      <td>[9.25, 9.5)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.982720</td>
    </tr>
    <tr>
      <th>38</th>
      <td>[9.5, 9.75)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.982720</td>
    </tr>
    <tr>
      <th>39</th>
      <td>[9.75, 10.0)</td>
      <td>1</td>
      <td>0.008640</td>
      <td>99.991360</td>
    </tr>
    <tr>
      <th>40</th>
      <td>[10.0, 10.25)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.991360</td>
    </tr>
    <tr>
      <th>41</th>
      <td>[10.25, 10.5)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.991360</td>
    </tr>
    <tr>
      <th>42</th>
      <td>[10.5, 10.75)</td>
      <td>1</td>
      <td>0.008640</td>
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
      <td>-59.7947</td>
      <td>62.0672</td>
      <td>11573</td>
      <td>99.99</td>
      <td>38.29</td>
      <td>61.70</td>
    </tr>
    <tr>
      <th>1</th>
      <td>±1.0σ</td>
      <td>-120.7257</td>
      <td>122.9981</td>
      <td>11573</td>
      <td>99.99</td>
      <td>68.27</td>
      <td>31.72</td>
    </tr>
    <tr>
      <th>2</th>
      <td>±1.5σ</td>
      <td>-181.6566</td>
      <td>183.9291</td>
      <td>11573</td>
      <td>99.99</td>
      <td>86.64</td>
      <td>13.35</td>
    </tr>
    <tr>
      <th>3</th>
      <td>±2.0σ</td>
      <td>-242.5875</td>
      <td>244.8600</td>
      <td>11573</td>
      <td>99.99</td>
      <td>95.45</td>
      <td>4.54</td>
    </tr>
    <tr>
      <th>4</th>
      <td>±2.5σ</td>
      <td>-303.5185</td>
      <td>305.7909</td>
      <td>11573</td>
      <td>99.99</td>
      <td>98.76</td>
      <td>1.23</td>
    </tr>
    <tr>
      <th>5</th>
      <td>±3.0σ</td>
      <td>-364.4494</td>
      <td>366.7219</td>
      <td>11573</td>
      <td>99.99</td>
      <td>99.73</td>
      <td>0.26</td>
    </tr>
    <tr>
      <th>6</th>
      <td>±3.5σ</td>
      <td>-425.3804</td>
      <td>427.6528</td>
      <td>11573</td>
      <td>99.99</td>
      <td>99.95</td>
      <td>0.04</td>
    </tr>
    <tr>
      <th>7</th>
      <td>±4.0σ</td>
      <td>-486.3113</td>
      <td>488.5838</td>
      <td>11573</td>
      <td>99.99</td>
      <td>99.99</td>
      <td>-0.00</td>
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
      <td>0.5847</td>
      <td>1.1797</td>
      <td>5348</td>
      <td>46.21</td>
      <td>38.29</td>
      <td>7.91</td>
    </tr>
    <tr>
      <th>1</th>
      <td>±1.0σ</td>
      <td>0.2872</td>
      <td>1.4773</td>
      <td>9232</td>
      <td>79.76</td>
      <td>68.27</td>
      <td>11.50</td>
    </tr>
    <tr>
      <th>2</th>
      <td>±1.5σ</td>
      <td>-0.0104</td>
      <td>1.7748</td>
      <td>10842</td>
      <td>93.68</td>
      <td>86.64</td>
      <td>7.04</td>
    </tr>
    <tr>
      <th>3</th>
      <td>±2.0σ</td>
      <td>-0.3079</td>
      <td>2.0723</td>
      <td>11127</td>
      <td>96.14</td>
      <td>95.45</td>
      <td>0.69</td>
    </tr>
    <tr>
      <th>4</th>
      <td>±2.5σ</td>
      <td>-0.6054</td>
      <td>2.3699</td>
      <td>11304</td>
      <td>97.67</td>
      <td>98.76</td>
      <td>-1.09</td>
    </tr>
    <tr>
      <th>5</th>
      <td>±3.0σ</td>
      <td>-0.9030</td>
      <td>2.6674</td>
      <td>11398</td>
      <td>98.48</td>
      <td>99.73</td>
      <td>-1.25</td>
    </tr>
    <tr>
      <th>6</th>
      <td>±3.5σ</td>
      <td>-1.2005</td>
      <td>2.9649</td>
      <td>11455</td>
      <td>98.97</td>
      <td>99.95</td>
      <td>-0.98</td>
    </tr>
    <tr>
      <th>7</th>
      <td>±4.0σ</td>
      <td>-1.4980</td>
      <td>3.2625</td>
      <td>11492</td>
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


    
![png](DOR_USDJPY_Daily_files/DOR_USDJPY_Daily_13_0.png)
    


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
<table id="T_0b121">
  <thead>
    <tr>
      <th class="blank level0" >&nbsp;</th>
      <th id="T_0b121_level0_col0" class="col_heading level0 col0" >Percentile</th>
      <th id="T_0b121_level0_col1" class="col_heading level0 col1" >Close-to-Close (%)</th>
      <th id="T_0b121_level0_col2" class="col_heading level0 col2" >Low-to-High (%)</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th id="T_0b121_level0_row0" class="row_heading level0 row0" >0</th>
      <td id="T_0b121_row0_col0" class="data row0 col0" >P1</td>
      <td id="T_0b121_row0_col1" class="data row0 col1" >-1.6062</td>
      <td id="T_0b121_row0_col2" class="data row0 col2" >0.1156</td>
    </tr>
    <tr>
      <th id="T_0b121_level0_row1" class="row_heading level0 row1" >1</th>
      <td id="T_0b121_row1_col0" class="data row1 col0" >P5</td>
      <td id="T_0b121_row1_col1" class="data row1 col1" >-0.9678</td>
      <td id="T_0b121_row1_col2" class="data row1 col2" >0.2176</td>
    </tr>
    <tr>
      <th id="T_0b121_level0_row2" class="row_heading level0 row2" >2</th>
      <td id="T_0b121_row2_col0" class="data row2 col0" >P10</td>
      <td id="T_0b121_row2_col1" class="data row2 col1" >-0.7003</td>
      <td id="T_0b121_row2_col2" class="data row2 col2" >0.3142</td>
    </tr>
    <tr>
      <th id="T_0b121_level0_row3" class="row_heading level0 row3" >3</th>
      <td id="T_0b121_row3_col0" class="data row3 col0" >P15</td>
      <td id="T_0b121_row3_col1" class="data row3 col1" >-0.5309</td>
      <td id="T_0b121_row3_col2" class="data row3 col2" >0.3887</td>
    </tr>
    <tr>
      <th id="T_0b121_level0_row4" class="row_heading level0 row4" >4</th>
      <td id="T_0b121_row4_col0" class="data row4 col0" >P20</td>
      <td id="T_0b121_row4_col1" class="data row4 col1" >-0.4098</td>
      <td id="T_0b121_row4_col2" class="data row4 col2" >0.4517</td>
    </tr>
    <tr>
      <th id="T_0b121_level0_row5" class="row_heading level0 row5" >5</th>
      <td id="T_0b121_row5_col0" class="data row5 col0" >P25</td>
      <td id="T_0b121_row5_col1" class="data row5 col1" >-0.3154</td>
      <td id="T_0b121_row5_col2" class="data row5 col2" >0.5063</td>
    </tr>
    <tr>
      <th id="T_0b121_level0_row6" class="row_heading level0 row6" >6</th>
      <td id="T_0b121_row6_col0" class="data row6 col0" >P30</td>
      <td id="T_0b121_row6_col1" class="data row6 col1" >-0.2402</td>
      <td id="T_0b121_row6_col2" class="data row6 col2" >0.5611</td>
    </tr>
    <tr>
      <th id="T_0b121_level0_row7" class="row_heading level0 row7" >7</th>
      <td id="T_0b121_row7_col0" class="data row7 col0" >P40</td>
      <td id="T_0b121_row7_col1" class="data row7 col1" >-0.1163</td>
      <td id="T_0b121_row7_col2" class="data row7 col2" >0.6583</td>
    </tr>
    <tr>
      <th id="T_0b121_level0_row8" class="row_heading level0 row8" >8</th>
      <td id="T_0b121_row8_col0" class="data row8 col0" >P50</td>
      <td id="T_0b121_row8_col1" class="data row8 col1" >-0.0181</td>
      <td id="T_0b121_row8_col2" class="data row8 col2" >0.7634</td>
    </tr>
    <tr>
      <th id="T_0b121_level0_row9" class="row_heading level0 row9" >9</th>
      <td id="T_0b121_row9_col0" class="data row9 col0" >P60</td>
      <td id="T_0b121_row9_col1" class="data row9 col1" >0.0857</td>
      <td id="T_0b121_row9_col2" class="data row9 col2" >0.8759</td>
    </tr>
    <tr>
      <th id="T_0b121_level0_row10" class="row_heading level0 row10" >10</th>
      <td id="T_0b121_row10_col0" class="data row10 col0" >P70</td>
      <td id="T_0b121_row10_col1" class="data row10 col1" >0.2249</td>
      <td id="T_0b121_row10_col2" class="data row10 col2" >1.0186</td>
    </tr>
    <tr>
      <th id="T_0b121_level0_row11" class="row_heading level0 row11" >11</th>
      <td id="T_0b121_row11_col0" class="data row11 col0" >P75</td>
      <td id="T_0b121_row11_col1" class="data row11 col1" >0.3053</td>
      <td id="T_0b121_row11_col2" class="data row11 col2" >1.1046</td>
    </tr>
    <tr>
      <th id="T_0b121_level0_row12" class="row_heading level0 row12" >12</th>
      <td id="T_0b121_row12_col0" class="data row12 col0" >P80</td>
      <td id="T_0b121_row12_col1" class="data row12 col1" >0.4039</td>
      <td id="T_0b121_row12_col2" class="data row12 col2" >1.2106</td>
    </tr>
    <tr>
      <th id="T_0b121_level0_row13" class="row_heading level0 row13" >13</th>
      <td id="T_0b121_row13_col0" class="data row13 col0" >P85</td>
      <td id="T_0b121_row13_col1" class="data row13 col1" >0.5373</td>
      <td id="T_0b121_row13_col2" class="data row13 col2" >1.3483</td>
    </tr>
    <tr>
      <th id="T_0b121_level0_row14" class="row_heading level0 row14" >14</th>
      <td id="T_0b121_row14_col0" class="data row14 col0" >P90</td>
      <td id="T_0b121_row14_col1" class="data row14 col1" >0.7249</td>
      <td id="T_0b121_row14_col2" class="data row14 col2" >1.5501</td>
    </tr>
    <tr>
      <th id="T_0b121_level0_row15" class="row_heading level0 row15" >15</th>
      <td id="T_0b121_row15_col0" class="data row15 col0" >P95</td>
      <td id="T_0b121_row15_col1" class="data row15 col1" >1.0306</td>
      <td id="T_0b121_row15_col2" class="data row15 col2" >1.9108</td>
    </tr>
    <tr>
      <th id="T_0b121_level0_row16" class="row_heading level0 row16" >16</th>
      <td id="T_0b121_row16_col0" class="data row16 col0" >P99</td>
      <td id="T_0b121_row16_col1" class="data row16 col1" >1.8360</td>
      <td id="T_0b121_row16_col2" class="data row16 col2" >2.9690</td>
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


    
![png](DOR_USDJPY_Daily_files/DOR_USDJPY_Daily_16_0.png)
    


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


    
![png](DOR_USDJPY_Daily_files/DOR_USDJPY_Daily_18_0.png)
    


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


    
![png](DOR_USDJPY_Daily_files/DOR_USDJPY_Daily_20_0.png)
    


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


    
![png](DOR_USDJPY_Daily_files/DOR_USDJPY_Daily_22_0.png)
    


    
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
      <td>0.0078</td>
      <td>0.6559</td>
      <td>-0.0112</td>
    </tr>
    <tr>
      <th>Tuesday</th>
      <td>0.0005</td>
      <td>0.6686</td>
      <td>-0.0303</td>
    </tr>
    <tr>
      <th>Wednesday</th>
      <td>0.0244</td>
      <td>0.6886</td>
      <td>-0.0128</td>
    </tr>
    <tr>
      <th>Thursday</th>
      <td>0.0025</td>
      <td>0.6851</td>
      <td>0.0000</td>
    </tr>
    <tr>
      <th>Friday</th>
      <td>-0.0155</td>
      <td>0.4869</td>
      <td>-0.0375</td>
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
      <td>0.8656</td>
      <td>0.5141</td>
      <td>0.7542</td>
    </tr>
    <tr>
      <th>Tuesday</th>
      <td>0.9246</td>
      <td>0.5422</td>
      <td>0.8004</td>
    </tr>
    <tr>
      <th>Wednesday</th>
      <td>0.9717</td>
      <td>0.6072</td>
      <td>0.8400</td>
    </tr>
    <tr>
      <th>Thursday</th>
      <td>0.9888</td>
      <td>0.6464</td>
      <td>0.8367</td>
    </tr>
    <tr>
      <th>Friday</th>
      <td>0.9850</td>
      <td>0.5998</td>
      <td>0.8450</td>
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


    
![png](DOR_USDJPY_Daily_files/DOR_USDJPY_Daily_24_0.png)
    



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
      <td>0.0752</td>
      <td>0.7617</td>
      <td>1.0461</td>
      <td>0.9130</td>
      <td>232</td>
    </tr>
    <tr>
      <th>1987</th>
      <td>0.1002</td>
      <td>0.7318</td>
      <td>0.9754</td>
      <td>0.8442</td>
      <td>259</td>
    </tr>
    <tr>
      <th>1988</th>
      <td>-0.0018</td>
      <td>0.6907</td>
      <td>0.8569</td>
      <td>0.7064</td>
      <td>259</td>
    </tr>
    <tr>
      <th>1989</th>
      <td>-0.0594</td>
      <td>0.7204</td>
      <td>0.9720</td>
      <td>0.8679</td>
      <td>258</td>
    </tr>
    <tr>
      <th>1990</th>
      <td>0.0353</td>
      <td>0.7334</td>
      <td>0.9828</td>
      <td>0.8132</td>
      <td>257</td>
    </tr>
    <tr>
      <th>1991</th>
      <td>0.0318</td>
      <td>0.6632</td>
      <td>1.0130</td>
      <td>0.9564</td>
      <td>258</td>
    </tr>
    <tr>
      <th>1992</th>
      <td>-0.0003</td>
      <td>0.5666</td>
      <td>0.8623</td>
      <td>0.7745</td>
      <td>260</td>
    </tr>
    <tr>
      <th>1993</th>
      <td>0.0435</td>
      <td>0.7368</td>
      <td>1.0462</td>
      <td>0.8723</td>
      <td>259</td>
    </tr>
    <tr>
      <th>1994</th>
      <td>0.0456</td>
      <td>0.6563</td>
      <td>0.9693</td>
      <td>0.8687</td>
      <td>259</td>
    </tr>
    <tr>
      <th>1995</th>
      <td>-0.0081</td>
      <td>0.9055</td>
      <td>1.2862</td>
      <td>1.0938</td>
      <td>258</td>
    </tr>
    <tr>
      <th>1996</th>
      <td>-0.0401</td>
      <td>0.4814</td>
      <td>0.7818</td>
      <td>0.6837</td>
      <td>260</td>
    </tr>
    <tr>
      <th>1997</th>
      <td>-0.0490</td>
      <td>0.7724</td>
      <td>1.1267</td>
      <td>0.9795</td>
      <td>259</td>
    </tr>
    <tr>
      <th>1998</th>
      <td>0.0710</td>
      <td>1.0869</td>
      <td>1.5937</td>
      <td>1.3524</td>
      <td>259</td>
    </tr>
    <tr>
      <th>1999</th>
      <td>0.0405</td>
      <td>0.8213</td>
      <td>1.2768</td>
      <td>1.1012</td>
      <td>260</td>
    </tr>
    <tr>
      <th>2000</th>
      <td>-0.0452</td>
      <td>0.6345</td>
      <td>1.0010</td>
      <td>0.8681</td>
      <td>253</td>
    </tr>
    <tr>
      <th>2001</th>
      <td>-0.0548</td>
      <td>0.6386</td>
      <td>0.9669</td>
      <td>0.8529</td>
      <td>253</td>
    </tr>
    <tr>
      <th>2002</th>
      <td>0.0429</td>
      <td>0.6104</td>
      <td>0.9508</td>
      <td>0.8772</td>
      <td>260</td>
    </tr>
    <tr>
      <th>2003</th>
      <td>0.0354</td>
      <td>0.4821</td>
      <td>0.7768</td>
      <td>0.7204</td>
      <td>295</td>
    </tr>
    <tr>
      <th>2004</th>
      <td>0.0162</td>
      <td>0.5627</td>
      <td>0.8475</td>
      <td>0.7618</td>
      <td>313</td>
    </tr>
    <tr>
      <th>2005</th>
      <td>-0.0432</td>
      <td>0.4843</td>
      <td>0.7314</td>
      <td>0.7037</td>
      <td>312</td>
    </tr>
    <tr>
      <th>2006</th>
      <td>-0.0021</td>
      <td>0.4606</td>
      <td>0.7423</td>
      <td>0.6908</td>
      <td>313</td>
    </tr>
    <tr>
      <th>2007</th>
      <td>0.0211</td>
      <td>0.5662</td>
      <td>0.7722</td>
      <td>0.6579</td>
      <td>313</td>
    </tr>
    <tr>
      <th>2008</th>
      <td>0.0713</td>
      <td>0.9302</td>
      <td>1.3221</td>
      <td>1.1268</td>
      <td>314</td>
    </tr>
    <tr>
      <th>2009</th>
      <td>-0.0052</td>
      <td>0.7754</td>
      <td>1.1938</td>
      <td>1.1037</td>
      <td>313</td>
    </tr>
    <tr>
      <th>2010</th>
      <td>0.0453</td>
      <td>0.5735</td>
      <td>0.9182</td>
      <td>0.8524</td>
      <td>313</td>
    </tr>
    <tr>
      <th>2011</th>
      <td>0.0178</td>
      <td>0.4985</td>
      <td>0.7718</td>
      <td>0.6465</td>
      <td>312</td>
    </tr>
    <tr>
      <th>2012</th>
      <td>-0.0363</td>
      <td>0.4503</td>
      <td>0.6366</td>
      <td>0.5835</td>
      <td>314</td>
    </tr>
    <tr>
      <th>2013</th>
      <td>-0.0599</td>
      <td>0.7226</td>
      <td>0.9758</td>
      <td>0.8925</td>
      <td>313</td>
    </tr>
    <tr>
      <th>2014</th>
      <td>-0.0403</td>
      <td>0.4576</td>
      <td>0.5992</td>
      <td>0.4969</td>
      <td>313</td>
    </tr>
    <tr>
      <th>2015</th>
      <td>-0.0001</td>
      <td>0.4501</td>
      <td>0.6633</td>
      <td>0.5862</td>
      <td>313</td>
    </tr>
    <tr>
      <th>2016</th>
      <td>0.0120</td>
      <td>0.6937</td>
      <td>0.9908</td>
      <td>0.8557</td>
      <td>312</td>
    </tr>
    <tr>
      <th>2017</th>
      <td>0.0124</td>
      <td>0.4924</td>
      <td>0.7056</td>
      <td>0.6804</td>
      <td>312</td>
    </tr>
    <tr>
      <th>2018</th>
      <td>0.0097</td>
      <td>0.3902</td>
      <td>0.5621</td>
      <td>0.5422</td>
      <td>313</td>
    </tr>
    <tr>
      <th>2019</th>
      <td>0.0033</td>
      <td>0.3328</td>
      <td>0.4676</td>
      <td>0.4156</td>
      <td>313</td>
    </tr>
    <tr>
      <th>2020</th>
      <td>0.0176</td>
      <td>0.4841</td>
      <td>0.5997</td>
      <td>0.4772</td>
      <td>314</td>
    </tr>
    <tr>
      <th>2021</th>
      <td>-0.0345</td>
      <td>0.3090</td>
      <td>0.4640</td>
      <td>0.4476</td>
      <td>312</td>
    </tr>
    <tr>
      <th>2022</th>
      <td>-0.0387</td>
      <td>0.6807</td>
      <td>0.9115</td>
      <td>0.7744</td>
      <td>312</td>
    </tr>
    <tr>
      <th>2023</th>
      <td>-0.0226</td>
      <td>0.5632</td>
      <td>0.8221</td>
      <td>0.7462</td>
      <td>312</td>
    </tr>
    <tr>
      <th>2024</th>
      <td>-0.0337</td>
      <td>0.5836</td>
      <td>0.8125</td>
      <td>0.6928</td>
      <td>314</td>
    </tr>
    <tr>
      <th>2025</th>
      <td>0.0036</td>
      <td>0.5672</td>
      <td>0.7955</td>
      <td>0.7364</td>
      <td>313</td>
    </tr>
    <tr>
      <th>2026</th>
      <td>397.2651</td>
      <td>2282.1662</td>
      <td>0.6725</td>
      <td>0.5156</td>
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


    
![png](DOR_USDJPY_Daily_files/DOR_USDJPY_Daily_26_0.png)
    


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

    Períodos más allá de ±2σ:  1  (esperado Normal: 527)
    Períodos más allá de ±3σ:  1  (esperado Normal: 31)
    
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
      <td>2026-02-08</td>
      <td>157.247</td>
      <td>13110.037300</td>
    </tr>
    <tr>
      <th>1</th>
      <td>1998-10-06</td>
      <td>130.350</td>
      <td>6.870542</td>
    </tr>
    <tr>
      <th>2</th>
      <td>1998-06-16</td>
      <td>143.040</td>
      <td>4.906491</td>
    </tr>
    <tr>
      <th>3</th>
      <td>1994-02-11</td>
      <td>107.000</td>
      <td>4.563667</td>
    </tr>
    <tr>
      <th>4</th>
      <td>2022-12-19</td>
      <td>136.972</td>
      <td>3.854786</td>
    </tr>
    <tr>
      <th>5</th>
      <td>1995-09-20</td>
      <td>102.550</td>
      <td>3.606789</td>
    </tr>
    <tr>
      <th>6</th>
      <td>1995-03-30</td>
      <td>89.620</td>
      <td>3.547083</td>
    </tr>
    <tr>
      <th>7</th>
      <td>2008-10-23</td>
      <td>97.590</td>
      <td>3.530585</td>
    </tr>
    <tr>
      <th>8</th>
      <td>1991-01-16</td>
      <td>136.850</td>
      <td>3.439153</td>
    </tr>
    <tr>
      <th>9</th>
      <td>1997-08-07</td>
      <td>118.490</td>
      <td>3.394415</td>
    </tr>
    <tr>
      <th>10</th>
      <td>1998-09-02</td>
      <td>138.190</td>
      <td>3.173063</td>
    </tr>
    <tr>
      <th>11</th>
      <td>2016-04-27</td>
      <td>111.525</td>
      <td>3.166454</td>
    </tr>
    <tr>
      <th>12</th>
      <td>2022-11-09</td>
      <td>146.199</td>
      <td>3.150267</td>
    </tr>
    <tr>
      <th>13</th>
      <td>1998-09-10</td>
      <td>135.070</td>
      <td>3.146239</td>
    </tr>
    <tr>
      <th>14</th>
      <td>1992-01-16</td>
      <td>128.000</td>
      <td>3.142627</td>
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
      <td>2008-10-27</td>
      <td>93.200</td>
      <td>-5.086817</td>
    </tr>
    <tr>
      <th>1</th>
      <td>1993-08-18</td>
      <td>101.600</td>
      <td>-3.987904</td>
    </tr>
    <tr>
      <th>2</th>
      <td>1988-01-04</td>
      <td>123.250</td>
      <td>-3.973510</td>
    </tr>
    <tr>
      <th>3</th>
      <td>1988-01-14</td>
      <td>126.100</td>
      <td>-3.850553</td>
    </tr>
    <tr>
      <th>4</th>
      <td>2013-04-03</td>
      <td>92.860</td>
      <td>-3.695176</td>
    </tr>
    <tr>
      <th>5</th>
      <td>1995-08-14</td>
      <td>93.670</td>
      <td>-3.681234</td>
    </tr>
    <tr>
      <th>6</th>
      <td>1995-08-01</td>
      <td>88.090</td>
      <td>-3.410088</td>
    </tr>
    <tr>
      <th>7</th>
      <td>2011-10-30</td>
      <td>75.764</td>
      <td>-3.253652</td>
    </tr>
    <tr>
      <th>8</th>
      <td>1999-01-11</td>
      <td>108.840</td>
      <td>-3.150027</td>
    </tr>
    <tr>
      <th>9</th>
      <td>1998-09-08</td>
      <td>132.020</td>
      <td>-3.012048</td>
    </tr>
    <tr>
      <th>10</th>
      <td>2020-03-12</td>
      <td>104.665</td>
      <td>-2.997247</td>
    </tr>
    <tr>
      <th>11</th>
      <td>2010-09-14</td>
      <td>83.080</td>
      <td>-2.949594</td>
    </tr>
    <tr>
      <th>12</th>
      <td>2008-11-12</td>
      <td>94.805</td>
      <td>-2.853776</td>
    </tr>
    <tr>
      <th>13</th>
      <td>2008-03-17</td>
      <td>97.100</td>
      <td>-2.749261</td>
    </tr>
    <tr>
      <th>14</th>
      <td>2014-10-30</td>
      <td>109.228</td>
      <td>-2.734664</td>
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
      <td>1998-10-08</td>
      <td>123.400</td>
      <td>111.580</td>
      <td>10.593296</td>
    </tr>
    <tr>
      <th>1</th>
      <td>1998-10-07</td>
      <td>130.720</td>
      <td>118.900</td>
      <td>9.941127</td>
    </tr>
    <tr>
      <th>2</th>
      <td>2008-10-28</td>
      <td>99.690</td>
      <td>92.625</td>
      <td>7.627530</td>
    </tr>
    <tr>
      <th>3</th>
      <td>2008-10-24</td>
      <td>97.605</td>
      <td>90.880</td>
      <td>7.399868</td>
    </tr>
    <tr>
      <th>4</th>
      <td>2016-06-24</td>
      <td>105.705</td>
      <td>98.955</td>
      <td>6.821282</td>
    </tr>
    <tr>
      <th>5</th>
      <td>2010-05-06</td>
      <td>93.970</td>
      <td>88.100</td>
      <td>6.662883</td>
    </tr>
    <tr>
      <th>6</th>
      <td>2011-03-16</td>
      <td>81.166</td>
      <td>76.388</td>
      <td>6.254909</td>
    </tr>
    <tr>
      <th>7</th>
      <td>2006-10-01</td>
      <td>118.150</td>
      <td>111.299</td>
      <td>6.155491</td>
    </tr>
    <tr>
      <th>8</th>
      <td>1998-09-09</td>
      <td>138.260</td>
      <td>130.470</td>
      <td>5.970721</td>
    </tr>
    <tr>
      <th>9</th>
      <td>1998-06-17</td>
      <td>144.140</td>
      <td>136.020</td>
      <td>5.969710</td>
    </tr>
    <tr>
      <th>10</th>
      <td>1995-09-21</td>
      <td>103.000</td>
      <td>97.220</td>
      <td>5.945279</td>
    </tr>
    <tr>
      <th>11</th>
      <td>1993-08-19</td>
      <td>106.750</td>
      <td>101.050</td>
      <td>5.640772</td>
    </tr>
    <tr>
      <th>12</th>
      <td>2022-12-20</td>
      <td>137.472</td>
      <td>130.566</td>
      <td>5.289279</td>
    </tr>
    <tr>
      <th>13</th>
      <td>2011-10-31</td>
      <td>79.526</td>
      <td>75.573</td>
      <td>5.230704</td>
    </tr>
    <tr>
      <th>14</th>
      <td>1994-02-14</td>
      <td>106.520</td>
      <td>101.250</td>
      <td>5.204938</td>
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


    
![png](DOR_USDJPY_Daily_files/DOR_USDJPY_Daily_30_0.png)
    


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
    ║  Período:  1986-02-10 → 2026-02-08
    ║  Total velas:  11,574
    ╠══════════════════════════════════════════════════════════════╣
    ║  Close-to-Close:  μ = +1.1362%  |  σ = 121.8619%
    ║    ±1σ range: [-120.73%, 123.00%]
    ║    ±2σ range: [-242.59%, 244.86%]
    ║    Kurtosis: 11573.38  (>0 = fat tails)
    ║    Skew:     107.5782
    ╠══════════════════════════════════════════════════════════════╣
    ║  Low-to-High:  μ = 0.8822%  |  σ = 0.5951%
    ║    Median:  0.7634%
    ║    P90:     1.5501%
    ║    P95:     1.9108%
    ║    P99:     2.9690%
    ╚══════════════════════════════════════════════════════════════╝
    
