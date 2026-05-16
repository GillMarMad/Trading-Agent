# Macro Economic Scorecard — Documentación de Tool para LangGraph

## Descripción general

Esta herramienta genera un **scorecard macroeconómico** para 8 divisas principales (USD, EUR, GBP, JPY, AUD, CAD, CHF, NZD), comparando el último dato publicado de 7 indicadores contra la previsión del mercado (o el dato anterior). El resultado es un dict estructurado y una tabla HTML lista para visualizar.

**Fuente de datos**: `investing.com` — scraping via Selenium + `undetected-chromedriver` para evadir Cloudflare.  
**Fallback**: JSON local en `data/manual_data.json` con el último scrape exitoso.

---

## Archivos del proyecto

| Archivo | Rol |
|---|---|
| `macro_scorecard.ipynb` | Notebook principal (5 celdas) |
| `extract_indicator.py` | Módulo de scraping (Selenium) |
| `data/manual_data.json` | Caché persistente del último scrape |

---

## Constantes globales

### `CURRENCIES`
```python
['USD', 'EUR', 'GBP', 'JPY', 'AUD', 'CAD', 'CHF', 'NZD']
```
Orden en que aparecen en la tabla.

### `INDICATORS`
```python
['gdp', 'manufacturing_pmi', 'services_pmi', 'retail_sales', 'inflation', 'unemployment', 'interest_rate']
```

### `INDICATOR_LABELS`
Mapea cada key interno a su etiqueta en la tabla:

| Key interno | Etiqueta |
|---|---|
| `gdp` | GDP |
| `manufacturing_pmi` | MfgPMI |
| `services_pmi` | SvcPMI |
| `retail_sales` | RetSales |
| `inflation` | CPI |
| `unemployment` | Unemp |
| `interest_rate` | Rate |

### `INDICATOR_DIRECTION`
Define cómo se interpreta el dato (si un valor más alto es bueno o malo para la divisa):

| Indicador | Dirección |
|---|---|
| gdp | `higher_better` |
| manufacturing_pmi | `higher_better` |
| services_pmi | `higher_better` |
| retail_sales | `higher_better` |
| inflation | `higher_better` (fortaleza de divisa) |
| unemployment | `lower_better` |
| interest_rate | `higher_better` |

### `BG_COLORS` y `SCORE_VALUES`
```python
BG_COLORS    = {'blue': '#4ECDC4', 'red': '#FF6B6B', 'gray': '#D3D3D3'}
SCORE_VALUES = {'blue': 1,         'red': -1,         'gray': 0}
```

### `PMI_INDICATORS`
```python
{'manufacturing_pmi', 'services_pmi'}
```
Indicadores que usan lógica híbrida cuando no hay forecast disponible.

---

## Módulo `extract_indicator.py`

Módulo independiente que maneja todo el scraping via Selenium.

### Constantes de configuración

| Constante | Valor por defecto | Descripción |
|---|---|---|
| `HEADLESS` | `False` | Chrome visible (ayuda con Cloudflare) |
| `PAGE_TIMEOUT` | `60` s | Tiempo máximo esperando datos en página |
| `CF_TIMEOUT` | `90` s | Tiempo máximo esperando clearance de Cloudflare |
| `DELAY_MIN` | `1.5` s | Delay mínimo entre requests |
| `DELAY_MAX` | `3.0` s | Delay máximo entre requests |

---

### Funciones de `extract_indicator.py`

#### `_start_driver()`
**Privada.** Inicializa una instancia global de `undetected_chromedriver.Chrome` con opciones anti-detección.  
- Configura `--window-size=1366,768`, `--lang=en-US`, `--no-sandbox`  
- Guarda la instancia en el singleton `_driver`

---

#### `_ensure_driver()`
**Privada.** Llama a `_start_driver()` solo si `_driver` es `None`. Garantiza que haya exactamente un navegador abierto durante toda la sesión.

---

#### `close_driver()`
**Pública.** Cierra el navegador Chrome y libera el singleton `_driver`.  
Debe llamarse al terminar todos los fetches para liberar recursos.

```python
from extract_indicator import close_driver
close_driver()
```

---

#### `_wait_cf_clear(timeout=90) -> bool`
**Privada.** Espera hasta que desaparezca la página de verificación de Cloudflare ("Just a moment…").  
- Revisa el `title` de la página cada 1.5 s  
- Retorna `True` si la página cargó correctamente, `False` si expiró el timeout

---

#### `_fetch_page_html(url: str) -> str | None`
**Privada.** Navega a `url` con Selenium, espera a que Cloudflare libere el acceso, luego espera a que aparezca el elemento con texto `"Actual"` en el DOM.  
Retorna el `page_source` como string HTML o `None` si hubo error/timeout.

