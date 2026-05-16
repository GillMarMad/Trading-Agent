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
DAILY_CSV    = '../../data/EURUSD/EURUSDDaily.csv'   # Ruta al CSV daily (fuente)
CSV_PATH     = '../../data/EURUSD/EURUSDWeekly.csv'  # Ruta al CSV weekly (destino)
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
# --- Update daily CSV first ---
# df_daily = pd.read_csv(DAILY_CSV, parse_dates=['date'])
# df_daily.sort_values('date', inplace=True)
# last_date = df_daily['date'].max()
# last_year = last_date.year
# current_year = pd.Timestamp.now().year
#
# dl = DukascopyDownloader()
# df_new = dl.get_candles(PAIR, last_year, current_year, side=SIDE)
# df_new = df_new[df_new['date'] > last_date]
#
# if len(df_new) > 0:
#     df_daily = pd.concat([df_daily, df_new], ignore_index=True)
#     df_daily.sort_values('date', inplace=True)
#     df_daily.drop_duplicates(subset='date', keep='last', inplace=True)
#     df_daily.reset_index(drop=True, inplace=True)
#     dl.to_csv(df_daily, DAILY_CSV)
#     print(f'Daily CSV actualizado: +{len(df_new)} registros nuevos.')
# else:
#     print('Daily CSV ya está al día.')
#
# # --- Resample daily → target timeframe ---
# df_daily['date'] = pd.to_datetime(df_daily['date'])
# df_resampled = dl.resample(df_daily, RESAMPLE_TF)
# dl.to_csv(df_resampled, CSV_PATH)
# print(f'{TIMEFRAME_LABEL} CSV actualizado: {len(df_resampled):,} registros')

# --- Prepare analysis columns ---
df = pd.read_csv(CSV_PATH, parse_dates=['date'])
df['c2c_returns'] = 100*(df['close'] - df['close'].shift(-1)) / df['close'].shift(-1)
df['l2h_returns'] = 100*(df['high'] - df['low']) / df['low']
df.dropna(subset=['c2c_returns'], inplace=True)

