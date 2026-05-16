"""Position management operations."""

from typing import Optional, List
import MetaTrader5 as mt5

from .connection import ensure_connected, MT5ConnectionError
from .utils import pips_to_price


class PositionError(Exception):
    """Raised when position operation fails."""
    pass


def get_positions(symbol: Optional[str] = None, ticket: Optional[int] = None) -> List:
    """
    Get open positions.

    Args:
        symbol: Filter by symbol (optional).
        ticket: Filter by ticket number (optional).

    Returns:
        List of position named tuples.

    Raises:
        PositionError: If unable to retrieve positions.
    """
    ensure_connected()

    if ticket:
        positions = mt5.positions_get(ticket=ticket)
    elif symbol:
        positions = mt5.positions_get(symbol=symbol)
    else:
        positions = mt5.positions_get()

    if positions is None:
        error = mt5.last_error()
        if error[0] != mt5.RES_S_OK:
            raise PositionError(f"Failed to get positions: {error}")
        return []

    return list(positions)


def close_position(ticket: int) -> dict:
    """
    Close a single position by ticket.

    Args:
        ticket: Position ticket number.

    Returns:
        Dictionary with operation result.

    Raises:
        PositionError: If close operation fails.
    """
    ensure_connected()

    # Get position info
    positions = mt5.positions_get(ticket=ticket)
    if not positions:
        raise PositionError(f"Position not found: {ticket}")

    position = positions[0]

    # Determine close direction (opposite of position type)
    if position.type == mt5.POSITION_TYPE_BUY:
        trade_type = mt5.ORDER_TYPE_SELL
        price = mt5.symbol_info_tick(position.symbol).bid
    else:
        trade_type = mt5.ORDER_TYPE_BUY
        price = mt5.symbol_info_tick(position.symbol).ask

    # Create close request
    request = {
        "action": mt5.TRADE_ACTION_DEAL,
        "symbol": position.symbol,
        "volume": position.volume,
        "type": trade_type,
        "position": ticket,
        "price": price,
        "deviation": 20,
        "magic": 0,
        "comment": "Closed by MT5CLI",
        "type_time": mt5.ORDER_TIME_GTC,
        "type_filling": mt5.ORDER_FILLING_IOC,
    }

    # Send order
    result = mt5.order_send(request)

    if result is None:
        error = mt5.last_error()
        raise PositionError(f"Close failed: {error}")

    if result.retcode != mt5.TRADE_RETCODE_DONE:
        raise PositionError(f"Close failed: {result.comment} (code: {result.retcode})")

    return result._asdict()


def close_positions_by_symbol(symbol: str) -> List[dict]:
    """
    Close all positions for a specific symbol.

    Args:
        symbol: Symbol name.

    Returns:
        List of close operation results.

    Raises:
        PositionError: If any close operation fails (after attempting all).
    """
    positions = get_positions(symbol=symbol)

    if not positions:
        return []

    results = []
    errors = []

    for pos in positions:
        try:
            result = close_position(pos.ticket)
            results.append({"ticket": pos.ticket, "success": True, "result": result})
        except PositionError as e:
            errors.append({"ticket": pos.ticket, "success": False, "error": str(e)})
            results.append({"ticket": pos.ticket, "success": False, "error": str(e)})

    if errors:
        error_tickets = [e["ticket"] for e in errors]
        raise PositionError(f"Failed to close positions: {error_tickets}")

    return results


def close_all_positions() -> List[dict]:
    """
    Close all open positions.

    Returns:
        List of close operation results.

    Raises:
        PositionError: If any close operation fails (after attempting all).
    """
    positions = get_positions()

    if not positions:
        return []

    results = []
    errors = []

    for pos in positions:
        try:
            result = close_position(pos.ticket)
            results.append({"ticket": pos.ticket, "symbol": pos.symbol, "success": True})
        except PositionError as e:
            errors.append({"ticket": pos.ticket, "symbol": pos.symbol, "error": str(e)})
            results.append({"ticket": pos.ticket, "symbol": pos.symbol, "success": False, "error": str(e)})

    if errors:
        raise PositionError(f"Failed to close {len(errors)} position(s)")

    return results


