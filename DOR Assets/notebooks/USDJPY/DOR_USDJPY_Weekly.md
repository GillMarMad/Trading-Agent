# DOR Analysis — Weekly
**Distribution of Returns (Distribución de Retornos)**

Two core analyses:
1. **Close-to-Close (C2C):** cambio semanal en returns del cierre al cierre siguiente
2. **Low-to-High (L2H):** rango semanal en returns (high - low)

---


```python
# ============================================================
# CONFIGURACIÓN — Modificar solo esta celda para otro activo
# ============================================================
ASSET_NAME   = 'EUR/USD'                          # Nombre para títulos y gráficos
PAIR         = 'EUR-USD'                          # Par para Dukascopy API
SIDE         = 'BID'                              # BID o ASK
DAILY_CSV    = '../../data/USDJPY/USDJPYDaily.csv'   # Ruta al CSV daily (fuente)
CSV_PATH     = '../../data/USDJPY/USDJPYWeekly.csv'  # Ruta al CSV weekly (destino)
RESAMPLE_TF  = 'W'                                # Timeframe de resample
BIN_SIZE     = 0.5                                # Tamaño de bin para intervalos (% returns)
HIST_BINS    = 100                                # Cantidad de bins para histogramas
ROLLING_FAST   = 4
ROLLING_MED    = 13
ROLLING_SLOW   = 52
TIMEFRAME_LABEL = 'Weekly'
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
    Weekly CSV actualizado: 2,088 registros
    
    Período: 1986-02-16 → 2026-02-08
    Registros: 2,087
    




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
      <td>1986-02-16</td>
      <td>190.65</td>
      <td>190.70</td>
      <td>179.90</td>
      <td>181.30</td>
      <td>-0.521262</td>
      <td>6.003335</td>
    </tr>
    <tr>
      <th>1</th>
      <td>1986-02-23</td>
      <td>181.30</td>
      <td>184.50</td>
      <td>177.45</td>
      <td>182.25</td>
      <td>1.137625</td>
      <td>3.972950</td>
    </tr>
    <tr>
      <th>2</th>
      <td>1986-03-02</td>
      <td>182.10</td>
      <td>183.20</td>
      <td>178.00</td>
      <td>180.20</td>
      <td>0.501952</td>
      <td>2.921348</td>
    </tr>
    <tr>
      <th>3</th>
      <td>1986-03-09</td>
      <td>180.10</td>
      <td>181.85</td>
      <td>178.70</td>
      <td>179.30</td>
      <td>1.414027</td>
      <td>1.762731</td>
    </tr>
    <tr>
      <th>4</th>
      <td>1986-03-16</td>
      <td>179.30</td>
      <td>180.90</td>
      <td>176.10</td>
      <td>176.80</td>
      <td>0.255174</td>
      <td>2.725724</td>
    </tr>
    <tr>
      <th>5</th>
      <td>1986-03-23</td>
      <td>176.50</td>
      <td>177.50</td>
      <td>174.35</td>
      <td>176.35</td>
      <td>-1.864218</td>
      <td>1.806711</td>
    </tr>
    <tr>
      <th>6</th>
      <td>1986-03-30</td>
      <td>176.80</td>
      <td>181.10</td>
      <td>176.80</td>
      <td>179.70</td>
      <td>-0.443213</td>
      <td>2.432127</td>
    </tr>
    <tr>
      <th>7</th>
      <td>1986-04-06</td>
      <td>179.85</td>
      <td>180.80</td>
      <td>177.00</td>
      <td>180.50</td>
      <td>1.148781</td>
      <td>2.146893</td>
    </tr>
    <tr>
      <th>8</th>
      <td>1986-04-13</td>
      <td>180.60</td>
      <td>183.35</td>
      <td>177.20</td>
      <td>178.45</td>
      <td>2.439724</td>
      <td>3.470655</td>
    </tr>
    <tr>
      <th>9</th>
      <td>1986-04-20</td>
      <td>178.50</td>
      <td>179.80</td>
      <td>172.40</td>
      <td>174.20</td>
      <td>4.062127</td>
      <td>4.292343</td>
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

    === EUR/USD Weekly ===
    




<style type="text/css">
</style>
<table id="T_369b9">
  <thead>
    <tr>
      <th class="blank level0" >&nbsp;</th>
      <th id="T_369b9_level0_col0" class="col_heading level0 col0" >Close-to-Close (returns)</th>
      <th id="T_369b9_level0_col1" class="col_heading level0 col1" >Low-to-High (returns)</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th id="T_369b9_level0_row0" class="row_heading level0 row0" >Mean</th>
      <td id="T_369b9_row0_col0" class="data row0 col0" >6.3001</td>
      <td id="T_369b9_row0_col1" class="data row0 col1" >2.2204</td>
    </tr>
    <tr>
      <th id="T_369b9_level0_row1" class="row_heading level0 row1" >Standard Error</th>
      <td id="T_369b9_row1_col0" class="data row1 col0" >6.2818</td>
      <td id="T_369b9_row1_col1" class="data row1 col1" >0.0274</td>
    </tr>
    <tr>
      <th id="T_369b9_level0_row2" class="row_heading level0 row2" >Median</th>
      <td id="T_369b9_row2_col0" class="data row2 col0" >-0.0704</td>
      <td id="T_369b9_row2_col1" class="data row2 col1" >1.9301</td>
    </tr>
    <tr>
      <th id="T_369b9_level0_row3" class="row_heading level0 row3" >Mode</th>
      <td id="T_369b9_row3_col0" class="data row3 col0" >-0.3000</td>
      <td id="T_369b9_row3_col1" class="data row3 col1" >1.8000</td>
    </tr>
    <tr>
      <th id="T_369b9_level0_row4" class="row_heading level0 row4" >Standard Deviation</th>
      <td id="T_369b9_row4_col0" class="data row4 col0" >286.9777</td>
      <td id="T_369b9_row4_col1" class="data row4 col1" >1.2527</td>
    </tr>
    <tr>
      <th id="T_369b9_level0_row5" class="row_heading level0 row5" >Sample Variance</th>
      <td id="T_369b9_row5_col0" class="data row5 col0" >82,356.2289</td>
      <td id="T_369b9_row5_col1" class="data row5 col1" >1.5693</td>
    </tr>
    <tr>
      <th id="T_369b9_level0_row6" class="row_heading level0 row6" >Kurtosis</th>
      <td id="T_369b9_row6_col0" class="data row6 col0" >2,086.8820</td>
      <td id="T_369b9_row6_col1" class="data row6 col1" >33.7002</td>
    </tr>
    <tr>
      <th id="T_369b9_level0_row7" class="row_heading level0 row7" >Skew</th>
      <td id="T_369b9_row7_col0" class="data row7 col0" >45.6818</td>
      <td id="T_369b9_row7_col1" class="data row7 col1" >3.4460</td>
    </tr>
    <tr>
      <th id="T_369b9_level0_row8" class="row_heading level0 row8" >Range</th>
      <td id="T_369b9_row8_col0" class="data row8 col0" >13,116.0942</td>
      <td id="T_369b9_row8_col1" class="data row8 col1" >21.4838</td>
    </tr>
    <tr>
      <th id="T_369b9_level0_row9" class="row_heading level0 row9" >Min</th>
      <td id="T_369b9_row9_col0" class="data row9 col0" >-6.0569</td>
      <td id="T_369b9_row9_col1" class="data row9 col1" >0.3570</td>
    </tr>
    <tr>
      <th id="T_369b9_level0_row10" class="row_heading level0 row10" >Max</th>
      <td id="T_369b9_row10_col0" class="data row10 col0" >13,110.0373</td>
      <td id="T_369b9_row10_col1" class="data row10 col1" >21.8408</td>
    </tr>
    <tr>
      <th id="T_369b9_level0_row11" class="row_heading level0 row11" >Sum</th>
      <td id="T_369b9_row11_col0" class="data row11 col0" >13,148.2998</td>
      <td id="T_369b9_row11_col1" class="data row11 col1" >4,633.9203</td>
    </tr>
    <tr>
      <th id="T_369b9_level0_row12" class="row_heading level0 row12" >Count</th>
      <td id="T_369b9_row12_col0" class="data row12 col0" >2,087.0000</td>
      <td id="T_369b9_row12_col1" class="data row12 col1" >2,087.0000</td>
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


    
![png](DOR_USDJPY_Weekly_files/DOR_USDJPY_Weekly_8_0.png)
    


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

    === Close-to-Close — Intervalos de 0.5% returns ===
    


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
      <td>[-6.5, -6.0)</td>
      <td>1</td>
      <td>0.047916</td>
      <td>0.047916</td>
    </tr>
    <tr>
      <th>1</th>
      <td>[-6.0, -5.5)</td>
      <td>1</td>
      <td>0.047916</td>
      <td>0.095831</td>
    </tr>
    <tr>
      <th>2</th>
      <td>[-5.5, -5.0)</td>
      <td>1</td>
      <td>0.047916</td>
      <td>0.143747</td>
    </tr>
    <tr>
      <th>3</th>
      <td>[-5.0, -4.5)</td>
      <td>2</td>
      <td>0.095831</td>
      <td>0.239578</td>
    </tr>
    <tr>
      <th>4</th>
      <td>[-4.5, -4.0)</td>
      <td>6</td>
      <td>0.287494</td>
      <td>0.527072</td>
    </tr>
    <tr>
      <th>...</th>
      <td>...</td>
      <td>...</td>
      <td>...</td>
      <td>...</td>
    </tr>
    <tr>
      <th>26229</th>
      <td>[13108.0, 13108.5)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.952084</td>
    </tr>
    <tr>
      <th>26230</th>
      <td>[13108.5, 13109.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.952084</td>
    </tr>
    <tr>
      <th>26231</th>
      <td>[13109.0, 13109.5)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.952084</td>
    </tr>
    <tr>
      <th>26232</th>
      <td>[13109.5, 13110.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.952084</td>
    </tr>
    <tr>
      <th>26233</th>
      <td>[13110.0, 13110.5)</td>
      <td>1</td>
      <td>0.047916</td>
      <td>100.000000</td>
    </tr>
  </tbody>
</table>
<p>26234 rows × 4 columns</p>
</div>


    
    === Low-to-High — Intervalos de 0.5% returns ===
    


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
      <td>[0.0, 0.5)</td>
      <td>6</td>
      <td>0.287494</td>
      <td>0.287494</td>
    </tr>
    <tr>
      <th>1</th>
      <td>[0.5, 1.0)</td>
      <td>145</td>
      <td>6.947772</td>
      <td>7.235266</td>
    </tr>
    <tr>
      <th>2</th>
      <td>[1.0, 1.5)</td>
      <td>466</td>
      <td>22.328701</td>
      <td>29.563967</td>
    </tr>
    <tr>
      <th>3</th>
      <td>[1.5, 2.0)</td>
      <td>488</td>
      <td>23.382846</td>
      <td>52.946814</td>
    </tr>
    <tr>
      <th>4</th>
      <td>[2.0, 2.5)</td>
      <td>357</td>
      <td>17.105894</td>
      <td>70.052707</td>
    </tr>
    <tr>
      <th>5</th>
      <td>[2.5, 3.0)</td>
      <td>252</td>
      <td>12.074748</td>
      <td>82.127456</td>
    </tr>
    <tr>
      <th>6</th>
      <td>[3.0, 3.5)</td>
      <td>138</td>
      <td>6.612362</td>
      <td>88.739818</td>
    </tr>
    <tr>
      <th>7</th>
      <td>[3.5, 4.0)</td>
      <td>71</td>
      <td>3.402012</td>
      <td>92.141830</td>
    </tr>
    <tr>
      <th>8</th>
      <td>[4.0, 4.5)</td>
      <td>63</td>
      <td>3.018687</td>
      <td>95.160517</td>
    </tr>
    <tr>
      <th>9</th>
      <td>[4.5, 5.0)</td>
      <td>32</td>
      <td>1.533301</td>
      <td>96.693819</td>
    </tr>
    <tr>
      <th>10</th>
      <td>[5.0, 5.5)</td>
      <td>21</td>
      <td>1.006229</td>
      <td>97.700048</td>
    </tr>
    <tr>
      <th>11</th>
      <td>[5.5, 6.0)</td>
      <td>18</td>
      <td>0.862482</td>
      <td>98.562530</td>
    </tr>
    <tr>
      <th>12</th>
      <td>[6.0, 6.5)</td>
      <td>13</td>
      <td>0.622904</td>
      <td>99.185434</td>
    </tr>
    <tr>
      <th>13</th>
      <td>[6.5, 7.0)</td>
      <td>5</td>
      <td>0.239578</td>
      <td>99.425012</td>
    </tr>
    <tr>
      <th>14</th>
      <td>[7.0, 7.5)</td>
      <td>3</td>
      <td>0.143747</td>
      <td>99.568759</td>
    </tr>
    <tr>
      <th>15</th>
      <td>[7.5, 8.0)</td>
      <td>4</td>
      <td>0.191663</td>
      <td>99.760422</td>
    </tr>
    <tr>
      <th>16</th>
      <td>[8.0, 8.5)</td>
      <td>1</td>
      <td>0.047916</td>
      <td>99.808337</td>
    </tr>
    <tr>
      <th>17</th>
      <td>[8.5, 9.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.808337</td>
    </tr>
    <tr>
      <th>18</th>
      <td>[9.0, 9.5)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.808337</td>
    </tr>
    <tr>
      <th>19</th>
      <td>[9.5, 10.0)</td>
      <td>2</td>
      <td>0.095831</td>
      <td>99.904169</td>
    </tr>
    <tr>
      <th>20</th>
      <td>[10.0, 10.5)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.904169</td>
    </tr>
    <tr>
      <th>21</th>
      <td>[10.5, 11.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.904169</td>
    </tr>
    <tr>
      <th>22</th>
      <td>[11.0, 11.5)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.904169</td>
    </tr>
    <tr>
      <th>23</th>
      <td>[11.5, 12.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.904169</td>
    </tr>
    <tr>
      <th>24</th>
      <td>[12.0, 12.5)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.904169</td>
    </tr>
    <tr>
      <th>25</th>
      <td>[12.5, 13.0)</td>
      <td>1</td>
      <td>0.047916</td>
      <td>99.952084</td>
    </tr>
    <tr>
      <th>26</th>
      <td>[13.0, 13.5)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.952084</td>
    </tr>
    <tr>
      <th>27</th>
      <td>[13.5, 14.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.952084</td>
    </tr>
    <tr>
      <th>28</th>
      <td>[14.0, 14.5)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.952084</td>
    </tr>
    <tr>
      <th>29</th>
      <td>[14.5, 15.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.952084</td>
    </tr>
    <tr>
      <th>30</th>
      <td>[15.0, 15.5)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.952084</td>
    </tr>
    <tr>
      <th>31</th>
      <td>[15.5, 16.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.952084</td>
    </tr>
    <tr>
      <th>32</th>
      <td>[16.0, 16.5)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.952084</td>
    </tr>
    <tr>
      <th>33</th>
      <td>[16.5, 17.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.952084</td>
    </tr>
    <tr>
      <th>34</th>
      <td>[17.0, 17.5)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.952084</td>
    </tr>
    <tr>
      <th>35</th>
      <td>[17.5, 18.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.952084</td>
    </tr>
    <tr>
      <th>36</th>
      <td>[18.0, 18.5)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.952084</td>
    </tr>
    <tr>
      <th>37</th>
      <td>[18.5, 19.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.952084</td>
    </tr>
    <tr>
      <th>38</th>
      <td>[19.0, 19.5)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.952084</td>
    </tr>
    <tr>
      <th>39</th>
      <td>[19.5, 20.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.952084</td>
    </tr>
    <tr>
      <th>40</th>
      <td>[20.0, 20.5)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.952084</td>
    </tr>
    <tr>
      <th>41</th>
      <td>[20.5, 21.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.952084</td>
    </tr>
    <tr>
      <th>42</th>
      <td>[21.0, 21.5)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.952084</td>
    </tr>
    <tr>
      <th>43</th>
      <td>[21.5, 22.0)</td>
      <td>1</td>
      <td>0.047916</td>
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

    === EUR/USD Weekly — Close-to-Close ===
    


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
      <td>-137.1888</td>
      <td>149.7890</td>
      <td>2086</td>
      <td>99.95</td>
      <td>38.29</td>
      <td>61.66</td>
    </tr>
    <tr>
      <th>1</th>
      <td>±1.0σ</td>
      <td>-280.6777</td>
      <td>293.2778</td>
      <td>2086</td>
      <td>99.95</td>
      <td>68.27</td>
      <td>31.68</td>
    </tr>
    <tr>
      <th>2</th>
      <td>±1.5σ</td>
      <td>-424.1665</td>
      <td>436.7667</td>
      <td>2086</td>
      <td>99.95</td>
      <td>86.64</td>
      <td>13.31</td>
    </tr>
    <tr>
      <th>3</th>
      <td>±2.0σ</td>
      <td>-567.6554</td>
      <td>580.2556</td>
      <td>2086</td>
      <td>99.95</td>
      <td>95.45</td>
      <td>4.50</td>
    </tr>
    <tr>
      <th>4</th>
      <td>±2.5σ</td>
      <td>-711.1443</td>
      <td>723.7445</td>
      <td>2086</td>
      <td>99.95</td>
      <td>98.76</td>
      <td>1.19</td>
    </tr>
    <tr>
      <th>5</th>
      <td>±3.0σ</td>
      <td>-854.6332</td>
      <td>867.2333</td>
      <td>2086</td>
      <td>99.95</td>
      <td>99.73</td>
      <td>0.22</td>
    </tr>
    <tr>
      <th>6</th>
      <td>±3.5σ</td>
      <td>-998.1220</td>
      <td>1010.7222</td>
      <td>2086</td>
      <td>99.95</td>
      <td>99.95</td>
      <td>-0.00</td>
    </tr>
    <tr>
      <th>7</th>
      <td>±4.0σ</td>
      <td>-1141.6109</td>
      <td>1154.2111</td>
      <td>2086</td>
      <td>99.95</td>
      <td>99.99</td>
      <td>-0.04</td>
    </tr>
  </tbody>
</table>
</div>


    
    === EUR/USD Weekly — Low-to-High ===
    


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
      <td>1.5940</td>
      <td>2.8467</td>
      <td>948</td>
      <td>45.42</td>
      <td>38.29</td>
      <td>7.13</td>
    </tr>
    <tr>
      <th>1</th>
      <td>±1.0σ</td>
      <td>0.9677</td>
      <td>3.4731</td>
      <td>1718</td>
      <td>82.32</td>
      <td>68.27</td>
      <td>14.05</td>
    </tr>
    <tr>
      <th>2</th>
      <td>±1.5σ</td>
      <td>0.3413</td>
      <td>4.0994</td>
      <td>1936</td>
      <td>92.76</td>
      <td>86.64</td>
      <td>6.13</td>
    </tr>
    <tr>
      <th>3</th>
      <td>±2.0σ</td>
      <td>-0.2850</td>
      <td>4.7258</td>
      <td>2004</td>
      <td>96.02</td>
      <td>95.45</td>
      <td>0.57</td>
    </tr>
    <tr>
      <th>4</th>
      <td>±2.5σ</td>
      <td>-0.9114</td>
      <td>5.3521</td>
      <td>2034</td>
      <td>97.46</td>
      <td>98.76</td>
      <td>-1.30</td>
    </tr>
    <tr>
      <th>5</th>
      <td>±3.0σ</td>
      <td>-1.5378</td>
      <td>5.9785</td>
      <td>2057</td>
      <td>98.56</td>
      <td>99.73</td>
      <td>-1.17</td>
    </tr>
    <tr>
      <th>6</th>
      <td>±3.5σ</td>
      <td>-2.1641</td>
      <td>6.6049</td>
      <td>2071</td>
      <td>99.23</td>
      <td>99.95</td>
      <td>-0.72</td>
    </tr>
    <tr>
      <th>7</th>
      <td>±4.0σ</td>
      <td>-2.7905</td>
      <td>7.2312</td>
      <td>2076</td>
      <td>99.47</td>
      <td>99.99</td>
      <td>-0.52</td>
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


    
![png](DOR_USDJPY_Weekly_files/DOR_USDJPY_Weekly_13_0.png)
    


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
<table id="T_023cf">
  <thead>
    <tr>
      <th class="blank level0" >&nbsp;</th>
      <th id="T_023cf_level0_col0" class="col_heading level0 col0" >Percentile</th>
      <th id="T_023cf_level0_col1" class="col_heading level0 col1" >Close-to-Close (%)</th>
      <th id="T_023cf_level0_col2" class="col_heading level0 col2" >Low-to-High (%)</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th id="T_023cf_level0_row0" class="row_heading level0 row0" >0</th>
      <td id="T_023cf_row0_col0" class="data row0 col0" >P1</td>
      <td id="T_023cf_row0_col1" class="data row0 col1" >-3.5182</td>
      <td id="T_023cf_row0_col2" class="data row0 col2" >0.6844</td>
    </tr>
    <tr>
      <th id="T_023cf_level0_row1" class="row_heading level0 row1" >1</th>
      <td id="T_023cf_row1_col0" class="data row1 col0" >P5</td>
      <td id="T_023cf_row1_col1" class="data row1 col1" >-2.1937</td>
      <td id="T_023cf_row1_col2" class="data row1 col2" >0.9134</td>
    </tr>
    <tr>
      <th id="T_023cf_level0_row2" class="row_heading level0 row2" >2</th>
      <td id="T_023cf_row2_col0" class="data row2 col0" >P10</td>
      <td id="T_023cf_row2_col1" class="data row2 col1" >-1.6976</td>
      <td id="T_023cf_row2_col2" class="data row2 col2" >1.0896</td>
    </tr>
    <tr>
      <th id="T_023cf_level0_row3" class="row_heading level0 row3" >3</th>
      <td id="T_023cf_row3_col0" class="data row3 col0" >P15</td>
      <td id="T_023cf_row3_col1" class="data row3 col1" >-1.3395</td>
      <td id="T_023cf_row3_col2" class="data row3 col2" >1.1997</td>
    </tr>
    <tr>
      <th id="T_023cf_level0_row4" class="row_heading level0 row4" >4</th>
      <td id="T_023cf_row4_col0" class="data row4 col0" >P20</td>
      <td id="T_023cf_row4_col1" class="data row4 col1" >-1.1147</td>
      <td id="T_023cf_row4_col2" class="data row4 col2" >1.3007</td>
    </tr>
    <tr>
      <th id="T_023cf_level0_row5" class="row_heading level0 row5" >5</th>
      <td id="T_023cf_row5_col0" class="data row5 col0" >P25</td>
      <td id="T_023cf_row5_col1" class="data row5 col1" >-0.9027</td>
      <td id="T_023cf_row5_col2" class="data row5 col2" >1.3974</td>
    </tr>
    <tr>
      <th id="T_023cf_level0_row6" class="row_heading level0 row6" >6</th>
      <td id="T_023cf_row6_col0" class="data row6 col0" >P30</td>
      <td id="T_023cf_row6_col1" class="data row6 col1" >-0.7331</td>
      <td id="T_023cf_row6_col2" class="data row6 col2" >1.5094</td>
    </tr>
    <tr>
      <th id="T_023cf_level0_row7" class="row_heading level0 row7" >7</th>
      <td id="T_023cf_row7_col0" class="data row7 col0" >P40</td>
      <td id="T_023cf_row7_col1" class="data row7 col1" >-0.3716</td>
      <td id="T_023cf_row7_col2" class="data row7 col2" >1.7479</td>
    </tr>
    <tr>
      <th id="T_023cf_level0_row8" class="row_heading level0 row8" >8</th>
      <td id="T_023cf_row8_col0" class="data row8 col0" >P50</td>
      <td id="T_023cf_row8_col1" class="data row8 col1" >-0.0704</td>
      <td id="T_023cf_row8_col2" class="data row8 col2" >1.9301</td>
    </tr>
    <tr>
      <th id="T_023cf_level0_row9" class="row_heading level0 row9" >9</th>
      <td id="T_023cf_row9_col0" class="data row9 col0" >P60</td>
      <td id="T_023cf_row9_col1" class="data row9 col1" >0.2216</td>
      <td id="T_023cf_row9_col2" class="data row9 col2" >2.1925</td>
    </tr>
    <tr>
      <th id="T_023cf_level0_row10" class="row_heading level0 row10" >10</th>
      <td id="T_023cf_row10_col0" class="data row10 col0" >P70</td>
      <td id="T_023cf_row10_col1" class="data row10 col1" >0.5471</td>
      <td id="T_023cf_row10_col2" class="data row10 col2" >2.4982</td>
    </tr>
    <tr>
      <th id="T_023cf_level0_row11" class="row_heading level0 row11" >11</th>
      <td id="T_023cf_row11_col0" class="data row11 col0" >P75</td>
      <td id="T_023cf_row11_col1" class="data row11 col1" >0.7584</td>
      <td id="T_023cf_row11_col2" class="data row11 col2" >2.6965</td>
    </tr>
    <tr>
      <th id="T_023cf_level0_row12" class="row_heading level0 row12" >12</th>
      <td id="T_023cf_row12_col0" class="data row12 col0" >P80</td>
      <td id="T_023cf_row12_col1" class="data row12 col1" >1.0712</td>
      <td id="T_023cf_row12_col2" class="data row12 col2" >2.9107</td>
    </tr>
    <tr>
      <th id="T_023cf_level0_row13" class="row_heading level0 row13" >13</th>
      <td id="T_023cf_row13_col0" class="data row13 col0" >P85</td>
      <td id="T_023cf_row13_col1" class="data row13 col1" >1.3899</td>
      <td id="T_023cf_row13_col2" class="data row13 col2" >3.1967</td>
    </tr>
    <tr>
      <th id="T_023cf_level0_row14" class="row_heading level0 row14" >14</th>
      <td id="T_023cf_row14_col0" class="data row14 col0" >P90</td>
      <td id="T_023cf_row14_col1" class="data row14 col1" >1.9554</td>
      <td id="T_023cf_row14_col2" class="data row14 col2" >3.6295</td>
    </tr>
    <tr>
      <th id="T_023cf_level0_row15" class="row_heading level0 row15" >15</th>
      <td id="T_023cf_row15_col0" class="data row15 col0" >P95</td>
      <td id="T_023cf_row15_col1" class="data row15 col1" >2.6855</td>
      <td id="T_023cf_row15_col2" class="data row15 col2" >4.4088</td>
    </tr>
    <tr>
      <th id="T_023cf_level0_row16" class="row_heading level0 row16" >16</th>
      <td id="T_023cf_row16_col0" class="data row16 col0" >P99</td>
      <td id="T_023cf_row16_col1" class="data row16 col1" >4.2081</td>
      <td id="T_023cf_row16_col2" class="data row16 col2" >6.3836</td>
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


    
![png](DOR_USDJPY_Weekly_files/DOR_USDJPY_Weekly_16_0.png)
    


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


    
![png](DOR_USDJPY_Weekly_files/DOR_USDJPY_Weekly_18_0.png)
    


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


    
![png](DOR_USDJPY_Weekly_files/DOR_USDJPY_Weekly_20_0.png)
    


## 9. Análisis por mes del año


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


    
![png](DOR_USDJPY_Weekly_files/DOR_USDJPY_Weekly_22_0.png)
    


    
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
      <td>0.0024</td>
      <td>1.3808</td>
      <td>-0.0283</td>
    </tr>
    <tr>
      <th>Feb</th>
      <td>81.3547</td>
      <td>1033.2227</td>
      <td>-0.1638</td>
    </tr>
    <tr>
      <th>Mar</th>
      <td>-0.0900</td>
      <td>1.6395</td>
      <td>-0.2710</td>
    </tr>
    <tr>
      <th>Apr</th>
      <td>0.1321</td>
      <td>1.4396</td>
      <td>0.0880</td>
    </tr>
    <tr>
      <th>May</th>
      <td>-0.0366</td>
      <td>1.4995</td>
      <td>-0.1214</td>
    </tr>
    <tr>
      <th>Jun</th>
      <td>-0.0016</td>
      <td>1.5694</td>
      <td>-0.1069</td>
    </tr>
    <tr>
      <th>Jul</th>
      <td>0.1605</td>
      <td>1.5048</td>
      <td>0.0099</td>
    </tr>
    <tr>
      <th>Aug</th>
      <td>0.1127</td>
      <td>1.4110</td>
      <td>0.0384</td>
    </tr>
    <tr>
      <th>Sep</th>
      <td>0.0203</td>
      <td>1.4851</td>
      <td>-0.1246</td>
    </tr>
    <tr>
      <th>Oct</th>
      <td>0.0642</td>
      <td>1.9607</td>
      <td>-0.0662</td>
    </tr>
    <tr>
      <th>Nov</th>
      <td>-0.0550</td>
      <td>1.5207</td>
      <td>-0.1534</td>
    </tr>
    <tr>
      <th>Dec</th>
      <td>-0.0213</td>
      <td>1.2401</td>
      <td>-0.0695</td>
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
      <td>2.2873</td>
      <td>1.1866</td>
      <td>2.0764</td>
    </tr>
    <tr>
      <th>Feb</th>
      <td>2.1914</td>
      <td>1.0035</td>
      <td>2.0769</td>
    </tr>
    <tr>
      <th>Mar</th>
      <td>2.3913</td>
      <td>1.2322</td>
      <td>2.1404</td>
    </tr>
    <tr>
      <th>Apr</th>
      <td>2.3015</td>
      <td>1.1043</td>
      <td>2.0718</td>
    </tr>
    <tr>
      <th>May</th>
      <td>2.2083</td>
      <td>1.1628</td>
      <td>1.9483</td>
    </tr>
    <tr>
      <th>Jun</th>
      <td>2.2495</td>
      <td>1.3591</td>
      <td>1.8535</td>
    </tr>
    <tr>
      <th>Jul</th>
      <td>2.1759</td>
      <td>0.9502</td>
      <td>1.9897</td>
    </tr>
    <tr>
      <th>Aug</th>
      <td>2.1956</td>
      <td>1.1288</td>
      <td>1.9416</td>
    </tr>
    <tr>
      <th>Sep</th>
      <td>2.2192</td>
      <td>1.2061</td>
      <td>1.9023</td>
    </tr>
    <tr>
      <th>Oct</th>
      <td>2.2092</td>
      <td>2.0294</td>
      <td>1.7906</td>
    </tr>
    <tr>
      <th>Nov</th>
      <td>2.1985</td>
      <td>1.1831</td>
      <td>1.8882</td>
    </tr>
    <tr>
      <th>Dec</th>
      <td>2.0162</td>
      <td>1.1298</td>
      <td>1.7288</td>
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


    
![png](DOR_USDJPY_Weekly_files/DOR_USDJPY_Weekly_24_0.png)
    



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
      <td>0.3079</td>
      <td>1.8908</td>
      <td>2.6798</td>
      <td>2.4431</td>
      <td>46</td>
    </tr>
    <tr>
      <th>1987</th>
      <td>0.5330</td>
      <td>1.5909</td>
      <td>2.3166</td>
      <td>2.0730</td>
      <td>52</td>
    </tr>
    <tr>
      <th>1988</th>
      <td>-0.0462</td>
      <td>1.7297</td>
      <td>2.1925</td>
      <td>1.6482</td>
      <td>52</td>
    </tr>
    <tr>
      <th>1989</th>
      <td>-0.2513</td>
      <td>1.6163</td>
      <td>2.2661</td>
      <td>1.7558</td>
      <td>53</td>
    </tr>
    <tr>
      <th>1990</th>
      <td>0.1391</td>
      <td>1.6663</td>
      <td>2.4148</td>
      <td>2.1160</td>
      <td>52</td>
    </tr>
    <tr>
      <th>1991</th>
      <td>0.1518</td>
      <td>1.1877</td>
      <td>2.1192</td>
      <td>1.9261</td>
      <td>52</td>
    </tr>
    <tr>
      <th>1992</th>
      <td>0.0096</td>
      <td>1.2556</td>
      <td>1.8581</td>
      <td>1.7227</td>
      <td>52</td>
    </tr>
    <tr>
      <th>1993</th>
      <td>0.2232</td>
      <td>1.4957</td>
      <td>2.4148</td>
      <td>2.0485</td>
      <td>52</td>
    </tr>
    <tr>
      <th>1994</th>
      <td>0.2296</td>
      <td>1.1766</td>
      <td>2.0954</td>
      <td>2.0653</td>
      <td>52</td>
    </tr>
    <tr>
      <th>1995</th>
      <td>-0.0867</td>
      <td>2.0053</td>
      <td>2.9693</td>
      <td>2.4496</td>
      <td>53</td>
    </tr>
    <tr>
      <th>1996</th>
      <td>-0.1882</td>
      <td>0.9142</td>
      <td>1.7215</td>
      <td>1.5829</td>
      <td>52</td>
    </tr>
    <tr>
      <th>1997</th>
      <td>-0.2339</td>
      <td>1.5436</td>
      <td>2.5287</td>
      <td>2.2899</td>
      <td>52</td>
    </tr>
    <tr>
      <th>1998</th>
      <td>0.3444</td>
      <td>3.2123</td>
      <td>3.8637</td>
      <td>3.2246</td>
      <td>52</td>
    </tr>
    <tr>
      <th>1999</th>
      <td>0.2231</td>
      <td>2.0557</td>
      <td>2.9222</td>
      <td>2.6487</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2000</th>
      <td>-0.2398</td>
      <td>1.3236</td>
      <td>2.0844</td>
      <td>1.9944</td>
      <td>53</td>
    </tr>
    <tr>
      <th>2001</th>
      <td>-0.2144</td>
      <td>1.3973</td>
      <td>2.2714</td>
      <td>2.0002</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2002</th>
      <td>0.1835</td>
      <td>1.4381</td>
      <td>2.1591</td>
      <td>1.9986</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2003</th>
      <td>0.2229</td>
      <td>1.1536</td>
      <td>1.9027</td>
      <td>1.8359</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2004</th>
      <td>0.0906</td>
      <td>1.3818</td>
      <td>2.1620</td>
      <td>2.0058</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2005</th>
      <td>-0.2582</td>
      <td>1.2572</td>
      <td>1.8575</td>
      <td>1.6756</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2006</th>
      <td>-0.0048</td>
      <td>1.2972</td>
      <td>1.9499</td>
      <td>1.8008</td>
      <td>53</td>
    </tr>
    <tr>
      <th>2007</th>
      <td>0.1809</td>
      <td>1.6101</td>
      <td>2.0833</td>
      <td>1.8538</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2008</th>
      <td>0.3404</td>
      <td>2.1338</td>
      <td>3.3788</td>
      <td>2.8204</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2009</th>
      <td>0.0058</td>
      <td>2.0012</td>
      <td>3.1723</td>
      <td>3.0118</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2010</th>
      <td>0.2674</td>
      <td>1.4104</td>
      <td>2.4109</td>
      <td>2.2530</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2011</th>
      <td>0.1060</td>
      <td>1.1482</td>
      <td>2.0014</td>
      <td>1.5578</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2012</th>
      <td>-0.2490</td>
      <td>1.1350</td>
      <td>1.7064</td>
      <td>1.7017</td>
      <td>53</td>
    </tr>
    <tr>
      <th>2013</th>
      <td>-0.3193</td>
      <td>1.6609</td>
      <td>2.6416</td>
      <td>2.3041</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2014</th>
      <td>-0.2568</td>
      <td>1.2385</td>
      <td>1.6970</td>
      <td>1.4006</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2015</th>
      <td>0.0063</td>
      <td>1.0123</td>
      <td>1.7219</td>
      <td>1.5963</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2016</th>
      <td>0.0770</td>
      <td>1.9881</td>
      <td>2.8398</td>
      <td>2.3958</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2017</th>
      <td>0.0657</td>
      <td>1.1530</td>
      <td>1.8605</td>
      <td>1.7563</td>
      <td>53</td>
    </tr>
    <tr>
      <th>2018</th>
      <td>0.0851</td>
      <td>1.0235</td>
      <td>1.4933</td>
      <td>1.3639</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2019</th>
      <td>0.0135</td>
      <td>0.8078</td>
      <td>1.2781</td>
      <td>1.1808</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2020</th>
      <td>0.0938</td>
      <td>1.2634</td>
      <td>1.6580</td>
      <td>1.2559</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2021</th>
      <td>-0.2073</td>
      <td>0.6681</td>
      <td>1.2071</td>
      <td>1.1667</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2022</th>
      <td>-0.2336</td>
      <td>1.5913</td>
      <td>2.5041</td>
      <td>2.3427</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2023</th>
      <td>-0.1813</td>
      <td>1.3037</td>
      <td>2.2203</td>
      <td>2.0306</td>
      <td>53</td>
    </tr>
    <tr>
      <th>2024</th>
      <td>-0.1489</td>
      <td>1.6817</td>
      <td>2.2928</td>
      <td>2.0290</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2025</th>
      <td>0.0114</td>
      <td>1.0361</td>
      <td>2.0064</td>
      <td>1.8870</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2026</th>
      <td>2184.9837</td>
      <td>5352.1614</td>
      <td>1.8160</td>
      <td>1.6695</td>
      <td>6</td>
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


    
![png](DOR_USDJPY_Weekly_files/DOR_USDJPY_Weekly_26_0.png)
    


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

    Períodos más allá de ±2σ:  1  (esperado Normal: 95)
    Períodos más allá de ±3σ:  1  (esperado Normal: 6)
    
    --- Top 15 movimientos C2C más alcistas (EUR/USD Weekly) ---
    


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
      <td>1998-10-04</td>
      <td>135.550</td>
      <td>16.202315</td>
    </tr>
    <tr>
      <th>2</th>
      <td>2008-10-19</td>
      <td>101.490</td>
      <td>8.510638</td>
    </tr>
    <tr>
      <th>3</th>
      <td>1998-08-30</td>
      <td>141.800</td>
      <td>6.161563</td>
    </tr>
    <tr>
      <th>4</th>
      <td>2024-07-28</td>
      <td>154.143</td>
      <td>5.875444</td>
    </tr>
    <tr>
      <th>5</th>
      <td>1997-05-04</td>
      <td>126.700</td>
      <td>5.539359</td>
    </tr>
    <tr>
      <th>6</th>
      <td>1987-08-16</td>
      <td>150.100</td>
      <td>5.518453</td>
    </tr>
    <tr>
      <th>7</th>
      <td>1988-10-09</td>
      <td>133.400</td>
      <td>5.412880</td>
    </tr>
    <tr>
      <th>8</th>
      <td>2022-11-06</td>
      <td>146.841</td>
      <td>5.181689</td>
    </tr>
    <tr>
      <th>9</th>
      <td>1998-06-14</td>
      <td>144.200</td>
      <td>5.140357</td>
    </tr>
    <tr>
      <th>10</th>
      <td>1998-04-05</td>
      <td>135.230</td>
      <td>5.098314</td>
    </tr>
    <tr>
      <th>11</th>
      <td>1989-09-24</td>
      <td>146.100</td>
      <td>4.994610</td>
    </tr>
    <tr>
      <th>12</th>
      <td>1995-05-21</td>
      <td>86.790</td>
      <td>4.882175</td>
    </tr>
    <tr>
      <th>13</th>
      <td>1990-09-30</td>
      <td>138.450</td>
      <td>4.767310</td>
    </tr>
    <tr>
      <th>14</th>
      <td>2016-04-24</td>
      <td>111.453</td>
      <td>4.715598</td>
    </tr>
  </tbody>
</table>
</div>


    
    --- Top 15 caídas C2C más bajistas (EUR/USD Weekly) ---
    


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
      <td>1999-02-14</td>
      <td>114.000</td>
      <td>-6.056860</td>
    </tr>
    <tr>
      <th>1</th>
      <td>1988-01-03</td>
      <td>121.100</td>
      <td>-5.611847</td>
    </tr>
    <tr>
      <th>2</th>
      <td>2008-10-26</td>
      <td>93.530</td>
      <td>-5.064961</td>
    </tr>
    <tr>
      <th>3</th>
      <td>1986-10-19</td>
      <td>154.350</td>
      <td>-4.604450</td>
    </tr>
    <tr>
      <th>4</th>
      <td>2013-03-31</td>
      <td>94.269</td>
      <td>-4.577340</td>
    </tr>
    <tr>
      <th>5</th>
      <td>2016-07-10</td>
      <td>100.698</td>
      <td>-4.458381</td>
    </tr>
    <tr>
      <th>6</th>
      <td>1995-09-10</td>
      <td>99.670</td>
      <td>-4.310676</td>
    </tr>
    <tr>
      <th>7</th>
      <td>1989-06-04</td>
      <td>140.600</td>
      <td>-4.158146</td>
    </tr>
    <tr>
      <th>8</th>
      <td>2014-10-26</td>
      <td>108.181</td>
      <td>-4.123757</td>
    </tr>
    <tr>
      <th>9</th>
      <td>2013-06-16</td>
      <td>94.332</td>
      <td>-4.120505</td>
    </tr>
    <tr>
      <th>10</th>
      <td>2024-09-29</td>
      <td>142.786</td>
      <td>-4.037797</td>
    </tr>
    <tr>
      <th>11</th>
      <td>1990-11-25</td>
      <td>127.400</td>
      <td>-3.885326</td>
    </tr>
    <tr>
      <th>12</th>
      <td>2009-11-29</td>
      <td>86.625</td>
      <td>-3.814124</td>
    </tr>
    <tr>
      <th>13</th>
      <td>2009-02-22</td>
      <td>93.495</td>
      <td>-3.811728</td>
    </tr>
    <tr>
      <th>14</th>
      <td>1988-06-19</td>
      <td>125.600</td>
      <td>-3.791651</td>
    </tr>
  </tbody>
</table>
</div>


    
    --- Top 15 rangos L2H más grandes (EUR/USD Weekly) ---
    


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
      <td>1998-10-11</td>
      <td>135.950</td>
      <td>111.580</td>
      <td>21.840832</td>
    </tr>
    <tr>
      <th>1</th>
      <td>2008-10-26</td>
      <td>102.410</td>
      <td>90.880</td>
      <td>12.687060</td>
    </tr>
    <tr>
      <th>2</th>
      <td>1998-06-21</td>
      <td>146.780</td>
      <td>133.670</td>
      <td>9.807735</td>
    </tr>
    <tr>
      <th>3</th>
      <td>1988-01-10</td>
      <td>131.900</td>
      <td>120.300</td>
      <td>9.642560</td>
    </tr>
    <tr>
      <th>4</th>
      <td>2008-11-02</td>
      <td>99.690</td>
      <td>92.050</td>
      <td>8.299837</td>
    </tr>
    <tr>
      <th>5</th>
      <td>2016-06-26</td>
      <td>106.809</td>
      <td>98.955</td>
      <td>7.936941</td>
    </tr>
    <tr>
      <th>6</th>
      <td>2011-03-20</td>
      <td>82.448</td>
      <td>76.388</td>
      <td>7.933183</td>
    </tr>
    <tr>
      <th>7</th>
      <td>2010-05-09</td>
      <td>94.980</td>
      <td>88.100</td>
      <td>7.809308</td>
    </tr>
    <tr>
      <th>8</th>
      <td>1995-09-24</td>
      <td>104.690</td>
      <td>97.220</td>
      <td>7.683604</td>
    </tr>
    <tr>
      <th>9</th>
      <td>1998-09-06</td>
      <td>142.450</td>
      <td>132.820</td>
      <td>7.250414</td>
    </tr>
    <tr>
      <th>10</th>
      <td>2020-03-15</td>
      <td>108.501</td>
      <td>101.180</td>
      <td>7.235620</td>
    </tr>
    <tr>
      <th>11</th>
      <td>1998-09-13</td>
      <td>138.260</td>
      <td>129.100</td>
      <td>7.095275</td>
    </tr>
    <tr>
      <th>12</th>
      <td>2008-10-12</td>
      <td>104.665</td>
      <td>97.895</td>
      <td>6.915573</td>
    </tr>
    <tr>
      <th>13</th>
      <td>2024-08-04</td>
      <td>155.213</td>
      <td>145.279</td>
      <td>6.837877</td>
    </tr>
    <tr>
      <th>14</th>
      <td>2013-04-07</td>
      <td>98.846</td>
      <td>92.568</td>
      <td>6.782041</td>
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


    
![png](DOR_USDJPY_Weekly_files/DOR_USDJPY_Weekly_30_0.png)
    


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
    ║                  RESUMEN DOR — EUR/USD WEEKLY                  ║
    ╠══════════════════════════════════════════════════════════════╣
    ║  Período:  1986-02-16 → 2026-02-08
    ║  Total velas:  2,087
    ╠══════════════════════════════════════════════════════════════╣
    ║  Close-to-Close:  μ = +6.3001%  |  σ = 286.9777%
    ║    ±1σ range: [-280.68%, 293.28%]
    ║    ±2σ range: [-567.66%, 580.26%]
    ║    Kurtosis: 2086.88  (>0 = fat tails)
    ║    Skew:     45.6818
    ╠══════════════════════════════════════════════════════════════╣
    ║  Low-to-High:  μ = 2.2204%  |  σ = 1.2527%
    ║    Median:  1.9301%
    ║    P90:     3.6295%
    ║    P95:     4.4088%
    ║    P99:     6.3836%
    ╚══════════════════════════════════════════════════════════════╝
    
