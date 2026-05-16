# QuantSessionsAnalysis — Tool Reference for LangGraph Integration

Este documento describe la arquitectura completa del sistema, todos los módulos, funciones, entradas y salidas, para facilitar su integración como tool en un agente LangGraph.

---

## Visión general del sistema

El sistema analiza **breakouts de rangos de sesión** en forex/futuros. El flujo principal es:

```
CSV (OHLC) → SessionRanges → BreakoutResults → Stats / Trades / Charts
```

Cuatro sesiones de trading se definen por horario UTC: **Sydney, Asia, London, New York**. Para cada sesión y día, se construye un rango de precio (high/low del primer N-minutos de la sesión) y luego se detecta si el precio rompe ese rango hacia arriba o hacia abajo en el resto de la sesión.

---

## Módulos y funciones

### `src/data_loader.py`

Carga datos OHLC desde CSV y configuración desde YAML.

---

#### `load_csv(filepath, tz=None) → pd.DataFrame`

Carga un CSV con datos de precios OHLC y lo normaliza.

| Parámetro | Tipo | Descripción |
|-----------|------|-------------|
| `filepath` | `str` | Ruta al archivo CSV |
| `tz` | `str \| None` | Timezone original de las timestamps (ej: `"America/New_York"`). Si es `None`, asume UTC. |

**Retorna:** `pd.DataFrame` indexado por `datetime (UTC)` con columnas `open`, `high`, `low`, `close`.

**Comportamiento:**
- Auto-detecta formato de timestamp: Unix segundos, Unix milisegundos, o string datetime.
- Normaliza nombres de columnas a minúsculas.
- Convierte todo a UTC.
- Elimina duplicados e índices nulos.
- Lanza `ValueError` si faltan columnas OHLC.

**Ejemplo de uso en tool:**
```python
df = load_csv("data/GBPUSD_M5.csv")
```

---

#### `load_config(config_path="config/settings.yaml") → dict`

Carga la configuración de sesiones y activos desde YAML.

| Parámetro | Tipo | Descripción |
|-----------|------|-------------|
| `config_path` | `str` | Ruta al archivo YAML de configuración |

**Retorna:** `dict` con claves:
- `sessions`: dict de sesiones con `name`, `open_utc`, `next_session`
- `range.duration_minutes`: int — duración del rango de sesión
- `range.offset_minutes`: int — offset de inicio del rango
- `candle_timeframe_minutes`: int
- `assets`: dict de activos con `pip_multiplier`

**Ejemplo del contenido:**
```python
{
  "sessions": {
    "london": {"name": "London", "open_utc": "08:00", "next_session": "new_york"},
    ...
  },
  "range": {"duration_minutes": 95, "offset_minutes": 0},
  "assets": {"GBPUSD": {"pip_multiplier": 10000}}
}
```

---

### `src/session_slicer.py`

Segmenta candles por sesión y día.

---

#### `get_session_ranges(df, config) → pd.DataFrame`

Calcula los timestamps de inicio/fin de rango y fin de sesión para cada día.

| Parámetro | Tipo | Descripción |
|-----------|------|-------------|
| `df` | `pd.DataFrame` | DataFrame OHLC indexado por UTC datetime |
| `config` | `dict` | Config cargada con `load_config()` |

**Retorna:** `pd.DataFrame` con columnas:

| Columna | Tipo | Descripción |
|---------|------|-------------|
| `date` | `str` | Fecha de trading (YYYY-MM-DD) |
| `session` | `str` | Clave de sesión ("sydney", "asia", "london", "new_york") |
| `range_start` | `pd.Timestamp` | Inicio del período de rango |
| `range_end` | `pd.Timestamp` | Fin del período de rango (range_start + duration_minutes) |
| `session_end` | `pd.Timestamp` | Inicio de la siguiente sesión (fin de ventana de trading) |

**Nota:** Sydney (22:00 UTC) se asigna al siguiente día calendario para coherencia.

---

#### `slice_candles(df, start, end) → pd.DataFrame`

Extrae candles de un intervalo de tiempo. O(log n) via `searchsorted`.

| Parámetro | Tipo | Descripción |
|-----------|------|-------------|
| `df` | `pd.DataFrame` | DataFrame OHLC con índice UTC ordenado |
| `start` | `pd.Timestamp` | Inicio del intervalo (inclusivo) |
| `end` | `pd.Timestamp` | Fin del intervalo (exclusivo) |

**Retorna:** Sub-DataFrame filtrado.

---

### `src/range_builder.py`