def modify_position(
    ticket: int,
    tp: Optional[float] = None,
    sl: Optional[float] = None
) -> dict:
    """
    Modify take profit and/or stop loss for a position.

    Args:
        ticket: Position ticket number.
        tp: New take profit price (None to keep current).
        sl: New stop loss price (None to keep current).

    Returns:
        Dictionary with operation result.

    Raises:
        PositionError: If modification fails.
    """
    ensure_connected()

    # Get position info
    positions = mt5.positions_get(ticket=ticket)
    if not positions:
        raise PositionError(f"Position not found: {ticket}")

    position = positions[0]

    # Get symbol info for proper rounding
    symbol_info = mt5.symbol_info(position.symbol)
    if symbol_info is None:
        raise PositionError(f"Symbol info not found: {position.symbol}")

    digits = symbol_info.digits

    # Use current values if not specified, round to proper digits
    new_tp = round(tp, digits) if tp is not None else position.tp
    new_sl = round(sl, digits) if sl is not None else position.sl

    # Create modification request
    request = {
        "action": mt5.TRADE_ACTION_SLTP,
        "symbol": position.symbol,
        "position": ticket,
        "sl": new_sl,
        "tp": new_tp,
    }

    # Send modification
    result = mt5.order_send(request)

    if result is None:
        error = mt5.last_error()
        raise PositionError(f"Ticket {ticket}: {error}")

    if result.retcode != mt5.TRADE_RETCODE_DONE:
        raise PositionError(f"Ticket {ticket}: {result.comment} (code: {result.retcode})")

    return result._asdict()


def modify_positions_by_symbol(
    symbol: str,
    tp: Optional[float] = None,
    sl: Optional[float] = None,
    tp_pips: Optional[float] = None,
    sl_pips: Optional[float] = None,
    skip_invalid: bool = True
) -> tuple:
    """
    Modify TP/SL for all positions of a symbol.

    Args:
        symbol: Symbol name.
        tp: Take profit price (absolute).
        sl: Stop loss price (absolute).
        tp_pips: Take profit in pips from entry.
        sl_pips: Stop loss in pips from entry.
        skip_invalid: If True, skip positions where modification is not valid.

    Returns:
        Tuple of (results list, summary dict).
    """
    ensure_connected()

    positions = get_positions(symbol=symbol)
    if not positions:
        return [], {"total": 0, "modified": 0, "skipped": 0, "errors": 0}

    # Get symbol info for validation
    trade_info = get_symbol_trade_info(symbol)
    digits = trade_info["digits"]

    results = []
    modified_count = 0
    skipped_count = 0
    error_count = 0

    for pos in positions:
        # Calculate TP/SL from pips if specified
        pos_tp = tp
        pos_sl = sl

        if tp_pips is not None:
            pip_price = pips_to_price(symbol, tp_pips)
            if pos.type == mt5.POSITION_TYPE_BUY:
                pos_tp = pos.price_open + pip_price
            else:
                pos_tp = pos.price_open - pip_price

        if sl_pips is not None:
            pip_price = pips_to_price(symbol, sl_pips)
            if pos.type == mt5.POSITION_TYPE_BUY:
                pos_sl = pos.price_open - pip_price
            else:
                pos_sl = pos.price_open + pip_price

        # Round to proper digits
        if pos_tp is not None:
            pos_tp = round(pos_tp, digits)
        if pos_sl is not None:
            pos_sl = round(pos_sl, digits)

        # Validate TP if set
        skip_reason = None
        if pos_tp is not None:
            is_valid, reason = is_tp_valid(
                pos.type, pos_tp, trade_info["bid"], trade_info["ask"],
                trade_info["stop_level"], trade_info["point"], digits
            )
            if not is_valid:
                skip_reason = reason

        # Validate SL if set
        if pos_sl is not None and skip_reason is None:
            is_valid, reason = is_sl_valid(
                pos.type, pos_sl, trade_info["bid"], trade_info["ask"],
                trade_info["stop_level"], trade_info["point"], digits
            )
            if not is_valid:
                skip_reason = reason

        # Skip if invalid
        if skip_reason:
            if skip_invalid:
                skipped_count += 1
                results.append({
                    "ticket": pos.ticket,
                    "status": "skipped",
                    "reason": skip_reason,
                })
                continue
            else:
                raise PositionError(f"Ticket {pos.ticket}: {skip_reason}")

        # Try to modify
        try:
            result = modify_position(pos.ticket, tp=pos_tp, sl=pos_sl)
            modified_count += 1
            results.append({"ticket": pos.ticket, "status": "success"})
        except PositionError as e:
            error_count += 1
            results.append({"ticket": pos.ticket, "status": "error", "error": str(e)})

    summary = {
        "total": len(positions),
        "modified": modified_count,
        "skipped": skipped_count,
        "errors": error_count,
    }

    return results, summary


