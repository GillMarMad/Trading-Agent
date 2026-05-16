# MT5CLI — Documentación para Integración con Agentes de IA (LangGraph)

## Descripción General

**MT5CLI** es una librería Python que actúa como interfaz de control para **MetaTrader 5**. Permite gestionar cuentas de trading, consultar y cerrar posiciones, modificar Take Profit/Stop Loss, calcular breakeven y obtener datos de mercado — todo desde código Python o CLI.

- **Versión:** 0.1.0
- **Plataforma:** Windows (requiere MT5 instalado)
- **Requisito principal:** MetaTrader 5 terminal corriendo en la máquina

---

## Arquitectura de Módulos

```
mt5cli/
├── connection.py   → Conexión con el terminal MT5
├── positions.py    → Gestión y modificación de posiciones
├── symbols.py      → Información de símbolos y precios
├── utils.py        → Formateo, validación y cálculos
├── cli.py          → Interfaz CLI (Typer)
└── bot.py          → Bot de Discord
```

Para integrar con LangGraph, los módulos relevantes son: `connection`, `positions`, `symbols` y `utils`.

---

## Módulo 1: `mt5cli.connection` — Gestión de Conexión

### Importación
```python
from mt5cli import connection
```

### Funciones

#### `initialize(path=None, timeout=60000) -> bool`
Inicializa la conexión con el terminal MT5.
- **`path`** *(str, opcional)*: Ruta al ejecutable de MT5. Si es `None`, usa la ruta por defecto.
- **`timeout`** *(int)*: Timeout en milisegundos (default: 60000).
- **Retorna:** `True` si la conexión fue exitosa.
- **Lanza:** `MT5ConnectionError` si falla.

#### `shutdown() -> None`
Cierra la conexión con MT5 y libera recursos.

#### `is_connected() -> bool`
Verifica si hay conexión activa con el terminal.
- **Retorna:** `True` si está conectado.

#### `ensure_connected() -> bool`
Garantiza que hay conexión activa. Si no la hay, intenta conectarse.
- **Retorna:** `True` si la conexión está disponible.
- **Lanza:** `MT5ConnectionError` si no puede conectar.

#### `get_terminal_info() -> dict`
Obtiene metadatos del terminal MT5.
- **Retorna:** Diccionario con `name`, `path`, `data_path`, `build`, `version`.
- **Lanza:** `MT5ConnectionError` si no está conectado.

#### `get_account_info() -> dict`
Obtiene información de la cuenta de trading.
- **Retorna:** Diccionario con:
  - `login`, `server`, `name`, `currency`, `leverage`
  - `balance`, `equity`, `margin`, `margin_free`
  - `margin_level`, `profit`
- **Lanza:** `MT5ConnectionError` si falla.

---

## Módulo 2: `mt5cli.positions` — Gestión de Posiciones

### Importación
```python
from mt5cli import positions
```

### Consultas de Posiciones

#### `get_positions(symbol=None, ticket=None) -> List`
Obtiene las posiciones abiertas.
- **`symbol`** *(str, opcional)*: Filtrar por símbolo (ej. `"EURUSD"`).
- **`ticket`** *(int, opcional)*: Filtrar por número de ticket.
- **Retorna:** Lista de named tuples de MT5 con los campos de cada posición.
- **Lanza:** `PositionError` si falla.

#### `get_position_profit(ticket) -> float`
Obtiene el profit actual de una posición específica.
- **`ticket`** *(int)*: Número de ticket.
- **Retorna:** Valor de profit en divisa de la cuenta.
- **Lanza:** `PositionError` si no encuentra la posición.

#### `get_total_profit(symbol=None) -> float`
Calcula el profit total de todas las posiciones (o de un símbolo).
- **`symbol`** *(str, opcional)*: Filtrar por símbolo.
- **Retorna:** Profit total acumulado.

#### `get_position_count(symbol=None) -> int`
Cuenta las posiciones abiertas.
- **`symbol`** *(str, opcional)*: Filtrar por símbolo.
- **Retorna:** Número de posiciones.

---

### Cierre de Posiciones

