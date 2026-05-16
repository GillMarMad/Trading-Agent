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
ASSET_NAME   = 'GBP/USD'                          # Nombre para títulos y gráficos
PAIR         = 'GBP-USD'                          # Par para Dukascopy API
SIDE         = 'BID'                              # BID o ASK
DAILY_CSV    = '../../data/GBPUSD/GBPUSDDaily.csv'   # Ruta al CSV daily (fuente)
CSV_PATH     = '../../data/GBPUSD/GBPUSDWeekly.csv'  # Ruta al CSV weekly (destino)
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

    https://jetta.dukascopy.com/v1/candles/day/GBP-USD/BID
    Daily CSV ya está al día.
    Weekly CSV actualizado: 2,048 registros
    
    Período: 1986-02-16 → 2026-02-08
    Registros: 2,047
    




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
      <td>1.3940</td>
      <td>1.4220</td>
      <td>1.3880</td>
      <td>1.4190</td>
      <td>-2.407153</td>
      <td>2.449568</td>
    </tr>
    <tr>
      <th>1</th>
      <td>1986-02-23</td>
      <td>1.4200</td>
      <td>1.4675</td>
      <td>1.4095</td>
      <td>1.4540</td>
      <td>0.832178</td>
      <td>4.114934</td>
    </tr>
    <tr>
      <th>2</th>
      <td>1986-03-02</td>
      <td>1.4560</td>
      <td>1.4960</td>
      <td>1.4370</td>
      <td>1.4420</td>
      <td>-0.722892</td>
      <td>4.105776</td>
    </tr>
    <tr>
      <th>3</th>
      <td>1986-03-09</td>
      <td>1.4395</td>
      <td>1.4710</td>
      <td>1.4320</td>
      <td>1.4525</td>
      <td>-1.089547</td>
      <td>2.723464</td>
    </tr>
    <tr>
      <th>4</th>
      <td>1986-03-16</td>
      <td>1.4525</td>
      <td>1.4825</td>
      <td>1.4385</td>
      <td>1.4685</td>
      <td>-3.069307</td>
      <td>3.058742</td>
    </tr>
    <tr>
      <th>5</th>
      <td>1986-03-23</td>
      <td>1.4600</td>
      <td>1.5190</td>
      <td>1.4540</td>
      <td>1.5150</td>
      <td>2.746694</td>
      <td>4.470426</td>
    </tr>
    <tr>
      <th>6</th>
      <td>1986-03-30</td>
      <td>1.5080</td>
      <td>1.5160</td>
      <td>1.4530</td>
      <td>1.4745</td>
      <td>1.619573</td>
      <td>4.335857</td>
    </tr>
    <tr>
      <th>7</th>
      <td>1986-04-06</td>
      <td>1.4740</td>
      <td>1.4790</td>
      <td>1.4410</td>
      <td>1.4510</td>
      <td>-1.959459</td>
      <td>2.637058</td>
    </tr>
    <tr>
      <th>8</th>
      <td>1986-04-13</td>
      <td>1.4500</td>
      <td>1.4840</td>
      <td>1.4460</td>
      <td>1.4800</td>
      <td>-2.406858</td>
      <td>2.627939</td>
    </tr>
    <tr>
      <th>9</th>
      <td>1986-04-20</td>
      <td>1.4790</td>
      <td>1.5315</td>
      <td>1.4740</td>
      <td>1.5165</td>
      <td>-2.224371</td>
      <td>3.900950</td>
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

    === GBP/USD Weekly ===
    