Construye rangos OHLC por sesión/día.

---

#### `build_ranges(df, config, asset=None, min_candles=3) → list[SessionRange]`

Construye objetos `SessionRange` para cada combinación fecha/sesión.

| Parámetro | Tipo | Descripción |
|-----------|------|-------------|
| `df` | `pd.DataFrame` | DataFrame OHLC completo |
| `config` | `dict` | Config cargada |
| `asset` | `str \| None` | Nombre del activo para obtener `pip_multiplier` |
| `min_candles` | `int` | Mínimo de candles para considerar el rango válido (default: 3) |

**Retorna:** `list[SessionRange]` — una por cada combinación válida de fecha/sesión.

---

#### Dataclass `SessionRange`

Representa el rango de precio de una sesión en un día específico.

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `date` | `str` | Fecha de trading |
| `session` | `str` | Nombre de la sesión |
| `range_high` | `float` | High máximo del período de rango |
| `range_low` | `float` | Low mínimo del período de rango |
| `high_candle_open` | `float` | Open de la candle que hizo el high |
| `high_candle_close` | `float` | Close de la candle que hizo el high |
| `low_candle_open` | `float` | Open de la candle que hizo el low |
| `low_candle_close` | `float` | Close de la candle que hizo el low |
| `range_start_time` | `pd.Timestamp` | Inicio del rango |
| `range_end_time` | `pd.Timestamp` | Fin del rango |
| `session_end_time` | `pd.Timestamp` | Fin de la sesión (inicio de la siguiente) |
| `num_candles` | `int` | Candles en el período de rango |
| `range_size_pips` | `float` | Tamaño del rango en pips |

---

### `src/breakout_analyzer.py`

Detecta breakouts y mide la excursión post-breakout.

---

#### `analyze_breakouts(df, ranges, config, asset=None) → list[BreakoutResult]`

Detecta si el precio rompe el rango hacia arriba o abajo, y mide MFE/MAE.

| Parámetro | Tipo | Descripción |
|-----------|------|-------------|
| `df` | `pd.DataFrame` | DataFrame OHLC completo |
| `ranges` | `list[SessionRange]` | Lista de SessionRange a analizar |
| `config` | `dict` | Config cargada |
| `asset` | `str \| None` | Activo para obtener `pip_multiplier` |

**Retorna:** `list[BreakoutResult]` — uno por cada `SessionRange`.

**Lógica de breakout:**
- Se revisa la zona **post-rango** (entre `range_end_time` y `session_end_time`).
- Si el high de una candle supera `range_high` → breakout UP.
- Si el low rompe `range_low` → breakout DOWN.
- Si ambos ocurren en la misma candle → gana el más cercano al open.

---

#### Dataclass `BreakoutResult`

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `session_range` | `SessionRange` | Rango de referencia |
| `breakout_direction` | `str \| None` | `"up"`, `"down"`, o `None` |
| `breakout_time` | `pd.Timestamp \| None` | Momento del breakout |
| `breakout_price` | `float \| None` | Nivel roto (range_high o range_low) |
| `max_favorable_excursion` | `float` | MFE en pips (máxima excursión a favor) |
| `max_adverse_excursion` | `float` | MAE en pips (máxima excursión en contra) |
| `close_at_session_end` | `float \| None` | Precio de cierre al final de sesión |
| `net_movement_pips` | `float` | Movimiento neto breakout → session end (pips) |
| `net_movement_pct` | `float` | Movimiento neto como % del precio de breakout |
| `mfe_time` | `pd.Timestamp \| None` | Momento en que se alcanzó el MFE |
| `drawdown_to_mfe` | `float` | Máxima excursión adversa antes de alcanzar el MFE (pips) |
| `reward_risk_ratio` | `float` | MFE / drawdown_to_mfe |
| `post_breakout_candles` | `int` | Candles desde breakout hasta fin de sesión |

---

### `src/statistics.py`

Estadísticas agregadas sobre listas de `BreakoutResult`.

---

#### `compute_session_stats(results, asset="") → pd.DataFrame`

Estadísticas agregadas por sesión.

| Parámetro | Tipo | Descripción |
|-----------|------|-------------|
| `results` | `list[BreakoutResult]` | Resultados de breakout |
| `asset` | `str` | Nombre del activo |

