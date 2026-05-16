---
tags:
  - macro
  - forex
  - python
  - jupyter
created: 2026-02-27
---

# Macro Economic Scorecard

Notebook que extrae datos macro en vivo desde investing.com y construye un scorecard con colores para 8 divisas principales.

---

## Resumen rápido

| Campo | Detalle |
| --- | --- |
| **Divisas** | USD · EUR · GBP · JPY · AUD · CAD · CHF · NZD |
| **Indicadores** | GDP · Mfg PMI · Svc PMI · Retail Sales · CPI · Unemployment · Interest Rate |
| **Fuente de datos** | investing.com (scraper con Chrome real) |
| **Fallback** | `data/manual_data.json` (último scrape guardado) |

**Colores:**

| Color | Puntuación | Significado |
| --- | --- | --- |
| 🔵 Azul | +1 | Actual superó expectativas |
| 🔴 Rojo | −1 | Actual no alcanzó expectativas |
| ⬜ Gris | 0 | En línea o sin datos suficientes |

---

## Setup

### Requisitos

- Python 3.11+
- Google Chrome instalado

```bash
pip install -r requirements.txt
```

### Primer uso

```bash
jupyter notebook macro_scorecard.ipynb
```

Correr las celdas de arriba hacia abajo. Chrome se abre automáticamente en Cell 4.

---

## Estructura de archivos

```
Macro Scorecard/
├── macro_scorecard.ipynb     ← Notebook principal (5 celdas)
├── extract_indicator.py      ← Módulo Selenium
├── requirements.txt
└── data/
    └── manual_data.json      ← Caché auto-actualizada
```

---

## Celdas del notebook

| Celda | Propósito |
| --- | --- |
| **1 — Config** | Constantes: divisas, indicadores, colores, scores |
| **2 — Scraper** | Clase `SeleniumScraper` + mapa de 56 URLs |
| **3 — Cache** | Carga `data/manual_data.json` como fallback |
| **4 — Build** | Obtiene datos, calcula colores/scores, guarda caché |
| **5 — Display** | Renderiza la tabla HTML del scorecard |

---

## Lógica de colores

### Indicadores estándar

> GDP · Retail Sales · CPI · Unemployment · Interest Rate

```
comparar = forecast   (si existe)
         = previous   (si no hay forecast)

actual > comparar  →  🔵 azul
actual < comparar  →  🔴 rojo
actual = comparar  →  ⬜ gris
```

> [!note] Dirección invertida
> `Unemployment` usa `lower_better`: un dato **menor** al forecast es azul (positivo para la divisa).

---

### PMI — Lógica híbrida

> Manufacturing PMI · Services PMI — **solo cuando no hay forecast**

Ambas señales deben coincidir para dar color definitivo:

| actual vs 50 | actual vs previous | Color |
| --- | --- | --- |
| > 50 | > previous | 🔵 Expansión + mejorando |
| < 50 | < previous | 🔴 Contracción + deteriorando |
| > 50 | < previous | ⬜ Expansión pero desacelerando |
| < 50 | > previous | ⬜ Contracción pero recuperando |

> [!tip] Si el PMI tiene forecast disponible, se usa la lógica estándar normal.

---

## Caché automática

Cada vez que Cell 4 corre con scraper activo:

1. Cada valor obtenido en vivo se guarda en `CACHED_DATA` en memoria
2. Al finalizar, `data/manual_data.json` se sobreescribe con los nuevos valores
3. En la próxima corrida, Cell 3 carga ese JSON como fallback

```json
{
  "USD": {
    "gdp": { "actual": 1.4, "forecast": 2.8, "previous": 3.0 },
    "manufacturing_pmi": { "actual": 51.2, "forecast": 52.4, "previous": 50.1 }
  }
}
```

> [!warning] Primera corrida
> Si no existe `data/manual_data.json`, el notebook arranca sin caché. Correr Cell 4 con `USE_SCRAPER = True` para poblarlo.

---

## Configuración

### `extract_indicator.py`

| Variable | Default | Descripción |
| --- | --- | --- |
| `HEADLESS` | `False` | `True` = Chrome corre invisible |
| `PAGE_TIMEOUT` | `20` | Segundos esperando contenido |
| `DELAY_MIN / MAX` | `1.5 / 3.0` | Delay aleatorio entre requests |
| `version_main` | `145` | Debe coincidir con tu versión de Chrome |

> [!warning] Actualización de Chrome
> Si Chrome se actualiza, cambiar `version_main` en `extract_indicator.py` línea 43.
> Verificar versión en Chrome: **Menú → Ayuda → Acerca de Google Chrome**.

### `macro_scorecard.ipynb` — Cell 4

| Variable | Default | Descripción |
| --- | --- | --- |
| `USE_SCRAPER` | `True` | `False` = solo caché, no abre Chrome |

---

## Indicadores en la tabla

Cada celda muestra tres líneas:

```
  51.2        ← valor actual (grande)
  h: 50.1     ← comparación usada (pequeño)
  ●           ← fuente del dato
```

**Etiquetas de comparación:**

| Etiqueta | Significado |
| --- | --- |
| `f: 52.4` | Comparado vs forecast |
| `p: 50.1` | Comparado vs previous (sin forecast) |
| `h: 50.1` | PMI híbrido (>50 & vs previous) |

**Fuente del dato:**

| Símbolo | Significado |
| --- | --- |
| `●` | Live — obtenido en este scrape |
| `○` | Cached — del último scrape guardado |

Hacer hover sobre cualquier celda muestra el tooltip completo con actual, valor de comparación y fuente.

---

## Notas

- La corrida completa tarda ~2 minutos (56 URLs con 1.5–3s de delay entre cada una)
- Chrome se abre y se cierra automáticamente durante Cell 4
- CHF no tiene Services PMI dedicado — usa el mismo índice compuesto que Manufacturing
- `USE_SCRAPER = False` en Cell 4 para vista offline instantánea con datos cacheados