def get_position_profit(ticket: int) -> float:
    """
    Get current profit for a position.

    Args:
        ticket: Position ticket number.

    Returns:
        Current profit.

    Raises:
        PositionError: If position not found.
    """
    positions = get_positions(ticket=ticket)
    if not positions:
        raise PositionError(f"Position not found: {ticket}")

    return positions[0].profit


def get_total_profit(symbol: Optional[str] = None) -> float:
    """
    Get total profit for all positions or specific symbol.

    Args:
        symbol: Filter by symbol (optional).

    Returns:
        Total profit.
    """
    positions = get_positions(symbol=symbol)
    return sum(pos.profit for pos in positions)


def get_position_count(symbol: Optional[str] = None) -> int:
    """
    Get number of open positions.

    Args:
        symbol: Filter by symbol (optional).

    Returns:
        Number of positions.
    """
    positions = get_positions(symbol=symbol)
    return len(positions)


def is_sl_valid(position_type: int, sl_price: float, current_bid: float, current_ask: float, stop_level_points: int, point: float, digits: int = 5) -> tuple:
    """
    Check if a stop loss price is valid for a position.

    Args:
        position_type: MT5 position type (BUY or SELL).
        sl_price: Proposed stop loss price.
        current_bid: Current bid price.
        current_ask: Current ask price.
        stop_level_points: Broker's minimum stop level in points.
        point: Symbol's point value.
        digits: Price decimal places.

    Returns:
        Tuple of (is_valid, reason).
    """
    min_distance = stop_level_points * point
    fmt = f"{{:.{digits}f}}"

    if position_type == mt5.POSITION_TYPE_BUY:
        # For BUY: SL must be below current bid - stop_level
        max_sl = current_bid - min_distance
        if sl_price >= current_bid:
            return False, f"SL ({fmt.format(sl_price)}) must be below bid ({fmt.format(current_bid)})"
        if sl_price > max_sl and min_distance > 0:
            return False, f"SL ({fmt.format(sl_price)}) too close to bid, min distance: {stop_level_points} points"
    else:
        # For SELL: SL must be above current ask + stop_level
        min_sl = current_ask + min_distance
        if sl_price <= current_ask:
            return False, f"SL ({fmt.format(sl_price)}) must be above ask ({fmt.format(current_ask)})"
        if sl_price < min_sl and min_distance > 0:
            return False, f"SL ({fmt.format(sl_price)}) too close to ask, min distance: {stop_level_points} points"

    return True, ""


def is_tp_valid(position_type: int, tp_price: float, current_bid: float, current_ask: float, stop_level_points: int, point: float, digits: int = 5) -> tuple:
    """
    Check if a take profit price is valid for a position.

    Args:
        position_type: MT5 position type (BUY or SELL).
        tp_price: Proposed take profit price.
        current_bid: Current bid price.
        current_ask: Current ask price.
        stop_level_points: Broker's minimum stop level in points.
        point: Symbol's point value.
        digits: Price decimal places.

    Returns:
        Tuple of (is_valid, reason).
    """
    min_distance = stop_level_points * point
    fmt = f"{{:.{digits}f}}"

    if position_type == mt5.POSITION_TYPE_BUY:
        # For BUY: TP must be above current bid + stop_level
        min_tp = current_bid + min_distance
        if tp_price <= current_bid:
            return False, f"TP ({fmt.format(tp_price)}) must be above bid ({fmt.format(current_bid)})"
        if tp_price < min_tp and min_distance > 0:
            return False, f"TP ({fmt.format(tp_price)}) too close to bid, min distance: {stop_level_points} points"
    else:
        # For SELL: TP must be below current ask - stop_level
        max_tp = current_ask - min_distance
        if tp_price >= current_ask:
            return False, f"TP ({fmt.format(tp_price)}) must be below ask ({fmt.format(current_ask)})"
        if tp_price > max_tp and min_distance > 0:
            return False, f"TP ({fmt.format(tp_price)}) too close to ask, min distance: {stop_level_points} points"

    return True, ""


