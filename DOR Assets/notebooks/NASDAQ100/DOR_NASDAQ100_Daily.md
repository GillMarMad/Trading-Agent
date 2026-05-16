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
CSV_PATH     = '../../data/NASDAQ100/NASDAQ100Daily.csv'  # Ruta al CSV daily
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

    CSV existente: 1990-11-07 → 2026-02-09  (9,445 registros)
    https://jetta.dukascopy.com/v1/candles/day/EUR-USD/BID
    CSV ya está al día, sin registros nuevos.
    
    Período de análisis: 1990-11-07 → 2026-02-08
    Registros: 9,444
    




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
      <td>1990-11-07</td>
      <td>180.26</td>
      <td>180.26</td>
      <td>176.61</td>
      <td>177.08</td>
      <td>-0.348903</td>
      <td>2.066701</td>
    </tr>
    <tr>
      <th>1</th>
      <td>1990-11-08</td>
      <td>177.08</td>
      <td>179.14</td>
      <td>176.19</td>
      <td>177.70</td>
      <td>-2.491220</td>
      <td>1.674329</td>
    </tr>
    <tr>
      <th>2</th>
      <td>1990-11-09</td>
      <td>177.70</td>
      <td>182.24</td>
      <td>177.70</td>
      <td>182.24</td>
      <td>-3.408067</td>
      <td>2.554868</td>
    </tr>
    <tr>
      <th>3</th>
      <td>1990-11-12</td>
      <td>182.24</td>
      <td>188.87</td>
      <td>182.24</td>
      <td>188.67</td>
      <td>-0.632011</td>
      <td>3.638060</td>
    </tr>
    <tr>
      <th>4</th>
      <td>1990-11-13</td>
      <td>188.67</td>
      <td>190.84</td>
      <td>187.79</td>
      <td>189.87</td>
      <td>-1.340608</td>
      <td>1.624155</td>
    </tr>
    <tr>
      <th>5</th>
      <td>1990-11-14</td>
      <td>189.87</td>
      <td>192.67</td>
      <td>189.13</td>
      <td>192.45</td>
      <td>1.529939</td>
      <td>1.871728</td>
    </tr>
    <tr>
      <th>6</th>
      <td>1990-11-15</td>
      <td>192.45</td>
      <td>192.45</td>
      <td>188.62</td>
      <td>189.55</td>
      <td>2.481618</td>
      <td>2.030538</td>
    </tr>
    <tr>
      <th>7</th>
      <td>1990-11-16</td>
      <td>189.55</td>
      <td>189.55</td>
      <td>183.16</td>
      <td>184.96</td>
      <td>-1.112062</td>
      <td>3.488753</td>
    </tr>
    <tr>
      <th>8</th>
      <td>1990-11-19</td>
      <td>184.96</td>
      <td>187.49</td>
      <td>184.96</td>
      <td>187.04</td>
      <td>2.034804</td>
      <td>1.367863</td>
    </tr>
    <tr>
      <th>9</th>
      <td>1990-11-20</td>
      <td>187.04</td>
      <td>187.54</td>
      <td>183.07</td>
      <td>183.31</td>
      <td>-0.337085</td>
      <td>2.441689</td>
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
<table id="T_aa2b1">
  <thead>
    <tr>
      <th class="blank level0" >&nbsp;</th>
      <th id="T_aa2b1_level0_col0" class="col_heading level0 col0" >Close-to-Close (returns)</th>
      <th id="T_aa2b1_level0_col1" class="col_heading level0 col1" >Low-to-High (returns)</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th id="T_aa2b1_level0_row0" class="row_heading level0 row0" >Mean</th>
      <td id="T_aa2b1_row0_col0" class="data row0 col0" >-0.0394</td>
      <td id="T_aa2b1_row0_col1" class="data row0 col1" >1.8739</td>
    </tr>
    <tr>
      <th id="T_aa2b1_level0_row1" class="row_heading level0 row1" >Standard Error</th>
      <td id="T_aa2b1_row1_col0" class="data row1 col0" >0.0166</td>
      <td id="T_aa2b1_row1_col1" class="data row1 col1" >0.0143</td>
    </tr>
    <tr>
      <th id="T_aa2b1_level0_row2" class="row_heading level0 row2" >Median</th>
      <td id="T_aa2b1_row2_col0" class="data row2 col0" >-0.1006</td>
      <td id="T_aa2b1_row2_col1" class="data row2 col1" >1.5214</td>
    </tr>
    <tr>
      <th id="T_aa2b1_level0_row3" class="row_heading level0 row3" >Mode</th>
      <td id="T_aa2b1_row3_col0" class="data row3 col0" >-0.1000</td>
      <td id="T_aa2b1_row3_col1" class="data row3 col1" >1.0000</td>
    </tr>
    <tr>
      <th id="T_aa2b1_level0_row4" class="row_heading level0 row4" >Standard Deviation</th>
      <td id="T_aa2b1_row4_col0" class="data row4 col0" >1.6178</td>
      <td id="T_aa2b1_row4_col1" class="data row4 col1" >1.3915</td>
    </tr>
    <tr>
      <th id="T_aa2b1_level0_row5" class="row_heading level0 row5" >Sample Variance</th>
      <td id="T_aa2b1_row5_col0" class="data row5 col0" >2.6174</td>
      <td id="T_aa2b1_row5_col1" class="data row5 col1" >1.9362</td>
    </tr>
    <tr>
      <th id="T_aa2b1_level0_row6" class="row_heading level0 row6" >Kurtosis</th>
      <td id="T_aa2b1_row6_col0" class="data row6 col0" >6.5105</td>
      <td id="T_aa2b1_row6_col1" class="data row6 col1" >14.9708</td>
    </tr>
    <tr>
      <th id="T_aa2b1_level0_row7" class="row_heading level0 row7" >Skew</th>
      <td id="T_aa2b1_row7_col0" class="data row7 col0" >0.1607</td>
      <td id="T_aa2b1_row7_col1" class="data row7 col1" >2.7084</td>
    </tr>
    <tr>
      <th id="T_aa2b1_level0_row8" class="row_heading level0 row8" >Range</th>
      <td id="T_aa2b1_row8_col0" class="data row8 col0" >28.1850</td>
      <td id="T_aa2b1_row8_col1" class="data row8 col1" >21.2334</td>
    </tr>
    <tr>
      <th id="T_aa2b1_level0_row9" class="row_heading level0 row9" >Min</th>
      <td id="T_aa2b1_row9_col0" class="data row9 col0" >-15.8046</td>
      <td id="T_aa2b1_row9_col1" class="data row9 col1" >0.0000</td>
    </tr>
    <tr>
      <th id="T_aa2b1_level0_row10" class="row_heading level0 row10" >Max</th>
      <td id="T_aa2b1_row10_col0" class="data row10 col0" >12.3804</td>
      <td id="T_aa2b1_row10_col1" class="data row10 col1" >21.2334</td>
    </tr>
    <tr>
      <th id="T_aa2b1_level0_row11" class="row_heading level0 row11" >Sum</th>
      <td id="T_aa2b1_row11_col0" class="data row11 col0" >-372.3446</td>
      <td id="T_aa2b1_row11_col1" class="data row11 col1" >17,696.9816</td>
    </tr>
    <tr>
      <th id="T_aa2b1_level0_row12" class="row_heading level0 row12" >Count</th>
      <td id="T_aa2b1_row12_col0" class="data row12 col0" >9,444.0000</td>
      <td id="T_aa2b1_row12_col1" class="data row12 col1" >9,444.0000</td>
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


    
![png](DOR_NASDAQ100_Daily_files/DOR_NASDAQ100_Daily_8_0.png)
    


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
      <td>-0.2957</td>
      <td>0.3066</td>
      <td>7204</td>
      <td>49.48</td>
      <td>38.29</td>
      <td>11.19</td>
    </tr>
    <tr>
      <th>1</th>
      <td>±1.0σ</td>
      <td>-0.5969</td>
      <td>0.6078</td>
      <td>10970</td>
      <td>75.35</td>
      <td>68.27</td>
      <td>7.08</td>
    </tr>
    <tr>
      <th>2</th>
      <td>±1.5σ</td>
      <td>-0.8980</td>
      <td>0.9090</td>
      <td>12854</td>
      <td>88.30</td>
      <td>86.64</td>
      <td>1.66</td>
    </tr>
    <tr>
      <th>3</th>
      <td>±2.0σ</td>
      <td>-1.1992</td>
      <td>1.2102</td>
      <td>13746</td>
      <td>94.42</td>
      <td>95.45</td>
      <td>-1.03</td>
    </tr>
    <tr>
      <th>4</th>
      <td>±2.5σ</td>
      <td>-1.5004</td>
      <td>1.5113</td>
      <td>14168</td>
      <td>97.32</td>
      <td>98.76</td>
      <td>-1.44</td>
    </tr>
    <tr>
      <th>5</th>
      <td>±3.0σ</td>
      <td>-1.8016</td>
      <td>1.8125</td>
      <td>14363</td>
      <td>98.66</td>
      <td>99.73</td>
      <td>-1.07</td>
    </tr>
    <tr>
      <th>6</th>
      <td>±3.5σ</td>
      <td>-2.1027</td>
      <td>2.1137</td>
      <td>14452</td>
      <td>99.27</td>
      <td>99.95</td>
      <td>-0.68</td>
    </tr>
    <tr>
      <th>7</th>
      <td>±4.0σ</td>
      <td>-2.4039</td>
      <td>2.4148</td>
      <td>14496</td>
      <td>99.57</td>
      <td>99.99</td>
      <td>-0.42</td>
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
      <td>0.4342</td>
      <td>0.9713</td>
      <td>6035</td>
      <td>41.45</td>
      <td>38.29</td>
      <td>3.16</td>
    </tr>
    <tr>
      <th>1</th>
      <td>±1.0σ</td>
      <td>0.1657</td>
      <td>1.2398</td>
      <td>10046</td>
      <td>69.01</td>
      <td>68.27</td>
      <td>0.74</td>
    </tr>
    <tr>
      <th>2</th>
      <td>±1.5σ</td>
      <td>-0.1028</td>
      <td>1.5084</td>
      <td>13499</td>
      <td>92.73</td>
      <td>86.64</td>
      <td>6.09</td>
    </tr>
    <tr>
      <th>3</th>
      <td>±2.0σ</td>
      <td>-0.3713</td>
      <td>1.7769</td>
      <td>13995</td>
      <td>96.13</td>
      <td>95.45</td>
      <td>0.68</td>
    </tr>
    <tr>
      <th>4</th>
      <td>±2.5σ</td>
      <td>-0.6399</td>
      <td>2.0454</td>
      <td>14241</td>
      <td>97.82</td>
      <td>98.76</td>
      <td>-0.94</td>
    </tr>
    <tr>
      <th>5</th>
      <td>±3.0σ</td>
      <td>-0.9084</td>
      <td>2.3139</td>
      <td>14369</td>
      <td>98.70</td>
      <td>99.73</td>
      <td>-1.03</td>
    </tr>
    <tr>
      <th>6</th>
      <td>±3.5σ</td>
      <td>-1.1769</td>
      <td>2.5825</td>
      <td>14447</td>
      <td>99.24</td>
      <td>99.95</td>
      <td>-0.72</td>
    </tr>
    <tr>
      <th>7</th>
      <td>±4.0σ</td>
      <td>-1.4455</td>
      <td>2.8510</td>
      <td>14485</td>
      <td>99.50</td>
      <td>99.99</td>
      <td>-0.50</td>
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


    
![png](DOR_NASDAQ100_Daily_files/DOR_NASDAQ100_Daily_13_0.png)
    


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
<table id="T_a5fcd">
  <thead>
    <tr>
      <th class="blank level0" >&nbsp;</th>
      <th id="T_a5fcd_level0_col0" class="col_heading level0 col0" >Percentile</th>
      <th id="T_a5fcd_level0_col1" class="col_heading level0 col1" >Close-to-Close (%)</th>
      <th id="T_a5fcd_level0_col2" class="col_heading level0 col2" >Low-to-High (%)</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th id="T_a5fcd_level0_row0" class="row_heading level0 row0" >0</th>
      <td id="T_a5fcd_row0_col0" class="data row0 col0" >P1</td>
      <td id="T_a5fcd_row0_col1" class="data row0 col1" >-1.6059</td>
      <td id="T_a5fcd_row0_col2" class="data row0 col2" >0.0126</td>
    </tr>
    <tr>
      <th id="T_a5fcd_level0_row1" class="row_heading level0 row1" >1</th>
      <td id="T_a5fcd_row1_col0" class="data row1 col0" >P5</td>
      <td id="T_a5fcd_row1_col1" class="data row1 col1" >-0.9460</td>
      <td id="T_a5fcd_row1_col2" class="data row1 col2" >0.0360</td>
    </tr>
    <tr>
      <th id="T_a5fcd_level0_row2" class="row_heading level0 row2" >2</th>
      <td id="T_a5fcd_row2_col0" class="data row2 col0" >P10</td>
      <td id="T_a5fcd_row2_col1" class="data row2 col1" >-0.6822</td>
      <td id="T_a5fcd_row2_col2" class="data row2 col2" >0.0789</td>
    </tr>
    <tr>
      <th id="T_a5fcd_level0_row3" class="row_heading level0 row3" >3</th>
      <td id="T_a5fcd_row3_col0" class="data row3 col0" >P15</td>
      <td id="T_a5fcd_row3_col1" class="data row3 col1" >-0.5166</td>
      <td id="T_a5fcd_row3_col2" class="data row3 col2" >0.1325</td>
    </tr>
    <tr>
      <th id="T_a5fcd_level0_row4" class="row_heading level0 row4" >4</th>
      <td id="T_a5fcd_row4_col0" class="data row4 col0" >P20</td>
      <td id="T_a5fcd_row4_col1" class="data row4 col1" >-0.3971</td>
      <td id="T_a5fcd_row4_col2" class="data row4 col2" >0.2107</td>
    </tr>
    <tr>
      <th id="T_a5fcd_level0_row5" class="row_heading level0 row5" >5</th>
      <td id="T_a5fcd_row5_col0" class="data row5 col0" >P25</td>
      <td id="T_a5fcd_row5_col1" class="data row5 col1" >-0.3024</td>
      <td id="T_a5fcd_row5_col2" class="data row5 col2" >0.3066</td>
    </tr>
    <tr>
      <th id="T_a5fcd_level0_row6" class="row_heading level0 row6" >6</th>
      <td id="T_a5fcd_row6_col0" class="data row6 col0" >P30</td>
      <td id="T_a5fcd_row6_col1" class="data row6 col1" >-0.2260</td>
      <td id="T_a5fcd_row6_col2" class="data row6 col2" >0.3872</td>
    </tr>
    <tr>
      <th id="T_a5fcd_level0_row7" class="row_heading level0 row7" >7</th>
      <td id="T_a5fcd_row7_col0" class="data row7 col0" >P40</td>
      <td id="T_a5fcd_row7_col1" class="data row7 col1" >-0.0969</td>
      <td id="T_a5fcd_row7_col2" class="data row7 col2" >0.5181</td>
    </tr>
    <tr>
      <th id="T_a5fcd_level0_row8" class="row_heading level0 row8" >8</th>
      <td id="T_a5fcd_row8_col0" class="data row8 col0" >P50</td>
      <td id="T_a5fcd_row8_col1" class="data row8 col1" >0.0000</td>
      <td id="T_a5fcd_row8_col2" class="data row8 col2" >0.6332</td>
    </tr>
    <tr>
      <th id="T_a5fcd_level0_row9" class="row_heading level0 row9" >9</th>
      <td id="T_a5fcd_row9_col0" class="data row9 col0" >P60</td>
      <td id="T_a5fcd_row9_col1" class="data row9 col1" >0.0928</td>
      <td id="T_a5fcd_row9_col2" class="data row9 col2" >0.7479</td>
    </tr>
    <tr>
      <th id="T_a5fcd_level0_row10" class="row_heading level0 row10" >10</th>
      <td id="T_a5fcd_row10_col0" class="data row10 col0" >P70</td>
      <td id="T_a5fcd_row10_col1" class="data row10 col1" >0.2258</td>
      <td id="T_a5fcd_row10_col2" class="data row10 col2" >0.8908</td>
    </tr>
    <tr>
      <th id="T_a5fcd_level0_row11" class="row_heading level0 row11" >11</th>
      <td id="T_a5fcd_row11_col0" class="data row11 col0" >P75</td>
      <td id="T_a5fcd_row11_col1" class="data row11 col1" >0.3076</td>
      <td id="T_a5fcd_row11_col2" class="data row11 col2" >0.9773</td>
    </tr>
    <tr>
      <th id="T_a5fcd_level0_row12" class="row_heading level0 row12" >12</th>
      <td id="T_a5fcd_row12_col0" class="data row12 col0" >P80</td>
      <td id="T_a5fcd_row12_col1" class="data row12 col1" >0.4054</td>
      <td id="T_a5fcd_row12_col2" class="data row12 col2" >1.0709</td>
    </tr>
    <tr>
      <th id="T_a5fcd_level0_row13" class="row_heading level0 row13" >13</th>
      <td id="T_a5fcd_row13_col0" class="data row13 col0" >P85</td>
      <td id="T_a5fcd_row13_col1" class="data row13 col1" >0.5294</td>
      <td id="T_a5fcd_row13_col2" class="data row13 col2" >1.1918</td>
    </tr>
    <tr>
      <th id="T_a5fcd_level0_row14" class="row_heading level0 row14" >14</th>
      <td id="T_a5fcd_row14_col0" class="data row14 col0" >P90</td>
      <td id="T_a5fcd_row14_col1" class="data row14 col1" >0.6971</td>
      <td id="T_a5fcd_row14_col2" class="data row14 col2" >1.3728</td>
    </tr>
    <tr>
      <th id="T_a5fcd_level0_row15" class="row_heading level0 row15" >15</th>
      <td id="T_a5fcd_row15_col0" class="data row15 col0" >P95</td>
      <td id="T_a5fcd_row15_col1" class="data row15 col1" >0.9869</td>
      <td id="T_a5fcd_row15_col2" class="data row15 col2" >1.6644</td>
    </tr>
    <tr>
      <th id="T_a5fcd_level0_row16" class="row_heading level0 row16" >16</th>
      <td id="T_a5fcd_row16_col0" class="data row16 col0" >P99</td>
      <td id="T_a5fcd_row16_col1" class="data row16 col1" >1.6749</td>
      <td id="T_a5fcd_row16_col2" class="data row16 col2" >2.4548</td>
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


    
![png](DOR_NASDAQ100_Daily_files/DOR_NASDAQ100_Daily_16_0.png)
    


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


    
![png](DOR_NASDAQ100_Daily_files/DOR_NASDAQ100_Daily_18_0.png)
    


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


    
![png](DOR_NASDAQ100_Daily_files/DOR_NASDAQ100_Daily_20_0.png)
    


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


    
![png](DOR_NASDAQ100_Daily_files/DOR_NASDAQ100_Daily_22_0.png)
    


    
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
      <td>-0.0027</td>
      <td>0.6303</td>
      <td>-0.0068</td>
    </tr>
    <tr>
      <th>Tuesday</th>
      <td>0.0106</td>
      <td>0.6133</td>
      <td>-0.0060</td>
    </tr>
    <tr>
      <th>Wednesday</th>
      <td>0.0269</td>
      <td>0.6243</td>
      <td>0.0263</td>
    </tr>
    <tr>
      <th>Thursday</th>
      <td>0.0188</td>
      <td>0.6287</td>
      <td>-0.0049</td>
    </tr>
    <tr>
      <th>Friday</th>
      <td>-0.0256</td>
      <td>0.6286</td>
      <td>-0.0198</td>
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
      <td>0.7028</td>
      <td>0.5274</td>
      <td>0.6142</td>
    </tr>
    <tr>
      <th>Tuesday</th>
      <td>0.7386</td>
      <td>0.5171</td>
      <td>0.6691</td>
    </tr>
    <tr>
      <th>Wednesday</th>
      <td>0.7395</td>
      <td>0.5264</td>
      <td>0.6748</td>
    </tr>
    <tr>
      <th>Thursday</th>
      <td>0.7790</td>
      <td>0.5551</td>
      <td>0.7112</td>
    </tr>
    <tr>
      <th>Friday</th>
      <td>0.7659</td>
      <td>0.5573</td>
      <td>0.7012</td>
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


    
![png](DOR_NASDAQ100_Daily_files/DOR_NASDAQ100_Daily_24_0.png)
    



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
      <th>1973</th>
      <td>0.0229</td>
      <td>0.8998</td>
      <td>0.1802</td>
      <td>0.0874</td>
      <td>183</td>
    </tr>
    <tr>
      <th>1974</th>
      <td>0.0518</td>
      <td>0.7634</td>
      <td>0.1638</td>
      <td>0.1002</td>
      <td>235</td>
    </tr>
    <tr>
      <th>1975</th>
      <td>-0.0346</td>
      <td>0.4574</td>
      <td>0.1364</td>
      <td>0.1051</td>
      <td>233</td>
    </tr>
    <tr>
      <th>1976</th>
      <td>0.0521</td>
      <td>0.3236</td>
      <td>0.0463</td>
      <td>0.0266</td>
      <td>204</td>
    </tr>
    <tr>
      <th>1977</th>
      <td>0.0603</td>
      <td>0.4045</td>
      <td>0.0587</td>
      <td>0.0246</td>
      <td>197</td>
    </tr>
    <tr>
      <th>1978</th>
      <td>0.0650</td>
      <td>0.7570</td>
      <td>0.1022</td>
      <td>0.0505</td>
      <td>228</td>
    </tr>
    <tr>
      <th>1979</th>
      <td>0.0248</td>
      <td>0.4437</td>
      <td>0.0732</td>
      <td>0.0291</td>
      <td>225</td>
    </tr>
    <tr>
      <th>1980</th>
      <td>-0.0537</td>
      <td>0.6174</td>
      <td>0.1440</td>
      <td>0.0804</td>
      <td>242</td>
    </tr>
    <tr>
      <th>1981</th>
      <td>-0.0490</td>
      <td>0.8770</td>
      <td>0.3230</td>
      <td>0.2709</td>
      <td>237</td>
    </tr>
    <tr>
      <th>1982</th>
      <td>-0.0226</td>
      <td>0.5667</td>
      <td>0.2287</td>
      <td>0.1751</td>
      <td>248</td>
    </tr>
    <tr>
      <th>1983</th>
      <td>-0.0549</td>
      <td>0.4870</td>
      <td>0.2240</td>
      <td>0.1567</td>
      <td>245</td>
    </tr>
    <tr>
      <th>1984</th>
      <td>-0.0581</td>
      <td>0.6830</td>
      <td>0.3064</td>
      <td>0.2263</td>
      <td>242</td>
    </tr>
    <tr>
      <th>1985</th>
      <td>0.1067</td>
      <td>0.8313</td>
      <td>0.4243</td>
      <td>0.2793</td>
      <td>246</td>
    </tr>
    <tr>
      <th>1986</th>
      <td>0.0988</td>
      <td>0.7987</td>
      <td>1.0825</td>
      <td>0.9927</td>
      <td>254</td>
    </tr>
    <tr>
      <th>1987</th>
      <td>0.0803</td>
      <td>0.6997</td>
      <td>0.9926</td>
      <td>0.9188</td>
      <td>258</td>
    </tr>
    <tr>
      <th>1988</th>
      <td>-0.0444</td>
      <td>0.6604</td>
      <td>0.8746</td>
      <td>0.7568</td>
      <td>258</td>
    </tr>
    <tr>
      <th>1989</th>
      <td>0.0203</td>
      <td>0.7132</td>
      <td>1.0522</td>
      <td>0.9601</td>
      <td>258</td>
    </tr>
    <tr>
      <th>1990</th>
      <td>0.0506</td>
      <td>0.6560</td>
      <td>0.9385</td>
      <td>0.8675</td>
      <td>257</td>
    </tr>
    <tr>
      <th>1991</th>
      <td>-0.0006</td>
      <td>0.8550</td>
      <td>1.3135</td>
      <td>1.1869</td>
      <td>259</td>
    </tr>
    <tr>
      <th>1992</th>
      <td>-0.0229</td>
      <td>0.8560</td>
      <td>1.2473</td>
      <td>1.1024</td>
      <td>260</td>
    </tr>
    <tr>
      <th>1993</th>
      <td>-0.0254</td>
      <td>0.6692</td>
      <td>0.9574</td>
      <td>0.8934</td>
      <td>259</td>
    </tr>
    <tr>
      <th>1994</th>
      <td>0.0461</td>
      <td>0.5935</td>
      <td>0.8064</td>
      <td>0.6918</td>
      <td>259</td>
    </tr>
    <tr>
      <th>1995</th>
      <td>0.0321</td>
      <td>0.7952</td>
      <td>1.1016</td>
      <td>0.9413</td>
      <td>258</td>
    </tr>
    <tr>
      <th>1996</th>
      <td>-0.0259</td>
      <td>0.4186</td>
      <td>0.6290</td>
      <td>0.5628</td>
      <td>260</td>
    </tr>
    <tr>
      <th>1997</th>
      <td>-0.0522</td>
      <td>0.6271</td>
      <td>0.9037</td>
      <td>0.8259</td>
      <td>260</td>
    </tr>
    <tr>
      <th>1998</th>
      <td>0.0239</td>
      <td>0.4406</td>
      <td>0.8900</td>
      <td>0.7927</td>
      <td>259</td>
    </tr>
    <tr>
      <th>1999</th>
      <td>-0.0577</td>
      <td>0.5457</td>
      <td>0.9716</td>
      <td>0.8641</td>
      <td>254</td>
    </tr>
    <tr>
      <th>2000</th>
      <td>-0.0232</td>
      <td>0.7729</td>
      <td>1.2540</td>
      <td>1.1493</td>
      <td>252</td>
    </tr>
    <tr>
      <th>2001</th>
      <td>-0.0199</td>
      <td>0.7399</td>
      <td>1.1080</td>
      <td>1.0213</td>
      <td>255</td>
    </tr>
    <tr>
      <th>2002</th>
      <td>0.0653</td>
      <td>0.5669</td>
      <td>0.8913</td>
      <td>0.8203</td>
      <td>260</td>
    </tr>
    <tr>
      <th>2003</th>
      <td>0.0639</td>
      <td>0.6208</td>
      <td>0.9309</td>
      <td>0.8998</td>
      <td>295</td>
    </tr>
    <tr>
      <th>2004</th>
      <td>0.0253</td>
      <td>0.6249</td>
      <td>0.8595</td>
      <td>0.8222</td>
      <td>314</td>
    </tr>
    <tr>
      <th>2005</th>
      <td>-0.0418</td>
      <td>0.5143</td>
      <td>0.7669</td>
      <td>0.7212</td>
      <td>312</td>
    </tr>
    <tr>
      <th>2006</th>
      <td>0.0353</td>
      <td>0.4378</td>
      <td>0.6422</td>
      <td>0.6039</td>
      <td>313</td>
    </tr>
    <tr>
      <th>2007</th>
      <td>0.0327</td>
      <td>0.3662</td>
      <td>0.5424</td>
      <td>0.5029</td>
      <td>313</td>
    </tr>
    <tr>
      <th>2008</th>
      <td>-0.0104</td>
      <td>0.8081</td>
      <td>1.1474</td>
      <td>0.9482</td>
      <td>314</td>
    </tr>
    <tr>
      <th>2009</th>
      <td>0.0106</td>
      <td>0.7188</td>
      <td>1.0825</td>
      <td>0.9852</td>
      <td>313</td>
    </tr>
    <tr>
      <th>2010</th>
      <td>-0.0194</td>
      <td>0.6983</td>
      <td>1.0170</td>
      <td>0.9806</td>
      <td>313</td>
    </tr>
    <tr>
      <th>2011</th>
      <td>-0.0082</td>
      <td>0.6846</td>
      <td>1.0091</td>
      <td>0.9773</td>
      <td>312</td>
    </tr>
    <tr>
      <th>2012</th>
      <td>0.0072</td>
      <td>0.4986</td>
      <td>0.7276</td>
      <td>0.6911</td>
      <td>314</td>
    </tr>
    <tr>
      <th>2013</th>
      <td>0.0140</td>
      <td>0.4549</td>
      <td>0.6326</td>
      <td>0.5839</td>
      <td>313</td>
    </tr>
    <tr>
      <th>2014</th>
      <td>-0.0400</td>
      <td>0.3581</td>
      <td>0.4905</td>
      <td>0.4411</td>
      <td>313</td>
    </tr>
    <tr>
      <th>2015</th>
      <td>-0.0322</td>
      <td>0.6952</td>
      <td>0.9749</td>
      <td>0.8726</td>
      <td>313</td>
    </tr>
    <tr>
      <th>2016</th>
      <td>-0.0091</td>
      <td>0.4766</td>
      <td>0.7188</td>
      <td>0.6494</td>
      <td>312</td>
    </tr>
    <tr>
      <th>2017</th>
      <td>0.0431</td>
      <td>0.4096</td>
      <td>0.5963</td>
      <td>0.5842</td>
      <td>312</td>
    </tr>
    <tr>
      <th>2018</th>
      <td>-0.0137</td>
      <td>0.4132</td>
      <td>0.6210</td>
      <td>0.6304</td>
      <td>313</td>
    </tr>
    <tr>
      <th>2019</th>
      <td>-0.0068</td>
      <td>0.2921</td>
      <td>0.4227</td>
      <td>0.3849</td>
      <td>313</td>
    </tr>
    <tr>
      <th>2020</th>
      <td>0.0283</td>
      <td>0.4281</td>
      <td>0.6426</td>
      <td>0.5958</td>
      <td>314</td>
    </tr>
    <tr>
      <th>2021</th>
      <td>-0.0225</td>
      <td>0.3195</td>
      <td>0.4608</td>
      <td>0.4517</td>
      <td>312</td>
    </tr>
    <tr>
      <th>2022</th>
      <td>-0.0177</td>
      <td>0.5677</td>
      <td>0.8506</td>
      <td>0.7949</td>
      <td>312</td>
    </tr>
    <tr>
      <th>2023</th>
      <td>0.0108</td>
      <td>0.4292</td>
      <td>0.6164</td>
      <td>0.5887</td>
      <td>312</td>
    </tr>
    <tr>
      <th>2024</th>
      <td>-0.0198</td>
      <td>0.3401</td>
      <td>0.4918</td>
      <td>0.4592</td>
      <td>314</td>
    </tr>
    <tr>
      <th>2025</th>
      <td>0.0414</td>
      <td>0.4581</td>
      <td>0.6353</td>
      <td>0.5801</td>
      <td>313</td>
    </tr>
    <tr>
      <th>2026</th>
      <td>0.0402</td>
      <td>0.4182</td>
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


    
![png](DOR_NASDAQ100_Daily_files/DOR_NASDAQ100_Daily_26_0.png)
    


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

    Períodos más allá de ±2σ:  812  (esperado Normal: 662)
    Períodos más allá de ±3σ:  195  (esperado Normal: 39)
    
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
      <td>1985-09-23</td>
      <td>0.70990</td>
      <td>3.801725</td>
    </tr>
    <tr>
      <th>1</th>
      <td>2009-03-18</td>
      <td>1.34870</td>
      <td>3.491406</td>
    </tr>
    <tr>
      <th>2</th>
      <td>1985-02-27</td>
      <td>0.58670</td>
      <td>3.419707</td>
    </tr>
    <tr>
      <th>3</th>
      <td>1991-08-21</td>
      <td>1.12360</td>
      <td>3.215139</td>
    </tr>
    <tr>
      <th>4</th>
      <td>1974-01-09</td>
      <td>0.70150</td>
      <td>3.085966</td>
    </tr>
    <tr>
      <th>5</th>
      <td>1994-07-11</td>
      <td>1.28130</td>
      <td>3.039807</td>
    </tr>
    <tr>
      <th>6</th>
      <td>1980-11-10</td>
      <td>1.03210</td>
      <td>3.024556</td>
    </tr>
    <tr>
      <th>7</th>
      <td>1980-04-09</td>
      <td>1.03520</td>
      <td>2.953754</td>
    </tr>
    <tr>
      <th>8</th>
      <td>2008-11-04</td>
      <td>1.29810</td>
      <td>2.913545</td>
    </tr>
    <tr>
      <th>9</th>
      <td>1986-04-16</td>
      <td>0.87050</td>
      <td>2.908145</td>
    </tr>
    <tr>
      <th>10</th>
      <td>2015-12-03</td>
      <td>1.09177</td>
      <td>2.896215</td>
    </tr>
    <tr>
      <th>11</th>
      <td>1995-05-25</td>
      <td>1.39840</td>
      <td>2.876481</td>
    </tr>
    <tr>
      <th>12</th>
      <td>1990-01-04</td>
      <td>1.16720</td>
      <td>2.837004</td>
    </tr>
    <tr>
      <th>13</th>
      <td>2025-04-10</td>
      <td>1.12576</td>
      <td>2.802561</td>
    </tr>
    <tr>
      <th>14</th>
      <td>1974-11-18</td>
      <td>0.79930</td>
      <td>2.777421</td>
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
      <td>1978-11-01</td>
      <td>1.05190</td>
      <td>-5.642268</td>
    </tr>
    <tr>
      <th>1</th>
      <td>1973-11-07</td>
      <td>0.76490</td>
      <td>-4.315737</td>
    </tr>
    <tr>
      <th>2</th>
      <td>1978-01-05</td>
      <td>0.90820</td>
      <td>-4.147757</td>
    </tr>
    <tr>
      <th>3</th>
      <td>1974-01-07</td>
      <td>0.67770</td>
      <td>-3.776800</td>
    </tr>
    <tr>
      <th>4</th>
      <td>1988-01-15</td>
      <td>1.15880</td>
      <td>-3.409186</td>
    </tr>
    <tr>
      <th>5</th>
      <td>1991-08-19</td>
      <td>1.07220</td>
      <td>-3.265969</td>
    </tr>
    <tr>
      <th>6</th>
      <td>1995-05-11</td>
      <td>1.36380</td>
      <td>-3.180463</td>
    </tr>
    <tr>
      <th>7</th>
      <td>1995-08-15</td>
      <td>1.31980</td>
      <td>-3.069918</td>
    </tr>
    <tr>
      <th>8</th>
      <td>1981-02-13</td>
      <td>0.88050</td>
      <td>-3.060663</td>
    </tr>
    <tr>
      <th>9</th>
      <td>1992-01-09</td>
      <td>1.25490</td>
      <td>-3.036625</td>
    </tr>
    <tr>
      <th>10</th>
      <td>1973-11-23</td>
      <td>0.73420</td>
      <td>-2.845044</td>
    </tr>
    <tr>
      <th>11</th>
      <td>1988-01-05</td>
      <td>1.19620</td>
      <td>-2.716331</td>
    </tr>
    <tr>
      <th>12</th>
      <td>2008-12-19</td>
      <td>1.39071</td>
      <td>-2.699923</td>
    </tr>
    <tr>
      <th>13</th>
      <td>1986-03-24</td>
      <td>0.84550</td>
      <td>-2.659452</td>
    </tr>
    <tr>
      <th>14</th>
      <td>2020-03-19</td>
      <td>1.06544</td>
      <td>-2.647978</td>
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
      <td>1991-05-17</td>
      <td>1.15450</td>
      <td>1.09900</td>
      <td>5.050045</td>
    </tr>
    <tr>
      <th>1</th>
      <td>2000-09-22</td>
      <td>0.90060</td>
      <td>0.85750</td>
      <td>5.026239</td>
    </tr>
    <tr>
      <th>2</th>
      <td>1991-08-21</td>
      <td>1.12750</td>
      <td>1.08020</td>
      <td>4.378819</td>
    </tr>
    <tr>
      <th>3</th>
      <td>1995-03-08</td>
      <td>1.45300</td>
      <td>1.39220</td>
      <td>4.367189</td>
    </tr>
    <tr>
      <th>4</th>
      <td>2015-12-03</td>
      <td>1.09812</td>
      <td>1.05220</td>
      <td>4.364189</td>
    </tr>
    <tr>
      <th>5</th>
      <td>1991-08-19</td>
      <td>1.11190</td>
      <td>1.06550</td>
      <td>4.354763</td>
    </tr>
    <tr>
      <th>6</th>
      <td>1992-01-09</td>
      <td>1.29750</td>
      <td>1.24370</td>
      <td>4.325802</td>
    </tr>
    <tr>
      <th>7</th>
      <td>2015-03-18</td>
      <td>1.10351</td>
      <td>1.05799</td>
      <td>4.302498</td>
    </tr>
    <tr>
      <th>8</th>
      <td>2009-03-18</td>
      <td>1.35345</td>
      <td>1.29860</td>
      <td>4.223779</td>
    </tr>
    <tr>
      <th>9</th>
      <td>2008-11-04</td>
      <td>1.30480</td>
      <td>1.25250</td>
      <td>4.175649</td>
    </tr>
    <tr>
      <th>10</th>
      <td>2008-10-28</td>
      <td>1.28374</td>
      <td>1.23290</td>
      <td>4.123611</td>
    </tr>
    <tr>
      <th>11</th>
      <td>1987-02-09</td>
      <td>1.08350</td>
      <td>1.04190</td>
      <td>3.992706</td>
    </tr>
    <tr>
      <th>12</th>
      <td>2016-06-24</td>
      <td>1.13372</td>
      <td>1.09116</td>
      <td>3.900436</td>
    </tr>
    <tr>
      <th>13</th>
      <td>1990-01-04</td>
      <td>1.17040</td>
      <td>1.12690</td>
      <td>3.860147</td>
    </tr>
    <tr>
      <th>14</th>
      <td>2008-12-16</td>
      <td>1.41475</td>
      <td>1.36300</td>
      <td>3.796772</td>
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


    
![png](DOR_NASDAQ100_Daily_files/DOR_NASDAQ100_Daily_30_0.png)
    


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
    ║  Período:  1973-03-02 → 2026-02-09
    ║  Total velas:  14,558
    ╠══════════════════════════════════════════════════════════════╣
    ║  Close-to-Close:  μ = +0.0055%  |  σ = 0.6023%
    ║    ±1σ range: [-0.60%, 0.61%]
    ║    ±2σ range: [-1.20%, 1.21%]
    ║    Kurtosis: 3.54  (>0 = fat tails)
    ║    Skew:     0.0438
    ╠══════════════════════════════════════════════════════════════╣
    ║  Low-to-High:  μ = 0.7028%  |  σ = 0.5371%
    ║    Median:  0.6332%
    ║    P90:     1.3728%
    ║    P95:     1.6644%
    ║    P99:     2.4548%
    ╚══════════════════════════════════════════════════════════════╝
    