print(f"\nPeríodo: {df['date'].min().date()} → {df['date'].max().date()}")
print(f"Registros: {len(df):,}")
df[['date','open','high','low','close','c2c_returns','l2h_returns']].head(10)
```

    
    Período: 2010-01-03 → 2026-02-08
    Registros: 841
    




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
      <td>2010-01-03</td>
      <td>1.43283</td>
      <td>1.43359</td>
      <td>1.42910</td>
      <td>1.43141</td>
      <td>-1.030208</td>
      <td>0.314184</td>
    </tr>
    <tr>
      <th>1</th>
      <td>2010-01-10</td>
      <td>1.43143</td>
      <td>1.44834</td>
      <td>1.42559</td>
      <td>1.44631</td>
      <td>0.672398</td>
      <td>1.595830</td>
    </tr>
    <tr>
      <th>2</th>
      <td>2010-01-17</td>
      <td>1.44631</td>
      <td>1.45797</td>
      <td>1.43335</td>
      <td>1.43665</td>
      <td>1.517839</td>
      <td>1.717654</td>
    </tr>
    <tr>
      <th>3</th>
      <td>2010-01-24</td>
      <td>1.43665</td>
      <td>1.44124</td>
      <td>1.40247</td>
      <td>1.41517</td>
      <td>2.007468</td>
      <td>2.764409</td>
    </tr>
    <tr>
      <th>4</th>
      <td>2010-01-31</td>
      <td>1.41498</td>
      <td>1.41939</td>
      <td>1.38511</td>
      <td>1.38732</td>
      <td>1.702967</td>
      <td>2.474894</td>
    </tr>
    <tr>
      <th>5</th>
      <td>2010-02-07</td>
      <td>1.38724</td>
      <td>1.40247</td>
      <td>1.35816</td>
      <td>1.36409</td>
      <td>0.138746</td>
      <td>3.262502</td>
    </tr>
    <tr>
      <th>6</th>
      <td>2010-02-14</td>
      <td>1.36421</td>
      <td>1.38385</td>
      <td>1.35276</td>
      <td>1.36220</td>
      <td>-0.042560</td>
      <td>2.298264</td>
    </tr>
    <tr>
      <th>7</th>
      <td>2010-02-21</td>
      <td>1.36219</td>
      <td>1.37892</td>
      <td>1.34431</td>
      <td>1.36278</td>
      <td>-0.067464</td>
      <td>2.574555</td>
    </tr>
    <tr>
      <th>8</th>
      <td>2010-02-28</td>
      <td>1.36284</td>
      <td>1.36917</td>
      <td>1.34484</td>
      <td>1.36370</td>
      <td>0.014668</td>
      <td>1.809137</td>
    </tr>
    <tr>
      <th>9</th>
      <td>2010-03-07</td>
      <td>1.36385</td>
      <td>1.37356</td>
      <td>1.34345</td>
      <td>1.36350</td>
      <td>-0.989021</td>
      <td>2.241245</td>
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
<table id="T_a5901">
  <thead>
    <tr>
      <th class="blank level0" >&nbsp;</th>
      <th id="T_a5901_level0_col0" class="col_heading level0 col0" >Close-to-Close (returns)</th>
      <th id="T_a5901_level0_col1" class="col_heading level0 col1" >Low-to-High (returns)</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th id="T_a5901_level0_row0" class="row_heading level0 row0" >Mean</th>
      <td id="T_a5901_row0_col0" class="data row0 col0" >0.0294</td>
      <td id="T_a5901_row0_col1" class="data row0 col1" >1.8158</td>
    </tr>
    <tr>
      <th id="T_a5901_level0_row1" class="row_heading level0 row1" >Standard Error</th>
      <td id="T_a5901_row1_col0" class="data row1 col0" >0.0416</td>
      <td id="T_a5901_row1_col1" class="data row1 col1" >0.0304</td>
    </tr>
    <tr>
      <th id="T_a5901_level0_row2" class="row_heading level0 row2" >Median</th>
      <td id="T_a5901_row2_col0" class="data row2 col0" >0.0035</td>
      <td id="T_a5901_row2_col1" class="data row2 col1" >1.6053</td>
    </tr>
    <tr>
      <th id="T_a5901_level0_row3" class="row_heading level0 row3" >Mode</th>
      <td id="T_a5901_row3_col0" class="data row3 col0" >0.2000</td>
      <td id="T_a5901_row3_col1" class="data row3 col1" >1.3000</td>
    </tr>
    <tr>
      <th id="T_a5901_level0_row4" class="row_heading level0 row4" >Standard Deviation</th>
      <td id="T_a5901_row4_col0" class="data row4 col0" >1.2078</td>
      <td id="T_a5901_row4_col1" class="data row4 col1" >0.8826</td>
    </tr>
    <tr>
      <th id="T_a5901_level0_row5" class="row_heading level0 row5" >Sample Variance</th>
      <td id="T_a5901_row5_col0" class="data row5 col0" >1.4587</td>
      <td id="T_a5901_row5_col1" class="data row5 col1" >0.7790</td>
    </tr>
    <tr>
      <th id="T_a5901_level0_row6" class="row_heading level0 row6" >Kurtosis</th>
      <td id="T_a5901_row6_col0" class="data row6 col0" >1.2864</td>
      <td id="T_a5901_row6_col1" class="data row6 col1" >3.1495</td>
    </tr>
    <tr>
      <th id="T_a5901_level0_row7" class="row_heading level0 row7" >Skew</th>
      <td id="T_a5901_row7_col0" class="data row7 col0" >0.2601</td>
      <td id="T_a5901_row7_col1" class="data row7 col1" >1.5196</td>
    </tr>
    <tr>
      <th id="T_a5901_level0_row8" class="row_heading level0 row8" >Range</th>
      <td id="T_a5901_row8_col0" class="data row8 col0" >8.4990</td>
      <td id="T_a5901_row8_col1" class="data row8 col1" >6.0315</td>
    </tr>
    <tr>
      <th id="T_a5901_level0_row9" class="row_heading level0 row9" >Min</th>
      <td id="T_a5901_row9_col0" class="data row9 col0" >-4.1262</td>
      <td id="T_a5901_row9_col1" class="data row9 col1" >0.3142</td>
    </tr>
    <tr>
      <th id="T_a5901_level0_row10" class="row_heading level0 row10" >Max</th>
      <td id="T_a5901_row10_col0" class="data row10 col0" >4.3729</td>
      <td id="T_a5901_row10_col1" class="data row10 col1" >6.3457</td>
    </tr>
    <tr>
      <th id="T_a5901_level0_row11" class="row_heading level0 row11" >Sum</th>
      <td id="T_a5901_row11_col0" class="data row11 col0" >24.6905</td>
      <td id="T_a5901_row11_col1" class="data row11 col1" >1,527.1251</td>
    </tr>
    <tr>
      <th id="T_a5901_level0_row12" class="row_heading level0 row12" >Count</th>
      <td id="T_a5901_row12_col0" class="data row12 col0" >841.0000</td>
      <td id="T_a5901_row12_col1" class="data row12 col1" >841.0000</td>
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


    
![png](DOR_EURUSD_Weekly_files/DOR_EURUSD_Weekly_8_0.png)
    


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
      <td>[-4.5, -4.0)</td>
      <td>2</td>
      <td>0.237812</td>
      <td>0.237812</td>
    </tr>
    <tr>
      <th>1</th>
      <td>[-4.0, -3.5)</td>
      <td>2</td>
      <td>0.237812</td>
      <td>0.475624</td>
    </tr>
    <tr>
      <th>2</th>
      <td>[-3.5, -3.0)</td>
      <td>4</td>
      <td>0.475624</td>
      <td>0.951249</td>
    </tr>
    <tr>
      <th>3</th>
      <td>[-3.0, -2.5)</td>
      <td>6</td>
      <td>0.713436</td>
      <td>1.664685</td>
    </tr>
    <tr>
      <th>4</th>
      <td>[-2.5, -2.0)</td>
      <td>18</td>
      <td>2.140309</td>
      <td>3.804994</td>
    </tr>
    <tr>
      <th>5</th>
      <td>[-2.0, -1.5)</td>
      <td>43</td>
      <td>5.112961</td>
      <td>8.917955</td>
    </tr>
    <tr>
      <th>6</th>
      <td>[-1.5, -1.0)</td>
      <td>67</td>
      <td>7.966706</td>
      <td>16.884661</td>
    </tr>
    <tr>
      <th>7</th>
      <td>[-1.0, -0.5)</td>
      <td>127</td>
      <td>15.101070</td>
      <td>31.985731</td>
    </tr>
    <tr>
      <th>8</th>
      <td>[-0.5, 0.0)</td>
      <td>150</td>
      <td>17.835910</td>
      <td>49.821641</td>
    </tr>
    <tr>
      <th>9</th>
      <td>[0.0, 0.5)</td>
      <td>150</td>
      <td>17.835910</td>
      <td>67.657551</td>
    </tr>
    <tr>
      <th>10</th>
      <td>[0.5, 1.0)</td>
      <td>133</td>
      <td>15.814507</td>
      <td>83.472057</td>
    </tr>
    <tr>
      <th>11</th>
      <td>[1.0, 1.5)</td>
      <td>64</td>
      <td>7.609988</td>
      <td>91.082045</td>
    </tr>
    <tr>
      <th>12</th>
      <td>[1.5, 2.0)</td>
      <td>27</td>
      <td>3.210464</td>
      <td>94.292509</td>
    </tr>
    <tr>
      <th>13</th>
      <td>[2.0, 2.5)</td>
      <td>18</td>
      <td>2.140309</td>
      <td>96.432818</td>
    </tr>
    <tr>
      <th>14</th>
      <td>[2.5, 3.0)</td>
      <td>13</td>
      <td>1.545779</td>
      <td>97.978597</td>
    </tr>
    <tr>
      <th>15</th>
      <td>[3.0, 3.5)</td>
      <td>7</td>
      <td>0.832342</td>
      <td>98.810939</td>
    </tr>
    <tr>
      <th>16</th>
      <td>[3.5, 4.0)</td>
      <td>5</td>
      <td>0.594530</td>
      <td>99.405470</td>
    </tr>
    <tr>
      <th>17</th>
      <td>[4.0, 4.5)</td>
      <td>5</td>
      <td>0.594530</td>
      <td>100.000000</td>
    </tr>
  </tbody>
</table>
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
      <td>2</td>
      <td>0.237812</td>
      <td>0.237812</td>
    </tr>
    <tr>
      <th>1</th>
      <td>[0.5, 1.0)</td>
      <td>106</td>
      <td>12.604043</td>
      <td>12.841855</td>
    </tr>
    <tr>
      <th>2</th>
      <td>[1.0, 1.5)</td>
      <td>262</td>
      <td>31.153389</td>
      <td>43.995244</td>
    </tr>
    <tr>
      <th>3</th>
      <td>[1.5, 2.0)</td>
      <td>196</td>
      <td>23.305589</td>
      <td>67.300832</td>
    </tr>
    <tr>
      <th>4</th>
      <td>[2.0, 2.5)</td>
      <td>123</td>
      <td>14.625446</td>
      <td>81.926278</td>
    </tr>
    <tr>
      <th>5</th>
      <td>[2.5, 3.0)</td>
      <td>78</td>
      <td>9.274673</td>
      <td>91.200951</td>
    </tr>
    <tr>
      <th>6</th>
      <td>[3.0, 3.5)</td>
      <td>29</td>
      <td>3.448276</td>
      <td>94.649227</td>
    </tr>
    <tr>
      <th>7</th>
      <td>[3.5, 4.0)</td>
      <td>18</td>
      <td>2.140309</td>
      <td>96.789536</td>
    </tr>
    <tr>
      <th>8</th>
      <td>[4.0, 4.5)</td>
      <td>14</td>
      <td>1.664685</td>
      <td>98.454221</td>
    </tr>
    <tr>
      <th>9</th>
      <td>[4.5, 5.0)</td>
      <td>5</td>
      <td>0.594530</td>
      <td>99.048751</td>
    </tr>
    <tr>
      <th>10</th>
      <td>[5.0, 5.5)</td>
      <td>5</td>
      <td>0.594530</td>
      <td>99.643282</td>
    </tr>
    <tr>
      <th>11</th>
      <td>[5.5, 6.0)</td>
      <td>1</td>
      <td>0.118906</td>
      <td>99.762188</td>
    </tr>
    <tr>
      <th>12</th>
      <td>[6.0, 6.5)</td>
      <td>2</td>
      <td>0.237812</td>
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
      <td>-0.5745</td>
      <td>0.6332</td>
      <td>372</td>
      <td>44.23</td>
      <td>38.29</td>
      <td>5.94</td>
    </tr>
    <tr>
      <th>1</th>
      <td>±1.0σ</td>
      <td>-1.1784</td>
      <td>1.2371</td>
      <td>624</td>
      <td>74.20</td>
      <td>68.27</td>
      <td>5.93</td>
    </tr>
    <tr>
      <th>2</th>
      <td>±1.5σ</td>
      <td>-1.7823</td>
      <td>1.8410</td>
      <td>741</td>
      <td>88.11</td>
      <td>86.64</td>
      <td>1.47</td>
    </tr>
    <tr>
      <th>3</th>
      <td>±2.0σ</td>
      <td>-2.3862</td>
      <td>2.4449</td>
      <td>790</td>
      <td>93.94</td>
      <td>95.45</td>
      <td>-1.51</td>
    </tr>
    <tr>
      <th>4</th>
      <td>±2.5σ</td>
      <td>-2.9900</td>
      <td>3.0488</td>
      <td>817</td>
      <td>97.15</td>
      <td>98.76</td>
      <td>-1.61</td>
    </tr>
    <tr>
      <th>5</th>
      <td>±3.0σ</td>
      <td>-3.5939</td>
      <td>3.6526</td>
      <td>829</td>
      <td>98.57</td>
      <td>99.73</td>
      <td>-1.16</td>
    </tr>
    <tr>
      <th>6</th>
      <td>±3.5σ</td>
      <td>-4.1978</td>
      <td>4.2565</td>
      <td>840</td>
      <td>99.88</td>
      <td>99.95</td>
      <td>-0.07</td>
    </tr>
    <tr>
      <th>7</th>
      <td>±4.0σ</td>
      <td>-4.8017</td>
      <td>4.8604</td>
      <td>841</td>
      <td>100.00</td>
      <td>99.99</td>
      <td>0.01</td>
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
      <td>1.3745</td>
      <td>2.2572</td>
      <td>320</td>
      <td>38.05</td>
      <td>38.29</td>
      <td>-0.24</td>
    </tr>
    <tr>
      <th>1</th>
      <td>±1.0σ</td>
      <td>0.9332</td>
      <td>2.6985</td>
      <td>648</td>
      <td>77.05</td>
      <td>68.27</td>
      <td>8.78</td>
    </tr>
    <tr>
      <th>2</th>
      <td>±1.5σ</td>
      <td>0.4919</td>
      <td>3.1398</td>
      <td>772</td>
      <td>91.80</td>
      <td>86.64</td>
      <td>5.16</td>
    </tr>
    <tr>
      <th>3</th>
      <td>±2.0σ</td>
      <td>0.0506</td>
      <td>3.5811</td>
      <td>801</td>
      <td>95.24</td>
      <td>95.45</td>
      <td>-0.21</td>
    </tr>
    <tr>
      <th>4</th>
      <td>±2.5σ</td>
      <td>-0.3907</td>
      <td>4.0224</td>
      <td>814</td>
      <td>96.79</td>
      <td>98.76</td>
      <td>-1.97</td>
    </tr>
    <tr>
      <th>5</th>
      <td>±3.0σ</td>
      <td>-0.8321</td>
      <td>4.4637</td>
      <td>827</td>
      <td>98.34</td>
      <td>99.73</td>
      <td>-1.39</td>
    </tr>
    <tr>
      <th>6</th>
      <td>±3.5σ</td>
      <td>-1.2734</td>
      <td>4.9051</td>
      <td>833</td>
      <td>99.05</td>
      <td>99.95</td>
      <td>-0.90</td>
    </tr>
    <tr>
      <th>7</th>
      <td>±4.0σ</td>
      <td>-1.7147</td>
      <td>5.3464</td>
      <td>837</td>
      <td>99.52</td>
      <td>99.99</td>
      <td>-0.47</td>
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


    
![png](DOR_EURUSD_Weekly_files/DOR_EURUSD_Weekly_13_0.png)
    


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
<table id="T_5273e">
  <thead>
    <tr>
      <th class="blank level0" >&nbsp;</th>
      <th id="T_5273e_level0_col0" class="col_heading level0 col0" >Percentile</th>
      <th id="T_5273e_level0_col1" class="col_heading level0 col1" >Close-to-Close (%)</th>
      <th id="T_5273e_level0_col2" class="col_heading level0 col2" >Low-to-High (%)</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th id="T_5273e_level0_row0" class="row_heading level0 row0" >0</th>
      <td id="T_5273e_row0_col0" class="data row0 col0" >P1</td>
      <td id="T_5273e_row0_col1" class="data row0 col1" >-2.9256</td>
      <td id="T_5273e_row0_col2" class="data row0 col2" >0.5952</td>
    </tr>
    <tr>
      <th id="T_5273e_level0_row1" class="row_heading level0 row1" >1</th>
      <td id="T_5273e_row1_col0" class="data row1 col0" >P5</td>
      <td id="T_5273e_row1_col1" class="data row1 col1" >-1.8671</td>
      <td id="T_5273e_row1_col2" class="data row1 col2" >0.8255</td>
    </tr>
    <tr>
      <th id="T_5273e_level0_row2" class="row_heading level0 row2" >2</th>
      <td id="T_5273e_row2_col0" class="data row2 col0" >P10</td>
      <td id="T_5273e_row2_col1" class="data row2 col1" >-1.4094</td>
      <td id="T_5273e_row2_col2" class="data row2 col2" >0.9507</td>
    </tr>
    <tr>
      <th id="T_5273e_level0_row3" class="row_heading level0 row3" >3</th>
      <td id="T_5273e_row3_col0" class="data row3 col0" >P15</td>
      <td id="T_5273e_row3_col1" class="data row3 col1" >-1.0860</td>
      <td id="T_5273e_row3_col2" class="data row3 col2" >1.0503</td>
    </tr>
    <tr>
      <th id="T_5273e_level0_row4" class="row_heading level0 row4" >4</th>
      <td id="T_5273e_row4_col0" class="data row4 col0" >P20</td>
      <td id="T_5273e_row4_col1" class="data row4 col1" >-0.8905</td>
      <td id="T_5273e_row4_col2" class="data row4 col2" >1.1214</td>
    </tr>
    <tr>
      <th id="T_5273e_level0_row5" class="row_heading level0 row5" >5</th>
      <td id="T_5273e_row5_col0" class="data row5 col0" >P25</td>
      <td id="T_5273e_row5_col1" class="data row5 col1" >-0.6786</td>
      <td id="T_5273e_row5_col2" class="data row5 col2" >1.2035</td>
    </tr>
    <tr>
      <th id="T_5273e_level0_row6" class="row_heading level0 row6" >6</th>
      <td id="T_5273e_row6_col0" class="data row6 col0" >P30</td>
      <td id="T_5273e_row6_col1" class="data row6 col1" >-0.5394</td>
      <td id="T_5273e_row6_col2" class="data row6 col2" >1.2783</td>
    </tr>
    <tr>
      <th id="T_5273e_level0_row7" class="row_heading level0 row7" >7</th>
      <td id="T_5273e_row7_col0" class="data row7 col0" >P40</td>
      <td id="T_5273e_row7_col1" class="data row7 col1" >-0.2473</td>
      <td id="T_5273e_row7_col2" class="data row7 col2" >1.4243</td>
    </tr>
    <tr>
      <th id="T_5273e_level0_row8" class="row_heading level0 row8" >8</th>
      <td id="T_5273e_row8_col0" class="data row8 col0" >P50</td>
      <td id="T_5273e_row8_col1" class="data row8 col1" >0.0035</td>
      <td id="T_5273e_row8_col2" class="data row8 col2" >1.6053</td>
    </tr>
    <tr>
      <th id="T_5273e_level0_row9" class="row_heading level0 row9" >9</th>
      <td id="T_5273e_row9_col0" class="data row9 col0" >P60</td>
      <td id="T_5273e_row9_col1" class="data row9 col1" >0.2845</td>
      <td id="T_5273e_row9_col2" class="data row9 col2" >1.8031</td>
    </tr>
    <tr>
      <th id="T_5273e_level0_row10" class="row_heading level0 row10" >10</th>
      <td id="T_5273e_row10_col0" class="data row10 col0" >P70</td>
      <td id="T_5273e_row10_col1" class="data row10 col1" >0.5578</td>
      <td id="T_5273e_row10_col2" class="data row10 col2" >2.0994</td>
    </tr>
    <tr>
      <th id="T_5273e_level0_row11" class="row_heading level0 row11" >11</th>
      <td id="T_5273e_row11_col0" class="data row11 col0" >P75</td>
      <td id="T_5273e_row11_col1" class="data row11 col1" >0.6749</td>
      <td id="T_5273e_row11_col2" class="data row11 col2" >2.2383</td>
    </tr>
    <tr>
      <th id="T_5273e_level0_row12" class="row_heading level0 row12" >12</th>
      <td id="T_5273e_row12_col0" class="data row12 col0" >P80</td>
      <td id="T_5273e_row12_col1" class="data row12 col1" >0.8333</td>
      <td id="T_5273e_row12_col2" class="data row12 col2" >2.3824</td>
    </tr>
    <tr>
      <th id="T_5273e_level0_row13" class="row_heading level0 row13" >13</th>
      <td id="T_5273e_row13_col0" class="data row13 col0" >P85</td>
      <td id="T_5273e_row13_col1" class="data row13 col1" >1.0631</td>
      <td id="T_5273e_row13_col2" class="data row13 col2" >2.6179</td>
    </tr>
    <tr>
      <th id="T_5273e_level0_row14" class="row_heading level0 row14" >14</th>
      <td id="T_5273e_row14_col0" class="data row14 col0" >P90</td>
      <td id="T_5273e_row14_col1" class="data row14 col1" >1.3918</td>
      <td id="T_5273e_row14_col2" class="data row14 col2" >2.9024</td>
    </tr>
    <tr>
      <th id="T_5273e_level0_row15" class="row_heading level0 row15" >15</th>
      <td id="T_5273e_row15_col0" class="data row15 col0" >P95</td>
      <td id="T_5273e_row15_col1" class="data row15 col1" >2.0874</td>
      <td id="T_5273e_row15_col2" class="data row15 col2" >3.5401</td>
    </tr>
    <tr>
      <th id="T_5273e_level0_row16" class="row_heading level0 row16" >16</th>
      <td id="T_5273e_row16_col0" class="data row16 col0" >P99</td>
      <td id="T_5273e_row16_col1" class="data row16 col1" >3.5590</td>
      <td id="T_5273e_row16_col2" class="data row16 col2" >4.7807</td>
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


    
![png](DOR_EURUSD_Weekly_files/DOR_EURUSD_Weekly_16_0.png)
    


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


    
![png](DOR_EURUSD_Weekly_files/DOR_EURUSD_Weekly_18_0.png)
    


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


    
![png](DOR_EURUSD_Weekly_files/DOR_EURUSD_Weekly_20_0.png)
    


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


    
![png](DOR_EURUSD_Weekly_files/DOR_EURUSD_Weekly_22_0.png)
    


    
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
      <td>-0.0355</td>
      <td>1.3573</td>
      <td>-0.0070</td>
    </tr>
    <tr>
      <th>Feb</th>
      <td>0.1667</td>
      <td>1.0163</td>
      <td>0.0198</td>
    </tr>
    <tr>
      <th>Mar</th>
      <td>-0.0916</td>
      <td>1.4649</td>
      <td>-0.1765</td>
    </tr>
    <tr>
      <th>Apr</th>
      <td>-0.0938</td>
      <td>1.2194</td>
      <td>-0.1398</td>
    </tr>
    <tr>
      <th>May</th>
      <td>0.2406</td>
      <td>1.3985</td>
      <td>0.2309</td>
    </tr>
    <tr>
      <th>Jun</th>
      <td>-0.0372</td>
      <td>1.2443</td>
      <td>-0.1392</td>
    </tr>
    <tr>
      <th>Jul</th>
      <td>-0.0697</td>
      <td>1.1026</td>
      <td>-0.1044</td>
    </tr>
    <tr>
      <th>Aug</th>
      <td>0.0742</td>
      <td>1.0937</td>
      <td>0.0768</td>
    </tr>
    <tr>
      <th>Sep</th>
      <td>0.0600</td>
      <td>1.2352</td>
      <td>0.0580</td>
    </tr>
    <tr>
      <th>Oct</th>
      <td>0.0261</td>
      <td>1.0609</td>
      <td>0.0035</td>
    </tr>
    <tr>
      <th>Nov</th>
      <td>0.0975</td>
      <td>1.3071</td>
      <td>-0.0716</td>
    </tr>
    <tr>
      <th>Dec</th>
      <td>0.0265</td>
      <td>0.8863</td>
      <td>-0.0545</td>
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
      <td>1.8269</td>
      <td>0.9213</td>
      <td>1.6524</td>
    </tr>
    <tr>
      <th>Feb</th>
      <td>1.7619</td>
      <td>0.6726</td>
      <td>1.6023</td>
    </tr>
    <tr>
      <th>Mar</th>
      <td>2.0297</td>
      <td>1.0893</td>
      <td>1.6542</td>
    </tr>
    <tr>
      <th>Apr</th>
      <td>1.7946</td>
      <td>0.9005</td>
      <td>1.5977</td>
    </tr>
    <tr>
      <th>May</th>
      <td>1.9958</td>
      <td>1.1338</td>
      <td>1.8056</td>
    </tr>
    <tr>
      <th>Jun</th>
      <td>1.9068</td>
      <td>0.8791</td>
      <td>1.7295</td>
    </tr>
    <tr>
      <th>Jul</th>
      <td>1.7971</td>
      <td>0.8740</td>
      <td>1.5097</td>
    </tr>
    <tr>
      <th>Aug</th>
      <td>1.6843</td>
      <td>0.7731</td>
      <td>1.4974</td>
    </tr>
    <tr>
      <th>Sep</th>
      <td>1.7643</td>
      <td>0.8071</td>
      <td>1.6177</td>
    </tr>
    <tr>
      <th>Oct</th>
      <td>1.7510</td>
      <td>0.7222</td>
      <td>1.6115</td>
    </tr>
    <tr>
      <th>Nov</th>
      <td>1.8746</td>
      <td>0.9123</td>
      <td>1.7084</td>
    </tr>
    <tr>
      <th>Dec</th>
      <td>1.5993</td>
      <td>0.7417</td>
      <td>1.3601</td>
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


    
![png](DOR_EURUSD_Weekly_files/DOR_EURUSD_Weekly_24_0.png)
    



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
      <th>2010</th>
      <td>0.1481</td>
      <td>1.7380</td>
      <td>2.7192</td>
      <td>2.4974</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2011</th>
      <td>0.0751</td>
      <td>1.7495</td>
      <td>2.6642</td>
      <td>2.6713</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2012</th>
      <td>-0.0093</td>
      <td>1.3198</td>
      <td>1.9723</td>
      <td>1.9247</td>
      <td>53</td>
    </tr>
    <tr>
      <th>2013</th>
      <td>-0.0704</td>
      <td>1.0821</td>
      <td>1.6728</td>
      <td>1.6066</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2014</th>
      <td>0.2522</td>
      <td>0.8205</td>
      <td>1.2968</td>
      <td>1.2356</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2015</th>
      <td>0.2020</td>
      <td>1.8625</td>
      <td>2.7748</td>
      <td>2.5943</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2016</th>
      <td>0.0664</td>
      <td>1.2186</td>
      <td>1.9625</td>
      <td>1.6912</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2017</th>
      <td>-0.2492</td>
      <td>0.9180</td>
      <td>1.5904</td>
      <td>1.4577</td>
      <td>53</td>
    </tr>
    <tr>
      <th>2018</th>
      <td>0.1064</td>
      <td>0.8406</td>
      <td>1.6120</td>
      <td>1.5460</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2019</th>
      <td>0.0451</td>
      <td>0.7188</td>
      <td>1.1377</td>
      <td>1.0987</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2020</th>
      <td>-0.1692</td>
      <td>1.4130</td>
      <td>1.7879</td>
      <td>1.5414</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2021</th>
      <td>0.1455</td>
      <td>0.7083</td>
      <td>1.1890</td>
      <td>1.1184</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2022</th>
      <td>0.1266</td>
      <td>1.3837</td>
      <td>2.1724</td>
      <td>2.0808</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2023</th>
      <td>-0.0385</td>
      <td>0.8480</td>
      <td>1.5719</td>
      <td>1.5048</td>
      <td>53</td>
    </tr>
    <tr>
      <th>2024</th>
      <td>0.1179</td>
      <td>0.7309</td>
      <td>1.2544</td>
      <td>1.1792</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2025</th>
      <td>-0.2389</td>
      <td>1.0793</td>
      <td>1.7286</td>
      <td>1.4778</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2026</th>
      <td>-0.2540</td>
      <td>0.9351</td>
      <td>1.4045</td>
      <td>1.0588</td>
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


    
![png](DOR_EURUSD_Weekly_files/DOR_EURUSD_Weekly_26_0.png)
    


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

    Períodos más allá de ±2σ:  51  (esperado Normal: 38)
    Períodos más allá de ±3σ:  12  (esperado Normal: 2)
    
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
      <td>2020-03-15</td>
      <td>1.11560</td>
      <td>4.372883</td>
    </tr>
    <tr>
      <th>1</th>
      <td>2011-09-04</td>
      <td>1.41479</td>
      <td>4.161942</td>
    </tr>
    <tr>
      <th>2</th>
      <td>2010-05-09</td>
      <td>1.28687</td>
      <td>4.155302</td>
    </tr>
    <tr>
      <th>3</th>
      <td>2010-08-08</td>
      <td>1.32834</td>
      <td>4.148405</td>
    </tr>
    <tr>
      <th>4</th>
      <td>2015-05-17</td>
      <td>1.14440</td>
      <td>4.120607</td>
    </tr>
    <tr>
      <th>5</th>
      <td>2010-11-21</td>
      <td>1.37412</td>
      <td>3.809804</td>
    </tr>
    <tr>
      <th>6</th>
      <td>2015-01-18</td>
      <td>1.15612</td>
      <td>3.765135</td>
    </tr>
    <tr>
      <th>7</th>
      <td>2015-04-05</td>
      <td>1.09946</td>
      <td>3.660054</td>
    </tr>
    <tr>
      <th>8</th>
      <td>2011-01-02</td>
      <td>1.33557</td>
      <td>3.580735</td>
    </tr>
    <tr>
      <th>9</th>
      <td>2015-06-21</td>
      <td>1.13613</td>
      <td>3.526421</td>
    </tr>
    <tr>
      <th>10</th>
      <td>2022-09-18</td>
      <td>1.00220</td>
      <td>3.474266</td>
    </tr>
    <tr>
      <th>11</th>
      <td>2015-03-08</td>
      <td>1.08446</td>
      <td>3.442487</td>
    </tr>
    <tr>
      <th>12</th>
      <td>2010-05-02</td>
      <td>1.33112</td>
      <td>3.438576</td>
    </tr>
    <tr>
      <th>13</th>
      <td>2012-07-01</td>
      <td>1.26544</td>
      <td>3.132844</td>
    </tr>
    <tr>
      <th>14</th>
      <td>2015-10-18</td>
      <td>1.13578</td>
      <td>3.078431</td>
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
      <td>2025-03-02</td>
      <td>1.04119</td>
      <td>-4.126151</td>
    </tr>
    <tr>
      <th>1</th>
      <td>2020-03-22</td>
      <td>1.06886</td>
      <td>-4.018462</td>
    </tr>
    <tr>
      <th>2</th>
      <td>2022-11-06</td>
      <td>0.99281</td>
      <td>-3.858966</td>
    </tr>
    <tr>
      <th>3</th>
      <td>2011-01-09</td>
      <td>1.28940</td>
      <td>-3.620762</td>
    </tr>
    <tr>
      <th>4</th>
      <td>2011-10-09</td>
      <td>1.33998</td>
      <td>-3.409550</td>
    </tr>
    <tr>
      <th>5</th>
      <td>2010-09-19</td>
      <td>1.30418</td>
      <td>-3.227051</td>
    </tr>
    <tr>
      <th>6</th>
      <td>2025-04-06</td>
      <td>1.09832</td>
      <td>-3.163463</td>
    </tr>
    <tr>
      <th>7</th>
      <td>2015-03-15</td>
      <td>1.04837</td>
      <td>-3.153781</td>
    </tr>
    <tr>
      <th>8</th>
      <td>2020-03-01</td>
      <td>1.10515</td>
      <td>-2.951456</td>
    </tr>
    <tr>
      <th>9</th>
      <td>2015-04-26</td>
      <td>1.08655</td>
      <td>-2.886893</td>
    </tr>
    <tr>
      <th>10</th>
      <td>2016-01-31</td>
      <td>1.08253</td>
      <td>-2.854605</td>
    </tr>
    <tr>
      <th>11</th>
      <td>2011-06-26</td>
      <td>1.41549</td>
      <td>-2.804309</td>
    </tr>
    <tr>
      <th>12</th>
      <td>2015-11-29</td>
      <td>1.05830</td>
      <td>-2.737825</td>
    </tr>
    <tr>
      <th>13</th>
      <td>2022-01-30</td>
      <td>1.11519</td>
      <td>-2.640907</td>
    </tr>
    <tr>
      <th>14</th>
      <td>2015-08-16</td>
      <td>1.10940</td>
      <td>-2.479760</td>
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
      <td>2010-05-09</td>
      <td>1.33131</td>
      <td>1.25187</td>
      <td>6.345707</td>
    </tr>
    <tr>
      <th>1</th>
      <td>2010-05-16</td>
      <td>1.30918</td>
      <td>1.23373</td>
      <td>6.115601</td>
    </tr>
    <tr>
      <th>2</th>
      <td>2020-03-22</td>
      <td>1.12366</td>
      <td>1.06357</td>
      <td>5.649840</td>
    </tr>
    <tr>
      <th>3</th>
      <td>2025-04-13</td>
      <td>1.14736</td>
      <td>1.08886</td>
      <td>5.372592</td>
    </tr>
    <tr>
      <th>4</th>
      <td>2015-03-22</td>
      <td>1.10351</td>
      <td>1.04834</td>
      <td>5.262606</td>
    </tr>
    <tr>
      <th>5</th>
      <td>2015-01-25</td>
      <td>1.16799</td>
      <td>1.10979</td>
      <td>5.244235</td>
    </tr>
    <tr>
      <th>6</th>
      <td>2011-09-11</td>
      <td>1.42347</td>
      <td>1.35560</td>
      <td>5.006639</td>
    </tr>
    <tr>
      <th>7</th>
      <td>2015-08-30</td>
      <td>1.17139</td>
      <td>1.11559</td>
      <td>5.001838</td>
    </tr>
    <tr>
      <th>8</th>
      <td>2025-03-09</td>
      <td>1.08884</td>
      <td>1.03883</td>
      <td>4.814070</td>
    </tr>
    <tr>
      <th>9</th>
      <td>2016-06-26</td>
      <td>1.14278</td>
      <td>1.09116</td>
      <td>4.730745</td>
    </tr>
    <tr>
      <th>10</th>
      <td>2020-03-29</td>
      <td>1.11473</td>
      <td>1.06577</td>
      <td>4.593862</td>
    </tr>
    <tr>
      <th>11</th>
      <td>2015-06-07</td>
      <td>1.13798</td>
      <td>1.08873</td>
      <td>4.523619</td>
    </tr>
    <tr>
      <th>12</th>
      <td>2022-11-13</td>
      <td>1.03640</td>
      <td>0.99175</td>
      <td>4.502143</td>
    </tr>
    <tr>
      <th>13</th>
      <td>2011-01-16</td>
      <td>1.34521</td>
      <td>1.28739</td>
      <td>4.491258</td>
    </tr>
    <tr>
      <th>14</th>
      <td>2016-11-13</td>
      <td>1.12995</td>
      <td>1.08191</td>
      <td>4.440295</td>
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


    
![png](DOR_EURUSD_Weekly_files/DOR_EURUSD_Weekly_30_0.png)
    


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
    ║  Período:  2010-01-03 → 2026-02-08
    ║  Total velas:  841
    ╠══════════════════════════════════════════════════════════════╣
    ║  Close-to-Close:  μ = +0.0294%  |  σ = 1.2078%
    ║    ±1σ range: [-1.18%, 1.24%]
    ║    ±2σ range: [-2.39%, 2.44%]
    ║    Kurtosis: 1.29  (>0 = fat tails)
    ║    Skew:     0.2601
    ╠══════════════════════════════════════════════════════════════╣
    ║  Low-to-High:  μ = 1.8158%  |  σ = 0.8826%
    ║    Median:  1.6053%
    ║    P90:     2.9024%
    ║    P95:     3.5401%
    ║    P99:     4.7807%
    ╚══════════════════════════════════════════════════════════════╝
    
