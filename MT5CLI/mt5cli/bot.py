"""Discord bot for MT5CLI - Control MetaTrader 5 via Discord."""

import os
import asyncio
from typing import Optional
import discord
from discord.ext import commands
from discord import app_commands
from dotenv import load_dotenv

from . import connection
from . import positions as pos_module
from . import symbols as sym_module
from . import __version__

# Load environment variables
load_dotenv()

# Bot configuration
DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
ALLOWED_USERS = os.getenv("ALLOWED_USERS", "").split(",")  # Comma-separated user IDs
ALLOWED_ROLES = os.getenv("ALLOWED_ROLES", "").split(",")  # Comma-separated role names
COMMAND_PREFIX = os.getenv("COMMAND_PREFIX", "!mt5")

# Discord bot setup
intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix=COMMAND_PREFIX + " ", intents=intents, help_command=None)


def is_authorized(ctx_or_interaction) -> bool:
    """Check if user is authorized to use the bot."""
    # If no restrictions configured, allow all
    if not ALLOWED_USERS[0] and not ALLOWED_ROLES[0]:
        return True

    # Check by user ID
    if isinstance(ctx_or_interaction, discord.Interaction):
        user = ctx_or_interaction.user
    else:
        user = ctx_or_interaction.author

    if str(user.id) in ALLOWED_USERS:
        return True

    # Check by role
    if hasattr(user, 'roles'):
        user_roles = [role.name for role in user.roles]
        for allowed_role in ALLOWED_ROLES:
            if allowed_role in user_roles:
                return True

    return False


def format_positions_text(positions: list) -> str:
    """Format positions for Discord message."""
    if not positions:
        return "No open positions."

    lines = ["```"]
    lines.append(f"{'Ticket':<12} {'Symbol':<10} {'Type':<6} {'Volume':<8} {'Entry':<12} {'Current':<12} {'Profit':>10}")
    lines.append("-" * 80)

    total_profit = 0
    for pos in positions:
        pos_type = "BUY" if pos.type == 0 else "SELL"
        profit_str = f"{pos.profit:+.2f}"
        lines.append(
            f"{pos.ticket:<12} {pos.symbol:<10} {pos_type:<6} {pos.volume:<8.2f} "
            f"{pos.price_open:<12.5f} {pos.price_current:<12.5f} {profit_str:>10}"
        )
        total_profit += pos.profit

    lines.append("-" * 80)
    lines.append(f"Total: {len(positions)} positions | Profit: {total_profit:+.2f}")
    lines.append("```")

    return "\n".join(lines)


def format_account_text(info: dict) -> str:
    """Format account info for Discord message."""
    return f"""```
Account Information
-------------------
Login:        {info.get('login', 'N/A')}
Server:       {info.get('server', 'N/A')}
Name:         {info.get('name', 'N/A')}
Currency:     {info.get('currency', 'N/A')}
Leverage:     1:{info.get('leverage', 'N/A')}
Balance:      {info.get('balance', 0):.2f}
Equity:       {info.get('equity', 0):.2f}
Margin:       {info.get('margin', 0):.2f}
Free Margin:  {info.get('margin_free', 0):.2f}
Profit:       {info.get('profit', 0):+.2f}
```"""


# =============================================================================
# Bot Events
# =============================================================================

@bot.event
async def on_ready():
    """Called when bot is ready."""
    print(f"MT5CLI Bot v{__version__} is online!")
    print(f"Logged in as {bot.user.name} ({bot.user.id})")
    print(f"Command prefix: {COMMAND_PREFIX}")
    print("-" * 40)

    # Sync slash commands
    try:
        synced = await bot.tree.sync()
        print(f"Synced {len(synced)} slash command(s)")
    except Exception as e:
        print(f"Failed to sync commands: {e}")


# =============================================================================
# Text Commands (prefix-based)
# =============================================================================

