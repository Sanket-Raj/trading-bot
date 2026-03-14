from typing import Any, Optional

from .client import BinanceFuturesClient
from .logging_config import setup_logger

logger = setup_logger("trading_bot.orders")


def _normalize_response(raw: dict) -> dict[str, Any]:
    """Extract the key fields from a Binance order response."""
    return {
        "orderId": raw.get("orderId"),
        "symbol": raw.get("symbol"),
        "side": raw.get("side"),
        "type": raw.get("type"),
        "origQty": raw.get("origQty"),
        "executedQty": raw.get("executedQty"),
        "avgPrice": raw.get("avgPrice"),
        "price": raw.get("price"),
        "stopPrice": raw.get("stopPrice"),
        "status": raw.get("status"),
        "timeInForce": raw.get("timeInForce"),
        "updateTime": raw.get("updateTime"),
    }


def place_market_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    quantity: float,
) -> dict[str, Any]:
    """Place a MARKET order."""
    logger.info(
        "MARKET_ORDER | symbol=%s side=%s quantity=%s", symbol, side, quantity
    )
    raw = client.place_order(
        symbol=symbol,
        side=side,
        order_type="MARKET",
        quantity=quantity,
    )
    result = _normalize_response(raw)
    logger.info("MARKET_ORDER_RESULT | %s", result)
    return result


def place_limit_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    quantity: float,
    price: float,
    time_in_force: str = "GTC",
) -> dict[str, Any]:
    """Place a LIMIT order."""
    logger.info(
        "LIMIT_ORDER | symbol=%s side=%s quantity=%s price=%s tif=%s",
        symbol, side, quantity, price, time_in_force,
    )
    raw = client.place_order(
        symbol=symbol,
        side=side,
        order_type="LIMIT",
        quantity=quantity,
        price=price,
        time_in_force=time_in_force,
    )
    result = _normalize_response(raw)
    logger.info("LIMIT_ORDER_RESULT | %s", result)
    return result


def place_stop_limit_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    quantity: float,
    price: float,
    stop_price: float,
    time_in_force: str = "GTC",
) -> dict[str, Any]:
    """Place a STOP-LIMIT order (bonus order type)."""
    logger.info(
        "STOP_LIMIT_ORDER | symbol=%s side=%s quantity=%s price=%s stop_price=%s tif=%s",
        symbol, side, quantity, price, stop_price, time_in_force,
    )
    raw = client.place_order(
        symbol=symbol,
        side=side,
        order_type="STOP_LIMIT",
        quantity=quantity,
        price=price,
        stop_price=stop_price,
        time_in_force=time_in_force,
    )
    result = _normalize_response(raw)
    logger.info("STOP_LIMIT_ORDER_RESULT | %s", result)
    return result