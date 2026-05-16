"""MT5 connection management."""

from typing import Optional
import MetaTrader5 as mt5
from rich.console import Console

console = Console()


class MT5ConnectionError(Exception):
    """Raised when MT5 connection fails."""
    pass


def initialize(path: Optional[str] = None, timeout: int = 60000) -> bool:
    """
    Initialize connection to MetaTrader 5 terminal.

    Args:
        path: Path to MetaTrader 5 terminal executable. If None, uses default.
        timeout: Connection timeout in milliseconds.

    Returns:
        True if connection successful.

    Raises:
        MT5ConnectionError: If connection fails.
    """
    if path:
        result = mt5.initialize(path=path, timeout=timeout)
    else:
        result = mt5.initialize(timeout=timeout)

    if not result:
        error = mt5.last_error()
        raise MT5ConnectionError(f"Failed to connect to MT5: {error}")

    return True


def shutdown() -> None:
    """Shutdown MT5 connection."""
    mt5.shutdown()


def is_connected() -> bool:
    """Check if connected to MT5 terminal."""
    info = mt5.terminal_info()
    return info is not None


def ensure_connected() -> bool:
    """
    Ensure connection to MT5 is established.

    Returns:
        True if connected (existing or new connection).

    Raises:
        MT5ConnectionError: If connection cannot be established.
    """
    if is_connected():
        return True
    return initialize()


def get_terminal_info() -> dict:
    """
    Get MT5 terminal information.

    Returns:
        Dictionary with terminal info.

    Raises:
        MT5ConnectionError: If not connected.
    """
    info = mt5.terminal_info()
    if info is None:
        raise MT5ConnectionError("Not connected to MT5 terminal")

    return info._asdict()


def get_account_info() -> dict:
    """
    Get trading account information.

    Returns:
        Dictionary with account info (balance, equity, margin, etc.)

    Raises:
        MT5ConnectionError: If not connected or cannot get account info.
    """
    ensure_connected()

    info = mt5.account_info()
    if info is None:
        raise MT5ConnectionError("Failed to get account info")

    return info._asdict()