---

#### `find_indicator_div(soup: BeautifulSoup) -> dict | None`
**Pública.** Parsea el HTML de la página de investing.com y extrae los valores del bloque Actual / Forecast / Previous.

**Algoritmo**:
1. Busca un `<span>` cuyo texto sea exactamente `"Actual"`
2. Sube hasta 8 niveles en el árbol DOM buscando un `<div>` que también contenga `"Forecast"` y `"Previous"`
3. Por cada etiqueta, busca el `<span dir="ltr">` hermano que contiene el valor numérico
4. Retorna un dict con las tres claves en minúsculas

**Retorna**:
```python
{
    'actual':   '2.4%',   # string crudo de la página
    'forecast': '2.1%',
    'previous': '1.8%'
}
# o None si no encontró el bloque
```

---

#### `fetch_and_extract(url: str) -> dict | None`
**Pública.** Función de alto nivel que combina `_fetch_page_html` + `find_indicator_div` para una sola URL.  
Incluye delay aleatorio (`1.5–3.0 s`) al final para no saturar el servidor.

```python
from extract_indicator import fetch_and_extract
result = fetch_and_extract('https://www.investing.com/economic-calendar/unemployment-rate-300')
# {'actual': '4.2%', 'forecast': '4.1%', 'previous': '4.0%'}
```

---

#### `fetch_all_concurrent(url_list, max_concurrent=1, progress_callback=None) -> dict[str, dict | None]`
**Pública.** Fetches secuenciales de todas las URLs en `url_list` usando el mismo driver compartido.  
> Nota: `max_concurrent` existe por compatibilidad de API pero se ignora — el scraping es siempre secuencial para maximizar la tasa de éxito con Cloudflare.

**Parámetros**:
- `url_list`: lista de URLs a scrapear
- `max_concurrent`: ignorado (mantenido para compatibilidad)
- `progress_callback`: función opcional `(url, result, error) -> None` llamada tras cada URL

**Retorna**: dict `{url -> {'actual', 'forecast', 'previous'} | None}`

```python
from extract_indicator import fetch_all_concurrent, close_driver

urls = ['https://...url1', 'https://...url2']
results = fetch_all_concurrent(urls, progress_callback=lambda u,r,e: print(u, r))
close_driver()
```

---

## Notebook — Funciones principales (Cell 4 y 5)

### `_parse_num(val) -> float | None`
Convierte un string de la página (e.g. `"4.2%"`, `"1,234"`, `"—"`) a float.  
Elimina todo carácter que no sea dígito, punto o signo negativo.  
Retorna `None` si el valor es vacío, N/A, dash, o no parseable.

---

### `get_color(actual, forecast, previous, direction, indicator=None) -> str`
**Función central de scoring.** Determina si el indicador fue beat (blue), miss (red) o in-line (gray).

**Lógica estándar** (todos los indicadores excepto PMI sin forecast):
```
compare = forecast  (si existe)  sino  previous
diff    = actual - compare
si direction == 'lower_better': diff = -diff
blue  si diff > 0
red   si diff < 0
gray  si diff == 0 o compare es None
```

**Lógica híbrida PMI** (solo `manufacturing_pmi`/`services_pmi` cuando `forecast=None`):
```
Ambas condiciones deben coincidir:
  actual > 50  AND  actual > previous  →  blue   (expansión + mejorando)
  actual < 50  AND  actual < previous  →  red    (contracción + deteriorando)
  señales mixtas                       →  gray
```

**Parámetros**:
| Param | Tipo | Descripción |
|---|---|---|
| `actual` | `float \| None` | Valor publicado |
| `forecast` | `float \| None` | Previsión del mercado |
| `previous` | `float \| None` | Dato del período anterior |
| `direction` | `str` | `'higher_better'` o `'lower_better'` |
| `indicator` | `str \| None` | Key del indicador (para detectar PMI hybrid) |

**Retorna**: `'blue'`, `'red'` o `'gray'`

---

### `get_data(currency, indicator) -> tuple[float|None, float|None, float|None, str]`
Recupera datos para una combinación (divisa, indicador) con fallback automático.

**Prioridad**:
1. Si `USE_SCRAPER=True`: intenta `scraper.get_latest_release(currency, indicator)` (del batch ya pre-fetched)  
   - Si tiene dato válido: actualiza `CACHED_DATA` y retorna `source='investing.com'`
2. Si el scraper falla o `USE_SCRAPER=False`: lee `CACHED_DATA` del JSON local  
   - Retorna `source='cache'`

**Retorna**: `(actual, forecast, previous, source)`

---

