"""Utility functions for formatting and validation."""

from typing import Optional
from datetime import datetime
from rich.table import Table
from rich.console import Console
import MetaTrader5 as mt5

console = Console()


def format_price(price: float, digits: int = 5) -> str:
    """Format price with appropriate decimal places."""
    return f"{price:.{digits}f}"


def format_volume(volume: float) -> str:
    """Format lot size."""
    return f"{volume:.2f}"


def format_profit(profit: float) -> str:
    """Format profit with color indication."""
    if profit >= 0:
        return f"[green]+{profit:.2f}[/green]"
    return f"[red]{profit:.2f}[/red]"


def format_profit_plain(profit: float) -> str:
    """Format profit without color."""
    if profit >= 0:
        return f"+{profit:.2f}"
    return f"{profit:.2f}"


def format_timestamp(timestamp: int) -> str:
    """Format Unix timestamp to readable date/time."""
    return datetime.fromtimestamp(timestamp).strftime("%Y-%m-%d %H:%M:%S")


def format_position_type(position_type: int) -> str:
    """Format position type (buy/sell)."""
    if position_type == mt5.POSITION_TYPE_BUY:
        return "[green]BUY[/green]"
    elif position_type == mt5.POSITION_TYPE_SELL:
        return "[red]SELL[/red]"
    return str(position_type)


def format_position_type_plain(position_type: int) -> str:
    """Format position type without color."""
    if position_type == mt5.POSITION_TYPE_BUY:
        return "BUY"
    elif position_type == mt5.POSITION_TYPE_SELL:
        return "SELL"
    return str(position_type)


def create_positions_table(positions: list) -> Table:
    """
    Create a Rich table for displaying positions.

    Args:
        positions: List of position named tuples from MT5.

    Returns:
        Rich Table object.
    """
    table = Table(title="Open Positions", show_header=True, header_style="bold cyan")

    table.add_column("Ticket", style="dim", justify="right")
    table.add_column("Symbol", style="bold")
    table.add_column("Type", justify="center")
    table.add_column("Volume", justify="right")
    table.add_column("Open Price", justify="right")
    table.add_column("Current", justify="right")
    table.add_column("SL", justify="right")
    table.add_column("TP", justify="right")
    table.add_column("Profit", justify="right")

    for pos in positions:
        # Get symbol info for digits
        symbol_info = mt5.symbol_info(pos.symbol)
        digits = symbol_info.digits if symbol_info else 5

        table.add_row(
            str(pos.ticket),
            pos.symbol,
            format_position_type(pos.type),
            format_volume(pos.volume),
            format_price(pos.price_open, digits),
            format_price(pos.price_current, digits),
            format_price(pos.sl, digits) if pos.sl > 0 else "-",
            format_price(pos.tp, digits) if pos.tp > 0 else "-",
            format_profit(pos.profit),
        )

    return table


def create_account_table(account_info: dict) -> Table:
    """
    Create a Rich table for displaying account information.

    Args:
        account_info: Dictionary with account information.

    Returns:
        Rich Table object.
    """
    table = Table(title="Account Information", show_header=True, header_style="bold cyan")

    table.add_column("Property", style="bold")
    table.add_column("Value", justify="right")

    # Key account metrics
    metrics = [
        ("Login", str(account_info.get("login", "N/A"))),
        ("Server", account_info.get("server", "N/A")),
        ("Name", account_info.get("name", "N/A")),
        ("Currency", account_info.get("currency", "N/A")),
        ("Leverage", f"1:{account_info.get('leverage', 'N/A')}"),
        ("Balance", f"{account_info.get('balance', 0):.2f}"),
        ("Equity", f"{account_info.get('equity', 0):.2f}"),
        ("Margin", f"{account_info.get('margin', 0):.2f}"),
        ("Free Margin", f"{account_info.get('margin_free', 0):.2f}"),
        ("Margin Level", f"{account_info.get('margin_level', 0):.2f}%" if account_info.get('margin_level') else "N/A"),
        ("Profit", format_profit_plain(account_info.get('profit', 0))),
    ]

    for prop, value in metrics:
        table.add_row(prop, value)

    return table


def create_symbol_table(symbol_info) -> Table:
    """
    Create a Rich table for displaying symbol information.

    Args:
        symbol_info: Symbol info named tuple from MT5.

    Returns:
        Rich Table object.
    """
    table = Table(title=f"Symbol: {symbol_info.name}", show_header=True, header_style="bold cyan")

    table.add_column("Property", style="bold")
    table.add_column("Value", justify="right")

    info = symbol_info._asdict()

    # Key symbol properties
    properties = [
        ("Description", info.get("description", "N/A")),
        ("Base Currency", info.get("currency_base", "N/A")),
        ("Quote Currency", info.get("currency_profit", "N/A")),
        ("Digits", str(info.get("digits", "N/A"))),
        ("Point", str(info.get("point", "N/A"))),
        ("Spread", str(info.get("spread", "N/A"))),
        ("Min Volume", str(info.get("volume_min", "N/A"))),
        ("Max Volume", str(info.get("volume_max", "N/A"))),
        ("Volume Step", str(info.get("volume_step", "N/A"))),
        ("Trade Mode", get_trade_mode_string(info.get("trade_mode", 0))),
    ]

    for prop, value in properties:
        table.add_row(prop, value)

    return table


def get_trade_mode_string(mode: int) -> str:
    """Convert trade mode integer to readable string."""
    modes = {
        mt5.SYMBOL_TRADE_MODE_DISABLED: "Disabled",
        mt5.SYMBOL_TRADE_MODE_LONGONLY: "Long Only",
        mt5.SYMBOL_TRADE_MODE_SHORTONLY: "Short Only",
        mt5.SYMBOL_TRADE_MODE_CLOSEONLY: "Close Only",
        mt5.SYMBOL_TRADE_MODE_FULL: "Full Access",
    }
    return modes.get(mode, f"Unknown ({mode})")


def calculate_pips(symbol: str, price_diff: float) -> float:
    """
    Calculate pips from price difference.

    Args:
        symbol: Trading symbol.
        price_diff: Price difference.

    Returns:
        Number of pips.
    """
    symbol_info = mt5.symbol_info(symbol)
    if symbol_info is None:
        return 0.0

    point = symbol_info.point
    # For most forex pairs, 1 pip = 10 points (5 digit broker)
    # For JPY pairs, 1 pip = 10 points (3 digit broker)
    pip_size = point * 10 if symbol_info.digits in [3, 5] else point

    return price_diff / pip_size


def pips_to_price(symbol: str, pips: float) -> float:
    """
    Convert pips to price difference.

    Args:
        symbol: Trading symbol.
        pips: Number of pips.

    Returns:
        Price difference.
    """
    symbol_info = mt5.symbol_info(symbol)
    if symbol_info is None:
        return 0.0

    point = symbol_info.point
    pip_size = point * 10 if symbol_info.digits in [3, 5] else point

    return pips * pip_size


def validate_symbol(symbol: str) -> bool:
    """Check if symbol exists and is tradeable."""
    info = mt5.symbol_info(symbol)
    return info is not None and info.trade_mode != mt5.SYMBOL_TRADE_MODE_DISABLED
