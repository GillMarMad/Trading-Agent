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
ASSET_NAME   = 'GBP/USD'                            # Nombre para títulos y gráficos
PAIR         = 'GBP-USD'                            # Par para Dukascopy API
SIDE         = 'BID'                                # BID o ASK
DAILY_CSV    = '../../data/GBPUSD/GBPUSDDaily.csv'     # Ruta al CSV daily (fuente)
CSV_PATH     = '../../data/GBPUSD/GBPUSDMonthly.csv'   # Ruta al CSV monthly (destino)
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

    https://jetta.dukascopy.com/v1/candles/day/GBP-USD/BID
    Daily CSV ya está al día.
    Monthly CSV actualizado: 476 registros
    
    Período: 1986-02-28 → 2026-01-31
    Registros: 475
    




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
      <td>1986-02-28</td>
      <td>1.3940</td>
      <td>1.4960</td>
      <td>1.3880</td>
      <td>1.4420</td>
      <td>-1.737649</td>
      <td>7.780980</td>
    </tr>
    <tr>
      <th>1</th>
      <td>1986-03-31</td>
      <td>1.4395</td>
      <td>1.5190</td>
      <td>1.4320</td>
      <td>1.4675</td>
      <td>-4.428525</td>
      <td>6.075419</td>
    </tr>
    <tr>
      <th>2</th>
      <td>1986-04-30</td>
      <td>1.4670</td>
      <td>1.5590</td>
      <td>1.4410</td>
      <td>1.5355</td>
      <td>4.278438</td>
      <td>8.188758</td>
    </tr>
    <tr>
      <th>3</th>
      <td>1986-05-31</td>
      <td>1.5360</td>
      <td>1.5540</td>
      <td>1.4710</td>
      <td>1.4725</td>
      <td>-4.599935</td>
      <td>5.642420</td>
    </tr>
    <tr>
      <th>4</th>
      <td>1986-06-30</td>
      <td>1.4720</td>
      <td>1.5435</td>
      <td>1.4645</td>
      <td>1.5435</td>
      <td>3.347841</td>
      <td>5.394333</td>
    </tr>
    <tr>
      <th>5</th>
      <td>1986-07-31</td>
      <td>1.5430</td>
      <td>1.5520</td>
      <td>1.4615</td>
      <td>1.4935</td>
      <td>0.167673</td>
      <td>6.192268</td>
    </tr>
    <tr>
      <th>6</th>
      <td>1986-08-31</td>
      <td>1.4950</td>
      <td>1.5065</td>
      <td>1.4655</td>
      <td>1.4910</td>
      <td>3.290613</td>
      <td>2.797680</td>
    </tr>
    <tr>
      <th>7</th>
      <td>1986-09-30</td>
      <td>1.4900</td>
      <td>1.5070</td>
      <td>1.4280</td>
      <td>1.4435</td>
      <td>2.667141</td>
      <td>5.532213</td>
    </tr>
    <tr>
      <th>8</th>
      <td>1986-10-31</td>
      <td>1.4430</td>
      <td>1.4475</td>
      <td>1.3945</td>
      <td>1.4060</td>
      <td>-1.952580</td>
      <td>3.800645</td>
    </tr>
    <tr>
      <th>9</th>
      <td>1986-11-30</td>
      <td>1.4055</td>
      <td>1.4425</td>
      <td>1.4055</td>
      <td>1.4340</td>
      <td>-3.531786</td>
      <td>2.632515</td>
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

    === GBP/USD Monthly ===
    