### `build_html_table(scorecard) -> str`
Genera la tabla HTML completa del scorecard.

**Input**: el dict `scorecard` con estructura:
```python
scorecard = {
    'USD': {
        'gdp': {
            'actual':       float | None,
            'forecast':     float | None,
            'previous':     float | None,
            'compare_used': 'forecast' | 'previous' | 'pmi_hybrid' | None,
            'color':        'blue' | 'red' | 'gray',
            'score':        1 | -1 | 0,
            'source':       'investing.com' | 'cache',
        },
        # ... otros 6 indicadores
    },
    # ... otras 7 divisas
}
```

**Output**: string HTML con CSS embebido, leyenda, tabla estilizada y footer de metadata.  
La tabla incluye para cada celda: valor actual + comparación (f: forecast | p: previous | h: PMI hybrid).

---

### `fmt_num(val) -> str`
Formatea un float para mostrar en la tabla: elimina ceros finales innecesarios.  
Ej: `2.40` → `"2.4"`, `3.00` → `"3"`, `None` → `"N/A"`.

---

## Clase `SeleniumScraper` (Cell 2)

Wrapper que orquesta el batch de 56 URLs (8 divisas × 7 indicadores).

### `SeleniumScraper.__init__()`
Inicializa el dict interno `_results: dict[url -> raw_data | None]`.

### `SeleniumScraper.prefetch_all()`
Llama a `fetch_all_concurrent` con las 56 URLs del mapa `INDICATOR_URLS`.  
Imprime progreso `[n/56]` por cada URL.  
**Debe llamarse una sola vez por sesión** antes de acceder a los datos.  
Guarda resultados en `self._results`.

### `SeleniumScraper.get_latest_release(currency, indicator) -> dict | None`
Consulta `self._results` (ya pre-cargado) para una combinación específica.  
Llama a `_parse_num` para convertir strings crudos a floats.

**Retorna**:
```python
{
    'actual':     float,
    'forecast':   float | None,
    'previous':   float | None,
    'date':       '',           # siempre vacío (investing.com no expone fecha)
    'event_name': 'USD/gdp',
}
# o None si no hay dato
```

### `SeleniumScraper.clear_cache()`
Vacía `self._results` para forzar un nuevo fetch en la misma sesión.

---

## Mapa de URLs — `INDICATOR_URLS`

Dict anidado `{currency -> {indicator -> url}}` con las 56 URLs de `investing.com/economic-calendar/`.  
Cada URL apunta a la página individual del indicador donde la página muestra el bloque Actual/Forecast/Previous del último release.

**Caso especial CHF**: `manufacturing_pmi` y `services_pmi` comparten la misma URL (`procure.ch-pmi-278`) porque Suiza no publica PMIs separados.

---

## Flujo de ejecución completo

```
Cell 1: Carga constantes
Cell 2: Instancia SeleniumScraper (sin requests aún)
Cell 3: Carga CACHED_DATA desde data/manual_data.json
Cell 4:
  ├── si USE_SCRAPER=True:
  │     scraper.prefetch_all()    ← abre Chrome, 56 requests secuenciales
  ├── loop CURRENCIES × INDICATORS:
  │     get_data()                ← lee de _results o CACHED_DATA
  │     get_color()               ← scoring logic
  ├── close_driver()              ← cierra Chrome
  └── guarda CACHED_DATA → data/manual_data.json
Cell 5: build_html_table(scorecard) → display(HTML(...))
```

---

## Estructura de datos de salida

### `scorecard` (dict completo)
```python
{
    'USD': {
        'gdp':              {'actual': 2.4, 'forecast': 2.8, 'previous': 3.1, 'compare_used': 'forecast', 'color': 'red',  'score': -1, 'source': 'investing.com'},
        'manufacturing_pmi':{'actual': 49.8,'forecast': 50.2,'previous': 49.4,'compare_used': 'forecast', 'color': 'red',  'score': -1, 'source': 'investing.com'},
        'services_pmi':     {'actual': 51.2,'forecast': 50.8,'previous': 50.9,'compare_used': 'forecast', 'color': 'blue', 'score':  1, 'source': 'investing.com'},
        'retail_sales':     {'actual': 0.4, 'forecast': 0.3, 'previous': 0.2, 'compare_used': 'forecast', 'color': 'blue', 'score':  1, 'source': 'investing.com'},
        'inflation':        {'actual': 2.4, 'forecast': 2.4, 'previous': 2.5, 'compare_used': 'forecast', 'color': 'gray', 'score':  0, 'source': 'investing.com'},
        'unemployment':     {'actual': 4.2, 'forecast': 4.1, 'previous': 4.0, 'compare_used': 'forecast', 'color': 'red',  'score': -1, 'source': 'investing.com'},
        'interest_rate':    {'actual': 4.5, 'forecast': 4.5, 'previous': 4.5, 'compare_used': 'forecast', 'color': 'gray', 'score':  0, 'source': 'investing.com'},
    },
    'EUR': { ... },
    # ... 6 divisas más
}
```