#### `close_position(ticket) -> dict`
Cierra una posición por número de ticket.
- **`ticket`** *(int)*: Ticket de la posición.
- **Retorna:** Diccionario con el resultado de la operación.
- **Lanza:** `PositionError` si falla.

#### `close_positions_by_symbol(symbol) -> List[dict]`
Cierra todas las posiciones de un símbolo.
- **`symbol`** *(str)*: Nombre del símbolo.
- **Retorna:** Lista con resultados de cada cierre.
- **Lanza:** `PositionError` si algún cierre falla.

#### `close_all_positions() -> List[dict]`
Cierra todas las posiciones abiertas.
- **Retorna:** Lista con resultados de cada cierre.
- **Lanza:** `PositionError` si algún cierre falla.

---

### Modificación de TP/SL

#### `modify_position(ticket, tp=None, sl=None) -> dict`
Modifica el TP y/o SL de una posición individual.
- **`ticket`** *(int)*: Ticket de la posición.
- **`tp`** *(float, opcional)*: Nuevo precio de Take Profit (`None` mantiene el actual).
- **`sl`** *(float, opcional)*: Nuevo precio de Stop Loss (`None` mantiene el actual).
- **Retorna:** Diccionario con el resultado.
- **Lanza:** `PositionError` si falla.

#### `modify_positions_by_symbol(symbol, tp=None, sl=None, tp_pips=None, sl_pips=None, skip_invalid=True) -> tuple`
Modifica TP/SL para todas las posiciones de un símbolo.
- **`symbol`** *(str)*: Nombre del símbolo.
- **`tp`** *(float, opcional)*: Precio absoluto de TP.
- **`sl`** *(float, opcional)*: Precio absoluto de SL.
- **`tp_pips`** *(float, opcional)*: TP en pips desde el precio de entrada.
- **`sl_pips`** *(float, opcional)*: SL en pips desde el precio de entrada.
- **`skip_invalid`** *(bool)*: Si `True`, omite posiciones inválidas en lugar de lanzar error.
- **Retorna:** Tupla `(results: List[dict], summary: dict)`.
  - `summary` contiene: `total`, `modified`, `skipped`, `errors`.

#### `set_tp_by_usd(symbol, target_usd, skip_invalid=True) -> tuple`
Establece TP para alcanzar un objetivo de ganancia en USD.
- **`symbol`** *(str)*: Nombre del símbolo.
- **`target_usd`** *(float)*: Ganancia objetivo en USD (positivo, ej. `100`).
- **`skip_invalid`** *(bool)*: Omitir posiciones inválidas.
- **Retorna:** Tupla `(results: List[dict], summary: dict)`.

#### `set_sl_by_usd(symbol, target_usd, skip_invalid=True) -> tuple`
Establece SL para limitar la pérdida a un monto en USD.
- **`symbol`** *(str)*: Nombre del símbolo.
- **`target_usd`** *(float)*: Pérdida objetivo en USD (negativo, ej. `-50`).
- **`skip_invalid`** *(bool)*: Omitir posiciones inválidas.
- **Retorna:** Tupla `(results: List[dict], summary: dict)`.

---

### Operaciones de Breakeven

#### `set_breakeven(symbol, offset_pips=0, skip_invalid=True) -> tuple`
Mueve el SL al precio de entrada (breakeven) para cada posición en ganancia.
- **`symbol`** *(str)*: Nombre del símbolo.
- **`offset_pips`** *(float)*: Pips de ganancia adicional a asegurar (default: 0).
- **`skip_invalid`** *(bool)*: Omitir posiciones donde no es posible el breakeven.
- **Retorna:** Tupla `(results: List[dict], summary: dict)`.

#### `set_global_breakeven(symbol, offset_pips=0, skip_invalid=True) -> tuple`
Calcula un único precio SL donde el P&L combinado de todas las posiciones del símbolo sea 0 y lo aplica a todas.
- **`symbol`** *(str)*: Nombre del símbolo.
- **`offset_pips`** *(float)*: Pips adicionales de ganancia a asegurar.
- **`skip_invalid`** *(bool)*: Omitir posiciones con SL inválido.
- **Retorna:** Tupla `(results: List[dict], summary: dict, calculation_info: dict)`.