@bot.command(name="help")
async def help_command(ctx):
    """Show bot help."""
    if not is_authorized(ctx):
        await ctx.send("You are not authorized to use this bot.")
        return

    help_text = f"""```
MT5CLI Discord Bot v{__version__}
================================

Commands (prefix: {COMMAND_PREFIX}):

  {COMMAND_PREFIX} connect          - Connect to MT5 terminal
  {COMMAND_PREFIX} account          - Show account info
  {COMMAND_PREFIX} positions        - List all positions
  {COMMAND_PREFIX} positions SYMBOL - List positions for symbol
  {COMMAND_PREFIX} close SYMBOL     - Close all positions for symbol
  {COMMAND_PREFIX} close --ticket N - Close position by ticket
  {COMMAND_PREFIX} tp SYMBOL PRICE  - Set TP for symbol
  {COMMAND_PREFIX} sl SYMBOL PRICE  - Set SL for symbol
  {COMMAND_PREFIX} be SYMBOL        - Set breakeven (individual)
  {COMMAND_PREFIX} be SYMBOL --global - Set breakeven (global)
  {COMMAND_PREFIX} be SYMBOL --global --offset 5 - Global BE + 5 pips
  {COMMAND_PREFIX} symbols          - List symbols
  {COMMAND_PREFIX} price SYMBOL     - Show current price
  {COMMAND_PREFIX} guide            - Show full guide
```"""
    await ctx.send(help_text)


@bot.command(name="connect")
async def connect_command(ctx):
    """Connect to MT5 terminal."""
    if not is_authorized(ctx):
        await ctx.send("Not authorized.")
        return

    try:
        connection.initialize()
        info = connection.get_terminal_info()
        await ctx.send(f"Connected to MT5\nTerminal: {info.get('name', 'N/A')}")
    except connection.MT5ConnectionError as e:
        await ctx.send(f"Connection failed: {e}")


@bot.command(name="account")
async def account_command(ctx):
    """Show account information."""
    if not is_authorized(ctx):
        await ctx.send("Not authorized.")
        return

    try:
        info = connection.get_account_info()
        await ctx.send(format_account_text(info))
    except connection.MT5ConnectionError as e:
        await ctx.send(f"Error: {e}")


@bot.command(name="positions")
async def positions_command(ctx, symbol: Optional[str] = None):
    """List open positions."""
    if not is_authorized(ctx):
        await ctx.send("Not authorized.")
        return

    try:
        positions = pos_module.get_positions(symbol=symbol)
        text = format_positions_text(positions)

        # Discord has 2000 char limit, split if needed
        if len(text) > 1900:
            chunks = [text[i:i+1900] for i in range(0, len(text), 1900)]
            for chunk in chunks:
                await ctx.send(chunk)
        else:
            await ctx.send(text)
    except Exception as e:
        await ctx.send(f"Error: {e}")


@bot.command(name="close")
async def close_command(ctx, symbol_or_option: str, value: Optional[str] = None):
    """Close positions."""
    if not is_authorized(ctx):
        await ctx.send("Not authorized.")
        return

    try:
        if symbol_or_option == "--ticket" and value:
            # Close single position
            ticket = int(value)
            pos_module.close_position(ticket)
            await ctx.send(f"Position {ticket} closed.")

        elif symbol_or_option == "--all":
            # Close all
            positions = pos_module.get_positions()
            if not positions:
                await ctx.send("No positions to close.")
                return
            results = pos_module.close_all_positions()
            await ctx.send(f"Closed {len(results)} position(s).")

        else:
            # Close by symbol
            symbol = symbol_or_option.upper()
            positions = pos_module.get_positions(symbol=symbol)
            if not positions:
                await ctx.send(f"No positions for {symbol}.")
                return
            results = pos_module.close_positions_by_symbol(symbol)
            await ctx.send(f"Closed {len(results)} {symbol} position(s).")

    except Exception as e:
        await ctx.send(f"Error: {e}")


@bot.command(name="tp")
async def tp_command(ctx, symbol: str, price: Optional[str] = None, *, args: str = ""):
    """Set Take Profit."""
    if not is_authorized(ctx):
        await ctx.send("Not authorized.")
        return

    try:
        symbol = symbol.upper()
        positions = pos_module.get_positions(symbol=symbol)
        if not positions:
            await ctx.send(f"No positions for {symbol}.")
            return

        # Parse price or USD
        if "--usd" in args:
            parts = args.split()
            usd_idx = parts.index("--usd")
            usd_value = float(parts[usd_idx + 1])
            results, summary = pos_module.set_tp_by_usd(symbol, usd_value)
            await ctx.send(f"TP set for ${usd_value} target.\nModified: {summary['modified']} | Skipped: {summary['skipped']}")
        elif price:
            tp_price = float(price)
            results, summary = pos_module.modify_positions_by_symbol(symbol=symbol, tp=tp_price)
            await ctx.send(f"TP set to {tp_price} for {symbol}.\nModified: {summary['modified']} | Skipped: {summary['skipped']}")
        else:
            await ctx.send("Usage: `!mt5 tp SYMBOL PRICE` or `!mt5 tp SYMBOL --usd 100`")

    except Exception as e:
        await ctx.send(f"Error: {e}")


