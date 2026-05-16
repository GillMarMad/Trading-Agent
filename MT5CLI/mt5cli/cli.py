"""Main CLI entry point using Typer."""

from typing import Optional
import typer
from rich.console import Console
from rich.table import Table

from . import connection
from . import positions as pos_module
from . import symbols as sym_module
from . import utils

app = typer.Typer(
    name="mt5",
    help="MetaTrader 5 Command Line Interface for fast trading operations.",
    add_completion=False,
)
console = Console()

# Sub-command groups
positions_app = typer.Typer(help="Manage open positions")
symbols_app = typer.Typer(help="Symbol information and utilities")
modify_app = typer.Typer(help="Modify position TP/SL")

app.add_typer(positions_app, name="positions")
app.add_typer(symbols_app, name="symbols")
app.add_typer(modify_app, name="modify")


# =============================================================================
# Connect Command
# =============================================================================

@app.command()
def open(
    path: Optional[str] = typer.Option(None, "--path", "-p", help="Path to MT5 terminal executable"),
    wait: bool = typer.Option(True, "--wait/--no-wait", "-w", help="Wait for terminal to be ready"),
    timeout: int = typer.Option(30, "--timeout", "-t", help="Timeout in seconds to wait for terminal"),
):
    """Open MetaTrader 5 terminal if not already running."""
    import subprocess
    import time
    import os
    import MetaTrader5 as mt5

    # Check if already running by trying to connect
    if mt5.initialize():
        info = mt5.terminal_info()
        if info:
            console.print("[yellow]MetaTrader 5 is already running[/yellow]")
            console.print(f"  Path: {info.path}")
            mt5.shutdown()
            return

    # Common MT5 installation paths
    common_paths = [
        path,  # User provided path first
        r"C:\Program Files\MetaTrader 5\terminal64.exe",
        r"C:\Program Files (x86)\MetaTrader 5\terminal.exe",
        os.path.expandvars(r"%APPDATA%\..\Local\Programs\MetaTrader 5\terminal64.exe"),
        os.path.expandvars(r"%PROGRAMFILES%\MetaTrader 5\terminal64.exe"),
    ]

    # Find existing terminal
    terminal_path = None
    for p in common_paths:
        if p and os.path.exists(p):
            terminal_path = p
            break

    if not terminal_path:
        # Try to find any MT5 installation
        program_files = [
            os.environ.get("PROGRAMFILES", r"C:\Program Files"),
            os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)"),
        ]
        for pf in program_files:
            if pf:
                for folder in os.listdir(pf):
                    if "metatrader" in folder.lower() or "mt5" in folder.lower():
                        candidate = os.path.join(pf, folder, "terminal64.exe")
                        if os.path.exists(candidate):
                            terminal_path = candidate
                            break
                        candidate = os.path.join(pf, folder, "terminal.exe")
                        if os.path.exists(candidate):
                            terminal_path = candidate
                            break

    if not terminal_path:
        console.print("[red]Error:[/red] MetaTrader 5 terminal not found.")
        console.print("Please specify the path with --path option:")
        console.print("  mt5 open --path \"C:\\Path\\To\\terminal64.exe\"")
        raise typer.Exit(1)

    console.print(f"Starting MetaTrader 5...")
    console.print(f"  Path: {terminal_path}")

    # Launch the terminal
    try:
        subprocess.Popen([terminal_path], shell=False)
    except Exception as e:
        console.print(f"[red]Error launching MT5:[/red] {e}")
        raise typer.Exit(1)

    if wait:
        console.print(f"Waiting for terminal to be ready (timeout: {timeout}s)...")
        start_time = time.time()
        connected = False

        while time.time() - start_time < timeout:
            time.sleep(2)
            if mt5.initialize():
                connected = True
                mt5.shutdown()
                break

        if connected:
            console.print("[green]MetaTrader 5 is ready![/green]")
        else:
            console.print("[yellow]Terminal launched but not yet ready for connections.[/yellow]")
            console.print("You may need to log in manually first.")
    else:
        console.print("[green]MetaTrader 5 launched.[/green]")