def get_symbol_trade_info(symbol: str) -> dict:
    """
    Get symbol information needed for trade validation.

    Returns dict with: digits, point, stop_level, bid, ask
    """
    ensure_connected()

    symbol_info = mt5.symbol_info(symbol)
    if symbol_info is None:
        raise PositionError(f"Symbol not found: {symbol}")

    tick = mt5.symbol_info_tick(symbol)
    if tick is None:
        raise PositionError(f"Cannot get tick data for: {symbol}")

    return {
        "digits": symbol_info.digits,
        "point": symbol_info.point,
        "stop_level": symbol_info.trade_stops_level,
        "bid": tick.bid,
        "ask": tick.ask,
    }


def calculate_global_breakeven_price(symbol: str, offset_pips: float = 0) -> dict:
    """
    Calculate a single price where all positions combined would have zero P&L.

    This finds the price where some positions may be in loss and others in profit,
    but the NET total equals zero (or the offset profit).

    Math:
    - For BUY: profit = (P - entry) * volume
    - For SELL: profit = (entry - P) * volume
    - Total profit = P * (Vbuy - Vsell) + (Svalue - Bvalue)
    - Set to 0: P = (Bvalue - Svalue) / (Vbuy - Vsell)

    Args:
        symbol: Symbol name.
        offset_pips: Pips of profit to add (positive = in profit direction).

    Returns:
        Dictionary with breakeven price and calculation details.
    """
    ensure_connected()

    positions = get_positions(symbol=symbol)
    if not positions:
        raise PositionError(f"No positions found for {symbol}")

    # Get symbol info
    symbol_info = mt5.symbol_info(symbol)
    if symbol_info is None:
        raise PositionError(f"Symbol not found: {symbol}")

    digits = symbol_info.digits
    point = symbol_info.point
    pip_size = point * 10 if digits in [3, 5] else point

    # Separate buy and sell positions
    buy_positions = [p for p in positions if p.type == mt5.POSITION_TYPE_BUY]
    sell_positions = [p for p in positions if p.type == mt5.POSITION_TYPE_SELL]

    # Calculate totals
    buy_volume = sum(p.volume for p in buy_positions)
    sell_volume = sum(p.volume for p in sell_positions)
    buy_value = sum(p.price_open * p.volume for p in buy_positions)  # Sum of (entry * volume)
    sell_value = sum(p.price_open * p.volume for p in sell_positions)

    net_volume = buy_volume - sell_volume

    if abs(net_volume) < 0.0001:
        raise PositionError("Net volume is zero - cannot calculate global breakeven (equal buy/sell volume)")

    # Calculate breakeven price: P = (Bvalue - Svalue) / (Vbuy - Vsell)
    breakeven_price = (buy_value - sell_value) / net_volume

    # Determine net direction
    is_net_long = net_volume > 0

    # Add offset (in profit direction)
    if offset_pips != 0:
        offset_price = pips_to_price(symbol, offset_pips)
        if is_net_long:
            breakeven_price += offset_price  # For long, higher price = more profit
        else:
            breakeven_price -= offset_price  # For short, lower price = more profit

    breakeven_price = round(breakeven_price, digits)

    # Calculate what each position's P&L would be at this price
    position_details = []
    for pos in positions:
        if pos.type == mt5.POSITION_TYPE_BUY:
            pnl_at_be = (breakeven_price - pos.price_open) * pos.volume
        else:
            pnl_at_be = (pos.price_open - breakeven_price) * pos.volume

        position_details.append({
            "ticket": pos.ticket,
            "type": "BUY" if pos.type == mt5.POSITION_TYPE_BUY else "SELL",
            "volume": pos.volume,
            "entry": pos.price_open,
            "pnl_at_breakeven": pnl_at_be,  # Relative P&L (not USD, just price units * volume)
        })

    return {
        "symbol": symbol,
        "breakeven_price": breakeven_price,
        "net_volume": abs(net_volume),
        "is_net_long": is_net_long,
        "buy_volume": buy_volume,
        "sell_volume": sell_volume,
        "buy_count": len(buy_positions),
        "sell_count": len(sell_positions),
        "offset_pips": offset_pips,
        "positions": position_details,
    }


