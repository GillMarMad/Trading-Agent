# Seasonality Tool — Documentación

Herramienta de análisis de estacionalidad para agentes LangGraph. Analiza patrones históricos mensuales del **DXY** (Dollar Index) y el **S&P 500** a partir de datos de precios mensuales.

---

## Instalación de dependencias

```bash
pip install langchain-core pandas numpy
```

---

## Instrumentos disponibles

| Código | Descripción | Datos desde |
|--------|-------------|-------------|
| `dxy` | US Dollar Index (DXY) | 1970 |
| `sp500` | S&P 500 | 2003 |

---

## Uso con LangGraph

```python
from seasonality_tool import SEASONALITY_TOOLS

# Enlazar todas las tools a un modelo
llm_with_tools = llm.bind_tools(SEASONALITY_TOOLS)

# O pasar directamente al nodo de tools de LangGraph
from langgraph.prebuilt import create_react_agent

agent = create_react_agent(llm, tools=SEASONALITY_TOOLS)
```

---

## Referencia de funciones

### `get_monthly_seasonality(instrument)`

Devuelve estadísticas de retorno para cada mes del año.

**Parámetros**
- `instrument` — `"dxy"` o `"sp500"`

**Retorna** — JSON con los siguientes campos por mes:

| Campo | Descripción |
|-------|-------------|
| `mean_return_pct` | Retorno promedio histórico del mes (%) |
| `median_return_pct` | Retorno mediano (%) |
| `std_dev_pct` | Desviación estándar (%) |
| `win_rate_pct` | % de años en que el mes cerró positivo |
| `positive_months` | Conteo de meses con retorno > 0 |
| `negative_months` | Conteo de meses con retorno < 0 |
| `n_observations` | Total de observaciones históricas |

**Ejemplo de pregunta para el agente:**  
> "¿Cuál es la estacionalidad mensual del DXY?"

---

### `get_quarterly_seasonality(instrument)`

Agrega la estacionalidad por trimestre (Q1–Q4).

**Parámetros**
- `instrument` — `"dxy"` o `"sp500"`

**Retorna** — JSON con los siguientes campos por trimestre:

| Campo | Descripción |
|-------|-------------|
| `mean_return_pct` | Retorno promedio del trimestre (%) |
| `median_return_pct` | Retorno mediano (%) |
| `std_dev_pct` | Desviación estándar (%) |
| `win_rate_pct` | % de trimestres que cerraron positivos |
| `n_observations` | Total de observaciones |

**Ejemplo de pregunta para el agente:**  
> "¿Qué trimestre es históricamente el más fuerte para el S&P 500?"

---

### `get_seasonality_summary(instrument)`

Resumen ejecutivo de la estacionalidad: mejores/peores meses, comparativa semestral, mejor/peor trimestre. Para el S&P 500 incluye además el análisis del efecto **"Sell in May and Go Away"**.

**Parámetros**
- `instrument` — `"dxy"` o `"sp500"`

**Retorna** — JSON con:

| Campo | Descripción |
|-------|-------------|
| `best_months` | Top 3 meses con mayor retorno promedio |
| `worst_months` | Top 3 meses con menor retorno promedio |
| `half_year_comparison` | Retorno acumulado H1 (Ene–Jun) vs H2 (Jul–Dic) |
| `best_quarter` | Trimestre con mejor retorno promedio |
| `worst_quarter` | Trimestre con peor retorno promedio |
| `sell_in_may` *(solo sp500)* | Estadísticas Nov–Abr vs May–Oct |

**Ejemplo de pregunta para el agente:**  
> "Dame un resumen de la estacionalidad del S&P 500 y dime si el efecto 'Sell in May' es real."

---

### `get_decade_seasonality(instrument)`

Retornos promedio mensuales desagregados por década, útil para detectar si los patrones de estacionalidad son estables o han cambiado con el tiempo.

**Parámetros**
- `instrument` — `"dxy"` o `"sp500"`

**Retorna** — JSON con una entrada por década (`"1970s"`, `"1980s"`, …), y dentro de cada una el retorno promedio para cada mes.

**Ejemplo de pregunta para el agente:**  
> "¿Ha cambiado la estacionalidad del DXY en enero entre los años 80 y los 2000?"

---

### `get_cumulative_seasonality(instrument)`

Calcula la curva de estacionalidad acumulada: la suma acumulada de retornos promedios mensuales desde enero hasta diciembre. Muestra el "camino típico" de un año.

**Parámetros**
- `instrument` — `"dxy"` o `"sp500"`

**Retorna** — JSON con una lista ordenada (Ene → Dic) donde cada elemento incluye:

| Campo | Descripción |
|-------|-------------|
| `month` | Nombre del mes |
| `avg_return_pct` | Retorno promedio de ese mes (%) |
| `cumulative_return_pct` | Retorno acumulado desde enero hasta ese mes (%) |

**Ejemplo de pregunta para el agente:**  
> "¿En qué punto del año suele el S&P 500 llegar a su pico estacional?"

---

### `get_month_detail(instrument, month)`

Detalle completo de un mes específico: estadísticas globales + desglose año por año de todos los retornos históricos.

**Parámetros**
- `instrument` — `"dxy"` o `"sp500"`
- `month` — Entero de `1` (enero) a `12` (diciembre)

**Retorna** — JSON con:

| Campo | Descripción |
|-------|-------------|
| `summary.mean_return_pct` | Promedio histórico (%) |
| `summary.win_rate_pct` | Win rate (%) |
| `summary.best_year` / `worst_year` | Mejor y peor año registrado |
| `summary.best_return_pct` / `worst_return_pct` | Retornos extremos |
| `year_by_year` | Lista `[{year, return_pct}]` ordenada cronológicamente |

**Ejemplo de pregunta para el agente:**  
> "Muéstrame el historial completo de enero para el DXY."

---

## Interpretación de win rate

| Rango | Interpretación |
|-------|---------------|
| ≥ 60% | Sesgo alcista fuerte |
| 50–59% | Sesgo alcista moderado |
| 45–49% | Sesgo bajista moderado |
| < 45% | Sesgo bajista fuerte |

---

## Consideraciones

- La estacionalidad refleja probabilidades históricas, **no garantías**.
- Combinar con análisis técnico y fundamental antes de tomar decisiones.
- Eventos macroeconómicos extraordinarios pueden romper patrones estacionales.
- Los datos del DXY arrancan en 1970; los del S&P 500 en 2003 — las muestras tienen distinto tamaño.
