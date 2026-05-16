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
CSV_PATH     = '../../data/SP500/SP500Daily.csv'  # Ruta al CSV daily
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

    CSV existente: 1980-01-02 → 2026-02-09  (12,218 registros)
    https://jetta.dukascopy.com/v1/candles/day/EUR-USD/BID
    CSV ya está al día, sin registros nuevos.
    
    Período de análisis: 1980-01-02 → 2026-02-08
    Registros: 12,217
    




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
      <td>1980-01-02</td>
      <td>106.50</td>
      <td>108.43</td>
      <td>105.29</td>
      <td>105.76</td>
      <td>0.513210</td>
      <td>2.982240</td>
    </tr>
    <tr>
      <th>1</th>
      <td>1980-01-03</td>
      <td>105.76</td>
      <td>106.08</td>
      <td>103.26</td>
      <td>105.22</td>
      <td>-1.220428</td>
      <td>2.730970</td>
    </tr>
    <tr>
      <th>2</th>
      <td>1980-01-04</td>
      <td>106.23</td>
      <td>107.08</td>
      <td>105.09</td>
      <td>106.52</td>
      <td>-0.271510</td>
      <td>1.893615</td>
    </tr>
    <tr>
      <th>3</th>
      <td>1980-01-07</td>
      <td>106.80</td>
      <td>107.80</td>
      <td>105.80</td>
      <td>106.81</td>
      <td>-1.964204</td>
      <td>1.890359</td>
    </tr>
    <tr>
      <th>4</th>
      <td>1980-01-08</td>
      <td>108.17</td>
      <td>109.29</td>
      <td>106.29</td>
      <td>108.95</td>
      <td>-0.091701</td>
      <td>2.822467</td>
    </tr>
    <tr>
      <th>5</th>
      <td>1980-01-09</td>
      <td>109.51</td>
      <td>111.09</td>
      <td>108.41</td>
      <td>109.05</td>
      <td>-0.764401</td>
      <td>2.472097</td>
    </tr>
    <tr>
      <th>6</th>
      <td>1980-01-10</td>
      <td>109.74</td>
      <td>110.86</td>
      <td>108.47</td>
      <td>109.89</td>
      <td>-0.027293</td>
      <td>2.203374</td>
    </tr>
    <tr>
      <th>7</th>
      <td>1980-01-11</td>
      <td>109.99</td>
      <td>111.16</td>
      <td>108.89</td>
      <td>109.92</td>
      <td>-0.416742</td>
      <td>2.084673</td>
    </tr>
    <tr>
      <th>8</th>
      <td>1980-01-14</td>
      <td>110.38</td>
      <td>111.44</td>
      <td>109.34</td>
      <td>110.38</td>
      <td>-0.683822</td>
      <td>1.920615</td>
    </tr>
    <tr>
      <th>9</th>
      <td>1980-01-15</td>
      <td>110.84</td>
      <td>111.93</td>
      <td>109.45</td>
      <td>111.14</td>
      <td>0.081045</td>
      <td>2.265875</td>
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
<table id="T_36e39">
  <thead>
    <tr>
      <th class="blank level0" >&nbsp;</th>
      <th id="T_36e39_level0_col0" class="col_heading level0 col0" >Close-to-Close (returns)</th>
      <th id="T_36e39_level0_col1" class="col_heading level0 col1" >Low-to-High (returns)</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th id="T_36e39_level0_row0" class="row_heading level0 row0" >Mean</th>
      <td id="T_36e39_row0_col0" class="data row0 col0" >-0.0282</td>
      <td id="T_36e39_row0_col1" class="data row0 col1" >1.3063</td>
    </tr>
    <tr>
      <th id="T_36e39_level0_row1" class="row_heading level0 row1" >Standard Error</th>
      <td id="T_36e39_row1_col0" class="data row1 col0" >0.0100</td>
      <td id="T_36e39_row1_col1" class="data row1 col1" >0.0091</td>
    </tr>
    <tr>
      <th id="T_36e39_level0_row2" class="row_heading level0 row2" >Median</th>
      <td id="T_36e39_row2_col0" class="data row2 col0" >-0.0555</td>
      <td id="T_36e39_row2_col1" class="data row2 col1" >1.0508</td>
    </tr>
    <tr>
      <th id="T_36e39_level0_row3" class="row_heading level0 row3" >Mode</th>
      <td id="T_36e39_row3_col0" class="data row3 col0" >-0.0000</td>
      <td id="T_36e39_row3_col1" class="data row3 col1" >0.8000</td>
    </tr>
    <tr>
      <th id="T_36e39_level0_row4" class="row_heading level0 row4" >Standard Deviation</th>
      <td id="T_36e39_row4_col0" class="data row4 col0" >1.1098</td>
      <td id="T_36e39_row4_col1" class="data row4 col1" >1.0066</td>
    </tr>
    <tr>
      <th id="T_36e39_level0_row5" class="row_heading level0 row5" >Sample Variance</th>
      <td id="T_36e39_row5_col0" class="data row5 col0" >1.2317</td>
      <td id="T_36e39_row5_col1" class="data row5 col1" >1.0133</td>
    </tr>
    <tr>
      <th id="T_36e39_level0_row6" class="row_heading level0 row6" >Kurtosis</th>
      <td id="T_36e39_row6_col0" class="data row6 col0" >32.8440</td>
      <td id="T_36e39_row6_col1" class="data row6 col1" >48.1049</td>
    </tr>
    <tr>
      <th id="T_36e39_level0_row7" class="row_heading level0 row7" >Skew</th>
      <td id="T_36e39_row7_col0" class="data row7 col0" >1.3878</td>
      <td id="T_36e39_row7_col1" class="data row7 col1" >4.2477</td>
    </tr>
    <tr>
      <th id="T_36e39_level0_row8" class="row_heading level0 row8" >Range</th>
      <td id="T_36e39_row8_col0" class="data row8 col0" >36.1121</td>
      <td id="T_36e39_row8_col1" class="data row8 col1" >25.7394</td>
    </tr>
    <tr>
      <th id="T_36e39_level0_row9" class="row_heading level0 row9" >Min</th>
      <td id="T_36e39_row9_col0" class="data row9 col0" >-10.3782</td>
      <td id="T_36e39_row9_col1" class="data row9 col1" >0.0000</td>
    </tr>
    <tr>
      <th id="T_36e39_level0_row10" class="row_heading level0 row10" >Max</th>
      <td id="T_36e39_row10_col0" class="data row10 col0" >25.7339</td>
      <td id="T_36e39_row10_col1" class="data row10 col1" >25.7394</td>
    </tr>
    <tr>
      <th id="T_36e39_level0_row11" class="row_heading level0 row11" >Sum</th>
      <td id="T_36e39_row11_col0" class="data row11 col0" >-343.9601</td>
      <td id="T_36e39_row11_col1" class="data row11 col1" >15,958.4844</td>
    </tr>
    <tr>
      <th id="T_36e39_level0_row12" class="row_heading level0 row12" >Count</th>
      <td id="T_36e39_row12_col0" class="data row12 col0" >12,217.0000</td>
      <td id="T_36e39_row12_col1" class="data row12 col1" >12,217.0000</td>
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


    
![png](DOR_SP500_Daily_files/DOR_SP500_Daily_8_0.png)
    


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
      <td>[-10.5, -10.25)</td>
      <td>1</td>
      <td>0.008185</td>
      <td>0.008185</td>
    </tr>
    <tr>
      <th>1</th>
      <td>[-10.25, -10.0)</td>
      <td>1</td>
      <td>0.008185</td>
      <td>0.016371</td>
    </tr>
    <tr>
      <th>2</th>
      <td>[-10.0, -9.75)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>0.016371</td>
    </tr>
    <tr>
      <th>3</th>
      <td>[-9.75, -9.5)</td>
      <td>2</td>
      <td>0.016371</td>
      <td>0.032741</td>
    </tr>
    <tr>
      <th>4</th>
      <td>[-9.5, -9.25)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>0.032741</td>
    </tr>
    <tr>
      <th>...</th>
      <td>...</td>
      <td>...</td>
      <td>...</td>
      <td>...</td>
    </tr>
    <tr>
      <th>140</th>
      <td>[24.5, 24.75)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.991815</td>
    </tr>
    <tr>
      <th>141</th>
      <td>[24.75, 25.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.991815</td>
    </tr>
    <tr>
      <th>142</th>
      <td>[25.0, 25.25)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.991815</td>
    </tr>
    <tr>
      <th>143</th>
      <td>[25.25, 25.5)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.991815</td>
    </tr>
    <tr>
      <th>144</th>
      <td>[25.5, 25.75)</td>
      <td>1</td>
      <td>0.008185</td>
      <td>100.000000</td>
    </tr>
  </tbody>
</table>
<p>145 rows × 4 columns</p>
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
      <td>281</td>
      <td>2.300074</td>
      <td>2.300074</td>
    </tr>
    <tr>
      <th>1</th>
      <td>[0.25, 0.5)</td>
      <td>1186</td>
      <td>9.707784</td>
      <td>12.007858</td>
    </tr>
    <tr>
      <th>2</th>
      <td>[0.5, 0.75)</td>
      <td>2127</td>
      <td>17.410166</td>
      <td>29.418024</td>
    </tr>
    <tr>
      <th>3</th>
      <td>[0.75, 1.0)</td>
      <td>2119</td>
      <td>17.344684</td>
      <td>46.762708</td>
    </tr>
    <tr>
      <th>4</th>
      <td>[1.0, 1.25)</td>
      <td>1612</td>
      <td>13.194729</td>
      <td>59.957436</td>
    </tr>
    <tr>
      <th>...</th>
      <td>...</td>
      <td>...</td>
      <td>...</td>
      <td>...</td>
    </tr>
    <tr>
      <th>98</th>
      <td>[24.5, 24.75)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.991815</td>
    </tr>
    <tr>
      <th>99</th>
      <td>[24.75, 25.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.991815</td>
    </tr>
    <tr>
      <th>100</th>
      <td>[25.0, 25.25)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.991815</td>
    </tr>
    <tr>
      <th>101</th>
      <td>[25.25, 25.5)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.991815</td>
    </tr>
    <tr>
      <th>102</th>
      <td>[25.5, 25.75)</td>
      <td>1</td>
      <td>0.008185</td>
      <td>100.000000</td>
    </tr>
  </tbody>
</table>
<p>103 rows × 4 columns</p>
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
      <td>-0.5831</td>
      <td>0.5268</td>
      <td>6671</td>
      <td>54.60</td>
      <td>38.29</td>
      <td>16.31</td>
    </tr>
    <tr>
      <th>1</th>
      <td>±1.0σ</td>
      <td>-1.1380</td>
      <td>1.0817</td>
      <td>9719</td>
      <td>79.55</td>
      <td>68.27</td>
      <td>11.28</td>
    </tr>
    <tr>
      <th>2</th>
      <td>±1.5σ</td>
      <td>-1.6929</td>
      <td>1.6366</td>
      <td>11065</td>
      <td>90.57</td>
      <td>86.64</td>
      <td>3.93</td>
    </tr>
    <tr>
      <th>3</th>
      <td>±2.0σ</td>
      <td>-2.2478</td>
      <td>2.1915</td>
      <td>11647</td>
      <td>95.33</td>
      <td>95.45</td>
      <td>-0.12</td>
    </tr>
    <tr>
      <th>4</th>
      <td>±2.5σ</td>
      <td>-2.8027</td>
      <td>2.7464</td>
      <td>11911</td>
      <td>97.50</td>
      <td>98.76</td>
      <td>-1.26</td>
    </tr>
    <tr>
      <th>5</th>
      <td>±3.0σ</td>
      <td>-3.3576</td>
      <td>3.3013</td>
      <td>12043</td>
      <td>98.58</td>
      <td>99.73</td>
      <td>-1.15</td>
    </tr>
    <tr>
      <th>6</th>
      <td>±3.5σ</td>
      <td>-3.9125</td>
      <td>3.8562</td>
      <td>12105</td>
      <td>99.08</td>
      <td>99.95</td>
      <td>-0.87</td>
    </tr>
    <tr>
      <th>7</th>
      <td>±4.0σ</td>
      <td>-4.4675</td>
      <td>4.4112</td>
      <td>12137</td>
      <td>99.35</td>
      <td>99.99</td>
      <td>-0.65</td>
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
      <td>0.8029</td>
      <td>1.8096</td>
      <td>5552</td>
      <td>45.44</td>
      <td>38.29</td>
      <td>7.15</td>
    </tr>
    <tr>
      <th>1</th>
      <td>±1.0σ</td>
      <td>0.2996</td>
      <td>2.3129</td>
      <td>10502</td>
      <td>85.96</td>
      <td>68.27</td>
      <td>17.69</td>
    </tr>
    <tr>
      <th>2</th>
      <td>±1.5σ</td>
      <td>-0.2037</td>
      <td>2.8162</td>
      <td>11524</td>
      <td>94.33</td>
      <td>86.64</td>
      <td>7.69</td>
    </tr>
    <tr>
      <th>3</th>
      <td>±2.0σ</td>
      <td>-0.7070</td>
      <td>3.3195</td>
      <td>11808</td>
      <td>96.65</td>
      <td>95.45</td>
      <td>1.20</td>
    </tr>
    <tr>
      <th>4</th>
      <td>±2.5σ</td>
      <td>-1.2104</td>
      <td>3.8229</td>
      <td>11962</td>
      <td>97.91</td>
      <td>98.76</td>
      <td>-0.85</td>
    </tr>
    <tr>
      <th>5</th>
      <td>±3.0σ</td>
      <td>-1.7137</td>
      <td>4.3262</td>
      <td>12044</td>
      <td>98.58</td>
      <td>99.73</td>
      <td>-1.15</td>
    </tr>
    <tr>
      <th>6</th>
      <td>±3.5σ</td>
      <td>-2.2170</td>
      <td>4.8295</td>
      <td>12087</td>
      <td>98.94</td>
      <td>99.95</td>
      <td>-1.02</td>
    </tr>
    <tr>
      <th>7</th>
      <td>±4.0σ</td>
      <td>-2.7203</td>
      <td>5.3328</td>
      <td>12126</td>
      <td>99.26</td>
      <td>99.99</td>
      <td>-0.74</td>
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


    
![png](DOR_SP500_Daily_files/DOR_SP500_Daily_13_0.png)
    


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
<table id="T_3fba3">
  <thead>
    <tr>
      <th class="blank level0" >&nbsp;</th>
      <th id="T_3fba3_level0_col0" class="col_heading level0 col0" >Percentile</th>
      <th id="T_3fba3_level0_col1" class="col_heading level0 col1" >Close-to-Close (%)</th>
      <th id="T_3fba3_level0_col2" class="col_heading level0 col2" >Low-to-High (%)</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th id="T_3fba3_level0_row0" class="row_heading level0 row0" >0</th>
      <td id="T_3fba3_row0_col0" class="data row0 col0" >P1</td>
      <td id="T_3fba3_row0_col1" class="data row0 col1" >-2.8075</td>
      <td id="T_3fba3_row0_col2" class="data row0 col2" >0.1451</td>
    </tr>
    <tr>
      <th id="T_3fba3_level0_row1" class="row_heading level0 row1" >1</th>
      <td id="T_3fba3_row1_col0" class="data row1 col0" >P5</td>
      <td id="T_3fba3_row1_col1" class="data row1 col1" >-1.5950</td>
      <td id="T_3fba3_row1_col2" class="data row1 col2" >0.3580</td>
    </tr>
    <tr>
      <th id="T_3fba3_level0_row2" class="row_heading level0 row2" >2</th>
      <td id="T_3fba3_row2_col0" class="data row2 col0" >P10</td>
      <td id="T_3fba3_row2_col1" class="data row2 col1" >-1.1378</td>
      <td id="T_3fba3_row2_col2" class="data row2 col2" >0.4658</td>
    </tr>
    <tr>
      <th id="T_3fba3_level0_row3" class="row_heading level0 row3" >3</th>
      <td id="T_3fba3_row3_col0" class="data row3 col0" >P15</td>
      <td id="T_3fba3_row3_col1" class="data row3 col1" >-0.8809</td>
      <td id="T_3fba3_row3_col2" class="data row3 col2" >0.5499</td>
    </tr>
    <tr>
      <th id="T_3fba3_level0_row4" class="row_heading level0 row4" >4</th>
      <td id="T_3fba3_row4_col0" class="data row4 col0" >P20</td>
      <td id="T_3fba3_row4_col1" class="data row4 col1" >-0.6929</td>
      <td id="T_3fba3_row4_col2" class="data row4 col2" >0.6209</td>
    </tr>
    <tr>
      <th id="T_3fba3_level0_row5" class="row_heading level0 row5" >5</th>
      <td id="T_3fba3_row5_col0" class="data row5 col0" >P25</td>
      <td id="T_3fba3_row5_col1" class="data row5 col1" >-0.5439</td>
      <td id="T_3fba3_row5_col2" class="data row5 col2" >0.6868</td>
    </tr>
    <tr>
      <th id="T_3fba3_level0_row6" class="row_heading level0 row6" >6</th>
      <td id="T_3fba3_row6_col0" class="data row6 col0" >P30</td>
      <td id="T_3fba3_row6_col1" class="data row6 col1" >-0.4212</td>
      <td id="T_3fba3_row6_col2" class="data row6 col2" >0.7567</td>
    </tr>
    <tr>
      <th id="T_3fba3_level0_row7" class="row_heading level0 row7" >7</th>
      <td id="T_3fba3_row7_col0" class="data row7 col0" >P40</td>
      <td id="T_3fba3_row7_col1" class="data row7 col1" >-0.2217</td>
      <td id="T_3fba3_row7_col2" class="data row7 col2" >0.8988</td>
    </tr>
    <tr>
      <th id="T_3fba3_level0_row8" class="row_heading level0 row8" >8</th>
      <td id="T_3fba3_row8_col0" class="data row8 col0" >P50</td>
      <td id="T_3fba3_row8_col1" class="data row8 col1" >-0.0555</td>
      <td id="T_3fba3_row8_col2" class="data row8 col2" >1.0508</td>
    </tr>
    <tr>
      <th id="T_3fba3_level0_row9" class="row_heading level0 row9" >9</th>
      <td id="T_3fba3_row9_col0" class="data row9 col0" >P60</td>
      <td id="T_3fba3_row9_col1" class="data row9 col1" >0.1022</td>
      <td id="T_3fba3_row9_col2" class="data row9 col2" >1.2506</td>
    </tr>
    <tr>
      <th id="T_3fba3_level0_row10" class="row_heading level0 row10" >10</th>
      <td id="T_3fba3_row10_col0" class="data row10 col0" >P70</td>
      <td id="T_3fba3_row10_col1" class="data row10 col1" >0.2985</td>
      <td id="T_3fba3_row10_col2" class="data row10 col2" >1.5055</td>
    </tr>
    <tr>
      <th id="T_3fba3_level0_row11" class="row_heading level0 row11" >11</th>
      <td id="T_3fba3_row11_col0" class="data row11 col0" >P75</td>
      <td id="T_3fba3_row11_col1" class="data row11 col1" >0.4295</td>
      <td id="T_3fba3_row11_col2" class="data row11 col2" >1.6685</td>
    </tr>
    <tr>
      <th id="T_3fba3_level0_row12" class="row_heading level0 row12" >12</th>
      <td id="T_3fba3_row12_col0" class="data row12 col0" >P80</td>
      <td id="T_3fba3_row12_col1" class="data row12 col1" >0.5987</td>
      <td id="T_3fba3_row12_col2" class="data row12 col2" >1.8472</td>
    </tr>
    <tr>
      <th id="T_3fba3_level0_row13" class="row_heading level0 row13" >13</th>
      <td id="T_3fba3_row13_col0" class="data row13 col0" >P85</td>
      <td id="T_3fba3_row13_col1" class="data row13 col1" >0.8164</td>
      <td id="T_3fba3_row13_col2" class="data row13 col2" >2.0598</td>
    </tr>
    <tr>
      <th id="T_3fba3_level0_row14" class="row_heading level0 row14" >14</th>
      <td id="T_3fba3_row14_col0" class="data row14 col0" >P90</td>
      <td id="T_3fba3_row14_col1" class="data row14 col1" >1.1170</td>
      <td id="T_3fba3_row14_col2" class="data row14 col2" >2.3558</td>
    </tr>
    <tr>
      <th id="T_3fba3_level0_row15" class="row_heading level0 row15" >15</th>
      <td id="T_3fba3_row15_col0" class="data row15 col0" >P95</td>
      <td id="T_3fba3_row15_col1" class="data row15 col1" >1.6516</td>
      <td id="T_3fba3_row15_col2" class="data row15 col2" >2.9096</td>
    </tr>
    <tr>
      <th id="T_3fba3_level0_row16" class="row_heading level0 row16" >16</th>
      <td id="T_3fba3_row16_col0" class="data row16 col0" >P99</td>
      <td id="T_3fba3_row16_col1" class="data row16 col1" >3.0896</td>
      <td id="T_3fba3_row16_col2" class="data row16 col2" >4.9240</td>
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


    
![png](DOR_SP500_Daily_files/DOR_SP500_Daily_16_0.png)
    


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


    
![png](DOR_SP500_Daily_files/DOR_SP500_Daily_18_0.png)
    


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


    
![png](DOR_SP500_Daily_files/DOR_SP500_Daily_20_0.png)
    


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


    
![png](DOR_SP500_Daily_files/DOR_SP500_Daily_22_0.png)
    


    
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
      <td>-0.0475</td>
      <td>1.0667</td>
      <td>-0.0207</td>
    </tr>
    <tr>
      <th>Tuesday</th>
      <td>-0.0555</td>
      <td>1.0721</td>
      <td>-0.0739</td>
    </tr>
    <tr>
      <th>Wednesday</th>
      <td>-0.0109</td>
      <td>1.1201</td>
      <td>-0.0587</td>
    </tr>
    <tr>
      <th>Thursday</th>
      <td>-0.0163</td>
      <td>1.0509</td>
      <td>-0.0612</td>
    </tr>
    <tr>
      <th>Friday</th>
      <td>0.0113</td>
      <td>1.2485</td>
      <td>-0.0409</td>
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
      <td>1.3273</td>
      <td>1.1443</td>
      <td>1.0272</td>
    </tr>
    <tr>
      <th>Tuesday</th>
      <td>1.3448</td>
      <td>0.9571</td>
      <td>1.0907</td>
    </tr>
    <tr>
      <th>Wednesday</th>
      <td>1.3504</td>
      <td>0.9543</td>
      <td>1.1144</td>
    </tr>
    <tr>
      <th>Thursday</th>
      <td>1.3751</td>
      <td>1.0230</td>
      <td>1.0992</td>
    </tr>
    <tr>
      <th>Friday</th>
      <td>1.3242</td>
      <td>0.9385</td>
      <td>1.0851</td>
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


    
![png](DOR_SP500_Daily_files/DOR_SP500_Daily_24_0.png)
    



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
      <td>-0.0948</td>
      <td>1.0501</td>
      <td>2.2251</td>
      <td>2.1303</td>
      <td>253</td>
    </tr>
    <tr>
      <th>1981</th>
      <td>0.0453</td>
      <td>0.8744</td>
      <td>2.0580</td>
      <td>1.9708</td>
      <td>253</td>
    </tr>
    <tr>
      <th>1982</th>
      <td>-0.0401</td>
      <td>1.2141</td>
      <td>1.6824</td>
      <td>1.6156</td>
      <td>252</td>
    </tr>
    <tr>
      <th>1983</th>
      <td>-0.0651</td>
      <td>0.8795</td>
      <td>1.0620</td>
      <td>0.9081</td>
      <td>260</td>
    </tr>
    <tr>
      <th>1984</th>
      <td>0.0039</td>
      <td>0.8537</td>
      <td>1.0501</td>
      <td>0.9103</td>
      <td>261</td>
    </tr>
    <tr>
      <th>1985</th>
      <td>-0.0894</td>
      <td>0.6997</td>
      <td>0.8171</td>
      <td>0.7300</td>
      <td>258</td>
    </tr>
    <tr>
      <th>1986</th>
      <td>-0.0596</td>
      <td>0.9414</td>
      <td>1.1341</td>
      <td>1.0318</td>
      <td>253</td>
    </tr>
    <tr>
      <th>1987</th>
      <td>0.0088</td>
      <td>2.2697</td>
      <td>1.8562</td>
      <td>1.3614</td>
      <td>253</td>
    </tr>
    <tr>
      <th>1988</th>
      <td>-0.0232</td>
      <td>1.0671</td>
      <td>1.2360</td>
      <td>1.0459</td>
      <td>253</td>
    </tr>
    <tr>
      <th>1989</th>
      <td>-0.1026</td>
      <td>0.8376</td>
      <td>0.9731</td>
      <td>0.7976</td>
      <td>252</td>
    </tr>
    <tr>
      <th>1990</th>
      <td>0.0433</td>
      <td>1.0029</td>
      <td>1.3270</td>
      <td>1.1623</td>
      <td>253</td>
    </tr>
    <tr>
      <th>1991</th>
      <td>-0.0930</td>
      <td>0.8941</td>
      <td>1.1140</td>
      <td>1.0134</td>
      <td>253</td>
    </tr>
    <tr>
      <th>1992</th>
      <td>-0.0149</td>
      <td>0.6094</td>
      <td>0.8237</td>
      <td>0.7512</td>
      <td>254</td>
    </tr>
    <tr>
      <th>1993</th>
      <td>-0.0250</td>
      <td>0.5423</td>
      <td>0.7063</td>
      <td>0.6318</td>
      <td>252</td>
    </tr>
    <tr>
      <th>1994</th>
      <td>0.0073</td>
      <td>0.6205</td>
      <td>0.8216</td>
      <td>0.7184</td>
      <td>252</td>
    </tr>
    <tr>
      <th>1995</th>
      <td>-0.1184</td>
      <td>0.4908</td>
      <td>0.7208</td>
      <td>0.6445</td>
      <td>252</td>
    </tr>
    <tr>
      <th>1996</th>
      <td>-0.0651</td>
      <td>0.7485</td>
      <td>1.0235</td>
      <td>0.9013</td>
      <td>253</td>
    </tr>
    <tr>
      <th>1997</th>
      <td>-0.1040</td>
      <td>1.1482</td>
      <td>1.4370</td>
      <td>1.2875</td>
      <td>253</td>
    </tr>
    <tr>
      <th>1998</th>
      <td>-0.0833</td>
      <td>1.2856</td>
      <td>1.6055</td>
      <td>1.2939</td>
      <td>252</td>
    </tr>
    <tr>
      <th>1999</th>
      <td>-0.0609</td>
      <td>1.1377</td>
      <td>1.5641</td>
      <td>1.5088</td>
      <td>252</td>
    </tr>
    <tr>
      <th>2000</th>
      <td>0.0598</td>
      <td>1.4094</td>
      <td>1.8628</td>
      <td>1.6012</td>
      <td>252</td>
    </tr>
    <tr>
      <th>2001</th>
      <td>0.0516</td>
      <td>1.3479</td>
      <td>1.7552</td>
      <td>1.5518</td>
      <td>248</td>
    </tr>
    <tr>
      <th>2002</th>
      <td>0.1085</td>
      <td>1.6447</td>
      <td>2.0485</td>
      <td>1.8990</td>
      <td>252</td>
    </tr>
    <tr>
      <th>2003</th>
      <td>-0.0731</td>
      <td>1.0546</td>
      <td>1.3830</td>
      <td>1.2755</td>
      <td>252</td>
    </tr>
    <tr>
      <th>2004</th>
      <td>-0.0297</td>
      <td>0.7006</td>
      <td>0.9330</td>
      <td>0.8790</td>
      <td>252</td>
    </tr>
    <tr>
      <th>2005</th>
      <td>-0.0193</td>
      <td>0.6535</td>
      <td>0.8623</td>
      <td>0.7997</td>
      <td>252</td>
    </tr>
    <tr>
      <th>2006</th>
      <td>-0.0420</td>
      <td>0.6233</td>
      <td>0.8508</td>
      <td>0.7856</td>
      <td>251</td>
    </tr>
    <tr>
      <th>2007</th>
      <td>-0.0034</td>
      <td>1.0160</td>
      <td>1.1765</td>
      <td>0.9713</td>
      <td>251</td>
    </tr>
    <tr>
      <th>2008</th>
      <td>0.2076</td>
      <td>2.5992</td>
      <td>2.8091</td>
      <td>2.0400</td>
      <td>253</td>
    </tr>
    <tr>
      <th>2009</th>
      <td>-0.0630</td>
      <td>1.7098</td>
      <td>2.0285</td>
      <td>1.8081</td>
      <td>252</td>
    </tr>
    <tr>
      <th>2010</th>
      <td>-0.0395</td>
      <td>1.1367</td>
      <td>1.3738</td>
      <td>1.2035</td>
      <td>252</td>
    </tr>
    <tr>
      <th>2011</th>
      <td>0.0093</td>
      <td>1.4822</td>
      <td>1.6177</td>
      <td>1.3209</td>
      <td>253</td>
    </tr>
    <tr>
      <th>2012</th>
      <td>-0.0393</td>
      <td>0.7816</td>
      <td>1.0358</td>
      <td>0.9423</td>
      <td>261</td>
    </tr>
    <tr>
      <th>2013</th>
      <td>-0.0918</td>
      <td>0.6544</td>
      <td>0.8601</td>
      <td>0.7715</td>
      <td>276</td>
    </tr>
    <tr>
      <th>2014</th>
      <td>-0.0340</td>
      <td>0.6549</td>
      <td>0.9007</td>
      <td>0.7858</td>
      <td>291</td>
    </tr>
    <tr>
      <th>2015</th>
      <td>0.0120</td>
      <td>0.9745</td>
      <td>1.2148</td>
      <td>1.0596</td>
      <td>270</td>
    </tr>
    <tr>
      <th>2016</th>
      <td>-0.0410</td>
      <td>0.8093</td>
      <td>1.0900</td>
      <td>0.9052</td>
      <td>258</td>
    </tr>
    <tr>
      <th>2017</th>
      <td>-0.0682</td>
      <td>0.4092</td>
      <td>0.5911</td>
      <td>0.5196</td>
      <td>257</td>
    </tr>
    <tr>
      <th>2018</th>
      <td>0.0280</td>
      <td>0.9903</td>
      <td>1.2613</td>
      <td>0.9665</td>
      <td>297</td>
    </tr>
    <tr>
      <th>2019</th>
      <td>-0.0776</td>
      <td>0.7804</td>
      <td>0.9729</td>
      <td>0.8061</td>
      <td>312</td>
    </tr>
    <tr>
      <th>2020</th>
      <td>-0.0314</td>
      <td>1.8173</td>
      <td>2.1087</td>
      <td>1.4858</td>
      <td>312</td>
    </tr>
    <tr>
      <th>2021</th>
      <td>-0.0747</td>
      <td>0.7657</td>
      <td>1.0484</td>
      <td>0.9234</td>
      <td>311</td>
    </tr>
    <tr>
      <th>2022</th>
      <td>0.0793</td>
      <td>1.3556</td>
      <td>1.9343</td>
      <td>1.8860</td>
      <td>310</td>
    </tr>
    <tr>
      <th>2023</th>
      <td>-0.0669</td>
      <td>0.7215</td>
      <td>1.0680</td>
      <td>0.9742</td>
      <td>310</td>
    </tr>
    <tr>
      <th>2024</th>
      <td>-0.0645</td>
      <td>0.7000</td>
      <td>0.9591</td>
      <td>0.8537</td>
      <td>313</td>
    </tr>
    <tr>
      <th>2025</th>
      <td>-0.0422</td>
      <td>1.1394</td>
      <td>1.2638</td>
      <td>0.9853</td>
      <td>312</td>
    </tr>
    <tr>
      <th>2026</th>
      <td>-0.0417</td>
      <td>0.7894</td>
      <td>1.0401</td>
      <td>0.8893</td>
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


    
![png](DOR_SP500_Daily_files/DOR_SP500_Daily_26_0.png)
    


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

    Períodos más allá de ±2σ:  570  (esperado Normal: 556)
    Períodos más allá de ±3σ:  174  (esperado Normal: 33)
    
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
      <td>1987-10-16</td>
      <td>282.700</td>
      <td>25.733855</td>
    </tr>
    <tr>
      <th>1</th>
      <td>2020-03-11</td>
      <td>2735.155</td>
      <td>12.007278</td>
    </tr>
    <tr>
      <th>2</th>
      <td>2008-10-14</td>
      <td>998.010</td>
      <td>9.932367</td>
    </tr>
    <tr>
      <th>3</th>
      <td>2008-11-28</td>
      <td>896.240</td>
      <td>9.805075</td>
    </tr>
    <tr>
      <th>4</th>
      <td>2008-09-26</td>
      <td>1213.270</td>
      <td>9.657273</td>
    </tr>
    <tr>
      <th>5</th>
      <td>1987-10-23</td>
      <td>248.220</td>
      <td>9.026222</td>
    </tr>
    <tr>
      <th>6</th>
      <td>2008-10-08</td>
      <td>984.940</td>
      <td>8.244681</td>
    </tr>
    <tr>
      <th>7</th>
      <td>1997-10-24</td>
      <td>941.640</td>
      <td>7.373030</td>
    </tr>
    <tr>
      <th>8</th>
      <td>1998-08-28</td>
      <td>1027.140</td>
      <td>7.297760</td>
    </tr>
    <tr>
      <th>9</th>
      <td>1988-01-07</td>
      <td>261.070</td>
      <td>7.259655</td>
    </tr>
    <tr>
      <th>10</th>
      <td>2008-11-19</td>
      <td>806.580</td>
      <td>7.195258</td>
    </tr>
    <tr>
      <th>11</th>
      <td>2011-08-05</td>
      <td>1199.380</td>
      <td>7.139156</td>
    </tr>
    <tr>
      <th>12</th>
      <td>1989-10-12</td>
      <td>355.390</td>
      <td>6.515810</td>
    </tr>
    <tr>
      <th>13</th>
      <td>2008-11-18</td>
      <td>859.120</td>
      <td>6.513923</td>
    </tr>
    <tr>
      <th>14</th>
      <td>2008-10-21</td>
      <td>955.050</td>
      <td>6.497692</td>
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
      <td>2008-10-10</td>
      <td>899.220</td>
      <td>-10.378233</td>
    </tr>
    <tr>
      <th>1</th>
      <td>2025-04-08</td>
      <td>4924.492</td>
      <td>-10.091610</td>
    </tr>
    <tr>
      <th>2</th>
      <td>2008-10-27</td>
      <td>848.920</td>
      <td>-9.738333</td>
    </tr>
    <tr>
      <th>3</th>
      <td>2020-03-12</td>
      <td>2441.944</td>
      <td>-9.566171</td>
    </tr>
    <tr>
      <th>4</th>
      <td>1987-10-20</td>
      <td>236.830</td>
      <td>-8.340429</td>
    </tr>
    <tr>
      <th>5</th>
      <td>2020-03-23</td>
      <td>2264.243</td>
      <td>-6.974404</td>
    </tr>
    <tr>
      <th>6</th>
      <td>2009-03-20</td>
      <td>768.540</td>
      <td>-6.608176</td>
    </tr>
    <tr>
      <th>7</th>
      <td>2008-11-12</td>
      <td>852.300</td>
      <td>-6.473241</td>
    </tr>
    <tr>
      <th>8</th>
      <td>2008-11-21</td>
      <td>800.030</td>
      <td>-6.078820</td>
    </tr>
    <tr>
      <th>9</th>
      <td>2020-03-25</td>
      <td>2481.352</td>
      <td>-6.042955</td>
    </tr>
    <tr>
      <th>10</th>
      <td>2009-03-09</td>
      <td>676.530</td>
      <td>-5.985270</td>
    </tr>
    <tr>
      <th>11</th>
      <td>2008-11-20</td>
      <td>752.440</td>
      <td>-5.948527</td>
    </tr>
    <tr>
      <th>12</th>
      <td>2002-07-23</td>
      <td>797.700</td>
      <td>-5.421908</td>
    </tr>
    <tr>
      <th>13</th>
      <td>2022-11-09</td>
      <td>3750.840</td>
      <td>-5.387946</td>
    </tr>
    <tr>
      <th>14</th>
      <td>2020-04-05</td>
      <td>2528.000</td>
      <td>-5.366378</td>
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
      <td>1987-10-19</td>
      <td>282.700</td>
      <td>224.830</td>
      <td>25.739448</td>
    </tr>
    <tr>
      <th>1</th>
      <td>1987-10-20</td>
      <td>245.620</td>
      <td>216.460</td>
      <td>13.471311</td>
    </tr>
    <tr>
      <th>2</th>
      <td>2020-03-12</td>
      <td>2744.934</td>
      <td>2420.543</td>
      <td>13.401580</td>
    </tr>
    <tr>
      <th>3</th>
      <td>2025-04-09</td>
      <td>5491.486</td>
      <td>4842.998</td>
      <td>13.390218</td>
    </tr>
    <tr>
      <th>4</th>
      <td>2020-03-13</td>
      <td>2710.040</td>
      <td>2396.246</td>
      <td>13.095233</td>
    </tr>
    <tr>
      <th>5</th>
      <td>2008-11-13</td>
      <td>913.010</td>
      <td>818.690</td>
      <td>11.520844</td>
    </tr>
    <tr>
      <th>6</th>
      <td>2008-10-10</td>
      <td>936.360</td>
      <td>839.800</td>
      <td>11.497976</td>
    </tr>
    <tr>
      <th>7</th>
      <td>2008-10-28</td>
      <td>940.510</td>
      <td>845.270</td>
      <td>11.267406</td>
    </tr>
    <tr>
      <th>8</th>
      <td>2008-10-09</td>
      <td>1005.250</td>
      <td>909.190</td>
      <td>10.565448</td>
    </tr>
    <tr>
      <th>9</th>
      <td>2008-10-13</td>
      <td>1006.930</td>
      <td>912.750</td>
      <td>10.318269</td>
    </tr>
    <tr>
      <th>10</th>
      <td>2020-03-24</td>
      <td>2481.900</td>
      <td>2252.843</td>
      <td>10.167464</td>
    </tr>
    <tr>
      <th>11</th>
      <td>2008-10-15</td>
      <td>994.600</td>
      <td>903.990</td>
      <td>10.023341</td>
    </tr>
    <tr>
      <th>12</th>
      <td>2020-03-23</td>
      <td>2397.052</td>
      <td>2184.237</td>
      <td>9.743219</td>
    </tr>
    <tr>
      <th>13</th>
      <td>2008-11-20</td>
      <td>820.520</td>
      <td>747.780</td>
      <td>9.727460</td>
    </tr>
    <tr>
      <th>14</th>
      <td>2010-05-06</td>
      <td>1167.580</td>
      <td>1065.790</td>
      <td>9.550662</td>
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


    
![png](DOR_SP500_Daily_files/DOR_SP500_Daily_30_0.png)
    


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
    ║  Período:  1980-01-02 → 2026-02-08
    ║  Total velas:  12,217
    ╠══════════════════════════════════════════════════════════════╣
    ║  Close-to-Close:  μ = -0.0282%  |  σ = 1.1098%
    ║    ±1σ range: [-1.14%, 1.08%]
    ║    ±2σ range: [-2.25%, 2.19%]
    ║    Kurtosis: 32.84  (>0 = fat tails)
    ║    Skew:     1.3878
    ╠══════════════════════════════════════════════════════════════╣
    ║  Low-to-High:  μ = 1.3063%  |  σ = 1.0066%
    ║    Median:  1.0508%
    ║    P90:     2.3558%
    ║    P95:     2.9096%
    ║    P99:     4.9240%
    ╚══════════════════════════════════════════════════════════════╝
    