#### `calculate_global_breakeven_price(symbol, offset_pips=0) -> dict`
Calcula el precio de breakeven global **sin modificar** nada. Útil para consultar antes de actuar.
- **`symbol`** *(str)*: Nombre del símbolo.
- **`offset_pips`** *(float)*: Pips adicionales.
- **Retorna:** Diccionario con:
  - `breakeven_price`, `net_volume`, `is_net_long`
  - `buy_volume`, `sell_volume`, `buy_count`, `sell_count`
  - `positions`: lista de detalles por posición.
- **Lanza:** `PositionError` si el cálculo falla.

---

### Cálculos y Validación

#### `calculate_price_for_usd_target(symbol, target_usd, is_tp=True) -> dict`
Calcula el precio necesario para alcanzar un objetivo de ganancia/pérdida en USD.
- **`symbol`** *(str)*: Nombre del símbolo.
- **`target_usd`** *(float)*: Monto objetivo en USD (positivo = ganancia, negativo = pérdida).
- **`is_tp`** *(bool)*: `True` para TP, `False` para SL.
- **Retorna:** Diccionario con:
  - `target_price`, `avg_entry`, `net_volume`
  - `is_net_long`, `pip_value`, `positions_count`.
- **Lanza:** `PositionError` si falla.

#### `is_tp_valid(position_type, tp_price, current_bid, current_ask, stop_level_points, point, digits=5) -> tuple`
Valida si un precio de TP es aceptable para el broker.
- **Retorna:** Tupla `(is_valid: bool, reason: str)`.

#### `is_sl_valid(position_type, sl_price, current_bid, current_ask, stop_level_points, point, digits=5) -> tuple`
Valida si un precio de SL es aceptable para el broker.
- **Retorna:** Tupla `(is_valid: bool, reason: str)`.

#### `get_symbol_trade_info(symbol) -> dict`
Obtiene información de un símbolo necesaria para validaciones de trading.
- **Retorna:** Diccionario con `digits`, `point`, `stop_level`, `bid`, `ask`.
- **Lanza:** `PositionError` si falla.

---

## Módulo 3: `mt5cli.symbols` — Información de Símbolos

### Importación
```python
from mt5cli import symbols
```

### Funciones

#### `get_symbols(group=None) -> List[str]`
Lista los símbolos disponibles en el broker.
- **`group`** *(str, opcional)*: Patrón de filtro (ej. `"*USD*"` para pares con USD).
- **Retorna:** Lista de nombres de símbolos.
- **Lanza:** `SymbolError` si falla.

#### `get_symbol_info(symbol) -> dict`
Obtiene información detallada de un símbolo.
- **`symbol`** *(str)*: Nombre del símbolo.
- **Retorna:** Diccionario con:
  - `name`, `description`, `currency_base`, `currency_profit`
  - `digits`, `point`, `spread`, `volume_min`, `volume_max`
  - `volume_step`, `trade_mode`.
- **Lanza:** `SymbolError` si el símbolo no existe.

#### `get_symbol_info_tick(symbol) -> dict`
Obtiene el tick actual de un símbolo (precios en tiempo real).
- **`symbol`** *(str)*: Nombre del símbolo.
- **Retorna:** Diccionario con `bid`, `ask`, `last`, `volume`, `time`, `spread`.
- **Lanza:** `SymbolError` si falla.

#### `get_symbol_price(symbol) -> tuple`
Obtiene los precios actuales de bid y ask.
- **`symbol`** *(str)*: Nombre del símbolo.
- **Retorna:** Tupla `(bid: float, ask: float)`.
- **Lanza:** `SymbolError` si falla.

#### `get_spread(symbol) -> int`
Obtiene el spread actual en puntos.
- **`symbol`** *(str)*: Nombre del símbolo.
- **Retorna:** Spread en puntos.
- **Lanza:** `SymbolError` si no encuentra el símbolo.