**Retorna:** `pd.DataFrame` indexado por `(asset, session)` con métricas:
- Conteos: `total_ranges`, `breakout_up_count`, `breakout_down_count`, `no_breakout_count`
- Porcentajes: `breakout_up_pct`, `breakout_down_pct`
- MFE: `avg/median/std_favorable_excursion_up/down`
- Drawdown: `avg/std/median_drawdown_to_mfe_up/down`
- R:R: `avg_reward_risk_ratio_up/down`, `rr_ratio_1std_up/down` (conservador: MFE / (dd_mean + dd_std))
- Rango: `avg_range_size_pips`
- Score: `best_session_score` (frecuencia × MFE promedio)

---

#### `compute_summary_table(stats) → pd.DataFrame`

Tabla resumen: mejor sesión por activo.

**Retorna:** `pd.DataFrame` con columnas `asset`, `best_session`, `direction_bias`, `avg_move`, `confidence`.

---

#### `compute_monthly_breakdown(results, asset) → pd.DataFrame`

Estacionalidad mensual por sesión.

**Retorna:** columnas `asset`, `year_month`, `session`, conteos de breakout, `avg_favorable_excursion`.

---

#### `classify_reward_risk(results, asset) → pd.DataFrame`

Clasifica breakouts por tier de R:R.

| Tier | Condición |
|------|-----------|
| Excellent | R:R >= 3 |
| Good | R:R >= 2 |
| Marginal | R:R >= 1 |
| Poor | R:R < 1 |

**Retorna:** columnas `asset`, `session`, `classification`, `count`, `pct`.

---

#### `compute_offset_comparison(results_by_offset, asset) → pd.DataFrame`

Compara métricas entre múltiples offsets de inicio de rango.

| Parámetro | Tipo | Descripción |
|-----------|------|-------------|
| `results_by_offset` | `dict[int, list[BreakoutResult]]` | Resultados agrupados por offset (minutos) |
| `asset` | `str` | Nombre del activo |

**Retorna:** `pd.DataFrame` indexado por `(offset, session)` con métricas de MFE, drawdown, R:R, breakout rate, etc.

---

#### `compute_seasonal_stats(results, asset) → pd.DataFrame`

Agrega métricas por mes calendario (1-12) y sesión.

---

#### `compute_seasonal_offset_matrix(results_by_offset, asset, metric) → dict[str, pd.DataFrame]`

Retorna `{session_name: DataFrame}` donde filas=meses, columnas=offsets, valores=`metric`.

---

#### `compute_dow_stats(results, asset) → pd.DataFrame`

Agrega métricas por día de la semana (0=Lun … 6=Dom) y sesión.

---

#### `compute_dow_offset_matrix(results_by_offset, asset, metric) → dict[str, pd.DataFrame]`

Igual que `compute_seasonal_offset_matrix` pero filas=día de semana.

---

### `src/strategy_simulator.py`

Simula estrategias de trading con TP/SL fijos sobre los breakouts.

---

#### `simulate_fixed_tp_sl(results, df, tp_pips, sl_pips, pip_multiplier, session_filter=None) → list[TradeResult]`

Simula entradas en el breakout con TP y SL fijos en pips.

| Parámetro | Tipo | Descripción |
|-----------|------|-------------|
| `results` | `list[BreakoutResult]` | Breakouts sobre los que simular |
| `df` | `pd.DataFrame` | DataFrame OHLC completo |
| `tp_pips` | `float` | Take profit en pips (default: 10.0) |
| `sl_pips` | `float` | Stop loss en pips (default: 10.0) |
| `pip_multiplier` | `float` | Multiplicador del activo (ej: 10000 para GBPUSD) |
| `session_filter` | `str \| None` | Filtrar solo una sesión (ej: `"london"`) |

**Retorna:** `list[TradeResult]`

**Lógica candle-by-candle:**
- Precio de entrada = nivel de breakout.
- TP y SL se calculan desde entry_price en pips.
- Si TP y SL ocurren en la misma candle → gana el más cercano al open.
- Si no se alcanza TP/SL antes de `session_end_time` → `outcome = "timeout"`.

---

#### `trades_to_dataframe(trades) → pd.DataFrame`

Convierte lista de `TradeResult` a DataFrame con columnas derivadas adicionales: `dow`, `month`, `year`, `won`, `hour_of_breakout`.

---