@bot.command(name="sl")
async def sl_command(ctx, symbol: str, price: Optional[str] = None, *, args: str = ""):
    """Set Stop Loss."""
    if not is_authorized(ctx):
        await ctx.send("Not authorized.")
        return

    try:
        symbol = symbol.upper()
        positions = pos_module.get_positions(symbol=symbol)
        if not positions:
            await ctx.send(f"No positions for {symbol}.")
            return

        # Parse price or USD
        if "--usd" in args:
            parts = args.split()
            usd_idx = parts.index("--usd")
            usd_value = float(parts[usd_idx + 1])
            results, summary = pos_module.set_sl_by_usd(symbol, usd_value)
            await ctx.send(f"SL set for ${usd_value} target.\nModified: {summary['modified']} | Skipped: {summary['skipped']}")
        elif price:
            sl_price = float(price)
            results, summary = pos_module.modify_positions_by_symbol(symbol=symbol, sl=sl_price)
            await ctx.send(f"SL set to {sl_price} for {symbol}.\nModified: {summary['modified']} | Skipped: {summary['skipped']}")
        else:
            await ctx.send("Usage: `!mt5 sl SYMBOL PRICE` or `!mt5 sl SYMBOL --usd -50`")

    except Exception as e:
        await ctx.send(f"Error: {e}")


@bot.command(name="be")
async def breakeven_command(ctx, symbol: str, *, args: str = ""):
    """Set breakeven."""
    if not is_authorized(ctx):
        await ctx.send("Not authorized.")
        return

    try:
        symbol = symbol.upper()
        positions = pos_module.get_positions(symbol=symbol)
        if not positions:
            await ctx.send(f"No positions for {symbol}.")
            return

        # Parse arguments
        use_global = "--global" in args or "-g" in args
        offset_pips = 0.0

        if "--offset" in args:
            parts = args.split()
            offset_idx = parts.index("--offset")
            offset_pips = float(parts[offset_idx + 1])
        elif "-o" in args:
            parts = args.split()
            offset_idx = parts.index("-o")
            offset_pips = float(parts[offset_idx + 1])

        if use_global:
            results, summary, calc = pos_module.set_global_breakeven(symbol, offset_pips=offset_pips)
            msg = f"""```
Global Breakeven for {symbol}
-----------------------------
Breakeven Price: {calc['breakeven_price']}
Net Direction:   {'LONG' if calc['is_net_long'] else 'SHORT'} {calc['net_volume']:.2f} lots
BUY positions:   {calc['buy_count']} ({calc['buy_volume']:.2f} lots)
SELL positions:  {calc['sell_count']} ({calc['sell_volume']:.2f} lots)
Offset:          {offset_pips} pips

Modified: {summary['modified']} | Skipped: {summary['skipped']}
```"""
        else:
            results, summary = pos_module.set_breakeven(symbol, offset_pips=offset_pips)
            msg = f"Individual breakeven set for {symbol}.\nModified: {summary['modified']} | Skipped: {summary['skipped']}"

        await ctx.send(msg)

    except Exception as e:
        await ctx.send(f"Error: {e}")


@bot.command(name="symbols")
async def symbols_command(ctx, group: Optional[str] = None):
    """List symbols."""
    if not is_authorized(ctx):
        await ctx.send("Not authorized.")
        return

    try:
        symbols = sym_module.get_symbols(group=group)
        if not symbols:
            await ctx.send("No symbols found.")
            return

        # Limit to first 50
        display_symbols = symbols[:50]
        text = "```\n" + ", ".join(display_symbols) + "\n```"
        if len(symbols) > 50:
            text += f"\n...and {len(symbols) - 50} more"

        await ctx.send(text)
    except Exception as e:
        await ctx.send(f"Error: {e}")