#### `get_pip_value(symbol, volume=1.0) -> float`
Calcula el valor en divisa de la cuenta de 1 pip para el volumen dado.
- **`symbol`** *(str)*: Nombre del símbolo.
- **`volume`** *(float)*: Tamaño en lotes (default: 1.0).
- **Retorna:** Valor del pip en divisa de la cuenta.
- **Lanza:** `SymbolError` si el cálculo falla.

#### `is_symbol_tradeable(symbol) -> bool`
Verifica si un símbolo puede ser operado.
- **`symbol`** *(str)*: Nombre del símbolo.
- **Retorna:** `True` si es operable.

#### `get_symbol_digits(symbol) -> int`
Obtiene los decimales del precio de un símbolo.
- **`symbol`** *(str)*: Nombre del símbolo.
- **Retorna:** Número de decimales.
- **Lanza:** `SymbolError` si no encuentra el símbolo.

---

## Módulo 4: `mt5cli.utils` — Utilidades

### Importación
```python
from mt5cli import utils
```

### Funciones de Conversión y Cálculo

#### `pips_to_price(symbol, pips) -> float`
Convierte pips a diferencia de precio.
- **`symbol`** *(str)*: Nombre del símbolo.
- **`pips`** *(float)*: Número de pips.
- **Retorna:** Diferencia de precio equivalente.

#### `calculate_pips(symbol, price_diff) -> float`
Convierte diferencia de precio a pips.
- **`symbol`** *(str)*: Nombre del símbolo.
- **`price_diff`** *(float)*: Diferencia de precios.
- **Retorna:** Número de pips.

#### `validate_symbol(symbol) -> bool`
Verifica que un símbolo existe y es operable.
- **`symbol`** *(str)*: Nombre del símbolo.
- **Retorna:** `True` si es válido y operable.

### Funciones de Formateo (para output al usuario)

| Función | Descripción |
|---|---|
| `format_price(price, digits=5)` | Precio con decimales apropiados |
| `format_volume(volume)` | Tamaño de lote (2 decimales) |
| `format_profit(profit)` | Profit con color Rich (verde/rojo) |
| `format_profit_plain(profit)` | Profit sin color |
| `format_timestamp(timestamp)` | Timestamp Unix a fecha legible |
| `format_position_type(type)` | BUY/SELL con color Rich |
| `format_position_type_plain(type)` | BUY/SELL sin color |
| `get_trade_mode_string(mode)` | Modo de trading legible |

### Funciones de Tablas Rich (para CLI/Bot)

| Función | Descripción |
|---|---|
| `create_positions_table(positions)` | Tabla Rich con lista de posiciones |
| `create_account_table(account_info)` | Tabla Rich con info de cuenta |
| `create_symbol_table(symbol_info)` | Tabla Rich con info de símbolo |

---

## Excepciones

| Excepción | Módulo | Cuándo se lanza |
|---|---|---|
| `MT5ConnectionError` | `connection` | Fallo de conexión al terminal |
| `PositionError` | `positions` | Error en operación de posición |
| `SymbolError` | `symbols` | Error al consultar símbolo |

---

## Integración con LangGraph: Guía Práctica

### Patrón de Uso como Tool

Cada función del módulo `positions` o `symbols` puede envuelta como una tool de LangGraph. El patrón recomendado es:

