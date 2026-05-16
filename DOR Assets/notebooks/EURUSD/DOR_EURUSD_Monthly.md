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
DAILY_CSV    = '../../data/EURUSD/EURUSDDaily.csv'     # Ruta al CSV daily (fuente)
CSV_PATH     = '../../data/EURUSD/EURUSDMonthly.csv'   # Ruta al CSV monthly (destino)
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
# # --- Update daily CSV first ---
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

    
    Período: 2000-01-31 → 2026-01-31
    Registros: 313
    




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
      <td>2000-01-31</td>
      <td>1.0064</td>
      <td>1.0414</td>
      <td>0.9669</td>
      <td>0.9700</td>
      <td>0.559818</td>
      <td>7.705037</td>
    </tr>
    <tr>
      <th>1</th>
      <td>2000-02-29</td>
      <td>0.9706</td>
      <td>1.0087</td>
      <td>0.9403</td>
      <td>0.9646</td>
      <td>0.994660</td>
      <td>7.274274</td>
    </tr>
    <tr>
      <th>2</th>
      <td>2000-03-31</td>
      <td>0.9639</td>
      <td>0.9791</td>
      <td>0.9479</td>
      <td>0.9551</td>
      <td>4.794821</td>
      <td>3.291486</td>
    </tr>
    <tr>
      <th>3</th>
      <td>2000-04-30</td>
      <td>0.9561</td>
      <td>0.9750</td>
      <td>0.9033</td>
      <td>0.9114</td>
      <td>-2.711358</td>
      <td>7.937562</td>
    </tr>
    <tr>
      <th>4</th>
      <td>2000-05-31</td>
      <td>0.9119</td>
      <td>0.9410</td>
      <td>0.8845</td>
      <td>0.9368</td>
      <td>-1.513877</td>
      <td>6.387790</td>
    </tr>
    <tr>
      <th>5</th>
      <td>2000-06-30</td>
      <td>0.9369</td>
      <td>0.9700</td>
      <td>0.9286</td>
      <td>0.9512</td>
      <td>2.665947</td>
      <td>4.458324</td>
    </tr>
    <tr>
      <th>6</th>
      <td>2000-07-31</td>
      <td>0.9521</td>
      <td>0.9597</td>
      <td>0.9194</td>
      <td>0.9265</td>
      <td>4.288609</td>
      <td>4.383293</td>
    </tr>
    <tr>
      <th>7</th>
      <td>2000-08-31</td>
      <td>0.9265</td>
      <td>0.9291</td>
      <td>0.8843</td>
      <td>0.8884</td>
      <td>0.531855</td>
      <td>5.066154</td>
    </tr>
    <tr>
      <th>8</th>
      <td>2000-09-30</td>
      <td>0.8885</td>
      <td>0.9015</td>
      <td>0.8440</td>
      <td>0.8837</td>
      <td>4.160773</td>
      <td>6.812796</td>
    </tr>
    <tr>
      <th>9</th>
      <td>2000-10-31</td>
      <td>0.8838</td>
      <td>0.8857</td>
      <td>0.8229</td>
      <td>0.8484</td>
      <td>-2.739883</td>
      <td>7.631547</td>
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
<table id="T_2ffcc">
  <thead>
    <tr>
      <th class="blank level0" >&nbsp;</th>
      <th id="T_2ffcc_level0_col0" class="col_heading level0 col0" >Close-to-Close (returns)</th>
      <th id="T_2ffcc_level0_col1" class="col_heading level0 col1" >Low-to-High (returns)</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th id="T_2ffcc_level0_row0" class="row_heading level0 row0" >Mean</th>
      <td id="T_2ffcc_row0_col0" class="data row0 col0" >-0.0286</td>
      <td id="T_2ffcc_row0_col1" class="data row0 col1" >4.2046</td>
    </tr>
    <tr>
      <th id="T_2ffcc_level0_row1" class="row_heading level0 row1" >Standard Error</th>
      <td id="T_2ffcc_row1_col0" class="data row1 col0" >0.1529</td>
      <td id="T_2ffcc_row1_col1" class="data row1 col1" >0.1132</td>
    </tr>
    <tr>
      <th id="T_2ffcc_level0_row2" class="row_heading level0 row2" >Median</th>
      <td id="T_2ffcc_row2_col0" class="data row2 col0" >-0.0675</td>
      <td id="T_2ffcc_row2_col1" class="data row2 col1" >3.7664</td>
    </tr>
    <tr>
      <th id="T_2ffcc_level0_row3" class="row_heading level0 row3" >Mode</th>
      <td id="T_2ffcc_row3_col0" class="data row3 col0" >0.8000</td>
      <td id="T_2ffcc_row3_col1" class="data row3 col1" >3.5000</td>
    </tr>
    <tr>
      <th id="T_2ffcc_level0_row4" class="row_heading level0 row4" >Standard Deviation</th>
      <td id="T_2ffcc_row4_col0" class="data row4 col0" >2.7045</td>
      <td id="T_2ffcc_row4_col1" class="data row4 col1" >2.0033</td>
    </tr>
    <tr>
      <th id="T_2ffcc_level0_row5" class="row_heading level0 row5" >Sample Variance</th>
      <td id="T_2ffcc_row5_col0" class="data row5 col0" >7.3144</td>
      <td id="T_2ffcc_row5_col1" class="data row5 col1" >4.0131</td>
    </tr>
    <tr>
      <th id="T_2ffcc_level0_row6" class="row_heading level0 row6" >Kurtosis</th>
      <td id="T_2ffcc_row6_col0" class="data row6 col0" >1.5418</td>
      <td id="T_2ffcc_row6_col1" class="data row6 col1" >7.5950</td>
    </tr>
    <tr>
      <th id="T_2ffcc_level0_row7" class="row_heading level0 row7" >Skew</th>
      <td id="T_2ffcc_row7_col0" class="data row7 col0" >0.3037</td>
      <td id="T_2ffcc_row7_col1" class="data row7 col1" >1.9879</td>
    </tr>
    <tr>
      <th id="T_2ffcc_level0_row8" class="row_heading level0 row8" >Range</th>
      <td id="T_2ffcc_row8_col0" class="data row8 col0" >20.2545</td>
      <td id="T_2ffcc_row8_col1" class="data row8 col1" >15.7476</td>
    </tr>
    <tr>
      <th id="T_2ffcc_level0_row9" class="row_heading level0 row9" >Min</th>
      <td id="T_2ffcc_row9_col0" class="data row9 col0" >-9.3527</td>
      <td id="T_2ffcc_row9_col1" class="data row9 col1" >1.3334</td>
    </tr>
    <tr>
      <th id="T_2ffcc_level0_row10" class="row_heading level0 row10" >Max</th>
      <td id="T_2ffcc_row10_col0" class="data row10 col0" >10.9018</td>
      <td id="T_2ffcc_row10_col1" class="data row10 col1" >17.0810</td>
    </tr>
    <tr>
      <th id="T_2ffcc_level0_row11" class="row_heading level0 row11" >Sum</th>
      <td id="T_2ffcc_row11_col0" class="data row11 col0" >-8.9625</td>
      <td id="T_2ffcc_row11_col1" class="data row11 col1" >1,316.0269</td>
    </tr>
    <tr>
      <th id="T_2ffcc_level0_row12" class="row_heading level0 row12" >Count</th>
      <td id="T_2ffcc_row12_col0" class="data row12 col0" >313.0000</td>
      <td id="T_2ffcc_row12_col1" class="data row12 col1" >313.0000</td>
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


    
![png](DOR_EURUSD_Monthly_files/DOR_EURUSD_Monthly_8_0.png)
    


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
      <td>0.319489</td>
      <td>0.319489</td>
    </tr>
    <tr>
      <th>1</th>
      <td>[-9.0, -8.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>0.319489</td>
    </tr>
    <tr>
      <th>2</th>
      <td>[-8.0, -7.0)</td>
      <td>2</td>
      <td>0.638978</td>
      <td>0.958466</td>
    </tr>
    <tr>
      <th>3</th>
      <td>[-7.0, -6.0)</td>
      <td>2</td>
      <td>0.638978</td>
      <td>1.597444</td>
    </tr>
    <tr>
      <th>4</th>
      <td>[-6.0, -5.0)</td>
      <td>5</td>
      <td>1.597444</td>
      <td>3.194888</td>
    </tr>
    <tr>
      <th>5</th>
      <td>[-5.0, -4.0)</td>
      <td>9</td>
      <td>2.875399</td>
      <td>6.070288</td>
    </tr>
    <tr>
      <th>6</th>
      <td>[-4.0, -3.0)</td>
      <td>15</td>
      <td>4.792332</td>
      <td>10.862620</td>
    </tr>
    <tr>
      <th>7</th>
      <td>[-3.0, -2.0)</td>
      <td>35</td>
      <td>11.182109</td>
      <td>22.044728</td>
    </tr>
    <tr>
      <th>8</th>
      <td>[-2.0, -1.0)</td>
      <td>38</td>
      <td>12.140575</td>
      <td>34.185304</td>
    </tr>
    <tr>
      <th>9</th>
      <td>[-1.0, 0.0)</td>
      <td>55</td>
      <td>17.571885</td>
      <td>51.757188</td>
    </tr>
    <tr>
      <th>10</th>
      <td>[0.0, 1.0)</td>
      <td>54</td>
      <td>17.252396</td>
      <td>69.009585</td>
    </tr>
    <tr>
      <th>11</th>
      <td>[1.0, 2.0)</td>
      <td>38</td>
      <td>12.140575</td>
      <td>81.150160</td>
    </tr>
    <tr>
      <th>12</th>
      <td>[2.0, 3.0)</td>
      <td>27</td>
      <td>8.626198</td>
      <td>89.776358</td>
    </tr>
    <tr>
      <th>13</th>
      <td>[3.0, 4.0)</td>
      <td>12</td>
      <td>3.833866</td>
      <td>93.610224</td>
    </tr>
    <tr>
      <th>14</th>
      <td>[4.0, 5.0)</td>
      <td>9</td>
      <td>2.875399</td>
      <td>96.485623</td>
    </tr>
    <tr>
      <th>15</th>
      <td>[5.0, 6.0)</td>
      <td>3</td>
      <td>0.958466</td>
      <td>97.444089</td>
    </tr>
    <tr>
      <th>16</th>
      <td>[6.0, 7.0)</td>
      <td>1</td>
      <td>0.319489</td>
      <td>97.763578</td>
    </tr>
    <tr>
      <th>17</th>
      <td>[7.0, 8.0)</td>
      <td>4</td>
      <td>1.277955</td>
      <td>99.041534</td>
    </tr>
    <tr>
      <th>18</th>
      <td>[8.0, 9.0)</td>
      <td>2</td>
      <td>0.638978</td>
      <td>99.680511</td>
    </tr>
    <tr>
      <th>19</th>
      <td>[9.0, 10.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.680511</td>
    </tr>
    <tr>
      <th>20</th>
      <td>[10.0, 11.0)</td>
      <td>1</td>
      <td>0.319489</td>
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
      <td>[1.0, 2.0)</td>
      <td>21</td>
      <td>6.709265</td>
      <td>6.709265</td>
    </tr>
    <tr>
      <th>1</th>
      <td>[2.0, 3.0)</td>
      <td>75</td>
      <td>23.961661</td>
      <td>30.670927</td>
    </tr>
    <tr>
      <th>2</th>
      <td>[3.0, 4.0)</td>
      <td>80</td>
      <td>25.559105</td>
      <td>56.230032</td>
    </tr>
    <tr>
      <th>3</th>
      <td>[4.0, 5.0)</td>
      <td>52</td>
      <td>16.613419</td>
      <td>72.843450</td>
    </tr>
    <tr>
      <th>4</th>
      <td>[5.0, 6.0)</td>
      <td>45</td>
      <td>14.376997</td>
      <td>87.220447</td>
    </tr>
    <tr>
      <th>5</th>
      <td>[6.0, 7.0)</td>
      <td>9</td>
      <td>2.875399</td>
      <td>90.095847</td>
    </tr>
    <tr>
      <th>6</th>
      <td>[7.0, 8.0)</td>
      <td>19</td>
      <td>6.070288</td>
      <td>96.166134</td>
    </tr>
    <tr>
      <th>7</th>
      <td>[8.0, 9.0)</td>
      <td>4</td>
      <td>1.277955</td>
      <td>97.444089</td>
    </tr>
    <tr>
      <th>8</th>
      <td>[9.0, 10.0)</td>
      <td>2</td>
      <td>0.638978</td>
      <td>98.083067</td>
    </tr>
    <tr>
      <th>9</th>
      <td>[10.0, 11.0)</td>
      <td>4</td>
      <td>1.277955</td>
      <td>99.361022</td>
    </tr>
    <tr>
      <th>10</th>
      <td>[11.0, 12.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.361022</td>
    </tr>
    <tr>
      <th>11</th>
      <td>[12.0, 13.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.361022</td>
    </tr>
    <tr>
      <th>12</th>
      <td>[13.0, 14.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.361022</td>
    </tr>
    <tr>
      <th>13</th>
      <td>[14.0, 15.0)</td>
      <td>1</td>
      <td>0.319489</td>
      <td>99.680511</td>
    </tr>
    <tr>
      <th>14</th>
      <td>[15.0, 16.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.680511</td>
    </tr>
    <tr>
      <th>15</th>
      <td>[16.0, 17.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.680511</td>
    </tr>
    <tr>
      <th>16</th>
      <td>[17.0, 18.0)</td>
      <td>1</td>
      <td>0.319489</td>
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
      <td>-1.3809</td>
      <td>1.3236</td>
      <td>135</td>
      <td>43.13</td>
      <td>38.29</td>
      <td>4.84</td>
    </tr>
    <tr>
      <th>1</th>
      <td>±1.0σ</td>
      <td>-2.7331</td>
      <td>2.6759</td>
      <td>235</td>
      <td>75.08</td>
      <td>68.27</td>
      <td>6.81</td>
    </tr>
    <tr>
      <th>2</th>
      <td>±1.5σ</td>
      <td>-4.0854</td>
      <td>4.0281</td>
      <td>274</td>
      <td>87.54</td>
      <td>86.64</td>
      <td>0.90</td>
    </tr>
    <tr>
      <th>3</th>
      <td>±2.0σ</td>
      <td>-5.4377</td>
      <td>5.3804</td>
      <td>297</td>
      <td>94.89</td>
      <td>95.45</td>
      <td>-0.56</td>
    </tr>
    <tr>
      <th>4</th>
      <td>±2.5σ</td>
      <td>-6.7899</td>
      <td>6.7327</td>
      <td>303</td>
      <td>96.81</td>
      <td>98.76</td>
      <td>-1.95</td>
    </tr>
    <tr>
      <th>5</th>
      <td>±3.0σ</td>
      <td>-8.1422</td>
      <td>8.0849</td>
      <td>309</td>
      <td>98.72</td>
      <td>99.73</td>
      <td>-1.01</td>
    </tr>
    <tr>
      <th>6</th>
      <td>±3.5σ</td>
      <td>-9.4944</td>
      <td>9.4372</td>
      <td>312</td>
      <td>99.68</td>
      <td>99.95</td>
      <td>-0.27</td>
    </tr>
    <tr>
      <th>7</th>
      <td>±4.0σ</td>
      <td>-10.8467</td>
      <td>10.7894</td>
      <td>312</td>
      <td>99.68</td>
      <td>99.99</td>
      <td>-0.31</td>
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
      <td>3.2029</td>
      <td>5.2062</td>
      <td>131</td>
      <td>41.85</td>
      <td>38.29</td>
      <td>3.56</td>
    </tr>
    <tr>
      <th>1</th>
      <td>±1.0σ</td>
      <td>2.2013</td>
      <td>6.2078</td>
      <td>244</td>
      <td>77.96</td>
      <td>68.27</td>
      <td>9.69</td>
    </tr>
    <tr>
      <th>2</th>
      <td>±1.5σ</td>
      <td>1.1996</td>
      <td>7.2095</td>
      <td>285</td>
      <td>91.05</td>
      <td>86.64</td>
      <td>4.42</td>
    </tr>
    <tr>
      <th>3</th>
      <td>±2.0σ</td>
      <td>0.1980</td>
      <td>8.2111</td>
      <td>302</td>
      <td>96.49</td>
      <td>95.45</td>
      <td>1.04</td>
    </tr>
    <tr>
      <th>4</th>
      <td>±2.5σ</td>
      <td>-0.8036</td>
      <td>9.2128</td>
      <td>307</td>
      <td>98.08</td>
      <td>98.76</td>
      <td>-0.67</td>
    </tr>
    <tr>
      <th>5</th>
      <td>±3.0σ</td>
      <td>-1.8053</td>
      <td>10.2144</td>
      <td>309</td>
      <td>98.72</td>
      <td>99.73</td>
      <td>-1.01</td>
    </tr>
    <tr>
      <th>6</th>
      <td>±3.5σ</td>
      <td>-2.8069</td>
      <td>11.2160</td>
      <td>311</td>
      <td>99.36</td>
      <td>99.95</td>
      <td>-0.59</td>
    </tr>
    <tr>
      <th>7</th>
      <td>±4.0σ</td>
      <td>-3.8086</td>
      <td>12.2177</td>
      <td>311</td>
      <td>99.36</td>
      <td>99.99</td>
      <td>-0.63</td>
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


    
![png](DOR_EURUSD_Monthly_files/DOR_EURUSD_Monthly_13_0.png)
    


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
<table id="T_1a344">
  <thead>
    <tr>
      <th class="blank level0" >&nbsp;</th>
      <th id="T_1a344_level0_col0" class="col_heading level0 col0" >Percentile</th>
      <th id="T_1a344_level0_col1" class="col_heading level0 col1" >Close-to-Close (%)</th>
      <th id="T_1a344_level0_col2" class="col_heading level0 col2" >Low-to-High (%)</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th id="T_1a344_level0_row0" class="row_heading level0 row0" >0</th>
      <td id="T_1a344_row0_col0" class="data row0 col0" >P1</td>
      <td id="T_1a344_row0_col1" class="data row0 col1" >-6.2733</td>
      <td id="T_1a344_row0_col2" class="data row0 col2" >1.4583</td>
    </tr>
    <tr>
      <th id="T_1a344_level0_row1" class="row_heading level0 row1" >1</th>
      <td id="T_1a344_row1_col0" class="data row1 col0" >P5</td>
      <td id="T_1a344_row1_col1" class="data row1 col1" >-4.3632</td>
      <td id="T_1a344_row1_col2" class="data row1 col2" >1.9388</td>
    </tr>
    <tr>
      <th id="T_1a344_level0_row2" class="row_heading level0 row2" >2</th>
      <td id="T_1a344_row2_col0" class="data row2 col0" >P10</td>
      <td id="T_1a344_row2_col1" class="data row2 col1" >-3.1026</td>
      <td id="T_1a344_row2_col2" class="data row2 col2" >2.2335</td>
    </tr>
    <tr>
      <th id="T_1a344_level0_row3" class="row_heading level0 row3" >3</th>
      <td id="T_1a344_row3_col0" class="data row3 col0" >P15</td>
      <td id="T_1a344_row3_col1" class="data row3 col1" >-2.4515</td>
      <td id="T_1a344_row3_col2" class="data row3 col2" >2.4519</td>
    </tr>
    <tr>
      <th id="T_1a344_level0_row4" class="row_heading level0 row4" >4</th>
      <td id="T_1a344_row4_col0" class="data row4 col0" >P20</td>
      <td id="T_1a344_row4_col1" class="data row4 col1" >-2.1502</td>
      <td id="T_1a344_row4_col2" class="data row4 col2" >2.6561</td>
    </tr>
    <tr>
      <th id="T_1a344_level0_row5" class="row_heading level0 row5" >5</th>
      <td id="T_1a344_row5_col0" class="data row5 col0" >P25</td>
      <td id="T_1a344_row5_col1" class="data row5 col1" >-1.6928</td>
      <td id="T_1a344_row5_col2" class="data row5 col2" >2.8457</td>
    </tr>
    <tr>
      <th id="T_1a344_level0_row6" class="row_heading level0 row6" >6</th>
      <td id="T_1a344_row6_col0" class="data row6 col0" >P30</td>
      <td id="T_1a344_row6_col1" class="data row6 col1" >-1.3306</td>
      <td id="T_1a344_row6_col2" class="data row6 col2" >2.9914</td>
    </tr>
    <tr>
      <th id="T_1a344_level0_row7" class="row_heading level0 row7" >7</th>
      <td id="T_1a344_row7_col0" class="data row7 col0" >P40</td>
      <td id="T_1a344_row7_col1" class="data row7 col1" >-0.5663</td>
      <td id="T_1a344_row7_col2" class="data row7 col2" >3.3928</td>
    </tr>
    <tr>
      <th id="T_1a344_level0_row8" class="row_heading level0 row8" >8</th>
      <td id="T_1a344_row8_col0" class="data row8 col0" >P50</td>
      <td id="T_1a344_row8_col1" class="data row8 col1" >-0.0675</td>
      <td id="T_1a344_row8_col2" class="data row8 col2" >3.7664</td>
    </tr>
    <tr>
      <th id="T_1a344_level0_row9" class="row_heading level0 row9" >9</th>
      <td id="T_1a344_row9_col0" class="data row9 col0" >P60</td>
      <td id="T_1a344_row9_col1" class="data row9 col1" >0.4840</td>
      <td id="T_1a344_row9_col2" class="data row9 col2" >4.2677</td>
    </tr>
    <tr>
      <th id="T_1a344_level0_row10" class="row_heading level0 row10" >10</th>
      <td id="T_1a344_row10_col0" class="data row10 col0" >P70</td>
      <td id="T_1a344_row10_col1" class="data row10 col1" >1.1053</td>
      <td id="T_1a344_row10_col2" class="data row10 col2" >4.7509</td>
    </tr>
    <tr>
      <th id="T_1a344_level0_row11" class="row_heading level0 row11" >11</th>
      <td id="T_1a344_row11_col0" class="data row11 col0" >P75</td>
      <td id="T_1a344_row11_col1" class="data row11 col1" >1.4733</td>
      <td id="T_1a344_row11_col2" class="data row11 col2" >5.0662</td>
    </tr>
    <tr>
      <th id="T_1a344_level0_row12" class="row_heading level0 row12" >12</th>
      <td id="T_1a344_row12_col0" class="data row12 col0" >P80</td>
      <td id="T_1a344_row12_col1" class="data row12 col1" >1.9627</td>
      <td id="T_1a344_row12_col2" class="data row12 col2" >5.3497</td>
    </tr>
    <tr>
      <th id="T_1a344_level0_row13" class="row_heading level0 row13" >13</th>
      <td id="T_1a344_row13_col0" class="data row13 col0" >P85</td>
      <td id="T_1a344_row13_col1" class="data row13 col1" >2.4417</td>
      <td id="T_1a344_row13_col2" class="data row13 col2" >5.7820</td>
    </tr>
    <tr>
      <th id="T_1a344_level0_row14" class="row_heading level0 row14" >14</th>
      <td id="T_1a344_row14_col0" class="data row14 col0" >P90</td>
      <td id="T_1a344_row14_col1" class="data row14 col1" >3.0089</td>
      <td id="T_1a344_row14_col2" class="data row14 col2" >6.9463</td>
    </tr>
    <tr>
      <th id="T_1a344_level0_row15" class="row_heading level0 row15" >15</th>
      <td id="T_1a344_row15_col0" class="data row15 col0" >P95</td>
      <td id="T_1a344_row15_col1" class="data row15 col1" >4.2214</td>
      <td id="T_1a344_row15_col2" class="data row15 col2" >7.6855</td>
    </tr>
    <tr>
      <th id="T_1a344_level0_row16" class="row_heading level0 row16" >16</th>
      <td id="T_1a344_row16_col0" class="data row16 col0" >P99</td>
      <td id="T_1a344_row16_col1" class="data row16 col1" >7.4903</td>
      <td id="T_1a344_row16_col2" class="data row16 col2" >10.2354</td>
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


    
![png](DOR_EURUSD_Monthly_files/DOR_EURUSD_Monthly_16_0.png)
    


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


    
![png](DOR_EURUSD_Monthly_files/DOR_EURUSD_Monthly_18_0.png)
    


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


    
![png](DOR_EURUSD_Monthly_files/DOR_EURUSD_Monthly_20_0.png)
    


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


    
![png](DOR_EURUSD_Monthly_files/DOR_EURUSD_Monthly_22_0.png)
    


    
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
      <td>0.2768</td>
      <td>1.5525</td>
      <td>0.1347</td>
    </tr>
    <tr>
      <th>Feb</th>
      <td>-0.1083</td>
      <td>2.4985</td>
      <td>0.0543</td>
    </tr>
    <tr>
      <th>Mar</th>
      <td>-0.6271</td>
      <td>2.6540</td>
      <td>-0.6524</td>
    </tr>
    <tr>
      <th>Apr</th>
      <td>0.5242</td>
      <td>3.6027</td>
      <td>0.4514</td>
    </tr>
    <tr>
      <th>May</th>
      <td>-0.5081</td>
      <td>1.8949</td>
      <td>-0.3870</td>
    </tr>
    <tr>
      <th>Jun</th>
      <td>0.0467</td>
      <td>2.4510</td>
      <td>0.0654</td>
    </tr>
    <tr>
      <th>Jul</th>
      <td>0.1700</td>
      <td>2.1993</td>
      <td>0.0151</td>
    </tr>
    <tr>
      <th>Aug</th>
      <td>0.0867</td>
      <td>3.0747</td>
      <td>0.3003</td>
    </tr>
    <tr>
      <th>Sep</th>
      <td>0.5534</td>
      <td>2.7932</td>
      <td>0.3977</td>
    </tr>
    <tr>
      <th>Oct</th>
      <td>-0.1076</td>
      <td>2.9059</td>
      <td>-0.1188</td>
    </tr>
    <tr>
      <th>Nov</th>
      <td>-1.2538</td>
      <td>3.1252</td>
      <td>-1.2533</td>
    </tr>
    <tr>
      <th>Dec</th>
      <td>0.5918</td>
      <td>3.0318</td>
      <td>0.3998</td>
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
      <td>4.6629</td>
      <td>2.0278</td>
      <td>4.5637</td>
    </tr>
    <tr>
      <th>Feb</th>
      <td>3.7182</td>
      <td>1.2553</td>
      <td>3.2156</td>
    </tr>
    <tr>
      <th>Mar</th>
      <td>4.3308</td>
      <td>2.0342</td>
      <td>3.9256</td>
    </tr>
    <tr>
      <th>Apr</th>
      <td>4.1454</td>
      <td>1.7066</td>
      <td>3.6686</td>
    </tr>
    <tr>
      <th>May</th>
      <td>4.7478</td>
      <td>2.0779</td>
      <td>4.3754</td>
    </tr>
    <tr>
      <th>Jun</th>
      <td>3.6914</td>
      <td>1.1788</td>
      <td>3.5487</td>
    </tr>
    <tr>
      <th>Jul</th>
      <td>3.9606</td>
      <td>1.4782</td>
      <td>3.8417</td>
    </tr>
    <tr>
      <th>Aug</th>
      <td>3.8378</td>
      <td>1.6078</td>
      <td>3.4824</td>
    </tr>
    <tr>
      <th>Sep</th>
      <td>4.5152</td>
      <td>2.0784</td>
      <td>3.8498</td>
    </tr>
    <tr>
      <th>Oct</th>
      <td>4.0179</td>
      <td>2.7534</td>
      <td>3.0310</td>
    </tr>
    <tr>
      <th>Nov</th>
      <td>4.4251</td>
      <td>1.9701</td>
      <td>4.1540</td>
    </tr>
    <tr>
      <th>Dec</th>
      <td>4.3840</td>
      <td>3.0701</td>
      <td>3.6334</td>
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


    
![png](DOR_EURUSD_Monthly_files/DOR_EURUSD_Monthly_24_0.png)
    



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
      <th>2000</th>
      <td>0.3478</td>
      <td>3.5376</td>
      <td>6.1862</td>
      <td>6.6003</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2001</th>
      <td>0.7678</td>
      <td>2.8883</td>
      <td>5.0910</td>
      <td>4.9840</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2002</th>
      <td>-1.8473</td>
      <td>2.2001</td>
      <td>4.2854</td>
      <td>3.8884</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2003</th>
      <td>-1.1695</td>
      <td>3.1788</td>
      <td>5.4094</td>
      <td>5.5022</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2004</th>
      <td>-0.3484</td>
      <td>2.3521</td>
      <td>4.2840</td>
      <td>4.2418</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2005</th>
      <td>0.6165</td>
      <td>1.9907</td>
      <td>3.9238</td>
      <td>3.5994</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2006</th>
      <td>-0.5638</td>
      <td>1.8369</td>
      <td>3.2644</td>
      <td>3.1161</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2007</th>
      <td>-1.0850</td>
      <td>1.4873</td>
      <td>3.1313</td>
      <td>2.9843</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2008</th>
      <td>1.3774</td>
      <td>5.5547</td>
      <td>6.7081</td>
      <td>5.2848</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2009</th>
      <td>-0.6123</td>
      <td>3.0073</td>
      <td>5.5989</td>
      <td>4.6741</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2010</th>
      <td>0.2000</td>
      <td>4.7665</td>
      <td>6.0748</td>
      <td>5.1203</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2011</th>
      <td>0.4478</td>
      <td>3.3246</td>
      <td>5.5045</td>
      <td>5.3100</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2012</th>
      <td>-0.2978</td>
      <td>2.8570</td>
      <td>4.1339</td>
      <td>3.8230</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2013</th>
      <td>0.0984</td>
      <td>2.0510</td>
      <td>3.4839</td>
      <td>3.5155</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2014</th>
      <td>1.5209</td>
      <td>2.4628</td>
      <td>2.6257</td>
      <td>2.4673</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2015</th>
      <td>0.3785</td>
      <td>2.6159</td>
      <td>5.6874</td>
      <td>5.2990</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2016</th>
      <td>0.0418</td>
      <td>2.2341</td>
      <td>3.9832</td>
      <td>4.1469</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2017</th>
      <td>-1.1395</td>
      <td>1.8422</td>
      <td>3.5316</td>
      <td>3.5110</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2018</th>
      <td>0.6884</td>
      <td>1.4348</td>
      <td>3.1097</td>
      <td>2.9120</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2019</th>
      <td>0.2717</td>
      <td>1.4572</td>
      <td>2.2394</td>
      <td>2.2604</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2020</th>
      <td>-0.7204</td>
      <td>1.8277</td>
      <td>3.6089</td>
      <td>3.0366</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2021</th>
      <td>0.6540</td>
      <td>1.7472</td>
      <td>2.5868</td>
      <td>2.4452</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2022</th>
      <td>0.3149</td>
      <td>2.8125</td>
      <td>4.8035</td>
      <td>4.4768</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2023</th>
      <td>0.0653</td>
      <td>2.1784</td>
      <td>3.7478</td>
      <td>3.9062</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2024</th>
      <td>0.3615</td>
      <td>1.5822</td>
      <td>2.8152</td>
      <td>2.3290</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2025</th>
      <td>-1.0885</td>
      <td>2.2875</td>
      <td>3.4869</td>
      <td>3.1561</td>
      <td>12</td>
    </tr>
    <tr>
      <th>2026</th>
      <td>-0.3247</td>
      <td>NaN</td>
      <td>4.3575</td>
      <td>4.3575</td>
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


    
![png](DOR_EURUSD_Monthly_files/DOR_EURUSD_Monthly_26_0.png)
    


    Shapiro-Wilk p-value — C2C: 0.000663  |  L2H: 0.000000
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

    Períodos más allá de ±2σ:  16  (esperado Normal: 14)
    Períodos más allá de ±3σ:  4  (esperado Normal: 1)
    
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
      <td>2008-09-30</td>
      <td>1.41178</td>
      <td>10.901807</td>
    </tr>
    <tr>
      <th>1</th>
      <td>2008-12-31</td>
      <td>1.39746</td>
      <td>8.983287</td>
    </tr>
    <tr>
      <th>2</th>
      <td>2010-04-30</td>
      <td>1.32890</td>
      <td>8.303926</td>
    </tr>
    <tr>
      <th>3</th>
      <td>2010-10-31</td>
      <td>1.39717</td>
      <td>7.513486</td>
    </tr>
    <tr>
      <th>4</th>
      <td>2011-08-31</td>
      <td>1.43634</td>
      <td>7.320098</td>
    </tr>
    <tr>
      <th>5</th>
      <td>2014-12-31</td>
      <td>1.20976</td>
      <td>7.200709</td>
    </tr>
    <tr>
      <th>6</th>
      <td>2012-04-30</td>
      <td>1.32387</td>
      <td>7.092761</td>
    </tr>
    <tr>
      <th>7</th>
      <td>2008-07-31</td>
      <td>1.55812</td>
      <td>6.018358</td>
    </tr>
    <tr>
      <th>8</th>
      <td>2001-04-30</td>
      <td>0.88900</td>
      <td>5.256926</td>
    </tr>
    <tr>
      <th>9</th>
      <td>2001-02-28</td>
      <td>0.92350</td>
      <td>5.230173</td>
    </tr>
    <tr>
      <th>10</th>
      <td>2022-03-31</td>
      <td>1.10726</td>
      <td>5.044161</td>
    </tr>
    <tr>
      <th>11</th>
      <td>2009-11-30</td>
      <td>1.50343</td>
      <td>4.927312</td>
    </tr>
    <tr>
      <th>12</th>
      <td>2000-03-31</td>
      <td>0.95510</td>
      <td>4.794821</td>
    </tr>
    <tr>
      <th>13</th>
      <td>2005-04-30</td>
      <td>1.28696</td>
      <td>4.632596</td>
    </tr>
    <tr>
      <th>14</th>
      <td>2000-07-31</td>
      <td>0.92650</td>
      <td>4.288609</td>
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
      <td>2008-11-30</td>
      <td>1.26676</td>
      <td>-9.352683</td>
    </tr>
    <tr>
      <th>1</th>
      <td>2000-11-30</td>
      <td>0.87230</td>
      <td>-7.369651</td>
    </tr>
    <tr>
      <th>2</th>
      <td>2010-08-31</td>
      <td>1.26722</td>
      <td>-7.023735</td>
    </tr>
    <tr>
      <th>3</th>
      <td>2010-06-30</td>
      <td>1.22270</td>
      <td>-6.297179</td>
    </tr>
    <tr>
      <th>4</th>
      <td>2009-04-30</td>
      <td>1.32440</td>
      <td>-6.098227</td>
    </tr>
    <tr>
      <th>5</th>
      <td>2003-08-31</td>
      <td>1.09887</td>
      <td>-5.868697</td>
    </tr>
    <tr>
      <th>6</th>
      <td>2002-05-31</td>
      <td>0.93370</td>
      <td>-5.743994</td>
    </tr>
    <tr>
      <th>7</th>
      <td>2003-04-30</td>
      <td>1.11070</td>
      <td>-5.725077</td>
    </tr>
    <tr>
      <th>8</th>
      <td>2002-11-30</td>
      <td>0.99480</td>
      <td>-5.175865</td>
    </tr>
    <tr>
      <th>9</th>
      <td>2022-10-31</td>
      <td>0.98856</td>
      <td>-5.154995</td>
    </tr>
    <tr>
      <th>10</th>
      <td>2020-06-30</td>
      <td>1.12335</td>
      <td>-4.601157</td>
    </tr>
    <tr>
      <th>11</th>
      <td>2003-11-30</td>
      <td>1.20270</td>
      <td>-4.502144</td>
    </tr>
    <tr>
      <th>12</th>
      <td>2007-08-31</td>
      <td>1.36284</td>
      <td>-4.476733</td>
    </tr>
    <tr>
      <th>13</th>
      <td>2025-03-31</td>
      <td>1.08173</td>
      <td>-4.456849</td>
    </tr>
    <tr>
      <th>14</th>
      <td>2009-02-28</td>
      <td>1.26677</td>
      <td>-4.437990</td>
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
      <td>2008-12-31</td>
      <td>1.46925</td>
      <td>1.25490</td>
      <td>17.081042</td>
    </tr>
    <tr>
      <th>1</th>
      <td>2008-10-31</td>
      <td>1.41740</td>
      <td>1.23290</td>
      <td>14.964717</td>
    </tr>
    <tr>
      <th>2</th>
      <td>2009-03-31</td>
      <td>1.37375</td>
      <td>1.24560</td>
      <td>10.288215</td>
    </tr>
    <tr>
      <th>3</th>
      <td>2009-01-31</td>
      <td>1.40707</td>
      <td>1.27625</td>
      <td>10.250343</td>
    </tr>
    <tr>
      <th>4</th>
      <td>2010-11-30</td>
      <td>1.42817</td>
      <td>1.29685</td>
      <td>10.126075</td>
    </tr>
    <tr>
      <th>5</th>
      <td>2010-05-31</td>
      <td>1.33586</td>
      <td>1.21429</td>
      <td>10.011612</td>
    </tr>
    <tr>
      <th>6</th>
      <td>2015-01-31</td>
      <td>1.21073</td>
      <td>1.10979</td>
      <td>9.095414</td>
    </tr>
    <tr>
      <th>7</th>
      <td>2003-09-30</td>
      <td>1.17323</td>
      <td>1.07606</td>
      <td>9.030166</td>
    </tr>
    <tr>
      <th>8</th>
      <td>2011-10-31</td>
      <td>1.42465</td>
      <td>1.31481</td>
      <td>8.354059</td>
    </tr>
    <tr>
      <th>9</th>
      <td>2000-12-31</td>
      <td>0.94250</td>
      <td>0.87020</td>
      <td>8.308435</td>
    </tr>
    <tr>
      <th>10</th>
      <td>2010-09-30</td>
      <td>1.36836</td>
      <td>1.26425</td>
      <td>8.234922</td>
    </tr>
    <tr>
      <th>11</th>
      <td>2020-03-31</td>
      <td>1.14954</td>
      <td>1.06357</td>
      <td>8.083154</td>
    </tr>
    <tr>
      <th>12</th>
      <td>2015-08-31</td>
      <td>1.17139</td>
      <td>1.08481</td>
      <td>7.981121</td>
    </tr>
    <tr>
      <th>13</th>
      <td>2000-04-30</td>
      <td>0.97500</td>
      <td>0.90330</td>
      <td>7.937562</td>
    </tr>
    <tr>
      <th>14</th>
      <td>2022-11-30</td>
      <td>1.04967</td>
      <td>0.97299</td>
      <td>7.880862</td>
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


    
![png](DOR_EURUSD_Monthly_files/DOR_EURUSD_Monthly_30_0.png)
    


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
    ║  Período:  2000-01-31 → 2026-01-31
    ║  Total velas:  313
    ╠══════════════════════════════════════════════════════════════╣
    ║  Close-to-Close:  μ = -0.0286%  |  σ = 2.7045%
    ║    ±1σ range: [-2.73%, 2.68%]
    ║    ±2σ range: [-5.44%, 5.38%]
    ║    Kurtosis: 1.54  (>0 = fat tails)
    ║    Skew:     0.3037
    ╠══════════════════════════════════════════════════════════════╣
    ║  Low-to-High:  μ = 4.2046%  |  σ = 2.0033%
    ║    Median:  3.7664%
    ║    P90:     6.9463%
    ║    P95:     7.6855%
    ║    P99:     10.2354%
    ╚══════════════════════════════════════════════════════════════╝
    
