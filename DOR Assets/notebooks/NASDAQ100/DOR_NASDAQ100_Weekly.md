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
DAILY_CSV    = '../../data/NASDAQ100/NASDAQ100Daily.csv'   # Ruta al CSV daily (fuente)
CSV_PATH     = '../../data/NASDAQ100/NASDAQ100Weekly.csv'  # Ruta al CSV weekly (destino)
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
    Weekly CSV actualizado: 1,841 registros
    
    Período: 1990-11-11 → 2026-02-08
    Registros: 1,840
    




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
      <td>1990-11-11</td>
      <td>180.26</td>
      <td>182.24</td>
      <td>176.19</td>
      <td>182.24</td>
      <td>-1.470588</td>
      <td>3.433793</td>
    </tr>
    <tr>
      <th>1</th>
      <td>1990-11-18</td>
      <td>182.24</td>
      <td>192.67</td>
      <td>182.24</td>
      <td>184.96</td>
      <td>0.369004</td>
      <td>5.723222</td>
    </tr>
    <tr>
      <th>2</th>
      <td>1990-11-25</td>
      <td>184.96</td>
      <td>187.54</td>
      <td>182.36</td>
      <td>184.28</td>
      <td>-4.344666</td>
      <td>2.840535</td>
    </tr>
    <tr>
      <th>3</th>
      <td>1990-12-02</td>
      <td>184.28</td>
      <td>193.05</td>
      <td>181.80</td>
      <td>192.65</td>
      <td>-3.356075</td>
      <td>6.188119</td>
    </tr>
    <tr>
      <th>4</th>
      <td>1990-12-09</td>
      <td>192.65</td>
      <td>203.48</td>
      <td>192.65</td>
      <td>199.34</td>
      <td>1.636670</td>
      <td>5.621594</td>
    </tr>
    <tr>
      <th>5</th>
      <td>1990-12-16</td>
      <td>199.34</td>
      <td>199.70</td>
      <td>194.72</td>
      <td>196.13</td>
      <td>-3.265105</td>
      <td>2.557518</td>
    </tr>
    <tr>
      <th>6</th>
      <td>1990-12-23</td>
      <td>196.13</td>
      <td>203.01</td>
      <td>193.37</td>
      <td>202.75</td>
      <td>1.669843</td>
      <td>4.985261</td>
    </tr>
    <tr>
      <th>7</th>
      <td>1990-12-30</td>
      <td>202.75</td>
      <td>202.75</td>
      <td>198.03</td>
      <td>199.42</td>
      <td>1.321004</td>
      <td>2.383477</td>
    </tr>
    <tr>
      <th>8</th>
      <td>1991-01-06</td>
      <td>199.42</td>
      <td>200.80</td>
      <td>195.67</td>
      <td>196.82</td>
      <td>0.321117</td>
      <td>2.621761</td>
    </tr>
    <tr>
      <th>9</th>
      <td>1991-01-13</td>
      <td>196.82</td>
      <td>197.43</td>
      <td>190.89</td>
      <td>196.19</td>
      <td>-7.234385</td>
      <td>3.426057</td>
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
<table id="T_eacbe">
  <thead>
    <tr>
      <th class="blank level0" >&nbsp;</th>
      <th id="T_eacbe_level0_col0" class="col_heading level0 col0" >Close-to-Close (returns)</th>
      <th id="T_eacbe_level0_col1" class="col_heading level0 col1" >Low-to-High (returns)</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th id="T_eacbe_level0_row0" class="row_heading level0 row0" >Mean</th>
      <td id="T_eacbe_row0_col0" class="data row0 col0" >-0.2113</td>
      <td id="T_eacbe_row0_col1" class="data row0 col1" >4.8680</td>
    </tr>
    <tr>
      <th id="T_eacbe_level0_row1" class="row_heading level0 row1" >Standard Error</th>
      <td id="T_eacbe_row1_col0" class="data row1 col0" >0.0789</td>
      <td id="T_eacbe_row1_col1" class="data row1 col1" >0.0767</td>
    </tr>
    <tr>
      <th id="T_eacbe_level0_row2" class="row_heading level0 row2" >Median</th>
      <td id="T_eacbe_row2_col0" class="data row2 col0" >-0.4427</td>
      <td id="T_eacbe_row2_col1" class="data row2 col1" >4.0134</td>
    </tr>
    <tr>
      <th id="T_eacbe_level0_row3" class="row_heading level0 row3" >Mode</th>
      <td id="T_eacbe_row3_col0" class="data row3 col0" >-0.5000</td>
      <td id="T_eacbe_row3_col1" class="data row3 col1" >2.9000</td>
    </tr>
    <tr>
      <th id="T_eacbe_level0_row4" class="row_heading level0 row4" >Standard Deviation</th>
      <td id="T_eacbe_row4_col0" class="data row4 col0" >3.3851</td>
      <td id="T_eacbe_row4_col1" class="data row4 col1" >3.2889</td>
    </tr>
    <tr>
      <th id="T_eacbe_level0_row5" class="row_heading level0 row5" >Sample Variance</th>
      <td id="T_eacbe_row5_col0" class="data row5 col0" >11.4590</td>
      <td id="T_eacbe_row5_col1" class="data row5 col1" >10.8167</td>
    </tr>
    <tr>
      <th id="T_eacbe_level0_row6" class="row_heading level0 row6" >Kurtosis</th>
      <td id="T_eacbe_row6_col0" class="data row6 col0" >8.2004</td>
      <td id="T_eacbe_row6_col1" class="data row6 col1" >11.1306</td>
    </tr>
    <tr>
      <th id="T_eacbe_level0_row7" class="row_heading level0 row7" >Skew</th>
      <td id="T_eacbe_row7_col0" class="data row7 col0" >1.0121</td>
      <td id="T_eacbe_row7_col1" class="data row7 col1" >2.5955</td>
    </tr>
    <tr>
      <th id="T_eacbe_level0_row8" class="row_heading level0 row8" >Range</th>
      <td id="T_eacbe_row8_col0" class="data row8 col0" >51.1973</td>
      <td id="T_eacbe_row8_col1" class="data row8 col1" >36.5313</td>
    </tr>
    <tr>
      <th id="T_eacbe_level0_row9" class="row_heading level0 row9" >Min</th>
      <td id="T_eacbe_row9_col0" class="data row9 col0" >-17.4198</td>
      <td id="T_eacbe_row9_col1" class="data row9 col1" >0.7550</td>
    </tr>
    <tr>
      <th id="T_eacbe_level0_row10" class="row_heading level0 row10" >Max</th>
      <td id="T_eacbe_row10_col0" class="data row10 col0" >33.7775</td>
      <td id="T_eacbe_row10_col1" class="data row10 col1" >37.2863</td>
    </tr>
    <tr>
      <th id="T_eacbe_level0_row11" class="row_heading level0 row11" >Sum</th>
      <td id="T_eacbe_row11_col0" class="data row11 col0" >-388.7613</td>
      <td id="T_eacbe_row11_col1" class="data row11 col1" >8,957.1334</td>
    </tr>
    <tr>
      <th id="T_eacbe_level0_row12" class="row_heading level0 row12" >Count</th>
      <td id="T_eacbe_row12_col0" class="data row12 col0" >1,840.0000</td>
      <td id="T_eacbe_row12_col1" class="data row12 col1" >1,840.0000</td>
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


    
![png](DOR_NASDAQ100_Weekly_files/DOR_NASDAQ100_Weekly_8_0.png)
    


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
      <td>[-17.5, -17.0)</td>
      <td>1</td>
      <td>0.054348</td>
      <td>0.054348</td>
    </tr>
    <tr>
      <th>1</th>
      <td>[-17.0, -16.5)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>0.054348</td>
    </tr>
    <tr>
      <th>2</th>
      <td>[-16.5, -16.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>0.054348</td>
    </tr>
    <tr>
      <th>3</th>
      <td>[-16.0, -15.5)</td>
      <td>1</td>
      <td>0.054348</td>
      <td>0.108696</td>
    </tr>
    <tr>
      <th>4</th>
      <td>[-15.5, -15.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>0.108696</td>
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
      <td>[31.5, 32.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.945652</td>
    </tr>
    <tr>
      <th>99</th>
      <td>[32.0, 32.5)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.945652</td>
    </tr>
    <tr>
      <th>100</th>
      <td>[32.5, 33.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.945652</td>
    </tr>
    <tr>
      <th>101</th>
      <td>[33.0, 33.5)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.945652</td>
    </tr>
    <tr>
      <th>102</th>
      <td>[33.5, 34.0)</td>
      <td>1</td>
      <td>0.054348</td>
      <td>100.000000</td>
    </tr>
  </tbody>
</table>
<p>103 rows × 4 columns</p>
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
      <td>[0.5, 1.0)</td>
      <td>7</td>
      <td>0.380435</td>
      <td>0.380435</td>
    </tr>
    <tr>
      <th>1</th>
      <td>[1.0, 1.5)</td>
      <td>44</td>
      <td>2.391304</td>
      <td>2.771739</td>
    </tr>
    <tr>
      <th>2</th>
      <td>[1.5, 2.0)</td>
      <td>111</td>
      <td>6.032609</td>
      <td>8.804348</td>
    </tr>
    <tr>
      <th>3</th>
      <td>[2.0, 2.5)</td>
      <td>176</td>
      <td>9.565217</td>
      <td>18.369565</td>
    </tr>
    <tr>
      <th>4</th>
      <td>[2.5, 3.0)</td>
      <td>224</td>
      <td>12.173913</td>
      <td>30.543478</td>
    </tr>
    <tr>
      <th>...</th>
      <td>...</td>
      <td>...</td>
      <td>...</td>
      <td>...</td>
    </tr>
    <tr>
      <th>69</th>
      <td>[35.0, 35.5)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.945652</td>
    </tr>
    <tr>
      <th>70</th>
      <td>[35.5, 36.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.945652</td>
    </tr>
    <tr>
      <th>71</th>
      <td>[36.0, 36.5)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.945652</td>
    </tr>
    <tr>
      <th>72</th>
      <td>[36.5, 37.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.945652</td>
    </tr>
    <tr>
      <th>73</th>
      <td>[37.0, 37.5)</td>
      <td>1</td>
      <td>0.054348</td>
      <td>100.000000</td>
    </tr>
  </tbody>
</table>
<p>74 rows × 4 columns</p>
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
      <td>-1.9038</td>
      <td>1.4813</td>
      <td>882</td>
      <td>47.93</td>
      <td>38.29</td>
      <td>9.64</td>
    </tr>
    <tr>
      <th>1</th>
      <td>±1.0σ</td>
      <td>-3.5964</td>
      <td>3.1738</td>
      <td>1407</td>
      <td>76.47</td>
      <td>68.27</td>
      <td>8.20</td>
    </tr>
    <tr>
      <th>2</th>
      <td>±1.5σ</td>
      <td>-5.2890</td>
      <td>4.8664</td>
      <td>1645</td>
      <td>89.40</td>
      <td>86.64</td>
      <td>2.76</td>
    </tr>
    <tr>
      <th>3</th>
      <td>±2.0σ</td>
      <td>-6.9815</td>
      <td>6.5589</td>
      <td>1747</td>
      <td>94.95</td>
      <td>95.45</td>
      <td>-0.50</td>
    </tr>
    <tr>
      <th>4</th>
      <td>±2.5σ</td>
      <td>-8.6741</td>
      <td>8.2515</td>
      <td>1795</td>
      <td>97.55</td>
      <td>98.76</td>
      <td>-1.20</td>
    </tr>
    <tr>
      <th>5</th>
      <td>±3.0σ</td>
      <td>-10.3666</td>
      <td>9.9441</td>
      <td>1818</td>
      <td>98.80</td>
      <td>99.73</td>
      <td>-0.93</td>
    </tr>
    <tr>
      <th>6</th>
      <td>±3.5σ</td>
      <td>-12.0592</td>
      <td>11.6366</td>
      <td>1827</td>
      <td>99.29</td>
      <td>99.95</td>
      <td>-0.66</td>
    </tr>
    <tr>
      <th>7</th>
      <td>±4.0σ</td>
      <td>-13.7517</td>
      <td>13.3292</td>
      <td>1831</td>
      <td>99.51</td>
      <td>99.99</td>
      <td>-0.48</td>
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
      <td>3.2236</td>
      <td>6.5124</td>
      <td>827</td>
      <td>44.95</td>
      <td>38.29</td>
      <td>6.65</td>
    </tr>
    <tr>
      <th>1</th>
      <td>±1.0σ</td>
      <td>1.5791</td>
      <td>8.1569</td>
      <td>1572</td>
      <td>85.43</td>
      <td>68.27</td>
      <td>17.17</td>
    </tr>
    <tr>
      <th>2</th>
      <td>±1.5σ</td>
      <td>-0.0653</td>
      <td>9.8013</td>
      <td>1714</td>
      <td>93.15</td>
      <td>86.64</td>
      <td>6.51</td>
    </tr>
    <tr>
      <th>3</th>
      <td>±2.0σ</td>
      <td>-1.7098</td>
      <td>11.4458</td>
      <td>1754</td>
      <td>95.33</td>
      <td>95.45</td>
      <td>-0.12</td>
    </tr>
    <tr>
      <th>4</th>
      <td>±2.5σ</td>
      <td>-3.3542</td>
      <td>13.0902</td>
      <td>1785</td>
      <td>97.01</td>
      <td>98.76</td>
      <td>-1.75</td>
    </tr>
    <tr>
      <th>5</th>
      <td>±3.0σ</td>
      <td>-4.9986</td>
      <td>14.7346</td>
      <td>1801</td>
      <td>97.88</td>
      <td>99.73</td>
      <td>-1.85</td>
    </tr>
    <tr>
      <th>6</th>
      <td>±3.5σ</td>
      <td>-6.6431</td>
      <td>16.3791</td>
      <td>1810</td>
      <td>98.37</td>
      <td>99.95</td>
      <td>-1.58</td>
    </tr>
    <tr>
      <th>7</th>
      <td>±4.0σ</td>
      <td>-8.2875</td>
      <td>18.0235</td>
      <td>1819</td>
      <td>98.86</td>
      <td>99.99</td>
      <td>-1.13</td>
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


    
![png](DOR_NASDAQ100_Weekly_files/DOR_NASDAQ100_Weekly_13_0.png)
    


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
<table id="T_bceb5">
  <thead>
    <tr>
      <th class="blank level0" >&nbsp;</th>
      <th id="T_bceb5_level0_col0" class="col_heading level0 col0" >Percentile</th>
      <th id="T_bceb5_level0_col1" class="col_heading level0 col1" >Close-to-Close (%)</th>
      <th id="T_bceb5_level0_col2" class="col_heading level0 col2" >Low-to-High (%)</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th id="T_bceb5_level0_row0" class="row_heading level0 row0" >0</th>
      <td id="T_bceb5_row0_col0" class="data row0 col0" >P1</td>
      <td id="T_bceb5_row0_col1" class="data row0 col1" >-7.9597</td>
      <td id="T_bceb5_row0_col2" class="data row0 col2" >1.2431</td>
    </tr>
    <tr>
      <th id="T_bceb5_level0_row1" class="row_heading level0 row1" >1</th>
      <td id="T_bceb5_row1_col0" class="data row1 col0" >P5</td>
      <td id="T_bceb5_row1_col1" class="data row1 col1" >-5.1290</td>
      <td id="T_bceb5_row1_col2" class="data row1 col2" >1.7253</td>
    </tr>
    <tr>
      <th id="T_bceb5_level0_row2" class="row_heading level0 row2" >2</th>
      <td id="T_bceb5_row2_col0" class="data row2 col0" >P10</td>
      <td id="T_bceb5_row2_col1" class="data row2 col1" >-3.8492</td>
      <td id="T_bceb5_row2_col2" class="data row2 col2" >2.0936</td>
    </tr>
    <tr>
      <th id="T_bceb5_level0_row3" class="row_heading level0 row3" >3</th>
      <td id="T_bceb5_row3_col0" class="data row3 col0" >P15</td>
      <td id="T_bceb5_row3_col1" class="data row3 col1" >-3.1922</td>
      <td id="T_bceb5_row3_col2" class="data row3 col2" >2.3472</td>
    </tr>
    <tr>
      <th id="T_bceb5_level0_row4" class="row_heading level0 row4" >4</th>
      <td id="T_bceb5_row4_col0" class="data row4 col0" >P20</td>
      <td id="T_bceb5_row4_col1" class="data row4 col1" >-2.5376</td>
      <td id="T_bceb5_row4_col2" class="data row4 col2" >2.5850</td>
    </tr>
    <tr>
      <th id="T_bceb5_level0_row5" class="row_heading level0 row5" >5</th>
      <td id="T_bceb5_row5_col0" class="data row5 col0" >P25</td>
      <td id="T_bceb5_row5_col1" class="data row5 col1" >-2.0775</td>
      <td id="T_bceb5_row5_col2" class="data row5 col2" >2.7902</td>
    </tr>
    <tr>
      <th id="T_bceb5_level0_row6" class="row_heading level0 row6" >6</th>
      <td id="T_bceb5_row6_col0" class="data row6 col0" >P30</td>
      <td id="T_bceb5_row6_col1" class="data row6 col1" >-1.7104</td>
      <td id="T_bceb5_row6_col2" class="data row6 col2" >2.9821</td>
    </tr>
    <tr>
      <th id="T_bceb5_level0_row7" class="row_heading level0 row7" >7</th>
      <td id="T_bceb5_row7_col0" class="data row7 col0" >P40</td>
      <td id="T_bceb5_row7_col1" class="data row7 col1" >-1.0105</td>
      <td id="T_bceb5_row7_col2" class="data row7 col2" >3.4548</td>
    </tr>
    <tr>
      <th id="T_bceb5_level0_row8" class="row_heading level0 row8" >8</th>
      <td id="T_bceb5_row8_col0" class="data row8 col0" >P50</td>
      <td id="T_bceb5_row8_col1" class="data row8 col1" >-0.4427</td>
      <td id="T_bceb5_row8_col2" class="data row8 col2" >4.0134</td>
    </tr>
    <tr>
      <th id="T_bceb5_level0_row9" class="row_heading level0 row9" >9</th>
      <td id="T_bceb5_row9_col0" class="data row9 col0" >P60</td>
      <td id="T_bceb5_row9_col1" class="data row9 col1" >0.1919</td>
      <td id="T_bceb5_row9_col2" class="data row9 col2" >4.5768</td>
    </tr>
    <tr>
      <th id="T_bceb5_level0_row10" class="row_heading level0 row10" >10</th>
      <td id="T_bceb5_row10_col0" class="data row10 col0" >P70</td>
      <td id="T_bceb5_row10_col1" class="data row10 col1" >0.9982</td>
      <td id="T_bceb5_row10_col2" class="data row10 col2" >5.3935</td>
    </tr>
    <tr>
      <th id="T_bceb5_level0_row11" class="row_heading level0 row11" >11</th>
      <td id="T_bceb5_row11_col0" class="data row11 col0" >P75</td>
      <td id="T_bceb5_row11_col1" class="data row11 col1" >1.4166</td>
      <td id="T_bceb5_row11_col2" class="data row11 col2" >5.8954</td>
    </tr>
    <tr>
      <th id="T_bceb5_level0_row12" class="row_heading level0 row12" >12</th>
      <td id="T_bceb5_row12_col0" class="data row12 col0" >P80</td>
      <td id="T_bceb5_row12_col1" class="data row12 col1" >2.0758</td>
      <td id="T_bceb5_row12_col2" class="data row12 col2" >6.4762</td>
    </tr>
    <tr>
      <th id="T_bceb5_level0_row13" class="row_heading level0 row13" >13</th>
      <td id="T_bceb5_row13_col0" class="data row13 col0" >P85</td>
      <td id="T_bceb5_row13_col1" class="data row13 col1" >2.6409</td>
      <td id="T_bceb5_row13_col2" class="data row13 col2" >7.1897</td>
    </tr>
    <tr>
      <th id="T_bceb5_level0_row14" class="row_heading level0 row14" >14</th>
      <td id="T_bceb5_row14_col0" class="data row14 col0" >P90</td>
      <td id="T_bceb5_row14_col1" class="data row14 col1" >3.5652</td>
      <td id="T_bceb5_row14_col2" class="data row14 col2" >8.5938</td>
    </tr>
    <tr>
      <th id="T_bceb5_level0_row15" class="row_heading level0 row15" >15</th>
      <td id="T_bceb5_row15_col0" class="data row15 col0" >P95</td>
      <td id="T_bceb5_row15_col1" class="data row15 col1" >5.5133</td>
      <td id="T_bceb5_row15_col2" class="data row15 col2" >11.1910</td>
    </tr>
    <tr>
      <th id="T_bceb5_level0_row16" class="row_heading level0 row16" >16</th>
      <td id="T_bceb5_row16_col0" class="data row16 col0" >P99</td>
      <td id="T_bceb5_row16_col1" class="data row16 col1" >9.2967</td>
      <td id="T_bceb5_row16_col2" class="data row16 col2" >18.3897</td>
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


    
![png](DOR_NASDAQ100_Weekly_files/DOR_NASDAQ100_Weekly_16_0.png)
    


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


    
![png](DOR_NASDAQ100_Weekly_files/DOR_NASDAQ100_Weekly_18_0.png)
    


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


    
![png](DOR_NASDAQ100_Weekly_files/DOR_NASDAQ100_Weekly_20_0.png)
    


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


    
![png](DOR_NASDAQ100_Weekly_files/DOR_NASDAQ100_Weekly_22_0.png)
    


    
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
      <td>-0.3480</td>
      <td>3.3858</td>
      <td>-0.5999</td>
    </tr>
    <tr>
      <th>Feb</th>
      <td>0.0340</td>
      <td>3.0092</td>
      <td>-0.3777</td>
    </tr>
    <tr>
      <th>Mar</th>
      <td>0.0475</td>
      <td>3.5744</td>
      <td>-0.3453</td>
    </tr>
    <tr>
      <th>Apr</th>
      <td>-0.2676</td>
      <td>4.6306</td>
      <td>-0.2614</td>
    </tr>
    <tr>
      <th>May</th>
      <td>-0.3715</td>
      <td>3.0854</td>
      <td>-0.3704</td>
    </tr>
    <tr>
      <th>Jun</th>
      <td>-0.0389</td>
      <td>2.8555</td>
      <td>-0.1221</td>
    </tr>
    <tr>
      <th>Jul</th>
      <td>-0.2496</td>
      <td>3.1043</td>
      <td>-0.3361</td>
    </tr>
    <tr>
      <th>Aug</th>
      <td>-0.2175</td>
      <td>2.9930</td>
      <td>-0.3704</td>
    </tr>
    <tr>
      <th>Sep</th>
      <td>0.2205</td>
      <td>3.5913</td>
      <td>-0.1751</td>
    </tr>
    <tr>
      <th>Oct</th>
      <td>-0.6108</td>
      <td>3.5542</td>
      <td>-0.8003</td>
    </tr>
    <tr>
      <th>Nov</th>
      <td>-0.5676</td>
      <td>3.3770</td>
      <td>-0.8460</td>
    </tr>
    <tr>
      <th>Dec</th>
      <td>-0.1362</td>
      <td>3.1468</td>
      <td>-0.4626</td>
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
      <td>4.7249</td>
      <td>3.2166</td>
      <td>3.9465</td>
    </tr>
    <tr>
      <th>Feb</th>
      <td>4.6674</td>
      <td>2.7015</td>
      <td>4.0524</td>
    </tr>
    <tr>
      <th>Mar</th>
      <td>5.1313</td>
      <td>3.4494</td>
      <td>4.3071</td>
    </tr>
    <tr>
      <th>Apr</th>
      <td>5.7008</td>
      <td>5.0644</td>
      <td>4.2389</td>
    </tr>
    <tr>
      <th>May</th>
      <td>4.7281</td>
      <td>2.8067</td>
      <td>4.0177</td>
    </tr>
    <tr>
      <th>Jun</th>
      <td>4.4097</td>
      <td>2.5970</td>
      <td>3.8989</td>
    </tr>
    <tr>
      <th>Jul</th>
      <td>4.7676</td>
      <td>2.7207</td>
      <td>4.0779</td>
    </tr>
    <tr>
      <th>Aug</th>
      <td>4.5778</td>
      <td>2.5291</td>
      <td>3.7840</td>
    </tr>
    <tr>
      <th>Sep</th>
      <td>4.6246</td>
      <td>2.9194</td>
      <td>3.8597</td>
    </tr>
    <tr>
      <th>Oct</th>
      <td>5.4487</td>
      <td>3.9839</td>
      <td>4.1830</td>
    </tr>
    <tr>
      <th>Nov</th>
      <td>5.0125</td>
      <td>3.1543</td>
      <td>4.1274</td>
    </tr>
    <tr>
      <th>Dec</th>
      <td>4.6305</td>
      <td>3.3328</td>
      <td>3.7973</td>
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


    
![png](DOR_NASDAQ100_Weekly_files/DOR_NASDAQ100_Weekly_24_0.png)
    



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
      <td>-0.9300</td>
      <td>2.4898</td>
      <td>4.2167</td>
      <td>4.2095</td>
      <td>8</td>
    </tr>
    <tr>
      <th>1991</th>
      <td>-0.9743</td>
      <td>2.9124</td>
      <td>4.5120</td>
      <td>3.9676</td>
      <td>52</td>
    </tr>
    <tr>
      <th>1992</th>
      <td>-0.1154</td>
      <td>2.2608</td>
      <td>4.1266</td>
      <td>3.9762</td>
      <td>52</td>
    </tr>
    <tr>
      <th>1993</th>
      <td>-0.1679</td>
      <td>2.1420</td>
      <td>3.7313</td>
      <td>3.4637</td>
      <td>52</td>
    </tr>
    <tr>
      <th>1994</th>
      <td>-0.0052</td>
      <td>2.3255</td>
      <td>3.9606</td>
      <td>3.6457</td>
      <td>52</td>
    </tr>
    <tr>
      <th>1995</th>
      <td>-0.5925</td>
      <td>2.7684</td>
      <td>4.6612</td>
      <td>4.4630</td>
      <td>53</td>
    </tr>
    <tr>
      <th>1996</th>
      <td>-0.7451</td>
      <td>2.5604</td>
      <td>4.9367</td>
      <td>4.6006</td>
      <td>52</td>
    </tr>
    <tr>
      <th>1997</th>
      <td>-0.2844</td>
      <td>3.1143</td>
      <td>5.5053</td>
      <td>4.7742</td>
      <td>52</td>
    </tr>
    <tr>
      <th>1998</th>
      <td>-1.0732</td>
      <td>3.8474</td>
      <td>6.4465</td>
      <td>5.5482</td>
      <td>52</td>
    </tr>
    <tr>
      <th>1999</th>
      <td>-1.2735</td>
      <td>3.7684</td>
      <td>6.9446</td>
      <td>6.4422</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2000</th>
      <td>1.2329</td>
      <td>8.0482</td>
      <td>12.4100</td>
      <td>11.1837</td>
      <td>53</td>
    </tr>
    <tr>
      <th>2001</th>
      <td>0.8253</td>
      <td>7.0515</td>
      <td>11.1940</td>
      <td>10.5921</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2002</th>
      <td>1.0452</td>
      <td>4.6971</td>
      <td>8.4021</td>
      <td>8.4803</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2003</th>
      <td>-0.6254</td>
      <td>3.0245</td>
      <td>4.9351</td>
      <td>4.5377</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2004</th>
      <td>-0.1668</td>
      <td>2.4636</td>
      <td>3.5262</td>
      <td>3.3191</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2005</th>
      <td>-0.0111</td>
      <td>1.8794</td>
      <td>2.8503</td>
      <td>2.6251</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2006</th>
      <td>-0.1286</td>
      <td>2.2792</td>
      <td>3.3424</td>
      <td>3.1491</td>
      <td>53</td>
    </tr>
    <tr>
      <th>2007</th>
      <td>-0.1498</td>
      <td>2.6257</td>
      <td>3.5966</td>
      <td>3.0672</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2008</th>
      <td>0.9632</td>
      <td>4.8394</td>
      <td>7.3018</td>
      <td>5.4995</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2009</th>
      <td>-0.6902</td>
      <td>3.1913</td>
      <td>5.0102</td>
      <td>4.6456</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2010</th>
      <td>-0.3011</td>
      <td>2.7420</td>
      <td>3.9271</td>
      <td>3.3828</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2011</th>
      <td>0.0023</td>
      <td>3.3004</td>
      <td>4.3467</td>
      <td>3.6333</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2012</th>
      <td>-0.3171</td>
      <td>2.0316</td>
      <td>3.0035</td>
      <td>2.8980</td>
      <td>53</td>
    </tr>
    <tr>
      <th>2013</th>
      <td>-0.4877</td>
      <td>1.4470</td>
      <td>2.4970</td>
      <td>2.3776</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2014</th>
      <td>-0.3209</td>
      <td>1.7574</td>
      <td>2.7824</td>
      <td>2.4300</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2015</th>
      <td>-0.1548</td>
      <td>2.4798</td>
      <td>3.6402</td>
      <td>3.4679</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2016</th>
      <td>-0.0681</td>
      <td>2.3235</td>
      <td>3.2543</td>
      <td>2.9123</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2017</th>
      <td>-0.5791</td>
      <td>1.3852</td>
      <td>2.1381</td>
      <td>1.9347</td>
      <td>53</td>
    </tr>
    <tr>
      <th>2018</th>
      <td>0.1153</td>
      <td>3.2405</td>
      <td>4.5615</td>
      <td>3.7318</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2019</th>
      <td>-0.5744</td>
      <td>1.8912</td>
      <td>3.3949</td>
      <td>2.9724</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2020</th>
      <td>-0.6392</td>
      <td>4.4712</td>
      <td>6.5131</td>
      <td>5.0590</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2021</th>
      <td>-0.4349</td>
      <td>2.4271</td>
      <td>3.9035</td>
      <td>3.4971</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2022</th>
      <td>0.8497</td>
      <td>3.8530</td>
      <td>6.7646</td>
      <td>6.4300</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2023</th>
      <td>-0.7235</td>
      <td>2.2713</td>
      <td>3.9777</td>
      <td>3.9449</td>
      <td>53</td>
    </tr>
    <tr>
      <th>2024</th>
      <td>-0.4806</td>
      <td>2.5709</td>
      <td>3.9264</td>
      <td>3.4734</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2025</th>
      <td>-0.2627</td>
      <td>3.6146</td>
      <td>4.5963</td>
      <td>3.7468</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2026</th>
      <td>0.0164</td>
      <td>1.1711</td>
      <td>3.5950</td>
      <td>2.9330</td>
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


    
![png](DOR_NASDAQ100_Weekly_files/DOR_NASDAQ100_Weekly_26_0.png)
    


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

    Períodos más allá de ±2σ:  93  (esperado Normal: 84)
    Períodos más allá de ±3σ:  22  (esperado Normal: 5)
    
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
      <td>2000-04-09</td>
      <td>4291.530</td>
      <td>33.777541</td>
    </tr>
    <tr>
      <th>1</th>
      <td>2001-09-16</td>
      <td>1365.390</td>
      <td>21.157993</td>
    </tr>
    <tr>
      <th>2</th>
      <td>2008-10-05</td>
      <td>1470.840</td>
      <td>15.832415</td>
    </tr>
    <tr>
      <th>3</th>
      <td>2025-03-30</td>
      <td>19077.298</td>
      <td>15.045326</td>
    </tr>
    <tr>
      <th>4</th>
      <td>2000-11-05</td>
      <td>3321.910</td>
      <td>14.934643</td>
    </tr>
    <tr>
      <th>5</th>
      <td>2008-09-28</td>
      <td>1672.040</td>
      <td>13.679258</td>
    </tr>
    <tr>
      <th>6</th>
      <td>2000-12-10</td>
      <td>2895.390</td>
      <td>13.567865</td>
    </tr>
    <tr>
      <th>7</th>
      <td>2020-03-15</td>
      <td>7559.470</td>
      <td>12.837173</td>
    </tr>
    <tr>
      <th>8</th>
      <td>2000-07-23</td>
      <td>3908.750</td>
      <td>12.407292</td>
    </tr>
    <tr>
      <th>9</th>
      <td>2000-01-23</td>
      <td>3849.960</td>
      <td>11.718362</td>
    </tr>
    <tr>
      <th>10</th>
      <td>2001-06-10</td>
      <td>1896.220</td>
      <td>11.442055</td>
    </tr>
    <tr>
      <th>11</th>
      <td>2020-02-23</td>
      <td>9300.840</td>
      <td>11.394109</td>
    </tr>
    <tr>
      <th>12</th>
      <td>2000-11-26</td>
      <td>2830.090</td>
      <td>10.995239</td>
    </tr>
    <tr>
      <th>13</th>
      <td>2002-04-21</td>
      <td>1385.010</td>
      <td>10.721966</td>
    </tr>
    <tr>
      <th>14</th>
      <td>2001-03-11</td>
      <td>1813.020</td>
      <td>10.046070</td>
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
      <td>2000-05-28</td>
      <td>3101.440</td>
      <td>-17.419795</td>
    </tr>
    <tr>
      <th>1</th>
      <td>2001-04-08</td>
      <td>1448.160</td>
      <td>-15.524211</td>
    </tr>
    <tr>
      <th>2</th>
      <td>2025-04-06</td>
      <td>16582.419</td>
      <td>-12.127284</td>
    </tr>
    <tr>
      <th>3</th>
      <td>2000-12-03</td>
      <td>2549.740</td>
      <td>-11.937943</td>
    </tr>
    <tr>
      <th>4</th>
      <td>2001-04-15</td>
      <td>1714.290</td>
      <td>-11.340681</td>
    </tr>
    <tr>
      <th>5</th>
      <td>2000-01-30</td>
      <td>3446.130</td>
      <td>-11.053152</td>
    </tr>
    <tr>
      <th>6</th>
      <td>2020-03-22</td>
      <td>6699.450</td>
      <td>-10.463530</td>
    </tr>
    <tr>
      <th>7</th>
      <td>2002-05-12</td>
      <td>1188.780</td>
      <td>-10.334892</td>
    </tr>
    <tr>
      <th>8</th>
      <td>2020-11-01</td>
      <td>11011.999</td>
      <td>-10.009227</td>
    </tr>
    <tr>
      <th>9</th>
      <td>1997-04-27</td>
      <td>818.570</td>
      <td>-9.996811</td>
    </tr>
    <tr>
      <th>10</th>
      <td>2008-10-26</td>
      <td>1202.270</td>
      <td>-9.927479</td>
    </tr>
    <tr>
      <th>11</th>
      <td>2001-01-07</td>
      <td>2267.850</td>
      <td>-9.504998</td>
    </tr>
    <tr>
      <th>12</th>
      <td>2009-03-08</td>
      <td>1064.700</td>
      <td>-8.884743</td>
    </tr>
    <tr>
      <th>13</th>
      <td>2001-10-07</td>
      <td>1271.730</td>
      <td>-8.760690</td>
    </tr>
    <tr>
      <th>14</th>
      <td>2022-11-06</td>
      <td>10759.389</td>
      <td>-8.621259</td>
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
      <td>2000-04-16</td>
      <td>4308.620</td>
      <td>3138.420</td>
      <td>37.286278</td>
    </tr>
    <tr>
      <th>1</th>
      <td>2001-04-22</td>
      <td>1981.900</td>
      <td>1603.990</td>
      <td>23.560621</td>
    </tr>
    <tr>
      <th>2</th>
      <td>2000-04-09</td>
      <td>4355.700</td>
      <td>3525.440</td>
      <td>23.550536</td>
    </tr>
    <tr>
      <th>3</th>
      <td>2008-10-19</td>
      <td>1470.990</td>
      <td>1192.250</td>
      <td>23.379325</td>
    </tr>
    <tr>
      <th>4</th>
      <td>2001-01-07</td>
      <td>2547.040</td>
      <td>2087.320</td>
      <td>22.024414</td>
    </tr>
    <tr>
      <th>5</th>
      <td>2000-12-24</td>
      <td>2639.000</td>
      <td>2174.760</td>
      <td>21.346723</td>
    </tr>
    <tr>
      <th>6</th>
      <td>2025-04-06</td>
      <td>19808.218</td>
      <td>16324.253</td>
      <td>21.342263</td>
    </tr>
    <tr>
      <th>7</th>
      <td>2000-06-04</td>
      <td>3759.810</td>
      <td>3101.430</td>
      <td>21.228272</td>
    </tr>
    <tr>
      <th>8</th>
      <td>2000-04-23</td>
      <td>3753.450</td>
      <td>3107.420</td>
      <td>20.789916</td>
    </tr>
    <tr>
      <th>9</th>
      <td>2020-03-15</td>
      <td>8384.800</td>
      <td>6943.900</td>
      <td>20.750587</td>
    </tr>
    <tr>
      <th>10</th>
      <td>2001-01-14</td>
      <td>2591.550</td>
      <td>2151.160</td>
      <td>20.472210</td>
    </tr>
    <tr>
      <th>11</th>
      <td>2008-10-12</td>
      <td>1440.190</td>
      <td>1196.110</td>
      <td>20.406150</td>
    </tr>
    <tr>
      <th>12</th>
      <td>2001-09-23</td>
      <td>1310.230</td>
      <td>1088.960</td>
      <td>20.319387</td>
    </tr>
    <tr>
      <th>13</th>
      <td>2000-12-03</td>
      <td>2913.760</td>
      <td>2426.410</td>
      <td>20.085229</td>
    </tr>
    <tr>
      <th>14</th>
      <td>2001-04-15</td>
      <td>1714.690</td>
      <td>1437.850</td>
      <td>19.253747</td>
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


    
![png](DOR_NASDAQ100_Weekly_files/DOR_NASDAQ100_Weekly_30_0.png)
    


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
    ║  Período:  1990-11-11 → 2026-02-08
    ║  Total velas:  1,840
    ╠══════════════════════════════════════════════════════════════╣
    ║  Close-to-Close:  μ = -0.2113%  |  σ = 3.3851%
    ║    ±1σ range: [-3.60%, 3.17%]
    ║    ±2σ range: [-6.98%, 6.56%]
    ║    Kurtosis: 8.20  (>0 = fat tails)
    ║    Skew:     1.0121
    ╠══════════════════════════════════════════════════════════════╣
    ║  Low-to-High:  μ = 4.8680%  |  σ = 3.2889%
    ║    Median:  4.0134%
    ║    P90:     8.5938%
    ║    P95:     11.1910%
    ║    P99:     18.3897%
    ╚══════════════════════════════════════════════════════════════╝
    
