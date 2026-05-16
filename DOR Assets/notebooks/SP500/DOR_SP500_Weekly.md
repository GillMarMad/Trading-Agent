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
DAILY_CSV    = '../../data/SP500/SP500Daily.csv'   # Ruta al CSV daily (fuente)
CSV_PATH     = '../../data/SP500/SP500Weekly.csv'  # Ruta al CSV weekly (destino)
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
    Weekly CSV actualizado: 2,407 registros
    
    Período: 1980-01-06 → 2026-02-08
    Registros: 2,406
    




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
      <td>1980-01-06</td>
      <td>106.50</td>
      <td>108.43</td>
      <td>103.26</td>
      <td>106.52</td>
      <td>-3.093159</td>
      <td>5.006779</td>
    </tr>
    <tr>
      <th>1</th>
      <td>1980-01-13</td>
      <td>106.80</td>
      <td>111.16</td>
      <td>105.80</td>
      <td>109.92</td>
      <td>-1.035383</td>
      <td>5.066163</td>
    </tr>
    <tr>
      <th>2</th>
      <td>1980-01-20</td>
      <td>110.38</td>
      <td>112.90</td>
      <td>109.34</td>
      <td>111.07</td>
      <td>-2.235719</td>
      <td>3.255899</td>
    </tr>
    <tr>
      <th>3</th>
      <td>1980-01-27</td>
      <td>111.88</td>
      <td>115.27</td>
      <td>110.66</td>
      <td>113.61</td>
      <td>-1.311675</td>
      <td>4.165914</td>
    </tr>
    <tr>
      <th>4</th>
      <td>1980-02-03</td>
      <td>114.47</td>
      <td>115.85</td>
      <td>112.93</td>
      <td>115.12</td>
      <td>-2.399322</td>
      <td>2.585673</td>
    </tr>
    <tr>
      <th>5</th>
      <td>1980-02-10</td>
      <td>114.73</td>
      <td>118.66</td>
      <td>112.15</td>
      <td>117.95</td>
      <td>2.200849</td>
      <td>5.804726</td>
    </tr>
    <tr>
      <th>6</th>
      <td>1980-02-17</td>
      <td>117.49</td>
      <td>120.22</td>
      <td>114.12</td>
      <td>115.41</td>
      <td>0.321627</td>
      <td>5.345251</td>
    </tr>
    <tr>
      <th>7</th>
      <td>1980-02-24</td>
      <td>114.54</td>
      <td>117.90</td>
      <td>113.35</td>
      <td>115.04</td>
      <td>1.214147</td>
      <td>4.014116</td>
    </tr>
    <tr>
      <th>8</th>
      <td>1980-03-02</td>
      <td>113.62</td>
      <td>115.12</td>
      <td>111.33</td>
      <td>113.66</td>
      <td>6.323667</td>
      <td>3.404294</td>
    </tr>
    <tr>
      <th>9</th>
      <td>1980-03-09</td>
      <td>112.95</td>
      <td>114.34</td>
      <td>105.99</td>
      <td>106.90</td>
      <td>1.394290</td>
      <td>7.878102</td>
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


    
![png](DOR_SP500_Weekly_files/DOR_SP500_Weekly_8_0.png)
    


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
      <td>[-12.0, -11.5)</td>
      <td>1</td>
      <td>0.041563</td>
      <td>0.041563</td>
    </tr>
    <tr>
      <th>1</th>
      <td>[-11.5, -11.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>0.041563</td>
    </tr>
    <tr>
      <th>2</th>
      <td>[-11.0, -10.5)</td>
      <td>1</td>
      <td>0.041563</td>
      <td>0.083126</td>
    </tr>
    <tr>
      <th>3</th>
      <td>[-10.5, -10.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>0.083126</td>
    </tr>
    <tr>
      <th>4</th>
      <td>[-10.0, -9.5)</td>
      <td>2</td>
      <td>0.083126</td>
      <td>0.166251</td>
    </tr>
    <tr>
      <th>...</th>
      <td>...</td>
      <td>...</td>
      <td>...</td>
      <td>...</td>
    </tr>
    <tr>
      <th>64</th>
      <td>[20.0, 20.5)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.958437</td>
    </tr>
    <tr>
      <th>65</th>
      <td>[20.5, 21.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.958437</td>
    </tr>
    <tr>
      <th>66</th>
      <td>[21.0, 21.5)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.958437</td>
    </tr>
    <tr>
      <th>67</th>
      <td>[21.5, 22.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.958437</td>
    </tr>
    <tr>
      <th>68</th>
      <td>[22.0, 22.5)</td>
      <td>1</td>
      <td>0.041563</td>
      <td>100.000000</td>
    </tr>
  </tbody>
</table>
<p>69 rows × 4 columns</p>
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
      <td>50</td>
      <td>2.078138</td>
      <td>2.078138</td>
    </tr>
    <tr>
      <th>1</th>
      <td>[1.0, 1.5)</td>
      <td>222</td>
      <td>9.226933</td>
      <td>11.305071</td>
    </tr>
    <tr>
      <th>2</th>
      <td>[1.5, 2.0)</td>
      <td>387</td>
      <td>16.084788</td>
      <td>27.389859</td>
    </tr>
    <tr>
      <th>3</th>
      <td>[2.0, 2.5)</td>
      <td>394</td>
      <td>16.375727</td>
      <td>43.765586</td>
    </tr>
    <tr>
      <th>4</th>
      <td>[2.5, 3.0)</td>
      <td>307</td>
      <td>12.759767</td>
      <td>56.525353</td>
    </tr>
    <tr>
      <th>...</th>
      <td>...</td>
      <td>...</td>
      <td>...</td>
      <td>...</td>
    </tr>
    <tr>
      <th>56</th>
      <td>[28.5, 29.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.916874</td>
    </tr>
    <tr>
      <th>57</th>
      <td>[29.0, 29.5)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.916874</td>
    </tr>
    <tr>
      <th>58</th>
      <td>[29.5, 30.0)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.916874</td>
    </tr>
    <tr>
      <th>59</th>
      <td>[30.0, 30.5)</td>
      <td>0</td>
      <td>0.000000</td>
      <td>99.916874</td>
    </tr>
    <tr>
      <th>60</th>
      <td>[30.5, 31.0)</td>
      <td>2</td>
      <td>0.083126</td>
      <td>100.000000</td>
    </tr>
  </tbody>
</table>
<p>61 rows × 4 columns</p>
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
      <td>-1.3206</td>
      <td>1.0280</td>
      <td>1138</td>
      <td>47.30</td>
      <td>38.29</td>
      <td>9.01</td>
    </tr>
    <tr>
      <th>1</th>
      <td>±1.0σ</td>
      <td>-2.4949</td>
      <td>2.2023</td>
      <td>1872</td>
      <td>77.81</td>
      <td>68.27</td>
      <td>9.54</td>
    </tr>
    <tr>
      <th>2</th>
      <td>±1.5σ</td>
      <td>-3.6692</td>
      <td>3.3766</td>
      <td>2174</td>
      <td>90.36</td>
      <td>86.64</td>
      <td>3.72</td>
    </tr>
    <tr>
      <th>3</th>
      <td>±2.0σ</td>
      <td>-4.8435</td>
      <td>4.5509</td>
      <td>2294</td>
      <td>95.34</td>
      <td>95.45</td>
      <td>-0.11</td>
    </tr>
    <tr>
      <th>4</th>
      <td>±2.5σ</td>
      <td>-6.0178</td>
      <td>5.7252</td>
      <td>2354</td>
      <td>97.84</td>
      <td>98.76</td>
      <td>-0.92</td>
    </tr>
    <tr>
      <th>5</th>
      <td>±3.0σ</td>
      <td>-7.1921</td>
      <td>6.8995</td>
      <td>2370</td>
      <td>98.50</td>
      <td>99.73</td>
      <td>-1.23</td>
    </tr>
    <tr>
      <th>6</th>
      <td>±3.5σ</td>
      <td>-8.3664</td>
      <td>8.0738</td>
      <td>2388</td>
      <td>99.25</td>
      <td>99.95</td>
      <td>-0.70</td>
    </tr>
    <tr>
      <th>7</th>
      <td>±4.0σ</td>
      <td>-9.5407</td>
      <td>9.2481</td>
      <td>2392</td>
      <td>99.42</td>
      <td>99.99</td>
      <td>-0.58</td>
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
      <td>2.1726</td>
      <td>4.3779</td>
      <td>1141</td>
      <td>47.42</td>
      <td>38.29</td>
      <td>9.13</td>
    </tr>
    <tr>
      <th>1</th>
      <td>±1.0σ</td>
      <td>1.0699</td>
      <td>5.4806</td>
      <td>2081</td>
      <td>86.49</td>
      <td>68.27</td>
      <td>18.22</td>
    </tr>
    <tr>
      <th>2</th>
      <td>±1.5σ</td>
      <td>-0.0328</td>
      <td>6.5833</td>
      <td>2263</td>
      <td>94.06</td>
      <td>86.64</td>
      <td>7.42</td>
    </tr>
    <tr>
      <th>3</th>
      <td>±2.0σ</td>
      <td>-1.1355</td>
      <td>7.6859</td>
      <td>2317</td>
      <td>96.30</td>
      <td>95.45</td>
      <td>0.85</td>
    </tr>
    <tr>
      <th>4</th>
      <td>±2.5σ</td>
      <td>-2.2381</td>
      <td>8.7886</td>
      <td>2355</td>
      <td>97.88</td>
      <td>98.76</td>
      <td>-0.88</td>
    </tr>
    <tr>
      <th>5</th>
      <td>±3.0σ</td>
      <td>-3.3408</td>
      <td>9.8913</td>
      <td>2375</td>
      <td>98.71</td>
      <td>99.73</td>
      <td>-1.02</td>
    </tr>
    <tr>
      <th>6</th>
      <td>±3.5σ</td>
      <td>-4.4435</td>
      <td>10.9940</td>
      <td>2381</td>
      <td>98.96</td>
      <td>99.95</td>
      <td>-0.99</td>
    </tr>
    <tr>
      <th>7</th>
      <td>±4.0σ</td>
      <td>-5.5461</td>
      <td>12.0966</td>
      <td>2388</td>
      <td>99.25</td>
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


    
![png](DOR_SP500_Weekly_files/DOR_SP500_Weekly_13_0.png)
    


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
<table id="T_1768d">
  <thead>
    <tr>
      <th class="blank level0" >&nbsp;</th>
      <th id="T_1768d_level0_col0" class="col_heading level0 col0" >Percentile</th>
      <th id="T_1768d_level0_col1" class="col_heading level0 col1" >Close-to-Close (%)</th>
      <th id="T_1768d_level0_col2" class="col_heading level0 col2" >Low-to-High (%)</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th id="T_1768d_level0_row0" class="row_heading level0 row0" >0</th>
      <td id="T_1768d_row0_col0" class="data row0 col0" >P1</td>
      <td id="T_1768d_row0_col1" class="data row0 col1" >-5.6404</td>
      <td id="T_1768d_row0_col2" class="data row0 col2" >0.8836</td>
    </tr>
    <tr>
      <th id="T_1768d_level0_row1" class="row_heading level0 row1" >1</th>
      <td id="T_1768d_row1_col0" class="data row1 col0" >P5</td>
      <td id="T_1768d_row1_col1" class="data row1 col1" >-3.4954</td>
      <td id="T_1768d_row1_col2" class="data row1 col2" >1.2260</td>
    </tr>
    <tr>
      <th id="T_1768d_level0_row2" class="row_heading level0 row2" >2</th>
      <td id="T_1768d_row2_col0" class="data row2 col0" >P10</td>
      <td id="T_1768d_row2_col1" class="data row2 col1" >-2.5949</td>
      <td id="T_1768d_row2_col2" class="data row2 col2" >1.4645</td>
    </tr>
    <tr>
      <th id="T_1768d_level0_row3" class="row_heading level0 row3" >3</th>
      <td id="T_1768d_row3_col0" class="data row3 col0" >P15</td>
      <td id="T_1768d_row3_col1" class="data row3 col1" >-2.0762</td>
      <td id="T_1768d_row3_col2" class="data row3 col2" >1.6143</td>
    </tr>
    <tr>
      <th id="T_1768d_level0_row4" class="row_heading level0 row4" >4</th>
      <td id="T_1768d_row4_col0" class="data row4 col0" >P20</td>
      <td id="T_1768d_row4_col1" class="data row4 col1" >-1.6819</td>
      <td id="T_1768d_row4_col2" class="data row4 col2" >1.7617</td>
    </tr>
    <tr>
      <th id="T_1768d_level0_row5" class="row_heading level0 row5" >5</th>
      <td id="T_1768d_row5_col0" class="data row5 col0" >P25</td>
      <td id="T_1768d_row5_col1" class="data row5 col1" >-1.4238</td>
      <td id="T_1768d_row5_col2" class="data row5 col2" >1.9088</td>
    </tr>
    <tr>
      <th id="T_1768d_level0_row6" class="row_heading level0 row6" >6</th>
      <td id="T_1768d_row6_col0" class="data row6 col0" >P30</td>
      <td id="T_1768d_row6_col1" class="data row6 col1" >-1.1861</td>
      <td id="T_1768d_row6_col2" class="data row6 col2" >2.0849</td>
    </tr>
    <tr>
      <th id="T_1768d_level0_row7" class="row_heading level0 row7" >7</th>
      <td id="T_1768d_row7_col0" class="data row7 col0" >P40</td>
      <td id="T_1768d_row7_col1" class="data row7 col1" >-0.7671</td>
      <td id="T_1768d_row7_col2" class="data row7 col2" >2.3841</td>
    </tr>
    <tr>
      <th id="T_1768d_level0_row8" class="row_heading level0 row8" >8</th>
      <td id="T_1768d_row8_col0" class="data row8 col0" >P50</td>
      <td id="T_1768d_row8_col1" class="data row8 col1" >-0.3148</td>
      <td id="T_1768d_row8_col2" class="data row8 col2" >2.7235</td>
    </tr>
    <tr>
      <th id="T_1768d_level0_row9" class="row_heading level0 row9" >9</th>
      <td id="T_1768d_row9_col0" class="data row9 col0" >P60</td>
      <td id="T_1768d_row9_col1" class="data row9 col1" >0.1552</td>
      <td id="T_1768d_row9_col2" class="data row9 col2" >3.1533</td>
    </tr>
    <tr>
      <th id="T_1768d_level0_row10" class="row_heading level0 row10" >10</th>
      <td id="T_1768d_row10_col0" class="data row10 col0" >P70</td>
      <td id="T_1768d_row10_col1" class="data row10 col1" >0.6885</td>
      <td id="T_1768d_row10_col2" class="data row10 col2" >3.6836</td>
    </tr>
    <tr>
      <th id="T_1768d_level0_row11" class="row_heading level0 row11" >11</th>
      <td id="T_1768d_row11_col0" class="data row11 col0" >P75</td>
      <td id="T_1768d_row11_col1" class="data row11 col1" >1.0683</td>
      <td id="T_1768d_row11_col2" class="data row11 col2" >4.0234</td>
    </tr>
    <tr>
      <th id="T_1768d_level0_row12" class="row_heading level0 row12" >12</th>
      <td id="T_1768d_row12_col0" class="data row12 col0" >P80</td>
      <td id="T_1768d_row12_col1" class="data row12 col1" >1.4124</td>
      <td id="T_1768d_row12_col2" class="data row12 col2" >4.3615</td>
    </tr>
    <tr>
      <th id="T_1768d_level0_row13" class="row_heading level0 row13" >13</th>
      <td id="T_1768d_row13_col0" class="data row13 col0" >P85</td>
      <td id="T_1768d_row13_col1" class="data row13 col1" >1.8673</td>
      <td id="T_1768d_row13_col2" class="data row13 col2" >4.8813</td>
    </tr>
    <tr>
      <th id="T_1768d_level0_row14" class="row_heading level0 row14" >14</th>
      <td id="T_1768d_row14_col0" class="data row14 col0" >P90</td>
      <td id="T_1768d_row14_col1" class="data row14 col1" >2.4311</td>
      <td id="T_1768d_row14_col2" class="data row14 col2" >5.6229</td>
    </tr>
    <tr>
      <th id="T_1768d_level0_row15" class="row_heading level0 row15" >15</th>
      <td id="T_1768d_row15_col0" class="data row15 col0" >P95</td>
      <td id="T_1768d_row15_col1" class="data row15 col1" >3.4766</td>
      <td id="T_1768d_row15_col2" class="data row15 col2" >6.9591</td>
    </tr>
    <tr>
      <th id="T_1768d_level0_row16" class="row_heading level0 row16" >16</th>
      <td id="T_1768d_row16_col0" class="data row16 col0" >P99</td>
      <td id="T_1768d_row16_col1" class="data row16 col1" >7.1314</td>
      <td id="T_1768d_row16_col2" class="data row16 col2" >11.1686</td>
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


    
![png](DOR_SP500_Weekly_files/DOR_SP500_Weekly_16_0.png)
    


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


    
![png](DOR_SP500_Weekly_files/DOR_SP500_Weekly_18_0.png)
    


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


    
![png](DOR_SP500_Weekly_files/DOR_SP500_Weekly_20_0.png)
    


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


    
![png](DOR_SP500_Weekly_files/DOR_SP500_Weekly_22_0.png)
    


    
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
      <td>-0.1700</td>
      <td>2.2421</td>
      <td>-0.5730</td>
    </tr>
    <tr>
      <th>Feb</th>
      <td>-0.1150</td>
      <td>2.1960</td>
      <td>-0.3077</td>
    </tr>
    <tr>
      <th>Mar</th>
      <td>-0.0142</td>
      <td>2.9133</td>
      <td>-0.1279</td>
    </tr>
    <tr>
      <th>Apr</th>
      <td>-0.3482</td>
      <td>2.2564</td>
      <td>-0.4877</td>
    </tr>
    <tr>
      <th>May</th>
      <td>-0.2696</td>
      <td>1.9842</td>
      <td>-0.1579</td>
    </tr>
    <tr>
      <th>Jun</th>
      <td>-0.0358</td>
      <td>2.0327</td>
      <td>-0.0773</td>
    </tr>
    <tr>
      <th>Jul</th>
      <td>-0.1060</td>
      <td>2.1249</td>
      <td>-0.3548</td>
    </tr>
    <tr>
      <th>Aug</th>
      <td>-0.0766</td>
      <td>2.1240</td>
      <td>-0.3033</td>
    </tr>
    <tr>
      <th>Sep</th>
      <td>0.1977</td>
      <td>2.4371</td>
      <td>-0.0655</td>
    </tr>
    <tr>
      <th>Oct</th>
      <td>-0.2058</td>
      <td>3.2231</td>
      <td>-0.5039</td>
    </tr>
    <tr>
      <th>Nov</th>
      <td>-0.4017</td>
      <td>2.3270</td>
      <td>-0.5416</td>
    </tr>
    <tr>
      <th>Dec</th>
      <td>-0.2091</td>
      <td>1.9614</td>
      <td>-0.2612</td>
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
      <td>3.1827</td>
      <td>1.7520</td>
      <td>2.6222</td>
    </tr>
    <tr>
      <th>Feb</th>
      <td>3.1363</td>
      <td>1.5151</td>
      <td>2.8708</td>
    </tr>
    <tr>
      <th>Mar</th>
      <td>3.6541</td>
      <td>2.8771</td>
      <td>2.8282</td>
    </tr>
    <tr>
      <th>Apr</th>
      <td>3.4000</td>
      <td>2.3134</td>
      <td>2.7944</td>
    </tr>
    <tr>
      <th>May</th>
      <td>3.0664</td>
      <td>1.5258</td>
      <td>2.6851</td>
    </tr>
    <tr>
      <th>Jun</th>
      <td>2.9899</td>
      <td>1.4247</td>
      <td>2.7278</td>
    </tr>
    <tr>
      <th>Jul</th>
      <td>2.9841</td>
      <td>1.6396</td>
      <td>2.6178</td>
    </tr>
    <tr>
      <th>Aug</th>
      <td>3.1545</td>
      <td>1.8739</td>
      <td>2.7030</td>
    </tr>
    <tr>
      <th>Sep</th>
      <td>3.3025</td>
      <td>2.1139</td>
      <td>2.6289</td>
    </tr>
    <tr>
      <th>Oct</th>
      <td>3.9647</td>
      <td>3.6502</td>
      <td>2.9706</td>
    </tr>
    <tr>
      <th>Nov</th>
      <td>3.4523</td>
      <td>2.5897</td>
      <td>2.7894</td>
    </tr>
    <tr>
      <th>Dec</th>
      <td>3.0070</td>
      <td>1.8415</td>
      <td>2.5065</td>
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


    
![png](DOR_SP500_Weekly_files/DOR_SP500_Weekly_24_0.png)
    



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
      <td>-0.4461</td>
      <td>2.3673</td>
      <td>4.6841</td>
      <td>4.4899</td>
      <td>52</td>
    </tr>
    <tr>
      <th>1981</th>
      <td>0.2264</td>
      <td>2.0784</td>
      <td>3.8358</td>
      <td>3.5009</td>
      <td>52</td>
    </tr>
    <tr>
      <th>1982</th>
      <td>-0.2258</td>
      <td>2.7844</td>
      <td>4.3954</td>
      <td>4.0851</td>
      <td>52</td>
    </tr>
    <tr>
      <th>1983</th>
      <td>-0.2918</td>
      <td>1.6955</td>
      <td>2.9768</td>
      <td>2.7625</td>
      <td>52</td>
    </tr>
    <tr>
      <th>1984</th>
      <td>0.0339</td>
      <td>1.9880</td>
      <td>2.9200</td>
      <td>2.6064</td>
      <td>53</td>
    </tr>
    <tr>
      <th>1985</th>
      <td>-0.4771</td>
      <td>1.3539</td>
      <td>2.2545</td>
      <td>2.2085</td>
      <td>52</td>
    </tr>
    <tr>
      <th>1986</th>
      <td>-0.2738</td>
      <td>2.2967</td>
      <td>2.9723</td>
      <td>2.5472</td>
      <td>52</td>
    </tr>
    <tr>
      <th>1987</th>
      <td>0.0524</td>
      <td>3.4821</td>
      <td>4.7353</td>
      <td>3.6828</td>
      <td>52</td>
    </tr>
    <tr>
      <th>1988</th>
      <td>-0.2034</td>
      <td>2.0755</td>
      <td>3.2029</td>
      <td>2.8243</td>
      <td>52</td>
    </tr>
    <tr>
      <th>1989</th>
      <td>-0.4301</td>
      <td>1.8862</td>
      <td>2.5302</td>
      <td>2.1759</td>
      <td>53</td>
    </tr>
    <tr>
      <th>1990</th>
      <td>0.2024</td>
      <td>2.2109</td>
      <td>3.3161</td>
      <td>3.2240</td>
      <td>52</td>
    </tr>
    <tr>
      <th>1991</th>
      <td>-0.4956</td>
      <td>1.8531</td>
      <td>2.7490</td>
      <td>2.5686</td>
      <td>52</td>
    </tr>
    <tr>
      <th>1992</th>
      <td>-0.0662</td>
      <td>1.2279</td>
      <td>1.9895</td>
      <td>1.9255</td>
      <td>52</td>
    </tr>
    <tr>
      <th>1993</th>
      <td>-0.1345</td>
      <td>1.0641</td>
      <td>1.7050</td>
      <td>1.5034</td>
      <td>52</td>
    </tr>
    <tr>
      <th>1994</th>
      <td>0.0481</td>
      <td>1.3740</td>
      <td>2.0719</td>
      <td>1.8214</td>
      <td>52</td>
    </tr>
    <tr>
      <th>1995</th>
      <td>-0.5504</td>
      <td>0.9273</td>
      <td>1.7866</td>
      <td>1.6308</td>
      <td>53</td>
    </tr>
    <tr>
      <th>1996</th>
      <td>-0.3551</td>
      <td>1.7733</td>
      <td>2.7324</td>
      <td>2.3674</td>
      <td>52</td>
    </tr>
    <tr>
      <th>1997</th>
      <td>-0.4855</td>
      <td>2.1537</td>
      <td>3.5965</td>
      <td>3.6496</td>
      <td>52</td>
    </tr>
    <tr>
      <th>1998</th>
      <td>-0.4125</td>
      <td>2.5589</td>
      <td>4.0175</td>
      <td>3.5108</td>
      <td>52</td>
    </tr>
    <tr>
      <th>1999</th>
      <td>-0.3101</td>
      <td>2.5702</td>
      <td>3.8706</td>
      <td>3.8546</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2000</th>
      <td>0.2824</td>
      <td>3.1695</td>
      <td>4.6945</td>
      <td>4.1807</td>
      <td>53</td>
    </tr>
    <tr>
      <th>2001</th>
      <td>0.2458</td>
      <td>3.2183</td>
      <td>4.4241</td>
      <td>4.1821</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2002</th>
      <td>0.5316</td>
      <td>2.8667</td>
      <td>4.7884</td>
      <td>4.2097</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2003</th>
      <td>-0.3611</td>
      <td>2.0456</td>
      <td>3.2281</td>
      <td>2.7148</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2004</th>
      <td>-0.1608</td>
      <td>1.4719</td>
      <td>2.2138</td>
      <td>2.0008</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2005</th>
      <td>-0.0479</td>
      <td>1.3545</td>
      <td>2.0184</td>
      <td>1.9948</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2006</th>
      <td>-0.2202</td>
      <td>1.3500</td>
      <td>2.0372</td>
      <td>1.8103</td>
      <td>53</td>
    </tr>
    <tr>
      <th>2007</th>
      <td>0.0173</td>
      <td>2.0256</td>
      <td>2.9235</td>
      <td>2.5354</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2008</th>
      <td>0.9189</td>
      <td>4.9877</td>
      <td>6.8910</td>
      <td>4.8291</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2009</th>
      <td>-0.2847</td>
      <td>3.4920</td>
      <td>4.9571</td>
      <td>4.4092</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2010</th>
      <td>-0.2024</td>
      <td>2.4300</td>
      <td>3.5005</td>
      <td>2.9359</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2011</th>
      <td>0.0451</td>
      <td>3.0335</td>
      <td>4.1260</td>
      <td>3.3774</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2012</th>
      <td>-0.2750</td>
      <td>1.7194</td>
      <td>2.5650</td>
      <td>2.3394</td>
      <td>53</td>
    </tr>
    <tr>
      <th>2013</th>
      <td>-0.4160</td>
      <td>1.2736</td>
      <td>2.2245</td>
      <td>2.1923</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2014</th>
      <td>-0.2022</td>
      <td>1.6450</td>
      <td>2.2978</td>
      <td>1.9219</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2015</th>
      <td>0.0066</td>
      <td>1.8932</td>
      <td>2.9582</td>
      <td>2.7093</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2016</th>
      <td>-0.1479</td>
      <td>1.7916</td>
      <td>2.6054</td>
      <td>2.3205</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2017</th>
      <td>-0.3765</td>
      <td>0.7957</td>
      <td>1.4115</td>
      <td>1.3321</td>
      <td>53</td>
    </tr>
    <tr>
      <th>2018</th>
      <td>0.1842</td>
      <td>2.7126</td>
      <td>3.3994</td>
      <td>2.5023</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2019</th>
      <td>-0.4464</td>
      <td>1.6258</td>
      <td>2.6395</td>
      <td>2.2284</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2020</th>
      <td>-0.1880</td>
      <td>4.7078</td>
      <td>5.6289</td>
      <td>3.8837</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2021</th>
      <td>-0.4481</td>
      <td>1.7727</td>
      <td>2.8267</td>
      <td>2.6666</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2022</th>
      <td>0.4659</td>
      <td>3.0342</td>
      <td>5.0999</td>
      <td>4.7859</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2023</th>
      <td>-0.3636</td>
      <td>1.7179</td>
      <td>2.8743</td>
      <td>3.0175</td>
      <td>53</td>
    </tr>
    <tr>
      <th>2024</th>
      <td>-0.4356</td>
      <td>1.7323</td>
      <td>2.6778</td>
      <td>2.5332</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2025</th>
      <td>-0.2344</td>
      <td>2.9669</td>
      <td>3.5286</td>
      <td>2.7875</td>
      <td>52</td>
    </tr>
    <tr>
      <th>2026</th>
      <td>-0.2242</td>
      <td>0.7594</td>
      <td>2.2537</td>
      <td>1.9228</td>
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


    
![png](DOR_SP500_Weekly_files/DOR_SP500_Weekly_26_0.png)
    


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

    Períodos más allá de ±2σ:  112  (esperado Normal: 109)
    Períodos más allá de ±3σ:  36  (esperado Normal: 6)
    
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
      <td>2008-10-05</td>
      <td>1099.230</td>
      <td>22.242610</td>
    </tr>
    <tr>
      <th>1</th>
      <td>2020-03-15</td>
      <td>2568.834</td>
      <td>16.620255</td>
    </tr>
    <tr>
      <th>2</th>
      <td>1987-10-18</td>
      <td>282.700</td>
      <td>13.890903</td>
    </tr>
    <tr>
      <th>3</th>
      <td>2025-03-30</td>
      <td>5548.134</td>
      <td>13.693857</td>
    </tr>
    <tr>
      <th>4</th>
      <td>2001-09-16</td>
      <td>1092.540</td>
      <td>13.122800</td>
    </tr>
    <tr>
      <th>5</th>
      <td>2020-02-23</td>
      <td>3298.100</td>
      <td>12.927166</td>
    </tr>
    <tr>
      <th>6</th>
      <td>2000-04-09</td>
      <td>1516.350</td>
      <td>11.717294</td>
    </tr>
    <tr>
      <th>7</th>
      <td>2008-09-28</td>
      <td>1213.270</td>
      <td>10.374535</td>
    </tr>
    <tr>
      <th>8</th>
      <td>1987-10-11</td>
      <td>311.070</td>
      <td>10.035373</td>
    </tr>
    <tr>
      <th>9</th>
      <td>2020-03-08</td>
      <td>2824.643</td>
      <td>9.958176</td>
    </tr>
    <tr>
      <th>10</th>
      <td>2008-11-16</td>
      <td>873.290</td>
      <td>9.157157</td>
    </tr>
    <tr>
      <th>11</th>
      <td>2002-07-14</td>
      <td>921.390</td>
      <td>8.686523</td>
    </tr>
    <tr>
      <th>12</th>
      <td>1986-09-07</td>
      <td>250.470</td>
      <td>8.583691</td>
    </tr>
    <tr>
      <th>13</th>
      <td>2018-12-16</td>
      <td>2604.170</td>
      <td>7.834511</td>
    </tr>
    <tr>
      <th>14</th>
      <td>2011-07-31</td>
      <td>1292.280</td>
      <td>7.745669</td>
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
      <td>2020-03-22</td>
      <td>2202.734</td>
      <td>-11.832414</td>
    </tr>
    <tr>
      <th>1</th>
      <td>2008-11-23</td>
      <td>800.030</td>
      <td>-10.734848</td>
    </tr>
    <tr>
      <th>2</th>
      <td>2009-03-08</td>
      <td>683.380</td>
      <td>-9.671535</td>
    </tr>
    <tr>
      <th>3</th>
      <td>2025-04-06</td>
      <td>4879.889</td>
      <td>-9.557137</td>
    </tr>
    <tr>
      <th>4</th>
      <td>2008-10-26</td>
      <td>876.770</td>
      <td>-9.494710</td>
    </tr>
    <tr>
      <th>5</th>
      <td>2020-04-05</td>
      <td>2528.000</td>
      <td>-8.170901</td>
    </tr>
    <tr>
      <th>6</th>
      <td>1982-08-15</td>
      <td>103.850</td>
      <td>-8.113608</td>
    </tr>
    <tr>
      <th>7</th>
      <td>2020-11-01</td>
      <td>3260.336</td>
      <td>-7.979422</td>
    </tr>
    <tr>
      <th>8</th>
      <td>2001-09-23</td>
      <td>965.800</td>
      <td>-7.218476</td>
    </tr>
    <tr>
      <th>9</th>
      <td>2003-03-16</td>
      <td>833.270</td>
      <td>-6.990736</td>
    </tr>
    <tr>
      <th>10</th>
      <td>1982-10-03</td>
      <td>121.970</td>
      <td>-6.928653</td>
    </tr>
    <tr>
      <th>11</th>
      <td>1984-07-29</td>
      <td>151.190</td>
      <td>-6.885508</td>
    </tr>
    <tr>
      <th>12</th>
      <td>2011-11-27</td>
      <td>1158.670</td>
      <td>-6.880284</td>
    </tr>
    <tr>
      <th>13</th>
      <td>1998-10-11</td>
      <td>984.390</td>
      <td>-6.818311</td>
    </tr>
    <tr>
      <th>14</th>
      <td>2000-05-28</td>
      <td>1378.020</td>
      <td>-6.717842</td>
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
      <td>2008-10-12</td>
      <td>1097.560</td>
      <td>839.800</td>
      <td>30.693022</td>
    </tr>
    <tr>
      <th>1</th>
      <td>1987-10-25</td>
      <td>282.700</td>
      <td>216.460</td>
      <td>30.601497</td>
    </tr>
    <tr>
      <th>2</th>
      <td>2020-03-29</td>
      <td>2644.055</td>
      <td>2184.237</td>
      <td>21.051653</td>
    </tr>
    <tr>
      <th>3</th>
      <td>2008-10-19</td>
      <td>1044.310</td>
      <td>865.830</td>
      <td>20.613746</td>
    </tr>
    <tr>
      <th>4</th>
      <td>2020-03-15</td>
      <td>2888.055</td>
      <td>2396.246</td>
      <td>20.524145</td>
    </tr>
    <tr>
      <th>5</th>
      <td>2008-11-23</td>
      <td>882.290</td>
      <td>741.020</td>
      <td>19.064263</td>
    </tr>
    <tr>
      <th>6</th>
      <td>2025-04-06</td>
      <td>5717.169</td>
      <td>4805.763</td>
      <td>18.964855</td>
    </tr>
    <tr>
      <th>7</th>
      <td>2020-03-22</td>
      <td>2564.946</td>
      <td>2186.043</td>
      <td>17.332825</td>
    </tr>
    <tr>
      <th>8</th>
      <td>2008-11-02</td>
      <td>984.380</td>
      <td>845.270</td>
      <td>16.457463</td>
    </tr>
    <tr>
      <th>9</th>
      <td>2008-11-16</td>
      <td>951.950</td>
      <td>818.690</td>
      <td>16.277223</td>
    </tr>
    <tr>
      <th>10</th>
      <td>2020-03-01</td>
      <td>3303.255</td>
      <td>2853.437</td>
      <td>15.764077</td>
    </tr>
    <tr>
      <th>11</th>
      <td>2008-10-26</td>
      <td>985.440</td>
      <td>852.850</td>
      <td>15.546696</td>
    </tr>
    <tr>
      <th>12</th>
      <td>2001-09-23</td>
      <td>1090.230</td>
      <td>944.750</td>
      <td>15.398783</td>
    </tr>
    <tr>
      <th>13</th>
      <td>2025-04-13</td>
      <td>5491.486</td>
      <td>4808.329</td>
      <td>14.207784</td>
    </tr>
    <tr>
      <th>14</th>
      <td>2000-04-16</td>
      <td>1527.190</td>
      <td>1339.400</td>
      <td>14.020457</td>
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


    
![png](DOR_SP500_Weekly_files/DOR_SP500_Weekly_30_0.png)
    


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
    ║  Período:  1980-01-06 → 2026-02-08
    ║  Total velas:  2,406
    ╠══════════════════════════════════════════════════════════════╣
    ║  Close-to-Close:  μ = -0.1463%  |  σ = 2.3486%
    ║    ±1σ range: [-2.49%, 2.20%]
    ║    ±2σ range: [-4.84%, 4.55%]
    ║    Kurtosis: 7.85  (>0 = fat tails)
    ║    Skew:     1.0228
    ╠══════════════════════════════════════════════════════════════╣
    ║  Low-to-High:  μ = 3.2752%  |  σ = 2.2053%
    ║    Median:  2.7235%
    ║    P90:     5.6229%
    ║    P95:     6.9591%
    ║    P99:     11.1686%
    ╚══════════════════════════════════════════════════════════════╝
    
