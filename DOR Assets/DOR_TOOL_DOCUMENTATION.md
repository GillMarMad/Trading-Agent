# DOR Assets — Documentación para Integración en Agente LangGraph

## Descripción General

Este sistema es una herramienta de **análisis cuantitativo financiero** centrada en la **Distribución de Retornos (DOR)** de activos forex e índices bursátiles. Descarga datos históricos de velas OHLCV desde la API de Dukascopy, calcula métricas estadísticas sobre las distribuciones de retornos y genera análisis de riesgo de cola.

**Activos soportados**: EURUSD, GBPUSD, USDJPY, XAUUSD, SP500, NASDAQ100  
**Temporalidades**: Diaria, Semanal, Mensual  
**Fuente de datos**: [Dukascopy API](https://jetta.dukascopy.com/v1/candles/day)

---

## Estructura de Archivos

```
DOR Assets/
├── dukascopy_download.py       # Módulo principal (clase DukascopyDownloader)
├── Downloader.py               # Script de ejemplo de uso
├── requirements.txt            # Dependencias Python
├── data/
│   ├── EURUSD/
│   │   ├── EURUSDDaily.csv
│   │   ├── EURUSDWeekly.csv
│   │   └── EURUSDMonthly.csv
│   ├── GBPUSD/
│   ├── USDJPY/
│   ├── XAUUSD/
│   ├── SP500/
│   └── NASDAQ100/
├── notebooks/
│   └── {ASSET}/
│       ├── DOR_{ASSET}_Daily.ipynb
│       ├── DOR_{ASSET}_Weekly.ipynb
│       └── DOR_{ASSET}_Monthly.ipynb
└── templates/
    ├── ATRP Template.xlsx
    └── Distribucion de Retorno Template.xlsx
```

---

## Módulo Principal: `dukascopy_download.py`

### Clase `DukascopyDownloader`

Clase central que encapsula toda la lógica de descarga y transformación de datos.

---

### `__init__(timeout: int = 30)`

Inicializa el downloader con una sesión HTTP.

| Parámetro | Tipo | Default | Descripción |
|-----------|------|---------|-------------|
| `timeout` | int | 30 | Tiempo límite en segundos para las peticiones HTTP |

```python
downloader = DukascopyDownloader(timeout=30)
```

---

### `get_candles(pair, year_from, year_to=None, side="BID") → pd.DataFrame`

**Método principal.** Descarga y devuelve velas OHLCV diarias para un activo y rango de años.

| Parámetro | Tipo | Default | Descripción |
|-----------|------|---------|-------------|
| `pair` | str | — | Par de activo en formato `"EUR-USD"`, `"GBP-USD"`, `"XAU-USD"`, etc. |
| `year_from` | int | — | Año de inicio de la descarga |
| `year_to` | int | `None` | Año de fin (inclusive). Si es `None`, descarga solo `year_from` |
| `side` | str | `"BID"` | Lado del precio: `"BID"` o `"ASK"` |

**Retorna**: `pd.DataFrame` con columnas `[date, open, high, low, close, volume]` indexado por fecha UTC.

```python
df = downloader.get_candles("EUR-USD", 2015, 2026, side="BID")
```

---

### `resample(df, timeframe="W") → pd.DataFrame`

Reagrupa velas diarias a temporalidades superiores. Aplica agregación OHLCV correcta (open=primero, high=máx, low=mín, close=último, volume=suma).

| Parámetro | Tipo | Default | Descripción |
|-----------|------|---------|-------------|
| `df` | pd.DataFrame | — | DataFrame de velas diarias (salida de `get_candles`) |
| `timeframe` | str | `"W"` | Temporalidad destino: `"W"` (semanal), `"ME"` (mensual), `"QE"` (trimestral), `"YE"` (anual) |

**Retorna**: `pd.DataFrame` en la temporalidad indicada con las mismas columnas.

```python
df_weekly  = downloader.resample(df, "W")
df_monthly = downloader.resample(df, "ME")
```

---

### `to_csv(df, path) → None`

Exporta un DataFrame a un archivo CSV.

| Parámetro | Tipo | Descripción |
|-----------|------|-------------|
| `df` | pd.DataFrame | DataFrame a exportar |
| `path` | str | Ruta de destino del archivo |

```python
downloader.to_csv(df, "./data/EURUSD/EURUSDDaily.csv")
```

---

### `_fetch(pair, year, side) → dict` *(privado)*

Realiza la petición HTTP a la API de Dukascopy y retorna los datos comprimidos en formato delta.

**URL del endpoint**: `https://jetta.dukascopy.com/v1/candles/day/{pair}/{side}/{year}`

---

### `_decompress(data) → pd.DataFrame` *(privado)*

Decodifica el formato delta comprimido de la API de Dukascopy y lo convierte en un DataFrame OHLCV estándar con timestamps UTC.

---

## Métricas Calculadas en los Notebooks

Los notebooks de análisis calculan dos métricas de retorno fundamentales sobre cada activo:

### 1. Retorno Close-to-Close (C2C)

Mide el movimiento direccional entre cierres consecutivos.

```
C2C = 100 * (close_t - close_{t-1}) / close_{t-1}
```

### 2. Retorno Low-to-High (L2H)

Mide el rango intradía (volatilidad realizada de la vela).

```
L2H = 100 * (high - low) / low
```

---

## Pipeline Completo de Análisis (por Notebook)

Cada notebook cubre 14 secciones analíticas:

| # | Sección | Descripción |
|---|---------|-------------|
| 1 | **Carga y Actualización** | Carga CSV existente, descarga velas recientes faltantes, calcula C2C y L2H |
| 2 | **Estadística Descriptiva** | Media, desv. estándar, sesgo, curtosis, mín/máx para C2C y L2H |
| 3 | **Histogramas** | Distribución de retornos con curva normal teórica superpuesta |
| 4 | **Tabla de Frecuencias** | Frecuencias absolutas y relativas por intervalos (bins de 0.25% por defecto) |
| 5 | **Probabilidades Sigma** | Comparación empírica vs teórica normal a ±0.5σ hasta ±4σ |
| 6 | **Percentiles** | P1, P5, P10, ..., P90, P95, P99 para ambas métricas |
| 7 | **Box Plots** | Visualización de cuartiles y outliers |
| 8 | **Volatilidad Rolling** | Desv. estándar rolling con ventanas de 20, 60 y 252 períodos |
| 9 | **Análisis por Día de Semana** | Media y mediana de retornos por día (Lun-Vie) |
| 10 | **Evolución Anual** | Tendencia de volatilidad y rango intradía por año |
| 11 | **QQ-Plots y Normalidad** | Evaluación de normalidad con test Shapiro-Wilk |
| 12 | **Riesgo de Cola** | Movimientos extremos más allá de ±2σ y ±3σ; top 15 movimientos |
| 13 | **CDF Empírica** | Función de distribución acumulada empírica vs teórica |
| 14 | **Resumen Ejecutivo** | Tabla consolidada con métricas clave del activo |

---

## Esquema de Datos de Salida

### DataFrame de Velas (`get_candles`)

```python
pd.DataFrame({
    "date":   pd.DatetimeTZDtype(tz="UTC"),  # índice
    "open":   float,
    "high":   float,
    "low":    float,
    "close":  float,
    "volume": float
})
```

### Objeto de Análisis DOR (para el agente)

```python
{
    "asset":        str,          # "EURUSD"
    "timeframe":    str,          # "Daily" | "Weekly" | "Monthly"
    "period_start": str,          # "2015-01-01"
    "period_end":   str,          # "2026-05-01"
    "candles":      int,          # número de velas analizadas
    "c2c": {
        "mean":       float,      # retorno medio
        "std":        float,      # desviación estándar
        "skew":       float,      # sesgo
        "kurtosis":   float,      # curtosis (exceso)
        "min":        float,
        "max":        float,
        "percentiles": {          # claves: "P1", "P5", ..., "P99"
            "P1": float, "P5": float, "P10": float,
            "P25": float, "P50": float, "P75": float,
            "P90": float, "P95": float, "P99": float
        }
    },
    "l2h": {
        "mean":       float,
        "std":        float,
        "median":     float,
        "percentiles": { ... }    # misma estructura que c2c
    },
    "sigma_table": {              # probabilidades empíricas vs normal
        "0.5": {"empirical": float, "theoretical": float},
        "1.0": {...}, "1.5": {...}, "2.0": {...},
        "2.5": {...}, "3.0": {...}, "3.5": {...}, "4.0": {...}
    },
    "tail_risk": {
        "beyond_2sigma_count":    int,
        "beyond_3sigma_count":    int,
        "expected_2sigma":        float,  # bajo distribución normal
        "expected_3sigma":        float,
        "top_15_up":   list[dict],        # [{date, return}, ...]
        "top_15_down": list[dict]
    },
    "weekday_stats": {            # claves: "Monday" ... "Friday"
        "Monday": {"mean": float, "median": float},
        ...
    },
    "yearly_volatility": {        # clave: año (int)
        2015: {"std_c2c": float, "mean_l2h": float},
        ...
    }
}
```

---

## Integración como Herramientas LangGraph

A continuación se definen las herramientas (`tools`) recomendadas para exponer este sistema a un agente LangGraph.

---

### Tool 1: `download_candles`

Descarga velas OHLCV desde Dukascopy.

```python
from langchain_core.tools import tool
from dukascopy_download import DukascopyDownloader

@tool
def download_candles(pair: str, year_from: int, year_to: int, side: str = "BID") -> dict:
    """
    Descarga velas OHLCV diarias desde Dukascopy para un activo y rango de años.
    
    Args:
        pair: Par del activo. Ejemplos: "EUR-USD", "GBP-USD", "XAU-USD", "US30-USD".
        year_from: Año de inicio (inclusive).
        year_to: Año de fin (inclusive).
        side: "BID" o "ASK". Por defecto "BID".
    
    Returns:
        Diccionario serializable con las velas: {date, open, high, low, close, volume}.
    """
    dl = DukascopyDownloader()
    df = dl.get_candles(pair, year_from, year_to, side=side)
    return df.reset_index().to_dict(orient="records")
```

---

### Tool 2: `resample_candles`

Reagrupa velas a una temporalidad superior.

```python
@tool
def resample_candles(records: list[dict], timeframe: str) -> list[dict]:
    """
    Convierte velas diarias a una temporalidad superior.
    
    Args:
        records: Lista de velas diarias (salida de download_candles).
        timeframe: "W" (semanal), "ME" (mensual), "QE" (trimestral), "YE" (anual).
    
    Returns:
        Lista de velas en la temporalidad indicada.
    """
    import pandas as pd
    dl = DukascopyDownloader()
    df = pd.DataFrame(records).set_index("date")
    df.index = pd.to_datetime(df.index, utc=True)
    resampled = dl.resample(df, timeframe)
    return resampled.reset_index().to_dict(orient="records")
```

---

### Tool 3: `calculate_returns`

Calcula los retornos C2C y L2H sobre las velas.

```python
@tool
def calculate_returns(records: list[dict]) -> list[dict]:
    """
    Calcula los retornos Close-to-Close (C2C) y Low-to-High (L2H) para cada vela.
    
    C2C mide el movimiento direccional entre cierres. L2H mide el rango intradía.
    
    Args:
        records: Lista de velas OHLCV (salida de download_candles o resample_candles).
    
    Returns:
        Lista de registros con columnas adicionales: c2c (%), l2h (%).
    """
    import pandas as pd
    df = pd.DataFrame(records)
    df["c2c"] = 100 * (df["close"] - df["close"].shift(1)) / df["close"].shift(1)
    df["l2h"] = 100 * (df["high"] - df["low"]) / df["low"]
    return df.dropna(subset=["c2c"]).to_dict(orient="records")
```

---

### Tool 4: `descriptive_stats`

Estadística descriptiva completa para los retornos.

```python
@tool
def descriptive_stats(records: list[dict], metric: str = "c2c") -> dict:
    """
    Calcula estadística descriptiva completa para una métrica de retorno.
    
    Args:
        records: Lista de velas con retornos calculados (salida de calculate_returns).
        metric: "c2c" (close-to-close) o "l2h" (low-to-high).
    
    Returns:
        Diccionario con: mean, std, skew, kurtosis, min, max, count y percentiles P1-P99.
    """
    import pandas as pd
    from scipy import stats as sp
    
    series = pd.DataFrame(records)[metric].dropna()
    percentiles = [1, 5, 10, 25, 50, 75, 90, 95, 99]
    
    return {
        "metric":     metric,
        "count":      int(len(series)),
        "mean":       round(float(series.mean()), 6),
        "std":        round(float(series.std()), 6),
        "skew":       round(float(sp.skew(series)), 4),
        "kurtosis":   round(float(sp.kurtosis(series)), 4),
        "min":        round(float(series.min()), 6),
        "max":        round(float(series.max()), 6),
        "percentiles": {
            f"P{p}": round(float(series.quantile(p / 100)), 6)
            for p in percentiles
        }
    }
```

---

### Tool 5: `sigma_probabilities`

Compara probabilidades empíricas vs distribución normal teórica.

```python
@tool
def sigma_probabilities(records: list[dict], metric: str = "c2c") -> dict:
    """
    Calcula la probabilidad empírica de que un retorno caiga dentro de ±Nσ
    y la compara con la predicción de la distribución normal teórica.
    
    Args:
        records: Lista de velas con retornos (salida de calculate_returns).
        metric: "c2c" o "l2h".
    
    Returns:
        Tabla con sigmas de 0.5 a 4.0: {"0.5": {"empirical": %, "theoretical": %}, ...}
    """
    import pandas as pd
    from scipy import stats as sp
    import numpy as np
    
    series = pd.DataFrame(records)[metric].dropna()
    mu, sigma = series.mean(), series.std()
    sigmas = [0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0]
    
    result = {}
    for s in sigmas:
        empirical   = float(((series >= mu - s*sigma) & (series <= mu + s*sigma)).mean() * 100)
        theoretical = float((sp.norm.cdf(s) - sp.norm.cdf(-s)) * 100)
        result[str(s)] = {
            "empirical":   round(empirical, 2),
            "theoretical": round(theoretical, 2)
        }
    return result
```

---

### Tool 6: `tail_risk_analysis`

Analiza eventos extremos más allá de los umbrales sigma.

```python
@tool
def tail_risk_analysis(records: list[dict], metric: str = "c2c") -> dict:
    """
    Identifica movimientos extremos más allá de ±2σ y ±3σ y lista los top 15
    movimientos alcistas y bajistas del histórico.
    
    Args:
        records: Lista de velas con retornos (salida de calculate_returns).
        metric: "c2c" o "l2h".
    
    Returns:
        Diccionario con conteos de eventos extremos, expectativas teóricas y top 15 movimientos.
    """
    import pandas as pd
    from scipy import stats as sp
    
    df = pd.DataFrame(records)
    series = df[metric].dropna()
    mu, sigma = series.mean(), series.std()
    n = len(series)
    
    beyond_2 = int(((series < mu - 2*sigma) | (series > mu + 2*sigma)).sum())
    beyond_3 = int(((series < mu - 3*sigma) | (series > mu + 3*sigma)).sum())
    
    top15_up   = df.nlargest(15, metric)[["date", metric]].to_dict(orient="records")
    top15_down = df.nsmallest(15, metric)[["date", metric]].to_dict(orient="records")
    
    return {
        "beyond_2sigma_count":    beyond_2,
        "beyond_3sigma_count":    beyond_3,
        "expected_2sigma_normal": round((1 - (sp.norm.cdf(2) - sp.norm.cdf(-2))) * n, 2),
        "expected_3sigma_normal": round((1 - (sp.norm.cdf(3) - sp.norm.cdf(-3))) * n, 2),
        "top_15_up":   top15_up,
        "top_15_down": top15_down
    }
```

---

### Tool 7: `load_local_csv`

Carga datos ya descargados desde el sistema de archivos local.

```python
@tool
def load_local_csv(asset: str, timeframe: str) -> list[dict]:
    """
    Carga un CSV de velas previamente guardado en el directorio local /data/.
    
    Args:
        asset: Nombre del activo en mayúsculas: "EURUSD", "GBPUSD", "USDJPY",
               "XAUUSD", "SP500", "NASDAQ100".
        timeframe: "Daily", "Weekly" o "Monthly".
    
    Returns:
        Lista de velas OHLCV como registros.
    
    Raises:
        FileNotFoundError si el archivo no existe en la ruta esperada.
    """
    import pandas as pd
    path = f"./data/{asset}/{asset}{timeframe}.csv"
    df = pd.read_csv(path, parse_dates=["date"])
    return df.to_dict(orient="records")
```

---

## Flujo de Datos Recomendado para el Agente

```
Usuario pregunta sobre un activo
        │
        ▼
load_local_csv(asset, timeframe)
    ── si no existe ──►  download_candles(pair, year_from, year_to)
                                │
                                ▼
                         resample_candles(records, timeframe)  [opcional]
        │
        ▼
calculate_returns(records)
        │
        ├──► descriptive_stats(records, "c2c")
        ├──► descriptive_stats(records, "l2h")
        ├──► sigma_probabilities(records, "c2c")
        └──► tail_risk_analysis(records, "c2c")
                │
                ▼
        Respuesta consolidada al usuario
```

---

## Pares de Activos Soportados

| Nombre | `pair` para API | `asset` para CSV |
|--------|----------------|-----------------|
| Euro / Dólar | `"EUR-USD"` | `"EURUSD"` |
| Libra / Dólar | `"GBP-USD"` | `"GBPUSD"` |
| Dólar / Yen | `"USD-JPY"` | `"USDJPY"` |
| Oro / Dólar | `"XAU-USD"` | `"XAUUSD"` |
| S&P 500 | `"US30-USD"` (verificar) | `"SP500"` |
| NASDAQ 100 | `"NAS100-USD"` (verificar) | `"NASDAQ100"` |

> **Nota**: Los pares exactos de índices para la API de Dukascopy pueden variar. Verificar con `_fetch()` directamente si falla la descarga.

---

## Dependencias

```
requests>=2.28
pandas>=2.0
scipy>=1.10
matplotlib>=3.7
numpy>=1.24
```

Instalar con:

```bash
pip install -r requirements.txt
```

---

## Ejemplo Completo de Integración LangGraph

```python
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langchain_anthropic import ChatAnthropic

# 1. Definir las tools
tools = [
    download_candles,
    resample_candles,
    calculate_returns,
    descriptive_stats,
    sigma_probabilities,
    tail_risk_analysis,
    load_local_csv,
]

# 2. Crear el modelo con las tools
model = ChatAnthropic(model="claude-sonnet-4-6").bind_tools(tools)

# 3. Definir el grafo del agente
tool_node = ToolNode(tools)

def agent_node(state):
    messages = state["messages"]
    response = model.invoke(messages)
    return {"messages": [response]}

def should_continue(state):
    last = state["messages"][-1]
    return "tools" if last.tool_calls else END

graph = StateGraph(dict)
graph.add_node("agent", agent_node)
graph.add_node("tools", tool_node)
graph.set_entry_point("agent")
graph.add_conditional_edges("agent", should_continue)
graph.add_edge("tools", "agent")

app = graph.compile()

# 4. Ejecutar
result = app.invoke({
    "messages": [{
        "role": "user",
        "content": "¿Cuál es la distribución de retornos diarios del EURUSD en los últimos 5 años?"
    }]
})
```

---

## Notas de Implementación

- La API de Dukascopy retorna datos en formato **delta comprimido**; el método `_decompress` maneja la decodificación automáticamente.
- Los timestamps están en **UTC**. Tener en cuenta al hacer joins con otras fuentes de datos.
- Los retornos C2C se calculan con `shift(1)`, por lo que la primera fila siempre será `NaN`.
- Para el análisis de L2H en velas **semanales o mensuales**, el significado cambia: mide el rango total de la vela agregada, no el intradía.
- Los archivos CSV locales ya existen en `./data/{ASSET}/` para todos los activos soportados con datos desde 2015.