### `data/manual_data.json` (caché)
```python
{
    'USD': {
        'gdp':           {'actual': 2.4, 'forecast': 2.8, 'previous': 3.1},
        'inflation':     {'actual': 2.4, 'forecast': 2.4, 'previous': 2.5},
        # ...
    },
    # ...
}
```

---

## Integración como tool en LangGraph

### Función recomendada para exponer como tool

```python
# macro_tool.py
import json
from pathlib import Path

# Importar las funciones del notebook (extraer a módulo .py)
from macro_scorecard import (
    build_scorecard,   # función que engloba Cell 4
    CURRENCIES,
    INDICATORS,
    INDICATOR_LABELS,
)

def get_macro_scorecard(use_live_data: bool = False) -> str:
    """
    Retorna el scorecard macroeconómico actual para 8 divisas.
    
    Args:
        use_live_data: si True, abre Chrome y scrapea investing.com (lento ~3-5 min).
                       si False, usa el caché local del último scrape (inmediato).
    
    Returns:
        JSON string con scores por divisa e indicador.
    """
    scorecard = build_scorecard(use_scraper=use_live_data)
    
    # Formato simplificado para el agente
    output = {}
    for currency in CURRENCIES:
        total_score = sum(scorecard[currency][ind]['score'] for ind in INDICATORS)
        output[currency] = {
            'total_score': total_score,
            'indicators': {
                INDICATOR_LABELS[ind]: {
                    'actual':    scorecard[currency][ind]['actual'],
                    'forecast':  scorecard[currency][ind]['forecast'],
                    'color':     scorecard[currency][ind]['color'],
                    'score':     scorecard[currency][ind]['score'],
                }
                for ind in INDICATORS
            }
        }
    return json.dumps(output, indent=2)


def get_currency_score(currency: str) -> str:
    """
    Retorna el score total y detalle de una divisa específica.
    
    Args:
        currency: código ISO de la divisa (USD, EUR, GBP, JPY, AUD, CAD, CHF, NZD)
    
    Returns:
        JSON string con score total e indicadores.
    """
    cache_path = Path('data/manual_data.json')
    if not cache_path.exists():
        return json.dumps({'error': 'No hay caché. Ejecutar scraper primero.'})
    
    with open(cache_path) as f:
        cached = json.load(f)
    
    currency = currency.upper()
    if currency not in cached:
        return json.dumps({'error': f'Divisa {currency} no encontrada.'})
    
    return json.dumps(cached[currency], indent=2)
```

### Registro en LangGraph

```python
from langgraph.prebuilt import ToolNode
from langchain_core.tools import tool

@tool
def macro_scorecard_tool(use_live_data: bool = False) -> str:
    """
    Obtiene el scorecard macroeconómico para USD, EUR, GBP, JPY, AUD, CAD, CHF, NZD.
    Compara el último dato publicado de GDP, PMI, Retail Sales, CPI, Unemployment y 
    Interest Rate contra la previsión del mercado.
    Score: +1 (beat) / -1 (miss) / 0 (in-line) por indicador.
    Score total por divisa va de -7 a +7.
    Usa use_live_data=True solo si necesitas datos frescos (requiere Chrome, tarda ~5 min).
    """
    return get_macro_scorecard(use_live_data=use_live_data)

tools = [macro_scorecard_tool]
tool_node = ToolNode(tools)
```

---

## Dependencias requeridas

```
selenium
undetected-chromedriver
beautifulsoup4
lxml
pandas
```

Chrome debe estar instalado en el sistema. La versión del driver se configura en `extract_indicator.py` con `version_main=145`.

---

## Limitaciones conocidas

| Limitación | Detalle |
|---|---|
| Cloudflare | Puede fallar si inviertes entre requests < 1.5 s. Chrome debe ser visible (`HEADLESS=False`) para mayor tasa de éxito |
| CHF PMIs | Mfg y Svc usan la misma URL (procure.ch) — mismo valor para ambos |
| Fecha no disponible | investing.com no expone la fecha del release en el elemento parseado; el campo `date` siempre es string vacío |
| Sin forecast → fallback | Cuando el mercado no publica forecast: PMIs usan lógica híbrida (vs 50 y vs previous); resto usa solo `previous` como referencia |
| Scraping secuencial | A pesar del parámetro `max_concurrent`, el fetch es siempre secuencial (un solo driver Chrome) |