<style type="text/css">
</style>
<table id="T_ff482">
  <thead>
    <tr>
      <th class="blank level0" >&nbsp;</th>
      <th id="T_ff482_level0_col0" class="col_heading level0 col0" >Close-to-Close (returns)</th>
      <th id="T_ff482_level0_col1" class="col_heading level0 col1" >Low-to-High (returns)</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th id="T_ff482_level0_row0" class="row_heading level0 row0" >Mean</th>
      <td id="T_ff482_row0_col0" class="data row0 col0" >0.0488</td>
      <td id="T_ff482_row0_col1" class="data row0 col1" >4.2618</td>
    </tr>
    <tr>
      <th id="T_ff482_level0_row1" class="row_heading level0 row1" >Standard Error</th>
      <td id="T_ff482_row1_col0" class="data row1 col0" >0.1270</td>
      <td id="T_ff482_row1_col1" class="data row1 col1" >0.1006</td>
    </tr>
    <tr>
      <th id="T_ff482_level0_row2" class="row_heading level0 row2" >Median</th>
      <td id="T_ff482_row2_col0" class="data row2 col0" >-0.0175</td>
      <td id="T_ff482_row2_col1" class="data row2 col1" >3.8681</td>
    </tr>
    <tr>
      <th id="T_ff482_level0_row3" class="row_heading level0 row3" >Mode</th>
      <td id="T_ff482_row3_col0" class="data row3 col0" >-0.2000</td>
      <td id="T_ff482_row3_col1" class="data row3 col1" >3.8000</td>
    </tr>
    <tr>
      <th id="T_ff482_level0_row4" class="row_heading level0 row4" >Standard Deviation</th>
      <td id="T_ff482_row4_col0" class="data row4 col0" >2.7683</td>
      <td id="T_ff482_row4_col1" class="data row4 col1" >2.1920</td>
    </tr>
    <tr>
      <th id="T_ff482_level0_row5" class="row_heading level0 row5" >Sample Variance</th>
      <td id="T_ff482_row5_col0" class="data row5 col0" >7.6634</td>
      <td id="T_ff482_row5_col1" class="data row5 col1" >4.8051</td>
    </tr>
    <tr>
      <th id="T_ff482_level0_row6" class="row_heading level0 row6" >Kurtosis</th>
      <td id="T_ff482_row6_col0" class="data row6 col0" >2.6909</td>
      <td id="T_ff482_row6_col1" class="data row6 col1" >11.3513</td>
    </tr>
    <tr>
      <th id="T_ff482_level0_row7" class="row_heading level0 row7" >Skew</th>
      <td id="T_ff482_row7_col0" class="data row7 col0" >0.7648</td>
      <td id="T_ff482_row7_col1" class="data row7 col1" >2.5592</td>
    </tr>
    <tr>
      <th id="T_ff482_level0_row8" class="row_heading level0 row8" >Range</th>
      <td id="T_ff482_row8_col0" class="data row8 col0" >23.2047</td>
      <td id="T_ff482_row8_col1" class="data row8 col1" >19.4235</td>
    </tr>
    <tr>
      <th id="T_ff482_level0_row9" class="row_heading level0 row9" >Min</th>
      <td id="T_ff482_row9_col0" class="data row9 col0" >-8.4822</td>
      <td id="T_ff482_row9_col1" class="data row9 col1" >0.0061</td>
    </tr>
    <tr>
      <th id="T_ff482_level0_row10" class="row_heading level0 row10" >Max</th>
      <td id="T_ff482_row10_col0" class="data row10 col0" >14.7225</td>
      <td id="T_ff482_row10_col1" class="data row10 col1" >19.4296</td>
    </tr>
    <tr>
      <th id="T_ff482_level0_row11" class="row_heading level0 row11" >Sum</th>
      <td id="T_ff482_row11_col0" class="data row11 col0" >23.1851</td>
      <td id="T_ff482_row11_col1" class="data row11 col1" >2,024.3720</td>
    </tr>
    <tr>
      <th id="T_ff482_level0_row12" class="row_heading level0 row12" >Count</th>
      <td id="T_ff482_row12_col0" class="data row12 col0" >475.0000</td>
      <td id="T_ff482_row12_col1" class="data row12 col1" >475.0000</td>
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


    
![png](DOR_GBPUSD_Monthly_files/DOR_GBPUSD_Monthly_8_0.png)
    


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
      <td>[-9.0, -8.0)</td>
      <td>1</td>
      <td>0.210526</td>
      <td>0.210526</td>
    </tr>
    <tr>
      <th>1</th>
      <td>[-8.0, -7.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>0.210526</td>
    </tr>
    <tr>
      <th>2</th>
      <td>[-7.0, -6.0)</td>
      <td>2</td>
      <td>0.421053</td>
      <td>0.631579</td>
    </tr>
    <tr>
      <th>3</th>
      <td>[-6.0, -5.0)</td>
      <td>9</td>
      <td>1.894737</td>
      <td>2.526316</td>
    </tr>
    <tr>
      <th>4</th>
      <td>[-5.0, -4.0)</td>
      <td>12</td>
      <td>2.526316</td>
      <td>5.052632</td>
    </tr>
    <tr>
      <th>5</th>
      <td>[-4.0, -3.0)</td>
      <td>29</td>
      <td>6.105263</td>
      <td>11.157895</td>
    </tr>
    <tr>
      <th>6</th>
      <td>[-3.0, -2.0)</td>
      <td>49</td>
      <td>10.315789</td>
      <td>21.473684</td>
    </tr>
    <tr>
      <th>7</th>
      <td>[-2.0, -1.0)</td>
      <td>73</td>
      <td>15.368421</td>
      <td>36.842105</td>
    </tr>
    <tr>
      <th>8</th>
      <td>[-1.0, 0.0)</td>
      <td>64</td>
      <td>13.473684</td>
      <td>50.315789</td>
    </tr>
    <tr>
      <th>9</th>
      <td>[0.0, 1.0)</td>
      <td>76</td>
      <td>16.000000</td>
      <td>66.315789</td>
    </tr>
    <tr>
      <th>10</th>
      <td>[1.0, 2.0)</td>
      <td>67</td>
      <td>14.105263</td>
      <td>80.421053</td>
    </tr>
    <tr>
      <th>11</th>
      <td>[2.0, 3.0)</td>
      <td>36</td>
      <td>7.578947</td>
      <td>88.000000</td>
    </tr>
    <tr>
      <th>12</th>
      <td>[3.0, 4.0)</td>
      <td>26</td>
      <td>5.473684</td>
      <td>93.473684</td>
    </tr>
    <tr>
      <th>13</th>
      <td>[4.0, 5.0)</td>
      <td>14</td>
      <td>2.947368</td>
      <td>96.421053</td>
    </tr>
    <tr>
      <th>14</th>
      <td>[5.0, 6.0)</td>
      <td>5</td>
      <td>1.052632</td>
      <td>97.473684</td>
    </tr>
    <tr>
      <th>15</th>
      <td>[6.0, 7.0)</td>
      <td>4</td>
      <td>0.842105</td>
      <td>98.315789</td>
    </tr>
    <tr>
      <th>16</th>
      <td>[7.0, 8.0)</td>
      <td>2</td>
      <td>0.421053</td>
      <td>98.736842</td>
    </tr>
    <tr>
      <th>17</th>
      <td>[8.0, 9.0)</td>
      <td>1</td>
      <td>0.210526</td>
      <td>98.947368</td>
    </tr>
    <tr>
      <th>18</th>
      <td>[9.0, 10.0)</td>
      <td>2</td>
      <td>0.421053</td>
      <td>99.368421</td>
    </tr>
    <tr>
      <th>19</th>
      <td>[10.0, 11.0)</td>
      <td>1</td>
      <td>0.210526</td>
      <td>99.578947</td>
    </tr>
    <tr>
      <th>20</th>
      <td>[11.0, 12.0)</td>
      <td>1</td>
      <td>0.210526</td>
      <td>99.789474</td>
    </tr>
    <tr>
      <th>21</th>
      <td>[12.0, 13.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.789474</td>
    </tr>
    <tr>
      <th>22</th>
      <td>[13.0, 14.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.789474</td>
    </tr>
    <tr>
      <th>23</th>
      <td>[14.0, 15.0)</td>
      <td>1</td>
      <td>0.210526</td>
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
      <td>[0.0, 1.0)</td>
      <td>4</td>
      <td>0.842105</td>
      <td>0.842105</td>
    </tr>
    <tr>
      <th>1</th>
      <td>[1.0, 2.0)</td>
      <td>26</td>
      <td>5.473684</td>
      <td>6.315789</td>
    </tr>
    <tr>
      <th>2</th>
      <td>[2.0, 3.0)</td>
      <td>108</td>
      <td>22.736842</td>
      <td>29.052632</td>
    </tr>
    <tr>
      <th>3</th>
      <td>[3.0, 4.0)</td>
      <td>118</td>
      <td>24.842105</td>
      <td>53.894737</td>
    </tr>
    <tr>
      <th>4</th>
      <td>[4.0, 5.0)</td>
      <td>94</td>
      <td>19.789474</td>
      <td>73.684211</td>
    </tr>
    <tr>
      <th>5</th>
      <td>[5.0, 6.0)</td>
      <td>61</td>
      <td>12.842105</td>
      <td>86.526316</td>
    </tr>
    <tr>
      <th>6</th>
      <td>[6.0, 7.0)</td>
      <td>29</td>
      <td>6.105263</td>
      <td>92.631579</td>
    </tr>
    <tr>
      <th>7</th>
      <td>[7.0, 8.0)</td>
      <td>15</td>
      <td>3.157895</td>
      <td>95.789474</td>
    </tr>
    <tr>
      <th>8</th>
      <td>[8.0, 9.0)</td>
      <td>7</td>
      <td>1.473684</td>
      <td>97.263158</td>
    </tr>
    <tr>
      <th>9</th>
      <td>[9.0, 10.0)</td>
      <td>4</td>
      <td>0.842105</td>
      <td>98.105263</td>
    </tr>
    <tr>
      <th>10</th>
      <td>[10.0, 11.0)</td>
      <td>1</td>
      <td>0.210526</td>
      <td>98.315789</td>
    </tr>
    <tr>
      <th>11</th>
      <td>[11.0, 12.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>98.315789</td>
    </tr>
    <tr>
      <th>12</th>
      <td>[12.0, 13.0)</td>
      <td>1</td>
      <td>0.210526</td>
      <td>98.526316</td>
    </tr>
    <tr>
      <th>13</th>
      <td>[13.0, 14.0)</td>
      <td>2</td>
      <td>0.421053</td>
      <td>98.947368</td>
    </tr>
    <tr>
      <th>14</th>
      <td>[14.0, 15.0)</td>
      <td>2</td>
      <td>0.421053</td>
      <td>99.368421</td>
    </tr>
    <tr>
      <th>15</th>
      <td>[15.0, 16.0)</td>
      <td>1</td>
      <td>0.210526</td>
      <td>99.578947</td>
    </tr>
    <tr>
      <th>16</th>
      <td>[16.0, 17.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.578947</td>
    </tr>
    <tr>
      <th>17</th>
      <td>[17.0, 18.0)</td>
      <td>1</td>
      <td>0.210526</td>
      <td>99.789474</td>
    </tr>
    <tr>
      <th>18</th>
      <td>[18.0, 19.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.789474</td>
    </tr>
    <tr>
      <th>19</th>
      <td>[19.0, 20.0)</td>
      <td>1</td>
      <td>0.210526</td>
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

    === GBP/USD Monthly — Close-to-Close ===
    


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
      <td>-1.3353</td>
      <td>1.4330</td>
      <td>191</td>
      <td>40.21</td>
      <td>38.29</td>
      <td>1.92</td>
    </tr>
    <tr>
      <th>1</th>
      <td>±1.0σ</td>
      <td>-2.7195</td>
      <td>2.8171</td>
      <td>350</td>
      <td>73.68</td>
      <td>68.27</td>
      <td>5.42</td>
    </tr>
    <tr>
      <th>2</th>
      <td>±1.5σ</td>
      <td>-4.1036</td>
      <td>4.2012</td>
      <td>423</td>
      <td>89.05</td>
      <td>86.64</td>
      <td>2.41</td>
    </tr>
    <tr>
      <th>3</th>
      <td>±2.0σ</td>
      <td>-5.4878</td>
      <td>5.5854</td>
      <td>456</td>
      <td>96.00</td>
      <td>95.45</td>
      <td>0.55</td>
    </tr>
    <tr>
      <th>4</th>
      <td>±2.5σ</td>
      <td>-6.8719</td>
      <td>6.9695</td>
      <td>466</td>
      <td>98.11</td>
      <td>98.76</td>
      <td>-0.65</td>
    </tr>
    <tr>
      <th>5</th>
      <td>±3.0σ</td>
      <td>-8.2560</td>
      <td>8.3537</td>
      <td>468</td>
      <td>98.53</td>
      <td>99.73</td>
      <td>-1.20</td>
    </tr>
    <tr>
      <th>6</th>
      <td>±3.5σ</td>
      <td>-9.6402</td>
      <td>9.7378</td>
      <td>471</td>
      <td>99.16</td>
      <td>99.95</td>
      <td>-0.80</td>
    </tr>
    <tr>
      <th>7</th>
      <td>±4.0σ</td>
      <td>-11.0243</td>
      <td>11.1219</td>
      <td>473</td>
      <td>99.58</td>
      <td>99.99</td>
      <td>-0.41</td>
    </tr>
  </tbody>
</table>
</div>


    
    === GBP/USD Monthly — Low-to-High ===
    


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
      <td>3.1658</td>
      <td>5.3579</td>
      <td>215</td>
      <td>45.26</td>
      <td>38.29</td>
      <td>6.97</td>
    </tr>
    <tr>
      <th>1</th>
      <td>±1.0σ</td>
      <td>2.0698</td>
      <td>6.4539</td>
      <td>395</td>
      <td>83.16</td>
      <td>68.27</td>
      <td>14.89</td>
    </tr>
    <tr>
      <th>2</th>
      <td>±1.5σ</td>
      <td>0.9738</td>
      <td>7.5499</td>
      <td>446</td>
      <td>93.89</td>
      <td>86.64</td>
      <td>7.26</td>
    </tr>
    <tr>
      <th>3</th>
      <td>±2.0σ</td>
      <td>-0.1223</td>
      <td>8.6459</td>
      <td>461</td>
      <td>97.05</td>
      <td>95.45</td>
      <td>1.60</td>
    </tr>
    <tr>
      <th>4</th>
      <td>±2.5σ</td>
      <td>-1.2183</td>
      <td>9.7419</td>
      <td>465</td>
      <td>97.89</td>
      <td>98.76</td>
      <td>-0.86</td>
    </tr>
    <tr>
      <th>5</th>
      <td>±3.0σ</td>
      <td>-2.3143</td>
      <td>10.8380</td>
      <td>466</td>
      <td>98.11</td>
      <td>99.73</td>
      <td>-1.62</td>
    </tr>
    <tr>
      <th>6</th>
      <td>±3.5σ</td>
      <td>-3.4103</td>
      <td>11.9340</td>
      <td>467</td>
      <td>98.32</td>
      <td>99.95</td>
      <td>-1.64</td>
    </tr>
    <tr>
      <th>7</th>
      <td>±4.0σ</td>
      <td>-4.5063</td>
      <td>13.0300</td>
      <td>468</td>
      <td>98.53</td>
      <td>99.99</td>
      <td>-1.47</td>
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


    
![png](DOR_GBPUSD_Monthly_files/DOR_GBPUSD_Monthly_13_0.png)
    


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
<table id="T_74ed8">
  <thead>
    <tr>
      <th class="blank level0" >&nbsp;</th>
      <th id="T_74ed8_level0_col0" class="col_heading level0 col0" >Percentile</th>
      <th id="T_74ed8_level0_col1" class="col_heading level0 col1" >Close-to-Close (%)</th>
      <th id="T_74ed8_level0_col2" class="col_heading level0 col2" >Low-to-High (%)</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th id="T_74ed8_level0_row0" class="row_heading level0 row0" >0</th>
      <td id="T_74ed8_row0_col0" class="data row0 col0" >P1</td>
      <td id="T_74ed8_row0_col1" class="data row0 col1" >-5.7484</td>
      <td id="T_74ed8_row0_col2" class="data row0 col2" >1.2980</td>
    </tr>
    <tr>
      <th id="T_74ed8_level0_row1" class="row_heading level0 row1" >1</th>
      <td id="T_74ed8_row1_col0" class="data row1 col0" >P5</td>
      <td id="T_74ed8_row1_col1" class="data row1 col1" >-3.9995</td>
      <td id="T_74ed8_row1_col2" class="data row1 col2" >1.9461</td>
    </tr>
    <tr>
      <th id="T_74ed8_level0_row2" class="row_heading level0 row2" >2</th>
      <td id="T_74ed8_row2_col0" class="data row2 col0" >P10</td>
      <td id="T_74ed8_row2_col1" class="data row2 col1" >-3.1024</td>
      <td id="T_74ed8_row2_col2" class="data row2 col2" >2.2841</td>
    </tr>
    <tr>
      <th id="T_74ed8_level0_row3" class="row_heading level0 row3" >3</th>
      <td id="T_74ed8_row3_col0" class="data row3 col0" >P15</td>
      <td id="T_74ed8_row3_col1" class="data row3 col1" >-2.6021</td>
      <td id="T_74ed8_row3_col2" class="data row3 col2" >2.5243</td>
    </tr>
    <tr>
      <th id="T_74ed8_level0_row4" class="row_heading level0 row4" >4</th>
      <td id="T_74ed8_row4_col0" class="data row4 col0" >P20</td>
      <td id="T_74ed8_row4_col1" class="data row4 col1" >-2.1034</td>
      <td id="T_74ed8_row4_col2" class="data row4 col2" >2.6852</td>
    </tr>
    <tr>
      <th id="T_74ed8_level0_row5" class="row_heading level0 row5" >5</th>
      <td id="T_74ed8_row5_col0" class="data row5 col0" >P25</td>
      <td id="T_74ed8_row5_col1" class="data row5 col1" >-1.8735</td>
      <td id="T_74ed8_row5_col2" class="data row5 col2" >2.8528</td>
    </tr>
    <tr>
      <th id="T_74ed8_level0_row6" class="row_heading level0 row6" >6</th>
      <td id="T_74ed8_row6_col0" class="data row6 col0" >P30</td>
      <td id="T_74ed8_row6_col1" class="data row6 col1" >-1.4581</td>
      <td id="T_74ed8_row6_col2" class="data row6 col2" >3.0330</td>
    </tr>
    <tr>
      <th id="T_74ed8_level0_row7" class="row_heading level0 row7" >7</th>
      <td id="T_74ed8_row7_col0" class="data row7 col0" >P40</td>
      <td id="T_74ed8_row7_col1" class="data row7 col1" >-0.5418</td>
      <td id="T_74ed8_row7_col2" class="data row7 col2" >3.5069</td>
    </tr>
    <tr>
      <th id="T_74ed8_level0_row8" class="row_heading level0 row8" >8</th>
      <td id="T_74ed8_row8_col0" class="data row8 col0" >P50</td>
      <td id="T_74ed8_row8_col1" class="data row8 col1" >-0.0175</td>
      <td id="T_74ed8_row8_col2" class="data row8 col2" >3.8681</td>
    </tr>
    <tr>
      <th id="T_74ed8_level0_row9" class="row_heading level0 row9" >9</th>
      <td id="T_74ed8_row9_col0" class="data row9 col0" >P60</td>
      <td id="T_74ed8_row9_col1" class="data row9 col1" >0.5241</td>
      <td id="T_74ed8_row9_col2" class="data row9 col2" >4.2692</td>
    </tr>
    <tr>
      <th id="T_74ed8_level0_row10" class="row_heading level0 row10" >10</th>
      <td id="T_74ed8_row10_col0" class="data row10 col0" >P70</td>
      <td id="T_74ed8_row10_col1" class="data row10 col1" >1.2534</td>
      <td id="T_74ed8_row10_col2" class="data row10 col2" >4.7983</td>
    </tr>
    <tr>
      <th id="T_74ed8_level0_row11" class="row_heading level0 row11" >11</th>
      <td id="T_74ed8_row11_col0" class="data row11 col0" >P75</td>
      <td id="T_74ed8_row11_col1" class="data row11 col1" >1.5618</td>
      <td id="T_74ed8_row11_col2" class="data row11 col2" >5.0991</td>
    </tr>
    <tr>
      <th id="T_74ed8_level0_row12" class="row_heading level0 row12" >12</th>
      <td id="T_74ed8_row12_col0" class="data row12 col0" >P80</td>
      <td id="T_74ed8_row12_col1" class="data row12 col1" >1.9650</td>
      <td id="T_74ed8_row12_col2" class="data row12 col2" >5.4530</td>
    </tr>
    <tr>
      <th id="T_74ed8_level0_row13" class="row_heading level0 row13" >13</th>
      <td id="T_74ed8_row13_col0" class="data row13 col0" >P85</td>
      <td id="T_74ed8_row13_col1" class="data row13 col1" >2.4230</td>
      <td id="T_74ed8_row13_col2" class="data row13 col2" >5.8546</td>
    </tr>
    <tr>
      <th id="T_74ed8_level0_row14" class="row_heading level0 row14" >14</th>
      <td id="T_74ed8_row14_col0" class="data row14 col0" >P90</td>
      <td id="T_74ed8_row14_col1" class="data row14 col1" >3.2894</td>
      <td id="T_74ed8_row14_col2" class="data row14 col2" >6.3949</td>
    </tr>
    <tr>
      <th id="T_74ed8_level0_row15" class="row_heading level0 row15" >15</th>
      <td id="T_74ed8_row15_col0" class="data row15 col0" >P95</td>
      <td id="T_74ed8_row15_col1" class="data row15 col1" >4.6050</td>
      <td id="T_74ed8_row15_col2" class="data row15 col2" >7.7160</td>
    </tr>
    <tr>
      <th id="T_74ed8_level0_row16" class="row_heading level0 row16" >16</th>
      <td id="T_74ed8_row16_col0" class="data row16 col0" >P99</td>
      <td id="T_74ed8_row16_col1" class="data row16 col1" >8.8546</td>
      <td id="T_74ed8_row16_col2" class="data row16 col2" >14.0159</td>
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


    
![png](DOR_GBPUSD_Monthly_files/DOR_GBPUSD_Monthly_16_0.png)
    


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


    
![png](DOR_GBPUSD_Monthly_files/DOR_GBPUSD_Monthly_18_0.png)
    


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


    
![png](DOR_GBPUSD_Monthly_files/DOR_GBPUSD_Monthly_20_0.png)
    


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


    
![png](DOR_GBPUSD_Monthly_files/DOR_GBPUSD_Monthly_22_0.png)
    


    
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
      <td>0.6122</td>
      <td>2.1506</td>
      <td>0.1366</td>
    </tr>
    <tr>
      <th>Feb</th>
      <td>0.1014</td>
      <td>2.7246</td>
      <td>-0.0839</td>
    </tr>
    <tr>
      <th>Mar</th>
      <td>-0.9780</td>
      <td>2.1450</td>
      <td>-1.2490</td>
    </tr>
    <tr>
      <th>Apr</th>
      <td>0.7219</td>
      <td>2.9045</td>
      <td>0.8044</td>
    </tr>
    <tr>
      <th>May</th>
      <td>-0.0002</td>
      <td>2.9584</td>
      <td>-0.4008</td>
    </tr>
    <tr>
      <th>Jun</th>
      <td>-0.5656</td>
      <td>2.5449</td>
      <td>-0.1126</td>
    </tr>
    <tr>
      <th>Jul</th>
      <td>0.6830</td>
      <td>2.5660</td>
      <td>0.8778</td>
    </tr>
    <tr>
      <th>Aug</th>
      <td>0.1346</td>
      <td>3.0581</td>
      <td>-0.2474</td>
    </tr>
    <tr>
      <th>Sep</th>
      <td>0.1769</td>
      <td>3.9424</td>
      <td>0.0742</td>
    </tr>
    <tr>
      <th>Oct</th>
      <td>-0.0841</td>
      <td>2.6964</td>
      <td>0.1263</td>
    </tr>
    <tr>
      <th>Nov</th>
      <td>-0.5707</td>
      <td>2.1457</td>
      <td>-0.3531</td>
    </tr>
    <tr>
      <th>Dec</th>
      <td>0.3447</td>
      <td>2.6852</td>
      <td>0.4028</td>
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
      <td>4.5017</td>
      <td>2.2222</td>
      <td>4.2463</td>
    </tr>
    <tr>
      <th>Feb</th>
      <td>3.8904</td>
      <td>1.4576</td>
      <td>3.6096</td>
    </tr>
    <tr>
      <th>Mar</th>
      <td>4.4106</td>
      <td>2.6417</td>
      <td>3.9418</td>
    </tr>
    <tr>
      <th>Apr</th>
      <td>3.8784</td>
      <td>1.7688</td>
      <td>3.4811</td>
    </tr>
    <tr>
      <th>May</th>
      <td>4.1949</td>
      <td>1.8492</td>
      <td>4.1532</td>
    </tr>
    <tr>
      <th>Jun</th>
      <td>4.3466</td>
      <td>2.3725</td>
      <td>3.8195</td>
    </tr>
    <tr>
      <th>Jul</th>
      <td>4.1118</td>
      <td>1.5487</td>
      <td>3.8170</td>
    </tr>
    <tr>
      <th>Aug</th>
      <td>4.1144</td>
      <td>1.6252</td>
      <td>3.8001</td>
    </tr>
    <tr>
      <th>Sep</th>
      <td>4.7913</td>
      <td>3.1992</td>
      <td>4.0521</td>
    </tr>
    <tr>
      <th>Oct</th>
      <td>4.7382</td>
      <td>3.1199</td>
      <td>4.0284</td>
    </tr>
    <tr>
      <th>Nov</th>
      <td>4.1858</td>
      <td>1.9240</td>
      <td>4.0006</td>
    </tr>
    <tr>
      <th>Dec</th>
      <td>3.9770</td>
      <td>1.7477</td>
      <td>3.7407</td>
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


    
![png](DOR_GBPUSD_Monthly_files/DOR_GBPUSD_Monthly_24_0.png)
    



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
      <td>-0.3805</td>
      <td>3.2987</td>
      <td>5.3781</td>
      <td>5.5322</td>
      <td>11</td>
    </tr>
    <tr>
      <th>1987</th>
      <td>-1.2227</td>
      <td>3.6448</td>
      <td>5.0054</td>
      <td>5.1968</td>
      <td>12</td>
    </tr>
    <tr>
      <th>1988</th>
      <td>0.1265</td>
      <td>3.6949</td>
      <td>5.1613</td>
      <td>5.2775</td>
      <td>12</td>
    </tr>
    <tr>
      <th>1989</th>
      <td>0.4256</td>
      <td>4.1250</td>
      <td>5.4871</td>
      <td>5.2657</td>
      <td>12</td>
    </tr>
    <tr>
      <th>1990</th>
      <td>-1.2732</td>
      <td>2.5325</td>
      <td>4.7443</td>
      <td>4.8760</td>
      <td>12</td>
    </tr>
    <tr>
      <th>1991</th>
      <td>0.8859</td>
      <td>4.3540</td>
      <td>6.1284</td>
      <td>5.7907</td>
      <td>12</td>
    </tr>
    <tr>
      <th>1992</th>
      <td>1.6968</td>
      <td>5.7846</td>
      <td>7.3081</td>
      <td>5.5937</td>
      <td>12</td>
    </tr>
    <tr>
      <th>1993</th>
      <td>-0.0763</td>
      <td>2.9258</td>
      <td>4.7863</td>
      <td>4.7601</td>
      <td>12</td>
    </tr>
    <tr>
      <th>1994</th>
      <td>-0.3733</td>
      <td>2.2142</td>
      <td>3.4177</td>
      <td>3.6579</td>
      <td>12</td>
    </tr>
    <tr>
      <th>1995</th>
      <td>0.3739</td>
      <td>1.8767</td>
      <td>3.4812</td>
      <td>3.2637</td>
      <td>12</td>
    </tr>
    <tr>
      <th>1996</th>
      <td>-0.4392</td>
      <td>2.8000</td>
      <td>3.1382</td>
      <td>2.4899</td>
      <td>12</td>
    </tr>
    <tr>
      <th>1997</th>
      <td>-0.2042</td>
      <td>1.5168</td>
      <td>4.1134</td>
      <td>3.8325</td>
      <td>12</td>
    </tr>
    <tr>
      <th>1998</th>
      <td>0.0267</td>
      <td>2.4923</td>
      <td>0.9325</td>
      <td>0.9182</td>
      <td>7</td>
    </tr>
    <tr>
      <th>1999</th>
      <td>0.1618</td>
      <td>1.7403</td>
      <td>2.9207</td>
      <td>2.8260</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2000</th>
      <td>0.8549</td>
      <td>2.4176</td>
      <td>4.0236</td>
      <td>3.9892</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2001</th>
      <td>0.3213</td>
      <td>1.7523</td>
      <td>3.5932</td>
      <td>3.5904</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2002</th>
      <td>-1.2702</td>
      <td>1.7728</td>
      <td>3.3018</td>
      <td>3.3144</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2003</th>
      <td>-0.8096</td>
      <td>2.7611</td>
      <td>4.5199</td>
      <td>4.0917</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2004</th>
      <td>-0.2477</td>
      <td>2.1440</td>
      <td>4.1332</td>
      <td>4.2129</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2005</th>
      <td>0.5076</td>
      <td>2.3849</td>
      <td>3.8913</td>
      <td>3.7919</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2006</th>
      <td>-0.8021</td>
      <td>2.0254</td>
      <td>3.5434</td>
      <td>3.1063</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2007</th>
      <td>-0.1037</td>
      <td>1.5225</td>
      <td>3.0983</td>
      <td>2.9085</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2008</th>
      <td>2.7089</td>
      <td>3.9369</td>
      <td>6.3677</td>
      <td>3.3262</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2009</th>
      <td>-0.7256</td>
      <td>3.0888</td>
      <td>6.8592</td>
      <td>6.0625</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2010</th>
      <td>0.0199</td>
      <td>3.2565</td>
      <td>4.6416</td>
      <td>4.2369</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2011</th>
      <td>0.1704</td>
      <td>2.5942</td>
      <td>4.0456</td>
      <td>4.2354</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2012</th>
      <td>-0.0378</td>
      <td>2.0996</td>
      <td>2.9375</td>
      <td>2.7559</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2013</th>
      <td>-0.2671</td>
      <td>2.3250</td>
      <td>3.7342</td>
      <td>3.9227</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2014</th>
      <td>0.7449</td>
      <td>1.7334</td>
      <td>2.4175</td>
      <td>2.1756</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2015</th>
      <td>0.4942</td>
      <td>2.5144</td>
      <td>4.0484</td>
      <td>3.7048</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2016</th>
      <td>1.0879</td>
      <td>3.4189</td>
      <td>5.7011</td>
      <td>4.7264</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2017</th>
      <td>-0.9785</td>
      <td>2.1128</td>
      <td>3.7422</td>
      <td>3.6848</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2018</th>
      <td>0.6843</td>
      <td>1.8847</td>
      <td>4.0482</td>
      <td>3.8674</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2019</th>
      <td>-0.0303</td>
      <td>2.4988</td>
      <td>4.1296</td>
      <td>4.6595</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2020</th>
      <td>-0.2716</td>
      <td>2.7612</td>
      <td>5.1492</td>
      <td>4.1997</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2021</th>
      <td>0.1730</td>
      <td>1.9564</td>
      <td>3.1618</td>
      <td>3.0086</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2022</th>
      <td>0.7834</td>
      <td>3.1309</td>
      <td>5.6985</td>
      <td>4.9650</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2023</th>
      <td>-0.2260</td>
      <td>2.1680</td>
      <td>3.7823</td>
      <td>3.8519</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2024</th>
      <td>0.2060</td>
      <td>1.7953</td>
      <td>3.0934</td>
      <td>3.0886</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2025</th>
      <td>-0.8010</td>
      <td>2.0699</td>
      <td>3.5389</td>
      <td>3.4512</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2026</th>
      <td>-0.0175</td>
      <td>NaN</td>
      <td>3.9601</td>
      <td>3.9601</td>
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


    
![png](DOR_GBPUSD_Monthly_files/DOR_GBPUSD_Monthly_26_0.png)
    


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

    Períodos más allá de ±2σ:  19  (esperado Normal: 22)
    Períodos más allá de ±3σ:  7  (esperado Normal: 1)
    
    --- Top 15 movimientos C2C más alcistas (GBP/USD Monthly) ---
    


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
      <td>1992-09-30</td>
      <td>1.78600</td>
      <td>14.722508</td>
    </tr>
    <tr>
      <th>1</th>
      <td>1992-08-31</td>
      <td>1.99050</td>
      <td>11.450168</td>
    </tr>
    <tr>
      <th>2</th>
      <td>2008-09-30</td>
      <td>1.78285</td>
      <td>10.982116</td>
    </tr>
    <tr>
      <th>3</th>
      <td>1991-02-28</td>
      <td>1.91200</td>
      <td>9.853490</td>
    </tr>
    <tr>
      <th>4</th>
      <td>2008-07-31</td>
      <td>1.98260</td>
      <td>9.430109</td>
    </tr>
    <tr>
      <th>5</th>
      <td>2016-05-31</td>
      <td>1.44825</td>
      <td>8.652432</td>
    </tr>
    <tr>
      <th>6</th>
      <td>1989-04-30</td>
      <td>1.68600</td>
      <td>7.320178</td>
    </tr>
    <tr>
      <th>7</th>
      <td>1988-05-31</td>
      <td>1.83500</td>
      <td>7.247224</td>
    </tr>
    <tr>
      <th>8</th>
      <td>1996-12-31</td>
      <td>1.71420</td>
      <td>6.963684</td>
    </tr>
    <tr>
      <th>9</th>
      <td>1987-12-31</td>
      <td>1.88700</td>
      <td>6.881903</td>
    </tr>
    <tr>
      <th>10</th>
      <td>1989-07-31</td>
      <td>1.66450</td>
      <td>6.086679</td>
    </tr>
    <tr>
      <th>11</th>
      <td>2016-09-30</td>
      <td>1.29737</td>
      <td>6.037597</td>
    </tr>
    <tr>
      <th>12</th>
      <td>2012-04-30</td>
      <td>1.62296</td>
      <td>5.413709</td>
    </tr>
    <tr>
      <th>13</th>
      <td>2010-04-30</td>
      <td>1.52710</td>
      <td>5.270051</td>
    </tr>
    <tr>
      <th>14</th>
      <td>2010-01-31</td>
      <td>1.59710</td>
      <td>5.214269</td>
    </tr>
  </tbody>
</table>
</div>


    
    --- Top 15 caídas C2C más bajistas (GBP/USD Monthly) ---
    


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
      <td>2009-04-30</td>
      <td>1.48030</td>
      <td>-8.482226</td>
    </tr>
    <tr>
      <th>1</th>
      <td>1989-06-30</td>
      <td>1.55150</td>
      <td>-6.788825</td>
    </tr>
    <tr>
      <th>2</th>
      <td>1990-06-30</td>
      <td>1.74450</td>
      <td>-6.335570</td>
    </tr>
    <tr>
      <th>3</th>
      <td>1988-02-29</td>
      <td>1.77400</td>
      <td>-5.813645</td>
    </tr>
    <tr>
      <th>4</th>
      <td>1987-10-31</td>
      <td>1.72150</td>
      <td>-5.748700</td>
    </tr>
    <tr>
      <th>5</th>
      <td>1993-02-28</td>
      <td>1.42650</td>
      <td>-5.748266</td>
    </tr>
    <tr>
      <th>6</th>
      <td>1987-09-30</td>
      <td>1.62450</td>
      <td>-5.634621</td>
    </tr>
    <tr>
      <th>7</th>
      <td>1991-11-30</td>
      <td>1.76750</td>
      <td>-5.390215</td>
    </tr>
    <tr>
      <th>8</th>
      <td>2020-06-30</td>
      <td>1.23874</td>
      <td>-5.321165</td>
    </tr>
    <tr>
      <th>9</th>
      <td>2002-05-31</td>
      <td>1.45380</td>
      <td>-5.153967</td>
    </tr>
    <tr>
      <th>10</th>
      <td>2022-10-31</td>
      <td>1.14669</td>
      <td>-5.031306</td>
    </tr>
    <tr>
      <th>11</th>
      <td>2019-09-30</td>
      <td>1.22888</td>
      <td>-5.019979</td>
    </tr>
    <tr>
      <th>12</th>
      <td>2003-08-31</td>
      <td>1.57889</td>
      <td>-4.973157</td>
    </tr>
    <tr>
      <th>13</th>
      <td>2017-12-31</td>
      <td>1.34944</td>
      <td>-4.959644</td>
    </tr>
    <tr>
      <th>14</th>
      <td>2006-03-31</td>
      <td>1.73690</td>
      <td>-4.754332</td>
    </tr>
  </tbody>
</table>
</div>


    
    --- Top 15 rangos L2H más grandes (GBP/USD Monthly) ---
    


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
      <td>1992-09-30</td>
      <td>2.01000</td>
      <td>1.68300</td>
      <td>19.429590</td>
    </tr>
    <tr>
      <th>1</th>
      <td>2008-10-31</td>
      <td>1.78725</td>
      <td>1.52590</td>
      <td>17.127597</td>
    </tr>
    <tr>
      <th>2</th>
      <td>2020-03-31</td>
      <td>1.32003</td>
      <td>1.14095</td>
      <td>15.695692</td>
    </tr>
    <tr>
      <th>3</th>
      <td>1992-10-31</td>
      <td>1.78500</td>
      <td>1.55350</td>
      <td>14.901835</td>
    </tr>
    <tr>
      <th>4</th>
      <td>2016-06-30</td>
      <td>1.50177</td>
      <td>1.31208</td>
      <td>14.457198</td>
    </tr>
    <tr>
      <th>5</th>
      <td>2009-01-31</td>
      <td>1.53735</td>
      <td>1.35020</td>
      <td>13.860909</td>
    </tr>
    <tr>
      <th>6</th>
      <td>2022-09-30</td>
      <td>1.17379</td>
      <td>1.03261</td>
      <td>13.672151</td>
    </tr>
    <tr>
      <th>7</th>
      <td>2008-11-30</td>
      <td>1.63980</td>
      <td>1.45565</td>
      <td>12.650706</td>
    </tr>
    <tr>
      <th>8</th>
      <td>1991-03-31</td>
      <td>1.91200</td>
      <td>1.72350</td>
      <td>10.937047</td>
    </tr>
    <tr>
      <th>9</th>
      <td>2009-05-31</td>
      <td>1.62277</td>
      <td>1.47530</td>
      <td>9.995933</td>
    </tr>
    <tr>
      <th>10</th>
      <td>2008-08-31</td>
      <td>1.98410</td>
      <td>1.80815</td>
      <td>9.730940</td>
    </tr>
    <tr>
      <th>11</th>
      <td>2008-12-31</td>
      <td>1.57205</td>
      <td>1.43505</td>
      <td>9.546706</td>
    </tr>
    <tr>
      <th>12</th>
      <td>2022-11-30</td>
      <td>1.21530</td>
      <td>1.11450</td>
      <td>9.044415</td>
    </tr>
    <tr>
      <th>13</th>
      <td>1989-05-31</td>
      <td>1.68900</td>
      <td>1.55250</td>
      <td>8.792271</td>
    </tr>
    <tr>
      <th>14</th>
      <td>2016-10-31</td>
      <td>1.29460</td>
      <td>1.19198</td>
      <td>8.609205</td>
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


    
![png](DOR_GBPUSD_Monthly_files/DOR_GBPUSD_Monthly_30_0.png)
    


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
    ║                 RESUMEN DOR — GBP/USD MONTHLY                  ║
    ╠══════════════════════════════════════════════════════════════╣
    ║  Período:  1986-02-28 → 2026-01-31
    ║  Total velas:  475
    ╠══════════════════════════════════════════════════════════════╣
    ║  Close-to-Close:  μ = +0.0488%  |  σ = 2.7683%
    ║    ±1σ range: [-2.72%, 2.82%]
    ║    ±2σ range: [-5.49%, 5.59%]
    ║    Kurtosis: 2.69  (>0 = fat tails)
    ║    Skew:     0.7648
    ╠══════════════════════════════════════════════════════════════╣
    ║  Low-to-High:  μ = 4.2618%  |  σ = 2.1920%
    ║    Median:  3.8681%
    ║    P90:     6.3949%
    ║    P95:     7.7160%
    ║    P99:     14.0159%
    ╚══════════════════════════════════════════════════════════════╝
    