def set_global_breakeven(symbol: str, offset_pips: float = 0, skip_invalid: bool = True) -> tuple:
    """
    Set a single SL price for all positions where combined P&L = 0.

    Unlike individual breakeven, this sets THE SAME SL for all positions.
    Some positions will have SL in loss, others in profit, but if all hit SL,
    the total P&L will be zero (or positive if offset is used).

    Args:
        symbol: Symbol name.
        offset_pips: Pips of profit to secure (positive).
        skip_invalid: If True, skip positions where the SL price is invalid.

    Returns:
        Tuple of (results list, summary dict, calculation info).
    """
    # Calculate the global breakeven price
    calc = calculate_global_breakeven_price(symbol, offset_pips)
    target_price = calc["breakeven_price"]

    # Get trade info for validation
    trade_info = get_symbol_trade_info(symbol)

    # Apply SL to all positions
    positions = get_positions(symbol=symbol)
    results = []
    modified_count = 0
    skipped_count = 0
    error_count = 0

    for pos in positions:
        # Validate SL for this position
        is_valid, reason = is_sl_valid(
            pos.type, target_price, trade_info["bid"], trade_info["ask"],
            trade_info["stop_level"], trade_info["point"], trade_info["digits"]
        )

        if not is_valid:
            if skip_invalid:
                skipped_count += 1
                results.append({
                    "ticket": pos.ticket,
                    "status": "skipped",
                    "reason": reason,
                })
                continue
            else:
                raise PositionError(f"Ticket {pos.ticket}: {reason}")

        try:
            result = modify_position(pos.ticket, sl=target_price)
            modified_count += 1
            results.append({
                "ticket": pos.ticket,
                "status": "success",
                "sl_price": target_price,
            })
        except PositionError as e:
            error_count += 1
            results.append({
                "ticket": pos.ticket,
                "status": "error",
                "error": str(e),
            })

    summary = {
        "total": len(positions),
        "modified": modified_count,
        "skipped": skipped_count,
        "errors": error_count,
    }

    return results, summary, calc


def set_breakeven(symbol: str, offset_pips: float = 0, skip_invalid: bool = True) -> tuple:
    """
    Set stop loss to breakeven (entry price) for EACH position individually.
    Only modifies positions that are in enough profit to allow breakeven.

    Args:
        symbol: Symbol name.
        offset_pips: Optional offset in pips from entry (positive = in profit direction).
        skip_invalid: If True, skip positions where breakeven is not possible (default).
                      If False, raise error on first invalid position.

    Returns:
        Tuple of (results list, summary dict).
    """
    ensure_connected()

    positions = get_positions(symbol=symbol)
    if not positions:
        return [], {"total": 0, "modified": 0, "skipped": 0, "errors": 0}

    # Get symbol info
    symbol_info = mt5.symbol_info(symbol)
    if symbol_info is None:
        raise PositionError(f"Symbol not found: {symbol}")

    tick = mt5.symbol_info_tick(symbol)
    if tick is None:
        raise PositionError(f"Cannot get tick data for: {symbol}")

    digits = symbol_info.digits
    point = symbol_info.point
    stop_level = symbol_info.trade_stops_level  # Minimum stop level in points

    results = []
    modified_count = 0
    skipped_count = 0
    error_count = 0

    for pos in positions:
        # Calculate breakeven price (entry price + optional offset)
        if offset_pips != 0:
            pip_price = pips_to_price(symbol, offset_pips)
            if pos.type == mt5.POSITION_TYPE_BUY:
                be_price = pos.price_open + pip_price
            else:
                be_price = pos.price_open - pip_price
        else:
            be_price = pos.price_open

        be_price = round(be_price, digits)

        # Check if breakeven is valid for this position
        is_valid, reason = is_sl_valid(
            pos.type, be_price, tick.bid, tick.ask, stop_level, point, digits
        )

        if not is_valid:
            if skip_invalid:
                skipped_count += 1
                results.append({
                    "ticket": pos.ticket,
                    "status": "skipped",
                    "reason": reason,
                    "entry": pos.price_open,
                    "current": pos.price_current,
                    "proposed_sl": be_price,
                })
                continue
            else:
                raise PositionError(f"Ticket {pos.ticket}: {reason}")

        # Try to modify the position
        try:
            result = modify_position(pos.ticket, sl=be_price)
            modified_count += 1
            results.append({
                "ticket": pos.ticket,
                "status": "success",
                "breakeven_price": be_price,
            })
        except PositionError as e:
            error_count += 1
            results.append({
                "ticket": pos.ticket,
                "status": "error",
                "error": str(e),
            })

    # Summary in results
    summary = {
        "total": len(positions),
        "modified": modified_count,
        "skipped": skipped_count,
        "errors": error_count,
    }

    # Only raise if there were actual errors (not skipped)
    if error_count > 0 and not skip_invalid:
        error_items = [r for r in results if r.get("status") == "error"]
        first_error = error_items[0]["error"]
        raise PositionError(f"Failed to set breakeven for {error_count} position(s). First error: {first_error}")

    return results, summary