@app.command()
def connect(
    path: Optional[str] = typer.Option(None, "--path", "-p", help="Path to MT5 terminal executable"),
    timeout: int = typer.Option(60000, "--timeout", "-t", help="Connection timeout in milliseconds"),
):
    """Initialize connection to MetaTrader 5 terminal."""
    try:
        connection.initialize(path=path, timeout=timeout)
        info = connection.get_terminal_info()
        console.print("[green]Successfully connected to MT5[/green]")
        console.print(f"  Terminal: {info.get('name', 'N/A')}")
        console.print(f"  Path: {info.get('path', 'N/A')}")
        console.print(f"  Data Path: {info.get('data_path', 'N/A')}")
    except connection.MT5ConnectionError as e:
        console.print(f"[red]Connection failed:[/red] {e}")
        raise typer.Exit(1)


# =============================================================================
# Account Command
# =============================================================================

@app.command()
def account():
    """Show trading account information."""
    try:
        info = connection.get_account_info()
        table = utils.create_account_table(info)
        console.print(table)
    except connection.MT5ConnectionError as e:
        console.print(f"[red]Error:[/red] {e}")
        raise typer.Exit(1)


# =============================================================================
# Positions Commands
# =============================================================================

@positions_app.command("list")
def positions_list(
    symbol: Optional[str] = typer.Option(None, "--symbol", "-s", help="Filter by symbol"),
):
    """List all open positions."""
    try:
        positions = pos_module.get_positions(symbol=symbol)

        if not positions:
            console.print("[yellow]No open positions[/yellow]")
            return

        table = utils.create_positions_table(positions)
        console.print(table)

        # Summary
        total_profit = sum(p.profit for p in positions)
        console.print(f"\nTotal positions: {len(positions)}")
        console.print(f"Total profit: {utils.format_profit(total_profit)}")

    except (connection.MT5ConnectionError, pos_module.PositionError) as e:
        console.print(f"[red]Error:[/red] {e}")
        raise typer.Exit(1)


@positions_app.command("close")
def positions_close(
    symbol: Optional[str] = typer.Option(None, "--symbol", "-s", help="Close all positions for symbol"),
    ticket: Optional[int] = typer.Option(None, "--ticket", "-t", help="Close specific position by ticket"),
    all_positions: bool = typer.Option(False, "--all", "-a", help="Close ALL open positions"),
):
    """Close positions."""
    try:
        if not symbol and not ticket and not all_positions:
            console.print("[red]Error:[/red] Specify --symbol, --ticket, or --all")
            raise typer.Exit(1)

        if ticket:
            # Close single position
            result = pos_module.close_position(ticket)
            console.print(f"[green]Position {ticket} closed successfully[/green]")

        elif symbol:
            # Close all positions for symbol
            positions = pos_module.get_positions(symbol=symbol)
            if not positions:
                console.print(f"[yellow]No open positions for {symbol}[/yellow]")
                return

            # Confirm
            count = len(positions)
            if not typer.confirm(f"Close {count} position(s) for {symbol}?"):
                console.print("[yellow]Cancelled[/yellow]")
                return

            results = pos_module.close_positions_by_symbol(symbol)
            console.print(f"[green]Closed {len(results)} position(s) for {symbol}[/green]")

        elif all_positions:
            # Close all positions
            positions = pos_module.get_positions()
            if not positions:
                console.print("[yellow]No open positions[/yellow]")
                return

            # Confirm
            count = len(positions)
            if not typer.confirm(f"Close ALL {count} position(s)?", default=False):
                console.print("[yellow]Cancelled[/yellow]")
                return

            results = pos_module.close_all_positions()
            console.print(f"[green]Closed {len(results)} position(s)[/green]")

    except (connection.MT5ConnectionError, pos_module.PositionError) as e:
        console.print(f"[red]Error:[/red] {e}")
        raise typer.Exit(1)


# =============================================================================
# Modify Commands
# =============================================================================