<style type="text/css">
</style>
<table id="T_5e4f9">
  <thead>
    <tr>
      <th class="blank level0" >&nbsp;</th>
      <th id="T_5e4f9_level0_col0" class="col_heading level0 col0" >Close-to-Close (returns)</th>
      <th id="T_5e4f9_level0_col1" class="col_heading level0 col1" >Low-to-High (returns)</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th id="T_5e4f9_level0_row0" class="row_heading level0 row0" >Mean</th>
      <td id="T_5e4f9_row0_col0" class="data row0 col0" >0.0112</td>
      <td id="T_5e4f9_row0_col1" class="data row0 col1" >1.9972</td>
    </tr>
    <tr>
      <th id="T_5e4f9_level0_row1" class="row_heading level0 row1" >Standard Error</th>
      <td id="T_5e4f9_row1_col0" class="data row1 col0" >0.0304</td>
      <td id="T_5e4f9_row1_col1" class="data row1 col1" >0.0241</td>
    </tr>
    <tr>
      <th id="T_5e4f9_level0_row2" class="row_heading level0 row2" >Median</th>
      <td id="T_5e4f9_row2_col0" class="data row2 col0" >-0.0327</td>
      <td id="T_5e4f9_row2_col1" class="data row2 col1" >1.7549</td>
    </tr>
    <tr>
      <th id="T_5e4f9_level0_row3" class="row_heading level0 row3" >Mode</th>
      <td id="T_5e4f9_row3_col0" class="data row3 col0" >0.0000</td>
      <td id="T_5e4f9_row3_col1" class="data row3 col1" >1.6000</td>
    </tr>
    <tr>
      <th id="T_5e4f9_level0_row4" class="row_heading level0 row4" >Standard Deviation</th>
      <td id="T_5e4f9_row4_col0" class="data row4 col0" >1.3748</td>
      <td id="T_5e4f9_row4_col1" class="data row4 col1" >1.0893</td>
    </tr>
    <tr>
      <th id="T_5e4f9_level0_row5" class="row_heading level0 row5" >Sample Variance</th>
      <td id="T_5e4f9_row5_col0" class="data row5 col0" >1.8901</td>
      <td id="T_5e4f9_row5_col1" class="data row5 col1" >1.1865</td>
    </tr>
    <tr>
      <th id="T_5e4f9_level0_row6" class="row_heading level0 row6" >Kurtosis</th>
      <td id="T_5e4f9_row6_col0" class="data row6 col0" >5.5348</td>
      <td id="T_5e4f9_row6_col1" class="data row6 col1" >24.3783</td>
    </tr>
    <tr>
      <th id="T_5e4f9_level0_row7" class="row_heading level0 row7" >Skew</th>
      <td id="T_5e4f9_row7_col0" class="data row7 col0" >0.7886</td>
      <td id="T_5e4f9_row7_col1" class="data row7 col1" >3.4509</td>
    </tr>
    <tr>
      <th id="T_5e4f9_level0_row8" class="row_heading level0 row8" >Range</th>
      <td id="T_5e4f9_row8_col0" class="data row8 col0" >17.4249</td>
      <td id="T_5e4f9_row8_col1" class="data row8 col1" >14.7917</td>
    </tr>
    <tr>
      <th id="T_5e4f9_level0_row9" class="row_heading level0 row9" >Min</th>
      <td id="T_5e4f9_row9_col0" class="data row9 col0" >-6.6822</td>
      <td id="T_5e4f9_row9_col1" class="data row9 col1" >0.0061</td>
    </tr>
    <tr>
      <th id="T_5e4f9_level0_row10" class="row_heading level0 row10" >Max</th>
      <td id="T_5e4f9_row10_col0" class="data row10 col0" >10.7427</td>
      <td id="T_5e4f9_row10_col1" class="data row10 col1" >14.7978</td>
    </tr>
    <tr>
      <th id="T_5e4f9_level0_row11" class="row_heading level0 row11" >Sum</th>
      <td id="T_5e4f9_row11_col0" class="data row11 col0" >22.8525</td>
      <td id="T_5e4f9_row11_col1" class="data row11 col1" >4,088.1931</td>
    </tr>
    <tr>
      <th id="T_5e4f9_level0_row12" class="row_heading level0 row12" >Count</th>
      <td id="T_5e4f9_row12_col0" class="data row12 col0" >2,047.0000</td>
      <td id="T_5e4f9_row12_col1" class="data row12 col1" >2,047.0000</td>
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


    
![png](DOR_GBPUSD_Weekly_files/DOR_GBPUSD_Weekly_8_0.png)
    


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
      <td>[-7.0, -6.5)</td>
      <td>1</td>
      <td>0.048852</td>
      <td>0.048852</td>
    </tr>
    <tr>
      <th>1</th>
      <td>[-6.5, -6.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>0.048852</td>
    </tr>
    <tr>
      <th>2</th>
      <td>[-6.0, -5.5)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>0.048852</td>
    </tr>
    <tr>
      <th>3</th>
      <td>[-5.5, -5.0)</td>
      <td>1</td>
      <td>0.048852</td>
      <td>0.097704</td>
    </tr>
    <tr>
      <th>4</th>
      <td>[-5.0, -4.5)</td>
      <td>3</td>
      <td>0.146556</td>
      <td>0.244260</td>
    </tr>
    <tr>
      <th>5</th>
      <td>[-4.5, -4.0)</td>
      <td>3</td>
      <td>0.146556</td>
      <td>0.390816</td>
    </tr>
    <tr>
      <th>6</th>
      <td>[-4.0, -3.5)</td>
      <td>8</td>
      <td>0.390816</td>
      <td>0.781632</td>
    </tr>
    <tr>
      <th>7</th>
      <td>[-3.5, -3.0)</td>
      <td>7</td>
      <td>0.341964</td>
      <td>1.123596</td>
    </tr>
    <tr>
      <th>8</th>
      <td>[-3.0, -2.5)</td>
      <td>25</td>
      <td>1.221299</td>
      <td>2.344895</td>
    </tr>
    <tr>
      <th>9</th>
      <td>[-2.5, -2.0)</td>
      <td>57</td>
      <td>2.784563</td>
      <td>5.129458</td>
    </tr>
    <tr>
      <th>10</th>
      <td>[-2.0, -1.5)</td>
      <td>120</td>
      <td>5.862237</td>
      <td>10.991695</td>
    </tr>
    <tr>
      <th>11</th>
      <td>[-1.5, -1.0)</td>
      <td>201</td>
      <td>9.819248</td>
      <td>20.810943</td>
    </tr>
    <tr>
      <th>12</th>
      <td>[-1.0, -0.5)</td>
      <td>282</td>
      <td>13.776258</td>
      <td>34.587201</td>
    </tr>
    <tr>
      <th>13</th>
      <td>[-0.5, 0.0)</td>
      <td>345</td>
      <td>16.853933</td>
      <td>51.441133</td>
    </tr>
    <tr>
      <th>14</th>
      <td>[0.0, 0.5)</td>
      <td>342</td>
      <td>16.707377</td>
      <td>68.148510</td>
    </tr>
    <tr>
      <th>15</th>
      <td>[0.5, 1.0)</td>
      <td>249</td>
      <td>12.164143</td>
      <td>80.312653</td>
    </tr>
    <tr>
      <th>16</th>
      <td>[1.0, 1.5)</td>
      <td>158</td>
      <td>7.718613</td>
      <td>88.031265</td>
    </tr>
    <tr>
      <th>17</th>
      <td>[1.5, 2.0)</td>
      <td>116</td>
      <td>5.666830</td>
      <td>93.698095</td>
    </tr>
    <tr>
      <th>18</th>
      <td>[2.0, 2.5)</td>
      <td>60</td>
      <td>2.931119</td>
      <td>96.629213</td>
    </tr>
    <tr>
      <th>19</th>
      <td>[2.5, 3.0)</td>
      <td>35</td>
      <td>1.709819</td>
      <td>98.339033</td>
    </tr>
    <tr>
      <th>20</th>
      <td>[3.0, 3.5)</td>
      <td>12</td>
      <td>0.586224</td>
      <td>98.925256</td>
    </tr>
    <tr>
      <th>21</th>
      <td>[3.5, 4.0)</td>
      <td>11</td>
      <td>0.537372</td>
      <td>99.462628</td>
    </tr>
    <tr>
      <th>22</th>
      <td>[4.0, 4.5)</td>
      <td>3</td>
      <td>0.146556</td>
      <td>99.609184</td>
    </tr>
    <tr>
      <th>23</th>
      <td>[4.5, 5.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.609184</td>
    </tr>
    <tr>
      <th>24</th>
      <td>[5.0, 5.5)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.609184</td>
    </tr>
    <tr>
      <th>25</th>
      <td>[5.5, 6.0)</td>
      <td>2</td>
      <td>0.097704</td>
      <td>99.706888</td>
    </tr>
    <tr>
      <th>26</th>
      <td>[6.0, 6.5)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.706888</td>
    </tr>
    <tr>
      <th>27</th>
      <td>[6.5, 7.0)</td>
      <td>1</td>
      <td>0.048852</td>
      <td>99.755740</td>
    </tr>
    <tr>
      <th>28</th>
      <td>[7.0, 7.5)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.755740</td>
    </tr>
    <tr>
      <th>29</th>
      <td>[7.5, 8.0)</td>
      <td>1</td>
      <td>0.048852</td>
      <td>99.804592</td>
    </tr>
    <tr>
      <th>30</th>
      <td>[8.0, 8.5)</td>
      <td>1</td>
      <td>0.048852</td>
      <td>99.853444</td>
    </tr>
    <tr>
      <th>31</th>
      <td>[8.5, 9.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.853444</td>
    </tr>
    <tr>
      <th>32</th>
      <td>[9.0, 9.5)</td>
      <td>2</td>
      <td>0.097704</td>
      <td>99.951148</td>
    </tr>
    <tr>
      <th>33</th>
      <td>[9.5, 10.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.951148</td>
    </tr>
    <tr>
      <th>34</th>
      <td>[10.0, 10.5)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.951148</td>
    </tr>
    <tr>
      <th>35</th>
      <td>[10.5, 11.0)</td>
      <td>1</td>
      <td>0.048852</td>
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
      <td>12</td>
      <td>0.586224</td>
      <td>0.586224</td>
    </tr>
    <tr>
      <th>1</th>
      <td>[0.5, 1.0)</td>
      <td>150</td>
      <td>7.327797</td>
      <td>7.914021</td>
    </tr>
    <tr>
      <th>2</th>
      <td>[1.0, 1.5)</td>
      <td>521</td>
      <td>25.451881</td>
      <td>33.365901</td>
    </tr>
    <tr>
      <th>3</th>
      <td>[1.5, 2.0)</td>
      <td>580</td>
      <td>28.334148</td>
      <td>61.700049</td>
    </tr>
    <tr>
      <th>4</th>
      <td>[2.0, 2.5)</td>
      <td>336</td>
      <td>16.414265</td>
      <td>78.114314</td>
    </tr>
    <tr>
      <th>5</th>
      <td>[2.5, 3.0)</td>
      <td>212</td>
      <td>10.356619</td>
      <td>88.470933</td>
    </tr>
    <tr>
      <th>6</th>
      <td>[3.0, 3.5)</td>
      <td>107</td>
      <td>5.227162</td>
      <td>93.698095</td>
    </tr>
    <tr>
      <th>7</th>
      <td>[3.5, 4.0)</td>
      <td>46</td>
      <td>2.247191</td>
      <td>95.945286</td>
    </tr>
    <tr>
      <th>8</th>
      <td>[4.0, 4.5)</td>
      <td>33</td>
      <td>1.612115</td>
      <td>97.557401</td>
    </tr>
    <tr>
      <th>9</th>
      <td>[4.5, 5.0)</td>
      <td>14</td>
      <td>0.683928</td>
      <td>98.241329</td>
    </tr>
    <tr>
      <th>10</th>
      <td>[5.0, 5.5)</td>
      <td>7</td>
      <td>0.341964</td>
      <td>98.583293</td>
    </tr>
    <tr>
      <th>11</th>
      <td>[5.5, 6.0)</td>
      <td>12</td>
      <td>0.586224</td>
      <td>99.169516</td>
    </tr>
    <tr>
      <th>12</th>
      <td>[6.0, 6.5)</td>
      <td>4</td>
      <td>0.195408</td>
      <td>99.364924</td>
    </tr>
    <tr>
      <th>13</th>
      <td>[6.5, 7.0)</td>
      <td>1</td>
      <td>0.048852</td>
      <td>99.413776</td>
    </tr>
    <tr>
      <th>14</th>
      <td>[7.0, 7.5)</td>
      <td>1</td>
      <td>0.048852</td>
      <td>99.462628</td>
    </tr>
    <tr>
      <th>15</th>
      <td>[7.5, 8.0)</td>
      <td>1</td>
      <td>0.048852</td>
      <td>99.511480</td>
    </tr>
    <tr>
      <th>16</th>
      <td>[8.0, 8.5)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.511480</td>
    </tr>
    <tr>
      <th>17</th>
      <td>[8.5, 9.0)</td>
      <td>3</td>
      <td>0.146556</td>
      <td>99.658036</td>
    </tr>
    <tr>
      <th>18</th>
      <td>[9.0, 9.5)</td>
      <td>3</td>
      <td>0.146556</td>
      <td>99.804592</td>
    </tr>
    <tr>
      <th>19</th>
      <td>[9.5, 10.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.804592</td>
    </tr>
    <tr>
      <th>20</th>
      <td>[10.0, 10.5)</td>
      <td>1</td>
      <td>0.048852</td>
      <td>99.853444</td>
    </tr>
    <tr>
      <th>21</th>
      <td>[10.5, 11.0)</td>
      <td>1</td>
      <td>0.048852</td>
      <td>99.902296</td>
    </tr>
    <tr>
      <th>22</th>
      <td>[11.0, 11.5)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.902296</td>
    </tr>
    <tr>
      <th>23</th>
      <td>[11.5, 12.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.902296</td>
    </tr>
    <tr>
      <th>24</th>
      <td>[12.0, 12.5)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.902296</td>
    </tr>
    <tr>
      <th>25</th>
      <td>[12.5, 13.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.902296</td>
    </tr>
    <tr>
      <th>26</th>
      <td>[13.0, 13.5)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.902296</td>
    </tr>
    <tr>
      <th>27</th>
      <td>[13.5, 14.0)</td>
      <td>1</td>
      <td>0.048852</td>
      <td>99.951148</td>
    </tr>
    <tr>
      <th>28</th>
      <td>[14.0, 14.5)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.951148</td>
    </tr>
    <tr>
      <th>29</th>
      <td>[14.5, 15.0)</td>
      <td>1</td>
      <td>0.048852</td>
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

    === GBP/USD Weekly — Close-to-Close ===
    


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
      <td>-0.6762</td>
      <td>0.6986</td>
      <td>892</td>
      <td>43.58</td>
      <td>38.29</td>
      <td>5.28</td>
    </tr>
    <tr>
      <th>1</th>
      <td>±1.0σ</td>
      <td>-1.3636</td>
      <td>1.3860</td>
      <td>1519</td>
      <td>74.21</td>
      <td>68.27</td>
      <td>5.94</td>
    </tr>
    <tr>
      <th>2</th>
      <td>±1.5σ</td>
      <td>-2.0510</td>
      <td>2.0734</td>
      <td>1828</td>
      <td>89.30</td>
      <td>86.64</td>
      <td>2.66</td>
    </tr>
    <tr>
      <th>3</th>
      <td>±2.0σ</td>
      <td>-2.7384</td>
      <td>2.7607</td>
      <td>1970</td>
      <td>96.24</td>
      <td>95.45</td>
      <td>0.79</td>
    </tr>
    <tr>
      <th>4</th>
      <td>±2.5σ</td>
      <td>-3.4258</td>
      <td>3.4481</td>
      <td>2006</td>
      <td>98.00</td>
      <td>98.76</td>
      <td>-0.76</td>
    </tr>
    <tr>
      <th>5</th>
      <td>±3.0σ</td>
      <td>-4.1132</td>
      <td>4.1355</td>
      <td>2030</td>
      <td>99.17</td>
      <td>99.73</td>
      <td>-0.56</td>
    </tr>
    <tr>
      <th>6</th>
      <td>±3.5σ</td>
      <td>-4.8006</td>
      <td>4.8229</td>
      <td>2037</td>
      <td>99.51</td>
      <td>99.95</td>
      <td>-0.44</td>
    </tr>
    <tr>
      <th>7</th>
      <td>±4.0σ</td>
      <td>-5.4880</td>
      <td>5.5103</td>
      <td>2038</td>
      <td>99.56</td>
      <td>99.99</td>
      <td>-0.43</td>
    </tr>
  </tbody>
</table>
</div>


    
    === GBP/USD Weekly — Low-to-High ===
    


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
      <td>1.4525</td>
      <td>2.5418</td>
      <td>982</td>
      <td>47.97</td>
      <td>38.29</td>
      <td>9.68</td>
    </tr>
    <tr>
      <th>1</th>
      <td>±1.0σ</td>
      <td>0.9079</td>
      <td>3.0864</td>
      <td>1729</td>
      <td>84.47</td>
      <td>68.27</td>
      <td>16.20</td>
    </tr>
    <tr>
      <th>2</th>
      <td>±1.5σ</td>
      <td>0.3633</td>
      <td>3.6311</td>
      <td>1936</td>
      <td>94.58</td>
      <td>86.64</td>
      <td>7.94</td>
    </tr>
    <tr>
      <th>3</th>
      <td>±2.0σ</td>
      <td>-0.1814</td>
      <td>4.1757</td>
      <td>1978</td>
      <td>96.63</td>
      <td>95.45</td>
      <td>1.18</td>
    </tr>
    <tr>
      <th>4</th>
      <td>±2.5σ</td>
      <td>-0.7260</td>
      <td>4.7203</td>
      <td>2003</td>
      <td>97.85</td>
      <td>98.76</td>
      <td>-0.91</td>
    </tr>
    <tr>
      <th>5</th>
      <td>±3.0σ</td>
      <td>-1.2706</td>
      <td>5.2650</td>
      <td>2015</td>
      <td>98.44</td>
      <td>99.73</td>
      <td>-1.29</td>
    </tr>
    <tr>
      <th>6</th>
      <td>±3.5σ</td>
      <td>-1.8153</td>
      <td>5.8096</td>
      <td>2026</td>
      <td>98.97</td>
      <td>99.95</td>
      <td>-0.98</td>
    </tr>
    <tr>
      <th>7</th>
      <td>±4.0σ</td>
      <td>-2.3599</td>
      <td>6.3542</td>
      <td>2034</td>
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


    
![png](DOR_GBPUSD_Weekly_files/DOR_GBPUSD_Weekly_13_0.png)
    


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
<table id="T_25cc1">
  <thead>
    <tr>
      <th class="blank level0" >&nbsp;</th>
      <th id="T_25cc1_level0_col0" class="col_heading level0 col0" >Percentile</th>
      <th id="T_25cc1_level0_col1" class="col_heading level0 col1" >Close-to-Close (%)</th>
      <th id="T_25cc1_level0_col2" class="col_heading level0 col2" >Low-to-High (%)</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th id="T_25cc1_level0_row0" class="row_heading level0 row0" >0</th>
      <td id="T_25cc1_row0_col0" class="data row0 col0" >P1</td>
      <td id="T_25cc1_row0_col1" class="data row0 col1" >-3.0746</td>
      <td id="T_25cc1_row0_col2" class="data row0 col2" >0.6077</td>
    </tr>
    <tr>
      <th id="T_25cc1_level0_row1" class="row_heading level0 row1" >1</th>
      <td id="T_25cc1_row1_col0" class="data row1 col0" >P5</td>
      <td id="T_25cc1_row1_col1" class="data row1 col1" >-2.0220</td>
      <td id="T_25cc1_row1_col2" class="data row1 col2" >0.9063</td>
    </tr>
    <tr>
      <th id="T_25cc1_level0_row2" class="row_heading level0 row2" >2</th>
      <td id="T_25cc1_row2_col0" class="data row2 col0" >P10</td>
      <td id="T_25cc1_row2_col1" class="data row2 col1" >-1.5548</td>
      <td id="T_25cc1_row2_col2" class="data row2 col2" >1.0606</td>
    </tr>
    <tr>
      <th id="T_25cc1_level0_row3" class="row_heading level0 row3" >3</th>
      <td id="T_25cc1_row3_col0" class="data row3 col0" >P15</td>
      <td id="T_25cc1_row3_col1" class="data row3 col1" >-1.2273</td>
      <td id="T_25cc1_row3_col2" class="data row3 col2" >1.1488</td>
    </tr>
    <tr>
      <th id="T_25cc1_level0_row4" class="row_heading level0 row4" >4</th>
      <td id="T_25cc1_row4_col0" class="data row4 col0" >P20</td>
      <td id="T_25cc1_row4_col1" class="data row4 col1" >-1.0336</td>
      <td id="T_25cc1_row4_col2" class="data row4 col2" >1.2472</td>
    </tr>
    <tr>
      <th id="T_25cc1_level0_row5" class="row_heading level0 row5" >5</th>
      <td id="T_25cc1_row5_col0" class="data row5 col0" >P25</td>
      <td id="T_25cc1_row5_col1" class="data row5 col1" >-0.8282</td>
      <td id="T_25cc1_row5_col2" class="data row5 col2" >1.3273</td>
    </tr>
    <tr>
      <th id="T_25cc1_level0_row6" class="row_heading level0 row6" >6</th>
      <td id="T_25cc1_row6_col0" class="data row6 col0" >P30</td>
      <td id="T_25cc1_row6_col1" class="data row6 col1" >-0.6649</td>
      <td id="T_25cc1_row6_col2" class="data row6 col2" >1.4293</td>
    </tr>
    <tr>
      <th id="T_25cc1_level0_row7" class="row_heading level0 row7" >7</th>
      <td id="T_25cc1_row7_col0" class="data row7 col0" >P40</td>
      <td id="T_25cc1_row7_col1" class="data row7 col1" >-0.3348</td>
      <td id="T_25cc1_row7_col2" class="data row7 col2" >1.5876</td>
    </tr>
    <tr>
      <th id="T_25cc1_level0_row8" class="row_heading level0 row8" >8</th>
      <td id="T_25cc1_row8_col0" class="data row8 col0" >P50</td>
      <td id="T_25cc1_row8_col1" class="data row8 col1" >-0.0327</td>
      <td id="T_25cc1_row8_col2" class="data row8 col2" >1.7549</td>
    </tr>
    <tr>
      <th id="T_25cc1_level0_row9" class="row_heading level0 row9" >9</th>
      <td id="T_25cc1_row9_col0" class="data row9 col0" >P60</td>
      <td id="T_25cc1_row9_col1" class="data row9 col1" >0.2603</td>
      <td id="T_25cc1_row9_col2" class="data row9 col2" >1.9618</td>
    </tr>
    <tr>
      <th id="T_25cc1_level0_row10" class="row_heading level0 row10" >10</th>
      <td id="T_25cc1_row10_col0" class="data row10 col0" >P70</td>
      <td id="T_25cc1_row10_col1" class="data row10 col1" >0.5652</td>
      <td id="T_25cc1_row10_col2" class="data row10 col2" >2.2397</td>
    </tr>
    <tr>
      <th id="T_25cc1_level0_row11" class="row_heading level0 row11" >11</th>
      <td id="T_25cc1_row11_col0" class="data row11 col0" >P75</td>
      <td id="T_25cc1_row11_col1" class="data row11 col1" >0.7722</td>
      <td id="T_25cc1_row11_col2" class="data row11 col2" >2.3949</td>
    </tr>
    <tr>
      <th id="T_25cc1_level0_row12" class="row_heading level0 row12" >12</th>
      <td id="T_25cc1_row12_col0" class="data row12 col0" >P80</td>
      <td id="T_25cc1_row12_col1" class="data row12 col1" >0.9841</td>
      <td id="T_25cc1_row12_col2" class="data row12 col2" >2.5841</td>
    </tr>
    <tr>
      <th id="T_25cc1_level0_row13" class="row_heading level0 row13" >13</th>
      <td id="T_25cc1_row13_col0" class="data row13 col0" >P85</td>
      <td id="T_25cc1_row13_col1" class="data row13 col1" >1.2700</td>
      <td id="T_25cc1_row13_col2" class="data row13 col2" >2.8096</td>
    </tr>
    <tr>
      <th id="T_25cc1_level0_row14" class="row_heading level0 row14" >14</th>
      <td id="T_25cc1_row14_col0" class="data row14 col0" >P90</td>
      <td id="T_25cc1_row14_col1" class="data row14 col1" >1.6707</td>
      <td id="T_25cc1_row14_col2" class="data row14 col2" >3.1242</td>
    </tr>
    <tr>
      <th id="T_25cc1_level0_row15" class="row_heading level0 row15" >15</th>
      <td id="T_25cc1_row15_col0" class="data row15 col0" >P95</td>
      <td id="T_25cc1_row15_col1" class="data row15 col1" >2.1818</td>
      <td id="T_25cc1_row15_col2" class="data row15 col2" >3.6777</td>
    </tr>
    <tr>
      <th id="T_25cc1_level0_row16" class="row_heading level0 row16" >16</th>
      <td id="T_25cc1_row16_col0" class="data row16 col0" >P99</td>
      <td id="T_25cc1_row16_col1" class="data row16 col1" >3.5872</td>
      <td id="T_25cc1_row16_col2" class="data row16 col2" >5.8166</td>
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


    
![png](DOR_GBPUSD_Weekly_files/DOR_GBPUSD_Weekly_16_0.png)
    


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


    
![png](DOR_GBPUSD_Weekly_files/DOR_GBPUSD_Weekly_18_0.png)
    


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


    
![png](DOR_GBPUSD_Weekly_files/DOR_GBPUSD_Weekly_20_0.png)
    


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


    
![png](DOR_GBPUSD_Weekly_files/DOR_GBPUSD_Weekly_22_0.png)
    


    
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
      <td>0.1069</td>
      <td>1.5350</td>
      <td>0.1126</td>
    </tr>
    <tr>
      <th>Feb</th>
      <td>0.0743</td>
      <td>1.2651</td>
      <td>-0.0251</td>
    </tr>
    <tr>
      <th>Mar</th>
      <td>-0.0115</td>
      <td>1.6278</td>
      <td>-0.0943</td>
    </tr>
    <tr>
      <th>Apr</th>
      <td>-0.1913</td>
      <td>1.1117</td>
      <td>-0.2315</td>
    </tr>
    <tr>
      <th>May</th>
      <td>0.1665</td>
      <td>1.2621</td>
      <td>0.1553</td>
    </tr>
    <tr>
      <th>Jun</th>
      <td>-0.0208</td>
      <td>1.4772</td>
      <td>-0.0996</td>
    </tr>
    <tr>
      <th>Jul</th>
      <td>-0.0905</td>
      <td>1.3183</td>
      <td>-0.1065</td>
    </tr>
    <tr>
      <th>Aug</th>
      <td>0.1152</td>
      <td>1.2294</td>
      <td>0.0584</td>
    </tr>
    <tr>
      <th>Sep</th>
      <td>0.0629</td>
      <td>1.6276</td>
      <td>-0.0572</td>
    </tr>
    <tr>
      <th>Oct</th>
      <td>0.0008</td>
      <td>1.4512</td>
      <td>-0.0207</td>
    </tr>
    <tr>
      <th>Nov</th>
      <td>-0.0335</td>
      <td>1.3970</td>
      <td>-0.0448</td>
    </tr>
    <tr>
      <th>Dec</th>
      <td>-0.0436</td>
      <td>1.0561</td>
      <td>-0.1708</td>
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
      <td>2.0747</td>
      <td>1.1734</td>
      <td>1.7766</td>
    </tr>
    <tr>
      <th>Feb</th>
      <td>1.9969</td>
      <td>0.9644</td>
      <td>1.7627</td>
    </tr>
    <tr>
      <th>Mar</th>
      <td>2.1604</td>
      <td>1.2940</td>
      <td>1.8147</td>
    </tr>
    <tr>
      <th>Apr</th>
      <td>1.8376</td>
      <td>0.8258</td>
      <td>1.7140</td>
    </tr>
    <tr>
      <th>May</th>
      <td>1.9256</td>
      <td>0.9032</td>
      <td>1.7818</td>
    </tr>
    <tr>
      <th>Jun</th>
      <td>2.0559</td>
      <td>1.2553</td>
      <td>1.7941</td>
    </tr>
    <tr>
      <th>Jul</th>
      <td>1.9777</td>
      <td>0.8582</td>
      <td>1.7892</td>
    </tr>
    <tr>
      <th>Aug</th>
      <td>1.8883</td>
      <td>0.7573</td>
      <td>1.7436</td>
    </tr>
    <tr>
      <th>Sep</th>
      <td>2.0728</td>
      <td>1.1197</td>
      <td>1.7779</td>
    </tr>
    <tr>
      <th>Oct</th>
      <td>2.0662</td>
      <td>1.5328</td>
      <td>1.7066</td>
    </tr>
    <tr>
      <th>Nov</th>
      <td>2.0110</td>
      <td>1.1700</td>
      <td>1.7353</td>
    </tr>
    <tr>
      <th>Dec</th>
      <td>1.8986</td>
      <td>0.9206</td>
      <td>1.6628</td>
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


    
![png](DOR_GBPUSD_Weekly_files/DOR_GBPUSD_Weekly_24_0.png)
    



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
      <td>-0.0928</td>
      <td>1.5531</td>
      <td>2.4364</td>
      <td>2.4308</td>
      <td>46</td>
    </tr>
    <tr>
      <th>1987</th>
      <td>-0.4454</td>
      <td>1.3585</td>
      <td>2.1526</td>
      <td>2.0621</td>
      <td>52</td>
    </tr>
    <tr>
      <th>1988</th>
      <td>0.0940</td>
      <td>1.7700</td>
      <td>2.2684</td>
      <td>1.9879</td>
      <td>52</td>
    </tr>
    <tr>
      <th>1989</th>
      <td>0.2022</td>
      <td>1.4920</td>
      <td>2.3534</td>
      <td>2.1203</td>
      <td>53</td>
    </tr>
    <tr>
      <th>1990</th>
      <td>-0.3120</td>
      <td>1.3669</td>
      <td>2.1365</td>
      <td>2.0729</td>
      <td>52</td>
    </tr>
    <tr>
      <th>1991</th>
      <td>0.1002</td>
      <td>1.5804</td>
      <td>2.5854</td>
      <td>2.5071</td>
      <td>52</td>
    </tr>
    <tr>
      <th>1992</th>
      <td>0.4147</td>
      <td>2.2897</td>
      <td>2.9022</td>
      <td>2.3935</td>
      <td>52</td>
    </tr>
    <tr>
      <th>1993</th>
      <td>0.0568</td>
      <td>1.7053</td>
      <td>2.6484</td>
      <td>2.5048</td>
      <td>52</td>
    </tr>
    <tr>
      <th>1994</th>
      <td>-0.1059</td>
      <td>0.9795</td>
      <td>1.5859</td>
      <td>1.4861</td>
      <td>52</td>
    </tr>
    <tr>
      <th>1995</th>
      <td>0.0208</td>
      <td>1.1243</td>
      <td>1.8171</td>
      <td>1.5872</td>
      <td>53</td>
    </tr>
    <tr>
      <th>1996</th>
      <td>-0.1563</td>
      <td>0.8840</td>
      <td>1.3559</td>
      <td>1.2455</td>
      <td>52</td>
    </tr>
    <tr>
      <th>1997</th>
      <td>0.0559</td>
      <td>1.0619</td>
      <td>1.8606</td>
      <td>1.7212</td>
      <td>51</td>
    </tr>
    <tr>
      <th>1998</th>
      <td>-0.0835</td>
      <td>1.5862</td>
      <td>0.7605</td>
      <td>0.8862</td>
      <td>13</td>
    </tr>
    <tr>
      <th>1999</th>
      <td>0.0640</td>
      <td>0.9671</td>
      <td>1.3153</td>
      <td>1.3677</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2000</th>
      <td>0.1435</td>
      <td>1.3015</td>
      <td>1.9935</td>
      <td>1.9101</td>
      <td>53</td>
    </tr>
    <tr>
      <th>2001</th>
      <td>0.0816</td>
      <td>1.1468</td>
      <td>1.8210</td>
      <td>1.7115</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2002</th>
      <td>-0.2029</td>
      <td>0.9990</td>
      <td>1.5235</td>
      <td>1.3786</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2003</th>
      <td>-0.2012</td>
      <td>1.1806</td>
      <td>1.8662</td>
      <td>1.8093</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2004</th>
      <td>-0.1193</td>
      <td>1.3929</td>
      <td>2.2240</td>
      <td>2.0094</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2005</th>
      <td>0.2150</td>
      <td>1.2159</td>
      <td>1.7397</td>
      <td>1.6097</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2006</th>
      <td>-0.2058</td>
      <td>1.2607</td>
      <td>1.7567</td>
      <td>1.6091</td>
      <td>53</td>
    </tr>
    <tr>
      <th>2007</th>
      <td>-0.0374</td>
      <td>0.9468</td>
      <td>1.5188</td>
      <td>1.4355</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2008</th>
      <td>0.6131</td>
      <td>2.2161</td>
      <td>3.0744</td>
      <td>2.0546</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2009</th>
      <td>-0.1754</td>
      <td>2.3611</td>
      <td>3.3736</td>
      <td>2.7713</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2010</th>
      <td>0.0776</td>
      <td>1.3416</td>
      <td>2.3328</td>
      <td>2.2004</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2011</th>
      <td>0.0147</td>
      <td>1.1156</td>
      <td>1.9492</td>
      <td>1.9951</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2012</th>
      <td>-0.0642</td>
      <td>0.8304</td>
      <td>1.3864</td>
      <td>1.3928</td>
      <td>53</td>
    </tr>
    <tr>
      <th>2013</th>
      <td>-0.0344</td>
      <td>1.1365</td>
      <td>1.6990</td>
      <td>1.5713</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2014</th>
      <td>0.1397</td>
      <td>0.7684</td>
      <td>1.2387</td>
      <td>1.1562</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2015</th>
      <td>0.0780</td>
      <td>1.2481</td>
      <td>1.9473</td>
      <td>1.7852</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2016</th>
      <td>0.3585</td>
      <td>1.8909</td>
      <td>2.7386</td>
      <td>2.2840</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2017</th>
      <td>-0.1727</td>
      <td>1.1770</td>
      <td>1.8156</td>
      <td>1.6014</td>
      <td>53</td>
    </tr>
    <tr>
      <th>2018</th>
      <td>0.1280</td>
      <td>0.9594</td>
      <td>1.7925</td>
      <td>1.6939</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2019</th>
      <td>-0.0435</td>
      <td>1.2724</td>
      <td>1.9208</td>
      <td>1.6718</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2020</th>
      <td>-0.0665</td>
      <td>2.0349</td>
      <td>2.4395</td>
      <td>1.9691</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2021</th>
      <td>0.0255</td>
      <td>0.7933</td>
      <td>1.4311</td>
      <td>1.3951</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2022</th>
      <td>0.2279</td>
      <td>1.6234</td>
      <td>2.5399</td>
      <td>2.1683</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2023</th>
      <td>-0.0899</td>
      <td>1.0143</td>
      <td>1.7754</td>
      <td>1.6781</td>
      <td>53</td>
    </tr>
    <tr>
      <th>2024</th>
      <td>0.0484</td>
      <td>0.8595</td>
      <td>1.3636</td>
      <td>1.2427</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2025</th>
      <td>-0.1463</td>
      <td>0.9419</td>
      <td>1.6450</td>
      <td>1.4512</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2026</th>
      <td>-0.2969</td>
      <td>0.8719</td>
      <td>1.4993</td>
      <td>1.4846</td>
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


    
![png](DOR_GBPUSD_Weekly_files/DOR_GBPUSD_Weekly_26_0.png)
    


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

    Períodos más allá de ±2σ:  77  (esperado Normal: 93)
    Períodos más allá de ±3σ:  17  (esperado Normal: 6)
    
    --- Top 15 movimientos C2C más alcistas (GBP/USD Weekly) ---
    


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
      <td>1992-09-13</td>
      <td>1.92050</td>
      <td>10.742706</td>
    </tr>
    <tr>
      <th>1</th>
      <td>2008-10-19</td>
      <td>1.73220</td>
      <td>9.304307</td>
    </tr>
    <tr>
      <th>2</th>
      <td>2009-01-18</td>
      <td>1.48730</td>
      <td>9.263885</td>
    </tr>
    <tr>
      <th>3</th>
      <td>2016-06-19</td>
      <td>1.45801</td>
      <td>8.484501</td>
    </tr>
    <tr>
      <th>4</th>
      <td>2008-11-09</td>
      <td>1.57750</td>
      <td>7.613070</td>
    </tr>
    <tr>
      <th>5</th>
      <td>2020-03-15</td>
      <td>1.23971</td>
      <td>6.709647</td>
    </tr>
    <tr>
      <th>6</th>
      <td>2022-09-18</td>
      <td>1.14336</td>
      <td>5.941218</td>
    </tr>
    <tr>
      <th>7</th>
      <td>2020-03-08</td>
      <td>1.30960</td>
      <td>5.637609</td>
    </tr>
    <tr>
      <th>8</th>
      <td>2008-11-30</td>
      <td>1.53420</td>
      <td>4.356698</td>
    </tr>
    <tr>
      <th>9</th>
      <td>1992-10-25</td>
      <td>1.62250</td>
      <td>4.220195</td>
    </tr>
    <tr>
      <th>10</th>
      <td>2009-02-08</td>
      <td>1.48155</td>
      <td>4.088945</td>
    </tr>
    <tr>
      <th>11</th>
      <td>2016-10-02</td>
      <td>1.29289</td>
      <td>3.976034</td>
    </tr>
    <tr>
      <th>12</th>
      <td>1992-09-06</td>
      <td>1.99650</td>
      <td>3.957303</td>
    </tr>
    <tr>
      <th>13</th>
      <td>1988-01-03</td>
      <td>1.88700</td>
      <td>3.823934</td>
    </tr>
    <tr>
      <th>14</th>
      <td>1990-02-25</td>
      <td>1.71000</td>
      <td>3.699212</td>
    </tr>
  </tbody>
</table>
</div>


    
    --- Top 15 caídas C2C más bajistas (GBP/USD Weekly) ---
    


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
      <td>2020-03-22</td>
      <td>1.16176</td>
      <td>-6.682196</td>
    </tr>
    <tr>
      <th>1</th>
      <td>2009-01-25</td>
      <td>1.36120</td>
      <td>-5.363785</td>
    </tr>
    <tr>
      <th>2</th>
      <td>2009-05-17</td>
      <td>1.51500</td>
      <td>-4.779862</td>
    </tr>
    <tr>
      <th>3</th>
      <td>1989-07-02</td>
      <td>1.55150</td>
      <td>-4.757520</td>
    </tr>
    <tr>
      <th>4</th>
      <td>1988-07-17</td>
      <td>1.66100</td>
      <td>-4.622452</td>
    </tr>
    <tr>
      <th>5</th>
      <td>1988-03-06</td>
      <td>1.77450</td>
      <td>-4.442649</td>
    </tr>
    <tr>
      <th>6</th>
      <td>1998-06-07</td>
      <td>1.63910</td>
      <td>-4.146199</td>
    </tr>
    <tr>
      <th>7</th>
      <td>2009-03-29</td>
      <td>1.42750</td>
      <td>-4.091642</td>
    </tr>
    <tr>
      <th>8</th>
      <td>2022-11-06</td>
      <td>1.13308</td>
      <td>-3.942081</td>
    </tr>
    <tr>
      <th>9</th>
      <td>2000-09-17</td>
      <td>1.39680</td>
      <td>-3.867860</td>
    </tr>
    <tr>
      <th>10</th>
      <td>1993-03-14</td>
      <td>1.43250</td>
      <td>-3.826788</td>
    </tr>
    <tr>
      <th>11</th>
      <td>2009-01-04</td>
      <td>1.45230</td>
      <td>-3.684053</td>
    </tr>
    <tr>
      <th>12</th>
      <td>1993-08-15</td>
      <td>1.45950</td>
      <td>-3.631562</td>
    </tr>
    <tr>
      <th>13</th>
      <td>1987-11-01</td>
      <td>1.72150</td>
      <td>-3.611422</td>
    </tr>
    <tr>
      <th>14</th>
      <td>2009-03-15</td>
      <td>1.39565</td>
      <td>-3.585368</td>
    </tr>
  </tbody>
</table>
</div>


    
    --- Top 15 rangos L2H más grandes (GBP/USD Weekly) ---
    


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
      <td>2008-10-26</td>
      <td>1.75170</td>
      <td>1.52590</td>
      <td>14.797824</td>
    </tr>
    <tr>
      <th>1</th>
      <td>2016-06-26</td>
      <td>1.50177</td>
      <td>1.32271</td>
      <td>13.537359</td>
    </tr>
    <tr>
      <th>2</th>
      <td>1992-09-20</td>
      <td>1.91050</td>
      <td>1.72700</td>
      <td>10.625362</td>
    </tr>
    <tr>
      <th>3</th>
      <td>2009-01-25</td>
      <td>1.49080</td>
      <td>1.35020</td>
      <td>10.413272</td>
    </tr>
    <tr>
      <th>4</th>
      <td>2008-11-02</td>
      <td>1.66715</td>
      <td>1.52755</td>
      <td>9.138817</td>
    </tr>
    <tr>
      <th>5</th>
      <td>2008-11-16</td>
      <td>1.58830</td>
      <td>1.45565</td>
      <td>9.112767</td>
    </tr>
    <tr>
      <th>6</th>
      <td>2020-03-29</td>
      <td>1.24851</td>
      <td>1.14462</td>
      <td>9.076375</td>
    </tr>
    <tr>
      <th>7</th>
      <td>2022-10-02</td>
      <td>1.12335</td>
      <td>1.03261</td>
      <td>8.787442</td>
    </tr>
    <tr>
      <th>8</th>
      <td>2020-03-22</td>
      <td>1.23991</td>
      <td>1.14095</td>
      <td>8.673474</td>
    </tr>
    <tr>
      <th>9</th>
      <td>2016-10-09</td>
      <td>1.29460</td>
      <td>1.19198</td>
      <td>8.609205</td>
    </tr>
    <tr>
      <th>10</th>
      <td>2020-03-15</td>
      <td>1.32003</td>
      <td>1.22597</td>
      <td>7.672292</td>
    </tr>
    <tr>
      <th>11</th>
      <td>2009-02-01</td>
      <td>1.45570</td>
      <td>1.35470</td>
      <td>7.455525</td>
    </tr>
    <tr>
      <th>12</th>
      <td>2009-01-11</td>
      <td>1.53735</td>
      <td>1.44250</td>
      <td>6.575390</td>
    </tr>
    <tr>
      <th>13</th>
      <td>2022-09-25</td>
      <td>1.14605</td>
      <td>1.07795</td>
      <td>6.317547</td>
    </tr>
    <tr>
      <th>14</th>
      <td>2008-12-07</td>
      <td>1.53555</td>
      <td>1.44670</td>
      <td>6.141564</td>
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


    
![png](DOR_GBPUSD_Weekly_files/DOR_GBPUSD_Weekly_30_0.png)
    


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
    ║                  RESUMEN DOR — GBP/USD WEEKLY                  ║
    ╠══════════════════════════════════════════════════════════════╣
    ║  Período:  1986-02-16 → 2026-02-08
    ║  Total velas:  2,047
    ╠══════════════════════════════════════════════════════════════╣
    ║  Close-to-Close:  μ = +0.0112%  |  σ = 1.3748%
    ║    ±1σ range: [-1.36%, 1.39%]
    ║    ±2σ range: [-2.74%, 2.76%]
    ║    Kurtosis: 5.53  (>0 = fat tails)
    ║    Skew:     0.7886
    ╠══════════════════════════════════════════════════════════════╣
    ║  Low-to-High:  μ = 1.9972%  |  σ = 1.0893%
    ║    Median:  1.7549%
    ║    P90:     3.1242%
    ║    P95:     3.6777%
    ║    P99:     5.8166%
    ╚══════════════════════════════════════════════════════════════╝
    