def calculate_price_for_usd_target(symbol: str, target_usd: float, is_tp: bool = True) -> dict:
    """
    Calculate the price level needed to achieve a target USD profit/loss for all positions.

    Args:
        symbol: Symbol name.
        target_usd: Target profit (positive) or loss (negative) in USD.
        is_tp: True for take profit calculation, False for stop loss.

    Returns:
        Dictionary with calculation details and target price.

    Raises:
        PositionError: If calculation fails or positions have mixed directions.
    """
    ensure_connected()

    positions = get_positions(symbol=symbol)
    if not positions:
        raise PositionError(f"No positions found for {symbol}")

    # Get symbol info
    symbol_info = mt5.symbol_info(symbol)
    if symbol_info is None:
        raise PositionError(f"Symbol not found: {symbol}")

    # Check if all positions are in the same direction
    buy_positions = [p for p in positions if p.type == mt5.POSITION_TYPE_BUY]
    sell_positions = [p for p in positions if p.type == mt5.POSITION_TYPE_SELL]

    if buy_positions and sell_positions:
        # Mixed directions - calculate net position
        buy_volume = sum(p.volume for p in buy_positions)
        sell_volume = sum(p.volume for p in sell_positions)
        net_volume = buy_volume - sell_volume
        is_net_long = net_volume > 0
        net_volume = abs(net_volume)

        if net_volume == 0:
            raise PositionError("Net position is zero (equal buy/sell volume)")

        # Calculate weighted average entry price
        buy_value = sum(p.price_open * p.volume for p in buy_positions)
        sell_value = sum(p.price_open * p.volume for p in sell_positions)

        if is_net_long:
            avg_entry = (buy_value - sell_value) / net_volume
        else:
            avg_entry = (sell_value - buy_value) / net_volume
    else:
        # All same direction
        is_net_long = len(buy_positions) > 0
        net_volume = sum(p.volume for p in positions)
        avg_entry = sum(p.price_open * p.volume for p in positions) / net_volume

    # Calculate pip value for net volume
    # pip_value = contract_size * pip_size * volume
    point = symbol_info.point
    pip_size = point * 10 if symbol_info.digits in [3, 5] else point
    contract_size = symbol_info.trade_contract_size

    # Value per pip for the net volume (in quote currency)
    pip_value = pip_size * net_volume * contract_size

    # For accurate USD conversion, we'd need to consider the quote currency
    # For simplicity, assuming account is USD and pairs ending in USD
    # For other pairs, MT5's profit calculation handles conversion

    # Calculate price move needed
    # target_usd = pip_value * price_change / pip_size
    # price_change = target_usd * pip_size / pip_value
    price_change = (target_usd * pip_size) / pip_value if pip_value != 0 else 0

    # Calculate target price based on direction and TP/SL
    if is_tp:
        if is_net_long:
            target_price = avg_entry + price_change
        else:
            target_price = avg_entry - price_change
    else:
        # For SL, target_usd is typically negative (loss)
        if is_net_long:
            target_price = avg_entry + price_change  # price_change will be negative for loss
        else:
            target_price = avg_entry - price_change

    # Round to symbol's digits
    target_price = round(target_price, symbol_info.digits)

    return {
        "symbol": symbol,
        "target_usd": target_usd,
        "target_price": target_price,
        "avg_entry": avg_entry,
        "net_volume": net_volume,
        "is_net_long": is_net_long,
        "pip_value": pip_value,
        "positions_count": len(positions),
    }