@modify_app.command("tp")
def modify_tp(
    symbol: str = typer.Option(..., "--symbol", "-s", help="Symbol to modify"),
    price: Optional[float] = typer.Option(None, "--price", "-p", help="Take profit price"),
    pips: Optional[float] = typer.Option(None, "--pips", help="Take profit in pips from entry"),
    usd: Optional[float] = typer.Option(None, "--usd", "-u", help="Target profit in USD"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Show details for skipped positions"),
):
    """Set take profit for all positions of a symbol."""
    try:
        if price is None and pips is None and usd is None:
            console.print("[red]Error:[/red] Specify --price, --pips, or --usd")
            raise typer.Exit(1)

        positions = pos_module.get_positions(symbol=symbol)
        if not positions:
            console.print(f"[yellow]No open positions for {symbol}[/yellow]")
            return

        count = len(positions)

        if usd is not None:
            # Use USD-based TP
            calc = pos_module.calculate_price_for_usd_target(symbol, usd, is_tp=True)
            console.print(f"Setting TP for ${usd:.2f} profit target...")
            console.print(f"  Target price: {calc['target_price']}")
            console.print(f"  Avg entry: {calc['avg_entry']:.5f}")
            console.print(f"  Net volume: {calc['net_volume']:.2f} ({'LONG' if calc['is_net_long'] else 'SHORT'})")

            results, summary = pos_module.set_tp_by_usd(symbol, usd)
        elif price:
            console.print(f"Setting TP to {price} for {count} {symbol} position(s)...")
            results, summary = pos_module.modify_positions_by_symbol(symbol=symbol, tp=price)
        else:
            console.print(f"Setting TP to {pips} pips from entry for {count} {symbol} position(s)...")
            results, summary = pos_module.modify_positions_by_symbol(symbol=symbol, tp_pips=pips)

        # Show summary
        if summary["modified"] > 0:
            console.print(f"[green]Modified: {summary['modified']} position(s)[/green]")
        if summary["skipped"] > 0:
            console.print(f"[yellow]Skipped: {summary['skipped']} position(s) (invalid TP level)[/yellow]")
        if summary["errors"] > 0:
            console.print(f"[red]Errors: {summary['errors']} position(s)[/red]")

        # Show skipped details if verbose
        if verbose:
            for r in results:
                if r.get("status") == "skipped":
                    console.print(f"  [yellow]Ticket {r['ticket']}[/yellow]: {r['reason']}")
                elif r.get("status") == "error":
                    console.print(f"  [red]Ticket {r['ticket']}[/red]: {r['error']}")

    except (connection.MT5ConnectionError, pos_module.PositionError) as e:
        console.print(f"[red]Error:[/red] {e}")
        raise typer.Exit(1)


@modify_app.command("sl")
def modify_sl(
    symbol: str = typer.Option(..., "--symbol", "-s", help="Symbol to modify"),
    price: Optional[float] = typer.Option(None, "--price", "-p", help="Stop loss price"),
    pips: Optional[float] = typer.Option(None, "--pips", help="Stop loss in pips from entry"),
    usd: Optional[float] = typer.Option(None, "--usd", "-u", help="Target loss in USD (use negative, e.g., -50)"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Show details for skipped positions"),
):
    """Set stop loss for all positions of a symbol."""
    try:
        if price is None and pips is None and usd is None:
            console.print("[red]Error:[/red] Specify --price, --pips, or --usd")
            raise typer.Exit(1)

        positions = pos_module.get_positions(symbol=symbol)
        if not positions:
            console.print(f"[yellow]No open positions for {symbol}[/yellow]")
            return

        count = len(positions)

        if usd is not None:
            # Use USD-based SL
            calc = pos_module.calculate_price_for_usd_target(symbol, usd, is_tp=False)
            console.print(f"Setting SL for ${usd:.2f} loss target...")
            console.print(f"  Target price: {calc['target_price']}")
            console.print(f"  Avg entry: {calc['avg_entry']:.5f}")
            console.print(f"  Net volume: {calc['net_volume']:.2f} ({'LONG' if calc['is_net_long'] else 'SHORT'})")

            results, summary = pos_module.set_sl_by_usd(symbol, usd)
        elif price:
            console.print(f"Setting SL to {price} for {count} {symbol} position(s)...")
            results, summary = pos_module.modify_positions_by_symbol(symbol=symbol, sl=price)
        else:
            console.print(f"Setting SL to {pips} pips from entry for {count} {symbol} position(s)...")
            results, summary = pos_module.modify_positions_by_symbol(symbol=symbol, sl_pips=pips)

        # Show summary
        if summary["modified"] > 0:
            console.print(f"[green]Modified: {summary['modified']} position(s)[/green]")
        if summary["skipped"] > 0:
            console.print(f"[yellow]Skipped: {summary['skipped']} position(s) (invalid SL level)[/yellow]")
        if summary["errors"] > 0:
            console.print(f"[red]Errors: {summary['errors']} position(s)[/red]")

        # Show skipped details if verbose
        if verbose:
            for r in results:
                if r.get("status") == "skipped":
                    console.print(f"  [yellow]Ticket {r['ticket']}[/yellow]: {r['reason']}")
                elif r.get("status") == "error":
                    console.print(f"  [red]Ticket {r['ticket']}[/red]: {r['error']}")

    except (connection.MT5ConnectionError, pos_module.PositionError) as e:
        console.print(f"[red]Error:[/red] {e}")
        raise typer.Exit(1)


@modify_app.command("breakeven")
def modify_breakeven(
    symbol: str = typer.Option(..., "--symbol", "-s", help="Symbol to modify"),
    offset: float = typer.Option(0, "--offset", "-o", help="Offset in pips (positive = profit direction)"),
    global_be: bool = typer.Option(False, "--global", "-g", help="Use global breakeven (single SL for all positions)"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Show details for all positions"),
):
    """Set stop loss to breakeven for all positions of a symbol.

    Two modes available:

    INDIVIDUAL (default): Each position gets SL at its own entry price.
    Only positions in profit can be modified.

    GLOBAL (--global): All positions get the SAME SL price calculated so that
    if all positions hit SL, the combined P&L = 0. Some positions may have
    SL in loss, others in profit, but the NET result is breakeven.
    """
    try:
        positions = pos_module.get_positions(symbol=symbol)
        if not positions:
            console.print(f"[yellow]No open positions for {symbol}[/yellow]")
            return

        count = len(positions)

        if global_be:
            # Global breakeven mode
            if offset:
                console.print(f"Calculating GLOBAL breakeven +{offset} pips for {count} {symbol} position(s)...")
            else:
                console.print(f"Calculating GLOBAL breakeven for {count} {symbol} position(s)...")

            results, summary, calc = pos_module.set_global_breakeven(symbol, offset_pips=offset)

            # Show calculation details
            console.print(f"\n[bold]Global Breakeven Calculation:[/bold]")
            console.print(f"  Breakeven Price: [cyan]{calc['breakeven_price']}[/cyan]")
            console.print(f"  Net Direction: {'LONG' if calc['is_net_long'] else 'SHORT'} {calc['net_volume']:.2f} lots")
            console.print(f"  BUY positions: {calc['buy_count']} ({calc['buy_volume']:.2f} lots)")
            console.print(f"  SELL positions: {calc['sell_count']} ({calc['sell_volume']:.2f} lots)")

            if verbose:
                console.print(f"\n[bold]Position P&L at breakeven price:[/bold]")
                for pos_info in calc["positions"]:
                    pnl = pos_info["pnl_at_breakeven"]
                    pnl_color = "green" if pnl >= 0 else "red"
                    console.print(f"  Ticket {pos_info['ticket']} ({pos_info['type']} {pos_info['volume']:.2f}): "
                                  f"Entry {pos_info['entry']:.5f} -> [{pnl_color}]{pnl:+.5f}[/{pnl_color}]")

        else:
            # Individual breakeven mode
            if offset:
                console.print(f"Setting INDIVIDUAL breakeven +{offset} pips for {count} {symbol} position(s)...")
            else:
                console.print(f"Setting INDIVIDUAL breakeven for {count} {symbol} position(s)...")

            results, summary = pos_module.set_breakeven(symbol, offset_pips=offset)

        # Show summary
        console.print()
        if summary["modified"] > 0:
            console.print(f"[green]Modified: {summary['modified']} position(s)[/green]")
        if summary["skipped"] > 0:
            console.print(f"[yellow]Skipped: {summary['skipped']} position(s)[/yellow]")
        if summary["errors"] > 0:
            console.print(f"[red]Errors: {summary['errors']} position(s)[/red]")

        # Show details for modified positions
        for r in results:
            if r.get("status") == "success":
                sl_price = r.get('sl_price') or r.get('breakeven_price')
                console.print(f"  [green]Ticket {r['ticket']}[/green]: SL = {sl_price}")
            elif r.get("status") == "skipped" and verbose:
                console.print(f"  [yellow]Ticket {r['ticket']}[/yellow]: {r['reason']}")
            elif r.get("status") == "error":
                console.print(f"  [red]Ticket {r['ticket']}[/red]: {r['error']}")

    except (connection.MT5ConnectionError, pos_module.PositionError) as e:
        console.print(f"[red]Error:[/red] {e}")
        raise typer.Exit(1)


# =============================================================================
# Symbols Commands
# =============================================================================

@symbols_app.command("list")
def symbols_list(
    group: Optional[str] = typer.Option(None, "--group", "-g", help="Filter by group pattern (e.g., '*USD*')"),
    limit: int = typer.Option(50, "--limit", "-l", help="Maximum symbols to display"),
):
    """List available trading symbols."""
    try:
        symbols = sym_module.get_symbols(group=group)

        if not symbols:
            console.print("[yellow]No symbols found[/yellow]")
            return

        # Create table
        table = Table(title="Available Symbols", show_header=True, header_style="bold cyan")
        table.add_column("#", style="dim", justify="right")
        table.add_column("Symbol", style="bold")

        for i, sym in enumerate(symbols[:limit], 1):
            table.add_row(str(i), sym)

        console.print(table)

        if len(symbols) > limit:
            console.print(f"\n[dim]Showing {limit} of {len(symbols)} symbols. Use --limit to show more.[/dim]")
        else:
            console.print(f"\nTotal: {len(symbols)} symbols")

    except (connection.MT5ConnectionError, sym_module.SymbolError) as e:
        console.print(f"[red]Error:[/red] {e}")
        raise typer.Exit(1)


@symbols_app.command("info")
def symbols_info(
    symbol: str = typer.Argument(..., help="Symbol name (e.g., EURUSD)"),
):
    """Show detailed information about a symbol."""
    try:
        import MetaTrader5 as mt5
        connection.ensure_connected()

        # Select and get symbol info
        if not mt5.symbol_select(symbol, True):
            console.print(f"[red]Error:[/red] Failed to select symbol: {symbol}")
            raise typer.Exit(1)

        info = mt5.symbol_info(symbol)
        if info is None:
            console.print(f"[red]Error:[/red] Symbol not found: {symbol}")
            raise typer.Exit(1)

        table = utils.create_symbol_table(info)
        console.print(table)

    except connection.MT5ConnectionError as e:
        console.print(f"[red]Error:[/red] {e}")
        raise typer.Exit(1)


@symbols_app.command("price")
def symbols_price(
    symbol: str = typer.Argument(..., help="Symbol name (e.g., EURUSD)"),
):
    """Show current bid/ask prices for a symbol."""
    try:
        tick = sym_module.get_symbol_info_tick(symbol)
        info = sym_module.get_symbol_info(symbol)
        digits = info.get("digits", 5)

        table = Table(title=f"Price: {symbol}", show_header=True, header_style="bold cyan")
        table.add_column("", style="bold")
        table.add_column("Price", justify="right")

        table.add_row("Bid", utils.format_price(tick["bid"], digits))
        table.add_row("Ask", utils.format_price(tick["ask"], digits))
        table.add_row("Spread", f"{info.get('spread', 0)} points")
        table.add_row("Last", utils.format_price(tick.get("last", 0), digits))

        console.print(table)

    except (connection.MT5ConnectionError, sym_module.SymbolError) as e:
        console.print(f"[red]Error:[/red] {e}")
        raise typer.Exit(1)


# =============================================================================
# Version Command
# =============================================================================

@app.command()
def version():
    """Show MT5CLI version."""
    from . import __version__
    console.print(f"MT5CLI version {__version__}")


# =============================================================================
# Guide Command
# =============================================================================

@app.command()
def guide():
    """Show complete guide of all MT5CLI capabilities."""
    from . import __version__

    guide_text = f"""
[bold cyan]MT5CLI v{__version__} - MetaTrader 5 Command Line Interface[/bold cyan]
[dim]Fast trading operations from your terminal[/dim]

[bold yellow]== TERMINAL ==[/bold yellow]

  [bold]mt5 open[/bold]
    Open MetaTrader 5 terminal if not running.
    [dim]--path PATH      Path to terminal executable
    --no-wait        Don't wait for terminal to be ready
    --timeout N      Seconds to wait (default: 30)[/dim]

  [bold]mt5 connect[/bold]
    Initialize connection to MT5 terminal.
    [dim]--path PATH      Path to terminal executable
    --timeout MS     Connection timeout in milliseconds[/dim]

[bold yellow]== ACCOUNT ==[/bold yellow]

  [bold]mt5 account[/bold]
    Show account information (balance, equity, margin, profit).

[bold yellow]== POSITIONS ==[/bold yellow]

  [bold]mt5 positions list[/bold]
    List all open positions.
    [dim]--symbol, -s     Filter by symbol (e.g., EURUSD)[/dim]

  [bold]mt5 positions close[/bold]
    Close positions.
    [dim]--symbol, -s     Close all positions for symbol
    --ticket, -t     Close specific position by ticket number
    --all, -a        Close ALL open positions (requires confirmation)[/dim]

[bold yellow]== MODIFY TP/SL ==[/bold yellow]

  [bold]mt5 modify tp[/bold]
    Set Take Profit for all positions of a symbol.
    [dim]--symbol, -s     Symbol to modify (required)
    --price, -p      TP price (absolute)
    --pips           TP in pips from entry price
    --usd, -u        TP for target USD profit (calculates price automatically)
    --verbose, -v    Show details for skipped positions[/dim]

  [bold]mt5 modify sl[/bold]
    Set Stop Loss for all positions of a symbol.
    [dim]--symbol, -s     Symbol to modify (required)
    --price, -p      SL price (absolute)
    --pips           SL in pips from entry price
    --usd, -u        SL for target USD loss (use negative, e.g., -50)
    --verbose, -v    Show details for skipped positions[/dim]

  [bold]mt5 modify breakeven[/bold]
    Set Stop Loss to breakeven.
    [dim]--symbol, -s     Symbol to modify (required)
    --offset, -o     Pips of profit to secure (default: 0)
    --global, -g     Use GLOBAL breakeven (see below)
    --verbose, -v    Show details for all positions[/dim]

    [cyan]Individual mode (default):[/cyan]
      Each position gets SL at its own entry price.
      Only positions currently in profit can be modified.

    [cyan]Global mode (--global):[/cyan]
      All positions get the SAME SL price, calculated so that
      if all positions close at that price, total P&L = 0.
      Some positions may have SL in loss, others in profit,
      but the NET result is breakeven.

[bold yellow]== SYMBOLS ==[/bold yellow]

  [bold]mt5 symbols list[/bold]
    List available trading symbols.
    [dim]--group, -g      Filter pattern (e.g., "*USD*")
    --limit, -l      Max symbols to show (default: 50)[/dim]

  [bold]mt5 symbols info SYMBOL[/bold]
    Show detailed symbol information (spread, pip value, etc.).

  [bold]mt5 symbols price SYMBOL[/bold]
    Show current bid/ask prices.

[bold yellow]== OTHER ==[/bold yellow]

  [bold]mt5 version[/bold]
    Show MT5CLI version.

  [bold]mt5 guide[/bold]
    Show this guide.

  [bold]mt5 --help[/bold]
    Show basic help.

[bold yellow]== EXAMPLES ==[/bold yellow]

  [dim]# Open MT5 and connect[/dim]
  mt5 open
  mt5 connect

  [dim]# View account and positions[/dim]
  mt5 account
  mt5 positions list
  mt5 positions list --symbol EURUSD

  [dim]# Set TP/SL by price[/dim]
  mt5 modify tp --symbol EURUSD --price 1.1050
  mt5 modify sl --symbol EURUSD --price 1.0950

  [dim]# Set TP/SL by pips from entry[/dim]
  mt5 modify tp --symbol EURUSD --pips 50
  mt5 modify sl --symbol EURUSD --pips 30

  [dim]# Set TP/SL by USD target[/dim]
  mt5 modify tp --symbol EURUSD --usd 100      # $100 profit target
  mt5 modify sl --symbol EURUSD --usd -50      # $50 max loss

  [dim]# Breakeven (individual - each position at its entry)[/dim]
  mt5 modify breakeven --symbol SP500
  mt5 modify breakeven --symbol SP500 --offset 5    # +5 pips profit

  [dim]# Breakeven (global - single price for all positions)[/dim]
  mt5 modify breakeven --symbol SP500 --global
  mt5 modify breakeven --symbol SP500 --global --offset 10 --verbose

  [dim]# Close positions[/dim]
  mt5 positions close --symbol EURUSD          # Close all EURUSD
  mt5 positions close --ticket 12345           # Close single position
  mt5 positions close --all                    # Close everything
"""
    console.print(guide_text)


# =============================================================================
# Main Entry Point
# =============================================================================

def main():
    """Main entry point."""
    app()


if __name__ == "__main__":
    main()