@bot.command(name="price")
async def price_command(ctx, symbol: str):
    """Show current price."""
    if not is_authorized(ctx):
        await ctx.send("Not authorized.")
        return

    try:
        symbol = symbol.upper()
        tick = sym_module.get_symbol_info_tick(symbol)
        info = sym_module.get_symbol_info(symbol)
        digits = info.get("digits", 5)

        msg = f"""```
{symbol} Price
-----------
Bid:    {tick['bid']:.{digits}f}
Ask:    {tick['ask']:.{digits}f}
Spread: {info.get('spread', 0)} points
```"""
        await ctx.send(msg)
    except Exception as e:
        await ctx.send(f"Error: {e}")


@bot.command(name="guide")
async def guide_command(ctx):
    """Show full guide."""
    if not is_authorized(ctx):
        await ctx.send("Not authorized.")
        return

    guide_text = f"""```
MT5CLI Discord Bot v{__version__}
==============================

ACCOUNT & CONNECTION
  {COMMAND_PREFIX} connect              Connect to MT5
  {COMMAND_PREFIX} account              Show account info

POSITIONS
  {COMMAND_PREFIX} positions            List all positions
  {COMMAND_PREFIX} positions EURUSD     List positions for symbol

CLOSE POSITIONS
  {COMMAND_PREFIX} close EURUSD         Close all EURUSD positions
  {COMMAND_PREFIX} close --ticket 123   Close specific ticket
  {COMMAND_PREFIX} close --all          Close ALL positions

TAKE PROFIT
  {COMMAND_PREFIX} tp EURUSD 1.1050     Set TP by price
  {COMMAND_PREFIX} tp EURUSD --usd 100  Set TP for $100 profit

STOP LOSS
  {COMMAND_PREFIX} sl EURUSD 1.0950     Set SL by price
  {COMMAND_PREFIX} sl EURUSD --usd -50  Set SL for $50 max loss

BREAKEVEN
  {COMMAND_PREFIX} be SP500             Individual BE (each at entry)
  {COMMAND_PREFIX} be SP500 --global    Global BE (single price)
  {COMMAND_PREFIX} be SP500 --global --offset 5   Global +5 pips

SYMBOLS
  {COMMAND_PREFIX} symbols              List all symbols
  {COMMAND_PREFIX} symbols *USD*        Filter symbols
  {COMMAND_PREFIX} price EURUSD         Show bid/ask
```"""
    await ctx.send(guide_text)


# =============================================================================
# Slash Commands (Discord interactions)
# =============================================================================

@bot.tree.command(name="mt5account", description="Show MT5 account information")
async def slash_account(interaction: discord.Interaction):
    """Show account info via slash command."""
    if not is_authorized(interaction):
        await interaction.response.send_message("Not authorized.", ephemeral=True)
        return

    await interaction.response.defer()
    try:
        info = connection.get_account_info()
        await interaction.followup.send(format_account_text(info))
    except Exception as e:
        await interaction.followup.send(f"Error: {e}")


@bot.tree.command(name="mt5positions", description="List open positions")
@app_commands.describe(symbol="Filter by symbol (optional)")
async def slash_positions(interaction: discord.Interaction, symbol: Optional[str] = None):
    """List positions via slash command."""
    if not is_authorized(interaction):
        await interaction.response.send_message("Not authorized.", ephemeral=True)
        return

    await interaction.response.defer()
    try:
        if symbol:
            symbol = symbol.upper()
        positions = pos_module.get_positions(symbol=symbol)
        await interaction.followup.send(format_positions_text(positions))
    except Exception as e:
        await interaction.followup.send(f"Error: {e}")


@bot.tree.command(name="mt5price", description="Show current price for a symbol")
@app_commands.describe(symbol="Symbol name (e.g., EURUSD)")
async def slash_price(interaction: discord.Interaction, symbol: str):
    """Show price via slash command."""
    if not is_authorized(interaction):
        await interaction.response.send_message("Not authorized.", ephemeral=True)
        return

    await interaction.response.defer()
    try:
        symbol = symbol.upper()
        tick = sym_module.get_symbol_info_tick(symbol)
        info = sym_module.get_symbol_info(symbol)
        digits = info.get("digits", 5)

        msg = f"**{symbol}** | Bid: `{tick['bid']:.{digits}f}` | Ask: `{tick['ask']:.{digits}f}` | Spread: {info.get('spread', 0)} pts"
        await interaction.followup.send(msg)
    except Exception as e:
        await interaction.followup.send(f"Error: {e}")