```python
from mt5cli import connection, positions, symbols
from langchain_core.tools import tool

# Asegura conexión antes de cualquier operación
connection.ensure_connected()

@tool
def get_open_positions(symbol: str = None) -> list:
    """Get all open positions, optionally filtered by symbol."""
    pos_list = positions.get_positions(symbol=symbol)
    return [
        {
            "ticket": p.ticket,
            "symbol": p.symbol,
            "type": "BUY" if p.type == 0 else "SELL",
            "volume": p.volume,
            "open_price": p.price_open,
            "sl": p.sl,
            "tp": p.tp,
            "profit": p.profit,
        }
        for p in pos_list
    ]

@tool
def set_take_profit_usd(symbol: str, target_usd: float) -> dict:
    """Set take profit for all positions of a symbol to reach a USD target."""
    results, summary = positions.set_tp_by_usd(symbol, target_usd)
    return summary

@tool
def set_stop_loss_usd(symbol: str, target_usd: float) -> dict:
    """Set stop loss for all positions of a symbol to limit loss to target_usd (negative value)."""
    results, summary = positions.set_sl_by_usd(symbol, target_usd)
    return summary

@tool
def move_to_breakeven(symbol: str, offset_pips: float = 0) -> dict:
    """Move stop loss to breakeven for profitable positions of a symbol."""
    results, summary = positions.set_breakeven(symbol, offset_pips=offset_pips)
    return summary

@tool
def get_account_summary() -> dict:
    """Get current account balance, equity, profit, and margin info."""
    return connection.get_account_info()

@tool
def get_current_price(symbol: str) -> dict:
    """Get current bid/ask price for a symbol."""
    bid, ask = symbols.get_symbol_price(symbol)
    return {"symbol": symbol, "bid": bid, "ask": ask}
```

---

### Grupos de Tools Recomendados por Caso de Uso

#### 1. Monitoreo de Cuenta
- `connection.get_account_info()` → balance, equity, profit
- `positions.get_positions()` → posiciones abiertas
- `positions.get_total_profit()` → P&L total
- `positions.get_position_count()` → número de posiciones

#### 2. Gestión de Riesgo
- `positions.set_sl_by_usd()` → limitar pérdida máxima en USD
- `positions.set_breakeven()` → proteger ganancias existentes
- `positions.set_global_breakeven()` → breakeven combinado de posiciones mixtas
- `positions.is_sl_valid()` → validar antes de enviar

#### 3. Gestión de Ganancia
- `positions.set_tp_by_usd()` → fijar objetivo de ganancia en USD
- `positions.calculate_price_for_usd_target()` → calcular precio objetivo
- `positions.calculate_global_breakeven_price()` → analizar antes de actuar

#### 4. Cierre de Posiciones
- `positions.close_position(ticket)` → cerrar una posición
- `positions.close_positions_by_symbol(symbol)` → cerrar todas de un símbolo
- `positions.close_all_positions()` → cerrar todo

#### 5. Datos de Mercado
- `symbols.get_symbol_price()` → precios en tiempo real
- `symbols.get_pip_value()` → valor del pip para sizing
- `symbols.get_symbol_info()` → especificaciones del instrumento
- `symbols.get_symbols()` → instrumentos disponibles

---

### Flujo Típico de un Agente

```
1. connection.ensure_connected()          → Establece sesión con MT5
2. connection.get_account_info()          → Contexto de la cuenta
3. positions.get_positions(symbol)        → Estado actual
4. positions.calculate_price_for_usd_target() → Calcular niveles
5. positions.set_tp_by_usd() / set_sl_by_usd() → Ejecutar cambio
6. positions.get_positions(symbol)        → Verificar resultado
```

---

## Variables de Entorno (`.env`)

```env
DISCORD_TOKEN=your_bot_token_here    # Solo requerido para el bot de Discord
ALLOWED_USERS=123456789,987654321    # IDs de Discord permitidos
ALLOWED_ROLES=Admin,Trader           # Roles de Discord permitidos
COMMAND_PREFIX=!mt5                  # Prefijo del bot (default: !mt5)
```

---

## Notas Importantes para el Agente

1. **Requiere Windows**: MT5 solo corre en Windows; la integración Python también.
2. **Conexión previa**: Siempre llamar `connection.ensure_connected()` o `connection.initialize()` antes de cualquier operación.
3. **Terminal activo**: El terminal de MetaTrader 5 debe estar abierto y con sesión activa.
4. **Manejo de errores**: Todas las operaciones de trading lanzan excepciones específicas (`PositionError`, `SymbolError`, `MT5ConnectionError`) — capturarlas siempre en las tools del agente.
5. **USD negativos para SL**: `set_sl_by_usd` espera un valor negativo (ej. `-50` para una pérdida máxima de $50).
6. **`skip_invalid=True`**: Por defecto las operaciones por lotes omiten posiciones inválidas en lugar de fallar; útil para portafolios mixtos (posiciones BUY y SELL del mismo símbolo).