def set_sl_by_usd(symbol: str, target_usd: float, skip_invalid: bool = True) -> tuple:
    """
    Set stop loss for all positions of a symbol to achieve a target USD loss.

    Args:
        symbol: Symbol name.
        target_usd: Target loss amount in USD (use negative for loss, e.g., -50).
        skip_invalid: If True, skip positions where SL is invalid.

    Returns:
        Tuple of (results list, summary dict).
    """
    # Calculate target price
    calc = calculate_price_for_usd_target(symbol, target_usd, is_tp=False)
    target_price = calc["target_price"]

    # Get trade info for validation
    trade_info = get_symbol_trade_info(symbol)

    # Apply SL to all positions
    positions = get_positions(symbol=symbol)
    results = []
    modified_count = 0
    skipped_count = 0
    error_count = 0

    for pos in positions:
        # Validate SL
        is_valid, reason = is_sl_valid(
            pos.type, target_price, trade_info["bid"], trade_info["ask"],
            trade_info["stop_level"], trade_info["point"], trade_info["digits"]
        )

        if not is_valid:
            if skip_invalid:
                skipped_count += 1
                results.append({
                    "ticket": pos.ticket,
                    "status": "skipped",
                    "reason": reason,
                })
                continue
            else:
                raise PositionError(f"Ticket {pos.ticket}: {reason}")

        try:
            result = modify_position(pos.ticket, sl=target_price)
            modified_count += 1
            results.append({
                "ticket": pos.ticket,
                "status": "success",
                "sl_price": target_price
            })
        except PositionError as e:
            error_count += 1
            results.append({"ticket": pos.ticket, "status": "error", "error": str(e)})

    summary = {
        "total": len(positions),
        "modified": modified_count,
        "skipped": skipped_count,
        "errors": error_count,
    }

    return results, summary


def set_tp_by_usd(symbol: str, target_usd: float, skip_invalid: bool = True) -> tuple:
    """
    Set take profit for all positions of a symbol to achieve a target USD profit.

    Args:
        symbol: Symbol name.
        target_usd: Target profit amount in USD (positive, e.g., 100).
        skip_invalid: If True, skip positions where TP is invalid.

    Returns:
        Tuple of (results list, summary dict).
    """
    # Calculate target price
    calc = calculate_price_for_usd_target(symbol, target_usd, is_tp=True)
    target_price = calc["target_price"]

    # Get trade info for validation
    trade_info = get_symbol_trade_info(symbol)

    # Apply TP to all positions
    positions = get_positions(symbol=symbol)
    results = []
    modified_count = 0
    skipped_count = 0
    error_count = 0

    for pos in positions:
        # Validate TP
        is_valid, reason = is_tp_valid(
            pos.type, target_price, trade_info["bid"], trade_info["ask"],
            trade_info["stop_level"], trade_info["point"], trade_info["digits"]
        )

        if not is_valid:
            if skip_invalid:
                skipped_count += 1
                results.append({
                    "ticket": pos.ticket,
                    "status": "skipped",
                    "reason": reason,
                })
                continue
            else:
                raise PositionError(f"Ticket {pos.ticket}: {reason}")

        try:
            result = modify_position(pos.ticket, tp=target_price)
            modified_count += 1
            results.append({
                "ticket": pos.ticket,
                "status": "success",
                "tp_price": target_price
            })
        except PositionError as e:
            error_count += 1
            results.append({"ticket": pos.ticket, "status": "error", "error": str(e)})

    summary = {
        "total": len(positions),
        "modified": modified_count,
        "skipped": skipped_count,
        "errors": error_count,
    }

    return results, summary
