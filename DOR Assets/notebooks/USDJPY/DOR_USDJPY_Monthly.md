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
DAILY_CSV    = '../../data/USDJPY/USDJPYDaily.csv'     # Ruta al CSV daily (fuente)
CSV_PATH     = '../../data/USDJPY/USDJPYMonthly.csv'   # Ruta al CSV monthly (destino)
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
    Monthly CSV actualizado: 481 registros
    
    Período: 1986-02-28 → 2026-01-31
    Registros: 480
    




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
      <td>190.65</td>
      <td>190.70</td>
      <td>177.45</td>
      <td>180.20</td>
      <td>1.406866</td>
      <td>7.466892</td>
    </tr>
    <tr>
      <th>1</th>
      <td>1986-03-31</td>
      <td>180.10</td>
      <td>181.85</td>
      <td>174.35</td>
      <td>177.70</td>
      <td>5.210184</td>
      <td>4.301692</td>
    </tr>
    <tr>
      <th>2</th>
      <td>1986-04-30</td>
      <td>177.80</td>
      <td>183.35</td>
      <td>166.30</td>
      <td>168.90</td>
      <td>-3.319977</td>
      <td>10.252556</td>
    </tr>
    <tr>
      <th>3</th>
      <td>1986-05-31</td>
      <td>168.85</td>
      <td>174.85</td>
      <td>160.00</td>
      <td>174.70</td>
      <td>7.177914</td>
      <td>9.281250</td>
    </tr>
    <tr>
      <th>4</th>
      <td>1986-06-30</td>
      <td>174.70</td>
      <td>177.10</td>
      <td>162.95</td>
      <td>163.00</td>
      <td>5.981795</td>
      <td>8.683645</td>
    </tr>
    <tr>
      <th>5</th>
      <td>1986-07-31</td>
      <td>163.10</td>
      <td>164.25</td>
      <td>153.60</td>
      <td>153.80</td>
      <td>-0.064977</td>
      <td>6.933594</td>
    </tr>
    <tr>
      <th>6</th>
      <td>1986-08-31</td>
      <td>153.75</td>
      <td>156.65</td>
      <td>152.60</td>
      <td>153.90</td>
      <td>-0.226904</td>
      <td>2.653997</td>
    </tr>
    <tr>
      <th>7</th>
      <td>1986-09-30</td>
      <td>154.05</td>
      <td>157.30</td>
      <td>151.85</td>
      <td>154.25</td>
      <td>-5.541947</td>
      <td>3.589068</td>
    </tr>
    <tr>
      <th>8</th>
      <td>1986-10-31</td>
      <td>154.25</td>
      <td>164.40</td>
      <td>153.35</td>
      <td>163.30</td>
      <td>0.864731</td>
      <td>7.205739</td>
    </tr>
    <tr>
      <th>9</th>
      <td>1986-11-30</td>
      <td>163.35</td>
      <td>165.00</td>
      <td>159.90</td>
      <td>161.90</td>
      <td>2.403542</td>
      <td>3.189493</td>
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
<table id="T_62a5e">
  <thead>
    <tr>
      <th class="blank level0" >&nbsp;</th>
      <th id="T_62a5e_level0_col0" class="col_heading level0 col0" >Close-to-Close (returns)</th>
      <th id="T_62a5e_level0_col1" class="col_heading level0 col1" >Low-to-High (returns)</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th id="T_62a5e_level0_row0" class="row_heading level0 row0" >Mean</th>
      <td id="T_62a5e_row0_col0" class="data row0 col0" >26.9572</td>
      <td id="T_62a5e_row0_col1" class="data row0 col1" >4.8195</td>
    </tr>
    <tr>
      <th id="T_62a5e_level0_row1" class="row_heading level0 row1" >Standard Error</th>
      <td id="T_62a5e_row1_col0" class="data row1 col0" >26.8768</td>
      <td id="T_62a5e_row1_col1" class="data row1 col1" >0.1069</td>
    </tr>
    <tr>
      <th id="T_62a5e_level0_row2" class="row_heading level0 row2" >Median</th>
      <td id="T_62a5e_row2_col0" class="data row2 col0" >-0.0636</td>
      <td id="T_62a5e_row2_col1" class="data row2 col1" >4.3570</td>
    </tr>
    <tr>
      <th id="T_62a5e_level0_row3" class="row_heading level0 row3" >Mode</th>
      <td id="T_62a5e_row3_col0" class="data row3 col0" >0.8000</td>
      <td id="T_62a5e_row3_col1" class="data row3 col1" >3.2000</td>
    </tr>
    <tr>
      <th id="T_62a5e_level0_row4" class="row_heading level0 row4" >Standard Deviation</th>
      <td id="T_62a5e_row4_col0" class="data row4 col0" >588.8417</td>
      <td id="T_62a5e_row4_col1" class="data row4 col1" >2.3428</td>
    </tr>
    <tr>
      <th id="T_62a5e_level0_row5" class="row_heading level0 row5" >Sample Variance</th>
      <td id="T_62a5e_row5_col0" class="data row5 col0" >346,734.5921</td>
      <td id="T_62a5e_row5_col1" class="data row5 col1" >5.4889</td>
    </tr>
    <tr>
      <th id="T_62a5e_level0_row6" class="row_heading level0 row6" >Kurtosis</th>
      <td id="T_62a5e_row6_col0" class="data row6 col0" >479.9725</td>
      <td id="T_62a5e_row6_col1" class="data row6 col1" >8.9660</td>
    </tr>
    <tr>
      <th id="T_62a5e_level0_row7" class="row_heading level0 row7" >Skew</th>
      <td id="T_62a5e_row7_col0" class="data row7 col0" >21.9080</td>
      <td id="T_62a5e_row7_col1" class="data row7 col1" >2.0448</td>
    </tr>
    <tr>
      <th id="T_62a5e_level0_row8" class="row_heading level0 row8" >Range</th>
      <td id="T_62a5e_row8_col0" class="data row8 col0" >12,910.0196</td>
      <td id="T_62a5e_row8_col1" class="data row8 col1" >21.4664</td>
    </tr>
    <tr>
      <th id="T_62a5e_level0_row9" class="row_heading level0 row9" >Min</th>
      <td id="T_62a5e_row9_col0" class="data row9 col0" >-9.2467</td>
      <td id="T_62a5e_row9_col1" class="data row9 col1" >1.1990</td>
    </tr>
    <tr>
      <th id="T_62a5e_level0_row10" class="row_heading level0 row10" >Max</th>
      <td id="T_62a5e_row10_col0" class="data row10 col0" >12,900.7729</td>
      <td id="T_62a5e_row10_col1" class="data row10 col1" >22.6654</td>
    </tr>
    <tr>
      <th id="T_62a5e_level0_row11" class="row_heading level0 row11" >Sum</th>
      <td id="T_62a5e_row11_col0" class="data row11 col0" >12,939.4357</td>
      <td id="T_62a5e_row11_col1" class="data row11 col1" >2,313.3569</td>
    </tr>
    <tr>
      <th id="T_62a5e_level0_row12" class="row_heading level0 row12" >Count</th>
      <td id="T_62a5e_row12_col0" class="data row12 col0" >480.0000</td>
      <td id="T_62a5e_row12_col1" class="data row12 col1" >480.0000</td>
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


    
![png](DOR_USDJPY_Monthly_files/DOR_USDJPY_Monthly_8_0.png)
    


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
      <td>[-10.0, -9.0)</td>
      <td>1</td>
      <td>0.208333</td>
      <td>0.208333</td>
    </tr>
    <tr>
      <th>1</th>
      <td>[-9.0, -8.0)</td>
      <td>1</td>
      <td>0.208333</td>
      <td>0.416667</td>
    </tr>
    <tr>
      <th>2</th>
      <td>[-8.0, -7.0)</td>
      <td>3</td>
      <td>0.625000</td>
      <td>1.041667</td>
    </tr>
    <tr>
      <th>3</th>
      <td>[-7.0, -6.0)</td>
      <td>5</td>
      <td>1.041667</td>
      <td>2.083333</td>
    </tr>
    <tr>
      <th>4</th>
      <td>[-6.0, -5.0)</td>
      <td>16</td>
      <td>3.333333</td>
      <td>5.416667</td>
    </tr>
    <tr>
      <th>...</th>
      <td>...</td>
      <td>...</td>
      <td>...</td>
      <td>...</td>
    </tr>
    <tr>
      <th>12906</th>
      <td>[12896.0, 12897.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.791667</td>
    </tr>
    <tr>
      <th>12907</th>
      <td>[12897.0, 12898.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.791667</td>
    </tr>
    <tr>
      <th>12908</th>
      <td>[12898.0, 12899.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.791667</td>
    </tr>
    <tr>
      <th>12909</th>
      <td>[12899.0, 12900.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.791667</td>
    </tr>
    <tr>
      <th>12910</th>
      <td>[12900.0, 12901.0)</td>
      <td>1</td>
      <td>0.208333</td>
      <td>100.000000</td>
    </tr>
  </tbody>
</table>
<p>12911 rows × 4 columns</p>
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
      <td>[1.0, 2.0)</td>
      <td>18</td>
      <td>3.750000</td>
      <td>3.750000</td>
    </tr>
    <tr>
      <th>1</th>
      <td>[2.0, 3.0)</td>
      <td>73</td>
      <td>15.208333</td>
      <td>18.958333</td>
    </tr>
    <tr>
      <th>2</th>
      <td>[3.0, 4.0)</td>
      <td>109</td>
      <td>22.708333</td>
      <td>41.666667</td>
    </tr>
    <tr>
      <th>3</th>
      <td>[4.0, 5.0)</td>
      <td>105</td>
      <td>21.875000</td>
      <td>63.541667</td>
    </tr>
    <tr>
      <th>4</th>
      <td>[5.0, 6.0)</td>
      <td>62</td>
      <td>12.916667</td>
      <td>76.458333</td>
    </tr>
    <tr>
      <th>5</th>
      <td>[6.0, 7.0)</td>
      <td>42</td>
      <td>8.750000</td>
      <td>85.208333</td>
    </tr>
    <tr>
      <th>6</th>
      <td>[7.0, 8.0)</td>
      <td>32</td>
      <td>6.666667</td>
      <td>91.875000</td>
    </tr>
    <tr>
      <th>7</th>
      <td>[8.0, 9.0)</td>
      <td>16</td>
      <td>3.333333</td>
      <td>95.208333</td>
    </tr>
    <tr>
      <th>8</th>
      <td>[9.0, 10.0)</td>
      <td>10</td>
      <td>2.083333</td>
      <td>97.291667</td>
    </tr>
    <tr>
      <th>9</th>
      <td>[10.0, 11.0)</td>
      <td>4</td>
      <td>0.833333</td>
      <td>98.125000</td>
    </tr>
    <tr>
      <th>10</th>
      <td>[11.0, 12.0)</td>
      <td>1</td>
      <td>0.208333</td>
      <td>98.333333</td>
    </tr>
    <tr>
      <th>11</th>
      <td>[12.0, 13.0)</td>
      <td>3</td>
      <td>0.625000</td>
      <td>98.958333</td>
    </tr>
    <tr>
      <th>12</th>
      <td>[13.0, 14.0)</td>
      <td>3</td>
      <td>0.625000</td>
      <td>99.583333</td>
    </tr>
    <tr>
      <th>13</th>
      <td>[14.0, 15.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.583333</td>
    </tr>
    <tr>
      <th>14</th>
      <td>[15.0, 16.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.583333</td>
    </tr>
    <tr>
      <th>15</th>
      <td>[16.0, 17.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.583333</td>
    </tr>
    <tr>
      <th>16</th>
      <td>[17.0, 18.0)</td>
      <td>1</td>
      <td>0.208333</td>
      <td>99.791667</td>
    </tr>
    <tr>
      <th>17</th>
      <td>[18.0, 19.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.791667</td>
    </tr>
    <tr>
      <th>18</th>
      <td>[19.0, 20.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.791667</td>
    </tr>
    <tr>
      <th>19</th>
      <td>[20.0, 21.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.791667</td>
    </tr>
    <tr>
      <th>20</th>
      <td>[21.0, 22.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.791667</td>
    </tr>
    <tr>
      <th>21</th>
      <td>[22.0, 23.0)</td>
      <td>1</td>
      <td>0.208333</td>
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
      <td>-267.4637</td>
      <td>321.3780</td>
      <td>479</td>
      <td>99.79</td>
      <td>38.29</td>
      <td>61.50</td>
    </tr>
    <tr>
      <th>1</th>
      <td>±1.0σ</td>
      <td>-561.8846</td>
      <td>615.7989</td>
      <td>479</td>
      <td>99.79</td>
      <td>68.27</td>
      <td>31.52</td>
    </tr>
    <tr>
      <th>2</th>
      <td>±1.5σ</td>
      <td>-856.3054</td>
      <td>910.2198</td>
      <td>479</td>
      <td>99.79</td>
      <td>86.64</td>
      <td>13.15</td>
    </tr>
    <tr>
      <th>3</th>
      <td>±2.0σ</td>
      <td>-1150.7263</td>
      <td>1204.6406</td>
      <td>479</td>
      <td>99.79</td>
      <td>95.45</td>
      <td>4.34</td>
    </tr>
    <tr>
      <th>4</th>
      <td>±2.5σ</td>
      <td>-1445.1472</td>
      <td>1499.0615</td>
      <td>479</td>
      <td>99.79</td>
      <td>98.76</td>
      <td>1.03</td>
    </tr>
    <tr>
      <th>5</th>
      <td>±3.0σ</td>
      <td>-1739.5681</td>
      <td>1793.4824</td>
      <td>479</td>
      <td>99.79</td>
      <td>99.73</td>
      <td>0.06</td>
    </tr>
    <tr>
      <th>6</th>
      <td>±3.5σ</td>
      <td>-2033.9889</td>
      <td>2087.9032</td>
      <td>479</td>
      <td>99.79</td>
      <td>99.95</td>
      <td>-0.16</td>
    </tr>
    <tr>
      <th>7</th>
      <td>±4.0σ</td>
      <td>-2328.4098</td>
      <td>2382.3241</td>
      <td>479</td>
      <td>99.79</td>
      <td>99.99</td>
      <td>-0.20</td>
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
      <td>3.6481</td>
      <td>5.9909</td>
      <td>202</td>
      <td>42.08</td>
      <td>38.29</td>
      <td>3.79</td>
    </tr>
    <tr>
      <th>1</th>
      <td>±1.0σ</td>
      <td>2.4767</td>
      <td>7.1623</td>
      <td>358</td>
      <td>74.58</td>
      <td>68.27</td>
      <td>6.31</td>
    </tr>
    <tr>
      <th>2</th>
      <td>±1.5σ</td>
      <td>1.3052</td>
      <td>8.3337</td>
      <td>450</td>
      <td>93.75</td>
      <td>86.64</td>
      <td>7.11</td>
    </tr>
    <tr>
      <th>3</th>
      <td>±2.0σ</td>
      <td>0.1338</td>
      <td>9.5052</td>
      <td>464</td>
      <td>96.67</td>
      <td>95.45</td>
      <td>1.22</td>
    </tr>
    <tr>
      <th>4</th>
      <td>±2.5σ</td>
      <td>-1.0376</td>
      <td>10.6766</td>
      <td>470</td>
      <td>97.92</td>
      <td>98.76</td>
      <td>-0.84</td>
    </tr>
    <tr>
      <th>5</th>
      <td>±3.0σ</td>
      <td>-2.2090</td>
      <td>11.8480</td>
      <td>472</td>
      <td>98.33</td>
      <td>99.73</td>
      <td>-1.40</td>
    </tr>
    <tr>
      <th>6</th>
      <td>±3.5σ</td>
      <td>-3.3804</td>
      <td>13.0194</td>
      <td>475</td>
      <td>98.96</td>
      <td>99.95</td>
      <td>-1.00</td>
    </tr>
    <tr>
      <th>7</th>
      <td>±4.0σ</td>
      <td>-4.5518</td>
      <td>14.1908</td>
      <td>478</td>
      <td>99.58</td>
      <td>99.99</td>
      <td>-0.41</td>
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


    
![png](DOR_USDJPY_Monthly_files/DOR_USDJPY_Monthly_13_0.png)
    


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
<table id="T_b2150">
  <thead>
    <tr>
      <th class="blank level0" >&nbsp;</th>
      <th id="T_b2150_level0_col0" class="col_heading level0 col0" >Percentile</th>
      <th id="T_b2150_level0_col1" class="col_heading level0 col1" >Close-to-Close (%)</th>
      <th id="T_b2150_level0_col2" class="col_heading level0 col2" >Low-to-High (%)</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th id="T_b2150_level0_row0" class="row_heading level0 row0" >0</th>
      <td id="T_b2150_row0_col0" class="data row0 col0" >P1</td>
      <td id="T_b2150_row0_col1" class="data row0 col1" >-6.8649</td>
      <td id="T_b2150_row0_col2" class="data row0 col2" >1.6871</td>
    </tr>
    <tr>
      <th id="T_b2150_level0_row1" class="row_heading level0 row1" >1</th>
      <td id="T_b2150_row1_col0" class="data row1 col0" >P5</td>
      <td id="T_b2150_row1_col1" class="data row1 col1" >-5.0332</td>
      <td id="T_b2150_row1_col2" class="data row1 col2" >2.0854</td>
    </tr>
    <tr>
      <th id="T_b2150_level0_row2" class="row_heading level0 row2" >2</th>
      <td id="T_b2150_row2_col0" class="data row2 col0" >P10</td>
      <td id="T_b2150_row2_col1" class="data row2 col1" >-3.7628</td>
      <td id="T_b2150_row2_col2" class="data row2 col2" >2.4503</td>
    </tr>
    <tr>
      <th id="T_b2150_level0_row3" class="row_heading level0 row3" >3</th>
      <td id="T_b2150_row3_col0" class="data row3 col0" >P15</td>
      <td id="T_b2150_row3_col1" class="data row3 col1" >-2.7295</td>
      <td id="T_b2150_row3_col2" class="data row3 col2" >2.7205</td>
    </tr>
    <tr>
      <th id="T_b2150_level0_row4" class="row_heading level0 row4" >4</th>
      <td id="T_b2150_row4_col0" class="data row4 col0" >P20</td>
      <td id="T_b2150_row4_col1" class="data row4 col1" >-2.3217</td>
      <td id="T_b2150_row4_col2" class="data row4 col2" >3.0333</td>
    </tr>
    <tr>
      <th id="T_b2150_level0_row5" class="row_heading level0 row5" >5</th>
      <td id="T_b2150_row5_col0" class="data row5 col0" >P25</td>
      <td id="T_b2150_row5_col1" class="data row5 col1" >-1.8784</td>
      <td id="T_b2150_row5_col2" class="data row5 col2" >3.2171</td>
    </tr>
    <tr>
      <th id="T_b2150_level0_row6" class="row_heading level0 row6" >6</th>
      <td id="T_b2150_row6_col0" class="data row6 col0" >P30</td>
      <td id="T_b2150_row6_col1" class="data row6 col1" >-1.4527</td>
      <td id="T_b2150_row6_col2" class="data row6 col2" >3.4313</td>
    </tr>
    <tr>
      <th id="T_b2150_level0_row7" class="row_heading level0 row7" >7</th>
      <td id="T_b2150_row7_col0" class="data row7 col0" >P40</td>
      <td id="T_b2150_row7_col1" class="data row7 col1" >-0.6274</td>
      <td id="T_b2150_row7_col2" class="data row7 col2" >3.9336</td>
    </tr>
    <tr>
      <th id="T_b2150_level0_row8" class="row_heading level0 row8" >8</th>
      <td id="T_b2150_row8_col0" class="data row8 col0" >P50</td>
      <td id="T_b2150_row8_col1" class="data row8 col1" >-0.0636</td>
      <td id="T_b2150_row8_col2" class="data row8 col2" >4.3570</td>
    </tr>
    <tr>
      <th id="T_b2150_level0_row9" class="row_heading level0 row9" >9</th>
      <td id="T_b2150_row9_col0" class="data row9 col0" >P60</td>
      <td id="T_b2150_row9_col1" class="data row9 col1" >0.5217</td>
      <td id="T_b2150_row9_col2" class="data row9 col2" >4.8105</td>
    </tr>
    <tr>
      <th id="T_b2150_level0_row10" class="row_heading level0 row10" >10</th>
      <td id="T_b2150_row10_col0" class="data row10 col0" >P70</td>
      <td id="T_b2150_row10_col1" class="data row10 col1" >1.4291</td>
      <td id="T_b2150_row10_col2" class="data row10 col2" >5.5195</td>
    </tr>
    <tr>
      <th id="T_b2150_level0_row11" class="row_heading level0 row11" >11</th>
      <td id="T_b2150_row11_col0" class="data row11 col0" >P75</td>
      <td id="T_b2150_row11_col1" class="data row11 col1" >1.9484</td>
      <td id="T_b2150_row11_col2" class="data row11 col2" >5.8710</td>
    </tr>
    <tr>
      <th id="T_b2150_level0_row12" class="row_heading level0 row12" >12</th>
      <td id="T_b2150_row12_col0" class="data row12 col0" >P80</td>
      <td id="T_b2150_row12_col1" class="data row12 col1" >2.4891</td>
      <td id="T_b2150_row12_col2" class="data row12 col2" >6.3508</td>
    </tr>
    <tr>
      <th id="T_b2150_level0_row13" class="row_heading level0 row13" >13</th>
      <td id="T_b2150_row13_col0" class="data row13 col0" >P85</td>
      <td id="T_b2150_row13_col1" class="data row13 col1" >3.0875</td>
      <td id="T_b2150_row13_col2" class="data row13 col2" >6.9437</td>
    </tr>
    <tr>
      <th id="T_b2150_level0_row14" class="row_heading level0 row14" >14</th>
      <td id="T_b2150_row14_col0" class="data row14 col0" >P90</td>
      <td id="T_b2150_row14_col1" class="data row14 col1" >3.9081</td>
      <td id="T_b2150_row14_col2" class="data row14 col2" >7.6793</td>
    </tr>
    <tr>
      <th id="T_b2150_level0_row15" class="row_heading level0 row15" >15</th>
      <td id="T_b2150_row15_col0" class="data row15 col0" >P95</td>
      <td id="T_b2150_row15_col1" class="data row15 col1" >5.2102</td>
      <td id="T_b2150_row15_col2" class="data row15 col2" >8.6919</td>
    </tr>
    <tr>
      <th id="T_b2150_level0_row16" class="row_heading level0 row16" >16</th>
      <td id="T_b2150_row16_col0" class="data row16 col0" >P99</td>
      <td id="T_b2150_row16_col1" class="data row16 col1" >8.5609</td>
      <td id="T_b2150_row16_col2" class="data row16 col2" >12.6554</td>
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


    
![png](DOR_USDJPY_Monthly_files/DOR_USDJPY_Monthly_16_0.png)
    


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


    
![png](DOR_USDJPY_Monthly_files/DOR_USDJPY_Monthly_18_0.png)
    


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


    
![png](DOR_USDJPY_Monthly_files/DOR_USDJPY_Monthly_20_0.png)
    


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


    
![png](DOR_USDJPY_Monthly_files/DOR_USDJPY_Monthly_22_0.png)
    


    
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
      <td>322.4636</td>
      <td>2039.8025</td>
      <td>0.2367</td>
    </tr>
    <tr>
      <th>Feb</th>
      <td>-0.3999</td>
      <td>3.7520</td>
      <td>-0.6107</td>
    </tr>
    <tr>
      <th>Mar</th>
      <td>0.3178</td>
      <td>3.0260</td>
      <td>0.2305</td>
    </tr>
    <tr>
      <th>Apr</th>
      <td>-0.0258</td>
      <td>3.0566</td>
      <td>-0.1228</td>
    </tr>
    <tr>
      <th>May</th>
      <td>-0.0126</td>
      <td>2.8112</td>
      <td>-0.1289</td>
    </tr>
    <tr>
      <th>Jun</th>
      <td>0.5627</td>
      <td>2.9487</td>
      <td>-0.0369</td>
    </tr>
    <tr>
      <th>Jul</th>
      <td>0.4905</td>
      <td>2.8795</td>
      <td>0.5906</td>
    </tr>
    <tr>
      <th>Aug</th>
      <td>0.0623</td>
      <td>2.3542</td>
      <td>-0.2171</td>
    </tr>
    <tr>
      <th>Sep</th>
      <td>0.2801</td>
      <td>4.2634</td>
      <td>-0.6508</td>
    </tr>
    <tr>
      <th>Oct</th>
      <td>-0.2753</td>
      <td>3.2333</td>
      <td>-0.0359</td>
    </tr>
    <tr>
      <th>Nov</th>
      <td>0.1960</td>
      <td>3.5819</td>
      <td>-0.0938</td>
    </tr>
    <tr>
      <th>Dec</th>
      <td>-0.1736</td>
      <td>2.6920</td>
      <td>0.0401</td>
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
      <td>4.8790</td>
      <td>1.8311</td>
      <td>4.8815</td>
    </tr>
    <tr>
      <th>Feb</th>
      <td>4.6761</td>
      <td>2.2669</td>
      <td>4.0778</td>
    </tr>
    <tr>
      <th>Mar</th>
      <td>5.5050</td>
      <td>2.4202</td>
      <td>4.7550</td>
    </tr>
    <tr>
      <th>Apr</th>
      <td>4.8401</td>
      <td>2.0911</td>
      <td>4.8185</td>
    </tr>
    <tr>
      <th>May</th>
      <td>4.8598</td>
      <td>2.2945</td>
      <td>4.6135</td>
    </tr>
    <tr>
      <th>Jun</th>
      <td>4.8222</td>
      <td>2.3585</td>
      <td>4.4532</td>
    </tr>
    <tr>
      <th>Jul</th>
      <td>4.6002</td>
      <td>1.5355</td>
      <td>4.4471</td>
    </tr>
    <tr>
      <th>Aug</th>
      <td>4.7403</td>
      <td>2.2494</td>
      <td>4.2327</td>
    </tr>
    <tr>
      <th>Sep</th>
      <td>4.4446</td>
      <td>1.7677</td>
      <td>3.9833</td>
    </tr>
    <tr>
      <th>Oct</th>
      <td>5.3267</td>
      <td>3.9911</td>
      <td>4.1487</td>
    </tr>
    <tr>
      <th>Nov</th>
      <td>4.5997</td>
      <td>2.3102</td>
      <td>3.9490</td>
    </tr>
    <tr>
      <th>Dec</th>
      <td>4.5402</td>
      <td>2.2260</td>
      <td>4.3876</td>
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


    
![png](DOR_USDJPY_Monthly_files/DOR_USDJPY_Monthly_24_0.png)
    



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
      <td>1.5200</td>
      <td>3.8384</td>
      <td>6.1407</td>
      <td>6.9336</td>
      <td>11</td>
    </tr>
    <tr>
      <th>1987</th>
      <td>1.6254</td>
      <td>4.5379</td>
      <td>6.1240</td>
      <td>5.7628</td>
      <td>12</td>
    </tr>
    <tr>
      <th>1988</th>
      <td>-0.0898</td>
      <td>3.4726</td>
      <td>4.8446</td>
      <td>4.3205</td>
      <td>12</td>
    </tr>
    <tr>
      <th>1989</th>
      <td>-0.7979</td>
      <td>3.5726</td>
      <td>5.4114</td>
      <td>5.6031</td>
      <td>12</td>
    </tr>
    <tr>
      <th>1990</th>
      <td>0.8737</td>
      <td>3.6496</td>
      <td>5.6640</td>
      <td>5.8846</td>
      <td>12</td>
    </tr>
    <tr>
      <th>1991</th>
      <td>0.3746</td>
      <td>2.6106</td>
      <td>4.2488</td>
      <td>4.0129</td>
      <td>12</td>
    </tr>
    <tr>
      <th>1992</th>
      <td>0.1033</td>
      <td>2.4583</td>
      <td>3.9993</td>
      <td>4.2070</td>
      <td>12</td>
    </tr>
    <tr>
      <th>1993</th>
      <td>1.2016</td>
      <td>2.6080</td>
      <td>5.0370</td>
      <td>4.7918</td>
      <td>12</td>
    </tr>
    <tr>
      <th>1994</th>
      <td>0.7462</td>
      <td>2.6262</td>
      <td>4.6617</td>
      <td>4.4057</td>
      <td>12</td>
    </tr>
    <tr>
      <th>1995</th>
      <td>-0.4860</td>
      <td>5.0195</td>
      <td>6.4261</td>
      <td>4.9616</td>
      <td>12</td>
    </tr>
    <tr>
      <th>1996</th>
      <td>-1.0156</td>
      <td>2.1851</td>
      <td>3.6719</td>
      <td>3.8371</td>
      <td>12</td>
    </tr>
    <tr>
      <th>1997</th>
      <td>-0.3188</td>
      <td>3.8521</td>
      <td>5.8724</td>
      <td>5.2774</td>
      <td>12</td>
    </tr>
    <tr>
      <th>1998</th>
      <td>0.9391</td>
      <td>6.8469</td>
      <td>8.6111</td>
      <td>7.6694</td>
      <td>12</td>
    </tr>
    <tr>
      <th>1999</th>
      <td>0.7135</td>
      <td>2.9690</td>
      <td>5.8562</td>
      <td>5.5625</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2000</th>
      <td>-0.6327</td>
      <td>3.2667</td>
      <td>4.5402</td>
      <td>4.3667</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2001</th>
      <td>-1.1315</td>
      <td>3.6669</td>
      <td>5.0069</td>
      <td>5.1382</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2002</th>
      <td>0.9910</td>
      <td>2.0731</td>
      <td>4.7281</td>
      <td>4.6899</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2003</th>
      <td>1.0681</td>
      <td>1.7800</td>
      <td>3.8105</td>
      <td>3.5901</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2004</th>
      <td>0.2088</td>
      <td>3.1350</td>
      <td>4.8718</td>
      <td>4.5974</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2005</th>
      <td>-1.0111</td>
      <td>2.0302</td>
      <td>3.8817</td>
      <td>3.7933</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2006</th>
      <td>-0.2234</td>
      <td>1.8830</td>
      <td>4.0622</td>
      <td>3.9052</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2007</th>
      <td>1.0962</td>
      <td>2.3276</td>
      <td>4.2026</td>
      <td>3.7211</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2008</th>
      <td>1.4539</td>
      <td>3.3049</td>
      <td>6.7364</td>
      <td>5.3951</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2009</th>
      <td>0.0408</td>
      <td>4.0167</td>
      <td>6.7967</td>
      <td>6.1838</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2010</th>
      <td>0.8302</td>
      <td>2.8892</td>
      <td>4.7965</td>
      <td>4.5736</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2011</th>
      <td>0.6285</td>
      <td>1.6896</td>
      <td>4.2928</td>
      <td>3.4042</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2012</th>
      <td>-1.4790</td>
      <td>3.1359</td>
      <td>3.9993</td>
      <td>3.5673</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2013</th>
      <td>-0.8553</td>
      <td>2.1873</td>
      <td>5.0026</td>
      <td>4.4697</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2014</th>
      <td>-1.1528</td>
      <td>2.2664</td>
      <td>3.5806</td>
      <td>2.7442</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2015</th>
      <td>-0.2518</td>
      <td>1.8806</td>
      <td>3.5641</td>
      <td>3.1023</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2016</th>
      <td>0.7239</td>
      <td>4.9320</td>
      <td>6.6641</td>
      <td>5.3578</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2017</th>
      <td>0.2789</td>
      <td>1.4564</td>
      <td>3.7286</td>
      <td>3.6312</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2018</th>
      <td>0.0425</td>
      <td>1.8618</td>
      <td>3.0860</td>
      <td>2.9428</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2019</th>
      <td>0.0517</td>
      <td>1.5105</td>
      <td>2.5558</td>
      <td>2.3800</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2020</th>
      <td>0.2846</td>
      <td>0.8414</td>
      <td>3.3342</td>
      <td>2.4531</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2021</th>
      <td>-0.7748</td>
      <td>1.5645</td>
      <td>2.5804</td>
      <td>2.3655</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2022</th>
      <td>-0.9235</td>
      <td>4.4828</td>
      <td>5.7436</td>
      <td>5.8457</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2023</th>
      <td>-0.9700</td>
      <td>3.0389</td>
      <td>4.9898</td>
      <td>5.1816</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2024</th>
      <td>-0.3900</td>
      <td>3.6297</td>
      <td>5.5445</td>
      <td>5.5711</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2025</th>
      <td>0.0562</td>
      <td>2.6948</td>
      <td>4.2190</td>
      <td>3.6639</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2026</th>
      <td>12900.7729</td>
      <td>NaN</td>
      <td>4.8378</td>
      <td>4.8378</td>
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


    
![png](DOR_USDJPY_Monthly_files/DOR_USDJPY_Monthly_26_0.png)
    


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

    Períodos más allá de ±2σ:  1  (esperado Normal: 22)
    Períodos más allá de ±3σ:  1  (esperado Normal: 1)
    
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
      <td>2026-01-31</td>
      <td>154.756</td>
      <td>12900.772875</td>
    </tr>
    <tr>
      <th>1</th>
      <td>1998-09-30</td>
      <td>136.450</td>
      <td>18.138528</td>
    </tr>
    <tr>
      <th>2</th>
      <td>1995-02-28</td>
      <td>96.670</td>
      <td>11.692663</td>
    </tr>
    <tr>
      <th>3</th>
      <td>1997-04-30</td>
      <td>127.100</td>
      <td>9.361556</td>
    </tr>
    <tr>
      <th>4</th>
      <td>1987-11-30</td>
      <td>132.400</td>
      <td>9.331131</td>
    </tr>
    <tr>
      <th>5</th>
      <td>1998-11-30</td>
      <td>122.930</td>
      <td>8.356104</td>
    </tr>
    <tr>
      <th>6</th>
      <td>2022-10-31</td>
      <td>148.733</td>
      <td>8.283645</td>
    </tr>
    <tr>
      <th>7</th>
      <td>2016-01-31</td>
      <td>121.348</td>
      <td>7.951250</td>
    </tr>
    <tr>
      <th>8</th>
      <td>2008-09-30</td>
      <td>106.010</td>
      <td>7.719509</td>
    </tr>
    <tr>
      <th>9</th>
      <td>2024-06-30</td>
      <td>160.922</td>
      <td>7.434607</td>
    </tr>
    <tr>
      <th>10</th>
      <td>2000-02-29</td>
      <td>110.160</td>
      <td>7.326578</td>
    </tr>
    <tr>
      <th>11</th>
      <td>2016-05-31</td>
      <td>110.633</td>
      <td>7.315867</td>
    </tr>
    <tr>
      <th>12</th>
      <td>1986-05-31</td>
      <td>174.700</td>
      <td>7.177914</td>
    </tr>
    <tr>
      <th>13</th>
      <td>1994-05-31</td>
      <td>104.750</td>
      <td>6.464072</td>
    </tr>
    <tr>
      <th>14</th>
      <td>1990-09-30</td>
      <td>138.450</td>
      <td>6.418140</td>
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
      <td>1995-07-31</td>
      <td>88.430</td>
      <td>-9.246716</td>
    </tr>
    <tr>
      <th>1</th>
      <td>2016-10-31</td>
      <td>104.824</td>
      <td>-8.595147</td>
    </tr>
    <tr>
      <th>2</th>
      <td>2009-01-31</td>
      <td>89.865</td>
      <td>-7.872345</td>
    </tr>
    <tr>
      <th>3</th>
      <td>2009-11-30</td>
      <td>86.275</td>
      <td>-7.233178</td>
    </tr>
    <tr>
      <th>4</th>
      <td>2001-02-28</td>
      <td>117.300</td>
      <td>-7.022828</td>
    </tr>
    <tr>
      <th>5</th>
      <td>1989-04-30</td>
      <td>133.150</td>
      <td>-6.822953</td>
    </tr>
    <tr>
      <th>6</th>
      <td>2022-03-31</td>
      <td>121.743</td>
      <td>-6.224581</td>
    </tr>
    <tr>
      <th>7</th>
      <td>2001-11-30</td>
      <td>123.440</td>
      <td>-6.200608</td>
    </tr>
    <tr>
      <th>8</th>
      <td>2012-01-31</td>
      <td>76.269</td>
      <td>-6.165108</td>
    </tr>
    <tr>
      <th>9</th>
      <td>1998-10-31</td>
      <td>115.500</td>
      <td>-6.044090</td>
    </tr>
    <tr>
      <th>10</th>
      <td>1988-05-31</td>
      <td>125.300</td>
      <td>-5.930931</td>
    </tr>
    <tr>
      <th>11</th>
      <td>2004-03-31</td>
      <td>103.984</td>
      <td>-5.903645</td>
    </tr>
    <tr>
      <th>12</th>
      <td>1990-02-28</td>
      <td>148.980</td>
      <td>-5.828066</td>
    </tr>
    <tr>
      <th>13</th>
      <td>1991-02-28</td>
      <td>133.000</td>
      <td>-5.740609</td>
    </tr>
    <tr>
      <th>14</th>
      <td>1997-10-31</td>
      <td>120.460</td>
      <td>-5.639981</td>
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
      <td>1998-10-31</td>
      <td>136.870</td>
      <td>111.580</td>
      <td>22.665352</td>
    </tr>
    <tr>
      <th>1</th>
      <td>2008-10-31</td>
      <td>106.525</td>
      <td>90.880</td>
      <td>17.215009</td>
    </tr>
    <tr>
      <th>2</th>
      <td>1997-05-31</td>
      <td>127.500</td>
      <td>111.950</td>
      <td>13.890130</td>
    </tr>
    <tr>
      <th>3</th>
      <td>2016-11-30</td>
      <td>114.824</td>
      <td>101.191</td>
      <td>13.472542</td>
    </tr>
    <tr>
      <th>4</th>
      <td>1995-08-31</td>
      <td>99.410</td>
      <td>87.770</td>
      <td>13.261935</td>
    </tr>
    <tr>
      <th>5</th>
      <td>1995-03-31</td>
      <td>96.970</td>
      <td>86.200</td>
      <td>12.494200</td>
    </tr>
    <tr>
      <th>6</th>
      <td>1990-10-31</td>
      <td>138.000</td>
      <td>123.150</td>
      <td>12.058465</td>
    </tr>
    <tr>
      <th>7</th>
      <td>2016-06-30</td>
      <td>110.830</td>
      <td>98.955</td>
      <td>12.000404</td>
    </tr>
    <tr>
      <th>8</th>
      <td>2009-02-28</td>
      <td>98.715</td>
      <td>88.590</td>
      <td>11.429055</td>
    </tr>
    <tr>
      <th>9</th>
      <td>1987-12-31</td>
      <td>134.000</td>
      <td>120.900</td>
      <td>10.835401</td>
    </tr>
    <tr>
      <th>10</th>
      <td>2020-03-31</td>
      <td>111.713</td>
      <td>101.180</td>
      <td>10.410160</td>
    </tr>
    <tr>
      <th>11</th>
      <td>1986-04-30</td>
      <td>183.350</td>
      <td>166.300</td>
      <td>10.252556</td>
    </tr>
    <tr>
      <th>12</th>
      <td>1999-02-28</td>
      <td>122.520</td>
      <td>111.340</td>
      <td>10.041315</td>
    </tr>
    <tr>
      <th>13</th>
      <td>1998-06-30</td>
      <td>146.780</td>
      <td>133.670</td>
      <td>9.807735</td>
    </tr>
    <tr>
      <th>14</th>
      <td>1988-01-31</td>
      <td>131.900</td>
      <td>120.300</td>
      <td>9.642560</td>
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


    
![png](DOR_USDJPY_Monthly_files/DOR_USDJPY_Monthly_30_0.png)
    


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
    ║  Período:  1986-02-28 → 2026-01-31
    ║  Total velas:  480
    ╠══════════════════════════════════════════════════════════════╣
    ║  Close-to-Close:  μ = +26.9572%  |  σ = 588.8417%
    ║    ±1σ range: [-561.88%, 615.80%]
    ║    ±2σ range: [-1150.73%, 1204.64%]
    ║    Kurtosis: 479.97  (>0 = fat tails)
    ║    Skew:     21.9080
    ╠══════════════════════════════════════════════════════════════╣
    ║  Low-to-High:  μ = 4.8195%  |  σ = 2.3428%
    ║    Median:  4.3570%
    ║    P90:     7.6793%
    ║    P95:     8.6919%
    ║    P99:     12.6554%
    ╚══════════════════════════════════════════════════════════════╝
    