#### Dataclass `TradeResult`

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `date` | `str` | Fecha |
| `session` | `str` | Sesión |
| `direction` | `str` | `"long"` o `"short"` |
| `entry_price` | `float` | Precio de entrada |
| `tp_price` | `float` | Nivel de take profit |
| `sl_price` | `float` | Nivel de stop loss |
| `exit_price` | `float` | Precio de salida real |
| `outcome` | `str` | `"tp"`, `"sl"`, o `"timeout"` |
| `pnl_pips` | `float` | P&L en pips |
| `entry_time` | `pd.Timestamp` | Timestamp de entrada |
| `exit_time` | `pd.Timestamp` | Timestamp de salida |
| `duration_candles` | `int` | Duración en candles |
| `duration_minutes` | `float` | Duración en minutos |
| `range_size_pips` | `float` | Tamaño del rango de referencia |
| `breakout_candle_number` | `int` | Número de candle post-rango donde ocurrió el breakout |
| `candles_remaining_in_session` | `int` | Candles restantes en sesión al momento de entrada |
| `tp_pips` | `float` | TP configurado |
| `sl_pips` | `float` | SL configurado |

---

### `src/strategy_analysis.py`

Análisis estadístico completo de resultados de estrategia.

---

#### Funciones de cómputo

| Función | Entrada | Retorna |
|---------|---------|---------|
| `compute_overall_stats(trades_df)` | DataFrame de trades | `dict` con win_rate, ev_pips, profit_factor, etc. |
| `compute_direction_stats(trades_df)` | DataFrame de trades | DataFrame indexado por direction con métricas por long/short |
| `compute_range_size_analysis(trades_df, bin_width=5.0)` | DataFrame de trades | Win rate por bins de tamaño de rango |
| `compute_time_to_outcome(trades_df)` | DataFrame de trades | Duración media/mediana/P25/P75 por outcome (tp/sl/timeout) |
| `compute_dow_seasonality(trades_df)` | DataFrame de trades | Win rate y P&L por día de semana |
| `compute_monthly_seasonality(trades_df)` | DataFrame de trades | Win rate y P&L por mes |
| `compute_yearly_stats(trades_df)` | DataFrame de trades | Win rate y P&L por año |
| `compute_equity_curve(trades_df)` | DataFrame de trades | DataFrame con cumulative_pnl, peak, drawdown por trade |
| `compute_streaks(trades_df)` | DataFrame de trades | `dict` con max/avg rachas ganadoras y perdedoras |
| `compute_breakout_timing(trades_df)` | DataFrame de trades | Win rate por número de candle del breakout |
| `compute_gap_analysis(trades_df)` | DataFrame de trades | Win rate por gap ratio (gap / entry price) |
| `compute_tp_feasibility(trades_df)` | DataFrame de trades | Win rate por TP como % del rango |

---

#### Funciones de visualización (`strategy_analysis.py`)

| Función | Descripción |
|---------|-------------|
| `plot_outcome_pie(trades_df)` | Pie chart: distribución TP/SL/timeout |
| `plot_equity_curve(eq_df)` | Curva de equity + drawdown |
| `plot_range_size_win_rate(range_df)` | Bars: win rate por tamaño de rango |
| `plot_time_to_outcome(trades_df)` | Histogramas superpuestos: duración TP vs SL |
| `plot_dow_win_rate(dow_df)` | Bars: win rate por día de semana |
| `plot_monthly_win_rate(monthly_df)` | Bars: win rate por mes |
| `plot_yearly_consistency(yearly_df)` | Bars + línea P&L por año |
| `plot_streak_distribution(streaks)` | Histograma de rachas |
| `plot_breakout_timing_win_rate(timing_df)` | Bars: win rate por candle de breakout |
| `plot_range_size_heatmap(trades_df)` | Heatmap: rango x dirección |
| `plot_trade(df, trade_row, config)` | Candlestick de un trade individual con zonas de rango, entry, TP, SL |

---

### `src/visualizer.py`

Visualizaciones para análisis de rangos y breakouts (sin estrategia).

| Función | Descripción |
|---------|-------------|
| `plot_single_range(df, breakout_result, config, show_candles=True)` | Candlestick con zona de rango, breakout marker y fin de sesión |
| `plot_session_stats(stats, asset)` | Bars: % breakout por sesión + línea MFE |
| `plot_distribution(results, asset, session)` | Histogramas: MFE UP vs DOWN para una sesión |
| `plot_heatmap(stats, metric)` | Heatmap: sesiones x activos |
| `plot_mfe_vs_drawdown(results, asset, session)` | Scatter MFE vs drawdown con líneas R:R de referencia |
| `plot_reward_risk_by_session(stats, asset)` | Bars: R:R UP vs DOWN por sesión |
| `plot_reward_risk_classification(classification_df, asset)` | Bars apiladas: distribución de tiers R:R |
| `plot_offset_comparison(offset_stats, asset, metric)` | Bars: comparación de métrica entre offsets |
| `plot_offset_line_comparison(offset_stats, asset)` | Grid 7x2: múltiples métricas por offset |
| `plot_seasonality_heatmap(seasonal_stats, asset, metric)` | Heatmap: meses x sesiones |
| `plot_seasonal_line(seasonal_stats, asset, metric)` | Líneas: métrica por mes por sesión |
| `plot_dow_heatmap(dow_stats, asset, metric)` | Heatmap: DOW x sesiones |
| `plot_dow_line(dow_stats, asset, metric)` | Líneas: métrica por DOW por sesión |
| `plot_drawdown_distribution(results, asset)` | Grid 4 subplots: histogramas de drawdown-to-MFE por sesión |
| `plot_mfe_distribution(results, asset)` | Grid 4 subplots: histogramas de MFE por sesión |

