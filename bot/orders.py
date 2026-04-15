"""Order placement logic and response formatting."""

import logging
from bot.client import BinanceTestnetClient
from bot.validators import validate_all, ValidationError

logger = logging.getLogger("trading_bot")


def place_order(client, symbol, side, order_type, quantity, price=None, stop_price=None):
    """Validate inputs and dispatch to the right client method."""
    params = validate_all(
        symbol=symbol, side=side, order_type=order_type,
        quantity=quantity, price=price, stop_price=stop_price,
    )

    logger.info("Order: %s %s %s qty=%s price=%s stop=%s",
                params["side"], params["symbol"], params["order_type"],
                params["quantity"], params["price"], params["stop_price"])

    if params["order_type"] == "MARKET":
        return client.place_market_order(params["symbol"], params["side"], params["quantity"])
    elif params["order_type"] == "LIMIT":
        return client.place_limit_order(params["symbol"], params["side"],
                                        params["quantity"], params["price"])
    elif params["order_type"] == "STOP_LIMIT":
        return client.place_stop_limit_order(params["symbol"], params["side"],
                                             params["quantity"], params["price"],
                                             params["stop_price"])
    else:
        raise ValidationError(f"Unsupported order type: {params['order_type']}")


def format_order_response(response):
    """Pull out the important fields from the API response."""
    return {
        "orderId": response.get("orderId"),
        "symbol": response.get("symbol"),
        "side": response.get("side"),
        "type": response.get("type"),
        "status": response.get("status"),
        "quantity": response.get("origQty"),
        "executedQty": response.get("executedQty"),
        "price": response.get("price"),
        "avgPrice": response.get("avgPrice", "N/A"),
        "stopPrice": response.get("stopPrice", "N/A"),
        "timeInForce": response.get("timeInForce", "N/A"),
        "updateTime": response.get("updateTime"),
    }
