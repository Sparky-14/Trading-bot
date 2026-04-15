"""Input validation helpers for order parameters."""

import logging

logger = logging.getLogger("trading_bot")

VALID_SIDES = ("BUY", "SELL")
VALID_ORDER_TYPES = ("MARKET", "LIMIT", "STOP_LIMIT")


class ValidationError(Exception):
    """Raised when user input fails validation."""
    pass


def validate_symbol(symbol):
    """Normalize and validate a trading pair symbol."""
    if not symbol or not symbol.strip():
        raise ValidationError("Symbol cannot be empty.")

    symbol = symbol.strip().upper()
    if not symbol.isalpha():
        raise ValidationError(f"Symbol must only contain letters, got: '{symbol}'")
    if len(symbol) < 2:
        raise ValidationError(f"Symbol too short: '{symbol}'")

    if not symbol.endswith("USDT"):
        logger.warning("Symbol '%s' doesn't end with USDT - make sure it's a valid pair", symbol)

    return symbol


def validate_side(side):
    """Validate BUY/SELL side."""
    side = side.strip().upper()
    if side not in VALID_SIDES:
        raise ValidationError(f"Side must be BUY or SELL, got: '{side}'")
    return side


def validate_order_type(order_type):
    """Validate order type (MARKET/LIMIT/STOP_LIMIT)."""
    order_type = order_type.strip().upper()
    if order_type not in VALID_ORDER_TYPES:
        raise ValidationError(f"Order type must be one of {VALID_ORDER_TYPES}, got: '{order_type}'")
    return order_type


def validate_quantity(quantity):
    """Make sure quantity is positive."""
    if quantity <= 0:
        raise ValidationError(f"Quantity must be positive, got: {quantity}")
    return quantity


def validate_price(price, order_type):
    """Validate price - required for LIMIT and STOP_LIMIT, ignored for MARKET."""
    if order_type in ("LIMIT", "STOP_LIMIT"):
        if price is None or price <= 0:
            raise ValidationError(f"Price is required for {order_type} orders and must be > 0")
        return price

    # price doesn't matter for MARKET orders
    return None


def validate_stop_price(stop_price, order_type):
    """Validate stop price - only needed for STOP_LIMIT."""
    if order_type == "STOP_LIMIT":
        if stop_price is None or stop_price <= 0:
            raise ValidationError("Stop price is required for STOP_LIMIT orders and must be > 0")
        return stop_price
    return None


def validate_all(symbol, side, order_type, quantity, price=None, stop_price=None):
    """Run all validators and return cleaned params dict."""
    otype = validate_order_type(order_type)
    return {
        "symbol": validate_symbol(symbol),
        "side": validate_side(side),
        "order_type": otype,
        "quantity": validate_quantity(quantity),
        "price": validate_price(price, otype),
        "stop_price": validate_stop_price(stop_price, otype),
    }