---

### `src/pipeline.py`

Runner paralelo para análisis multi-activo/multi-offset.

---

#### `run_asset_offsets(args) → tuple[str, dict[int, list[BreakoutResult]]]`

Diseñada para correr en subproceso (compatible con `multiprocessing.Pool`).

| Parámetro | Tipo | Descripción |
|-----------|------|-------------|
| `args` | `tuple` | `(asset, csv_path, config, offsets_list)` |

**Retorna:** `(asset_name, {offset_minutes: [BreakoutResult, ...]})`.

Carga su propia copia de datos (no picklea DataFrames grandes). Hace deepcopy del config por offset para evitar mutación.

---

## Flujo típico de uso (pipeline completo)

```python
from src.data_loader import load_csv, load_config
from src.range_builder import build_ranges
from src.breakout_analyzer import analyze_breakouts
from src.statistics import compute_session_stats
from src.strategy_simulator import simulate_fixed_tp_sl, trades_to_dataframe
from src.strategy_analysis import compute_overall_stats

# 1. Cargar datos y configuración
config = load_config("config/settings.yaml")
df = load_csv("data/GBPUSD_M5.csv")

# 2. Construir rangos de sesión
ranges = build_ranges(df, config, asset="GBPUSD")

# 3. Detectar breakouts y medir excursión
results = analyze_breakouts(df, ranges, config, asset="GBPUSD")

# 4. Estadísticas de breakout
stats = compute_session_stats(results, asset="GBPUSD")

# 5. Simular estrategia TP/SL fija
trades = simulate_fixed_tp_sl(
    results, df,
    tp_pips=10.0, sl_pips=10.0,
    pip_multiplier=10000.0,
    session_filter="london"
)
trades_df = trades_to_dataframe(trades)

# 6. Estadísticas de estrategia
overall = compute_overall_stats(trades_df)
```

---

## Configuración: `config/settings.yaml`

```yaml
sessions:
  sydney:  { name: "Sydney",   open_utc: "22:00", next_session: "asia"     }
  asia:    { name: "Asia",     open_utc: "00:00", next_session: "london"   }
  london:  { name: "London",   open_utc: "08:00", next_session: "new_york" }
  new_york:{ name: "New York", open_utc: "13:00", next_session: "sydney"   }

range:
  duration_minutes: 95
  offset_minutes: 0

candle_timeframe_minutes: 5

assets:
  EURUSD: { pip_multiplier: 10000 }
  AUDUSD: { pip_multiplier: 10000 }
  GBPUSD: { pip_multiplier: 10000 }
  USDJPY: { pip_multiplier: 100  }
  XAUUSD: { pip_multiplier: 10   }
```

---

## Dependencias

```
pandas>=1.5,<3
numpy>=1.24,<2
matplotlib>=3.7,<4
mplfinance>=0.12,<1
pyyaml>=6.0,<7
```

---

## Notas para integración con LangGraph

- **Todas las funciones son puras** (sin estado global): seguras para llamar desde nodos de un agente.
- **Las visualizaciones retornan `plt.Figure`**: el agente puede guardarlas con `fig.savefig(path)` o serializar a base64.
- **`BreakoutResult` y `TradeResult` son dataclasses**: fáciles de serializar a JSON con `dataclasses.asdict()`.
- **El análisis multi-activo** puede paralelizarse con `pipeline.run_asset_offsets` via `multiprocessing.Pool`.
- **`compute_overall_stats`** retorna un `dict` plano: ideal como output de un nodo que resume una estrategia.
- **Las funciones de estadísticas** reciben listas de dataclasses y retornan DataFrames: conviértelos a dict con `df.to_dict(orient="records")` para pasar entre nodos.
