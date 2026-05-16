"""Symbol information and utilities."""

from typing import Optional, List
import MetaTrader5 as mt5

from .connection import ensure_connected, MT5ConnectionError


class SymbolError(Exception):
    """Raised when symbol operation fails."""
    pass


def get_symbols(group: Optional[str] = None) -> List[str]:
    """
    Get list of available symbols.

    Args:
        group: Optional group filter (e.g., "*USD*" for USD pairs).

    Returns:
        List of symbol names.

    Raises:
        SymbolError: If unable to retrieve symbols.
    """
    ensure_connected()

    if group:
        symbols = mt5.symbols_get(group=group)
    else:
        symbols = mt5.symbols_get()

    if symbols is None:
        raise SymbolError("Failed to retrieve symbols")

    return [s.name for s in symbols]


def get_symbol_info(symbol: str) -> dict:
    """
    Get detailed information about a symbol.

    Args:
        symbol: Symbol name (e.g., "EURUSD").

    Returns:
        Dictionary with symbol properties.

    Raises:
        SymbolError: If symbol not found.
    """
    ensure_connected()

    # Ensure symbol is selected in Market Watch
    if not mt5.symbol_select(symbol, True):
        raise SymbolError(f"Failed to select symbol: {symbol}")

    info = mt5.symbol_info(symbol)
    if info is None:
        raise SymbolError(f"Symbol not found: {symbol}")

    return info._asdict()


def get_symbol_info_tick(symbol: str) -> dict:
    """
    Get current tick information for a symbol.

    Args:
        symbol: Symbol name.

    Returns:
        Dictionary with bid, ask, last price, volume, time.

    Raises:
        SymbolError: If unable to get tick data.
    """
    ensure_connected()

    # Ensure symbol is selected
    if not mt5.symbol_select(symbol, True):
        raise SymbolError(f"Failed to select symbol: {symbol}")

    tick = mt5.symbol_info_tick(symbol)
    if tick is None:
        raise SymbolError(f"Failed to get tick data for: {symbol}")

    return tick._asdict()


def get_symbol_price(symbol: str) -> tuple:
    """
    Get current bid/ask prices for a symbol.

    Args:
        symbol: Symbol name.

    Returns:
        Tuple of (bid, ask).

    Raises:
        SymbolError: If unable to get price.
    """
    tick = get_symbol_info_tick(symbol)
    return tick["bid"], tick["ask"]


def get_spread(symbol: str) -> int:
    """
    Get current spread for a symbol in points.

    Args:
        symbol: Symbol name.

    Returns:
        Spread in points.

    Raises:
        SymbolError: If symbol not found.
    """
    info = get_symbol_info(symbol)
    return info.get("spread", 0)


def get_pip_value(symbol: str, volume: float = 1.0) -> float:
    """
    Calculate pip value for a given volume.

    Args:
        symbol: Symbol name.
        volume: Lot size (default 1.0).

    Returns:
        Pip value in account currency.

    Raises:
        SymbolError: If calculation fails.
    """
    ensure_connected()

    info = mt5.symbol_info(symbol)
    if info is None:
        raise SymbolError(f"Symbol not found: {symbol}")

    # Calculate pip value
    # For forex: pip_value = (pip_size * lot_size * contract_size) / exchange_rate
    point = info.point
    pip_size = point * 10 if info.digits in [3, 5] else point

    # Contract size (usually 100,000 for forex)
    contract_size = info.trade_contract_size

    # This is a simplified calculation
    # Actual pip value depends on account currency and may need conversion
    pip_value = pip_size * volume * contract_size

    return pip_value


def is_symbol_tradeable(symbol: str) -> bool:
    """
    Check if a symbol can be traded.

    Args:
        symbol: Symbol name.

    Returns:
        True if symbol is tradeable.
    """
    try:
        info = get_symbol_info(symbol)
        return info.get("trade_mode", 0) == mt5.SYMBOL_TRADE_MODE_FULL
    except SymbolError:
        return False


def get_symbol_digits(symbol: str) -> int:
    """
    Get the number of decimal places for a symbol's price.

    Args:
        symbol: Symbol name.

    Returns:
        Number of digits.

    Raises:
        SymbolError: If symbol not found.
    """
    info = get_symbol_info(symbol)
    return info.get("digits", 5)