@bot.tree.command(name="mt5close", description="Close positions")
@app_commands.describe(
    symbol="Symbol to close (e.g., EURUSD)",
    ticket="Specific ticket number to close"
)
async def slash_close(interaction: discord.Interaction, symbol: Optional[str] = None, ticket: Optional[int] = None):
    """Close positions via slash command."""
    if not is_authorized(interaction):
        await interaction.response.send_message("Not authorized.", ephemeral=True)
        return

    if not symbol and not ticket:
        await interaction.response.send_message("Provide either `symbol` or `ticket`.", ephemeral=True)
        return

    await interaction.response.defer()
    try:
        if ticket:
            pos_module.close_position(ticket)
            await interaction.followup.send(f"Position {ticket} closed.")
        else:
            symbol = symbol.upper()
            positions = pos_module.get_positions(symbol=symbol)
            if not positions:
                await interaction.followup.send(f"No positions for {symbol}.")
                return
            results = pos_module.close_positions_by_symbol(symbol)
            await interaction.followup.send(f"Closed {len(results)} {symbol} position(s).")
    except Exception as e:
        await interaction.followup.send(f"Error: {e}")


@bot.tree.command(name="mt5breakeven", description="Set breakeven for positions")
@app_commands.describe(
    symbol="Symbol (e.g., SP500)",
    mode="Breakeven mode",
    offset="Pips of profit to secure"
)
@app_commands.choices(mode=[
    app_commands.Choice(name="Individual (each at entry)", value="individual"),
    app_commands.Choice(name="Global (single price for all)", value="global"),
])
async def slash_breakeven(
    interaction: discord.Interaction,
    symbol: str,
    mode: str = "individual",
    offset: float = 0.0
):
    """Set breakeven via slash command."""
    if not is_authorized(interaction):
        await interaction.response.send_message("Not authorized.", ephemeral=True)
        return

    await interaction.response.defer()
    try:
        symbol = symbol.upper()
        positions = pos_module.get_positions(symbol=symbol)
        if not positions:
            await interaction.followup.send(f"No positions for {symbol}.")
            return

        if mode == "global":
            results, summary, calc = pos_module.set_global_breakeven(symbol, offset_pips=offset)
            msg = f"""**Global Breakeven for {symbol}**
Breakeven Price: `{calc['breakeven_price']}`
Direction: {'LONG' if calc['is_net_long'] else 'SHORT'} {calc['net_volume']:.2f} lots
Modified: {summary['modified']} | Skipped: {summary['skipped']}"""
        else:
            results, summary = pos_module.set_breakeven(symbol, offset_pips=offset)
            msg = f"**Individual Breakeven for {symbol}**\nModified: {summary['modified']} | Skipped: {summary['skipped']}"

        await interaction.followup.send(msg)
    except Exception as e:
        await interaction.followup.send(f"Error: {e}")


# =============================================================================
# Main Entry Point
# =============================================================================

def main():
    """Run the Discord bot."""
    if not DISCORD_TOKEN:
        print("Error: DISCORD_TOKEN not found!")
        print("\nSetup instructions:")
        print("1. Create a .env file in the project root")
        print("2. Add your Discord bot token:")
        print("   DISCORD_TOKEN=your_token_here")
        print("\n3. Optional settings:")
        print("   ALLOWED_USERS=user_id_1,user_id_2")
        print("   ALLOWED_ROLES=Admin,Trader")
        print("   COMMAND_PREFIX=!mt5")
        print("\nGet a bot token at: https://discord.com/developers/applications")
        return

    print("Starting MT5CLI Discord Bot...")
    print(f"Version: {__version__}")
    print(f"Prefix: {COMMAND_PREFIX}")

    if ALLOWED_USERS[0]:
        print(f"Allowed users: {ALLOWED_USERS}")
    if ALLOWED_ROLES[0]:
        print(f"Allowed roles: {ALLOWED_ROLES}")

    bot.run(DISCORD_TOKEN)


if __name__ == "__main__":
    main()
