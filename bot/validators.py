from typing import Optional


class ValidationError(ValueError):
    """Raised when user input fails validation."""
    pass


VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP_LIMIT"}


def validate_symbol(symbol: str) -> str:
    symbol = symbol.strip().upper()
    if not symbol:
        raise ValidationError("Symbol cannot be empty. Example: BTCUSDT")
    if not symbol.isalnum():
        raise ValidationError(f"Invalid symbol '{symbol}'. Use alphanumeric only. Example: BTCUSDT")
    return symbol


def validate_side(side: str) -> str:
    side = side.strip().upper()
    if side not in VALID_SIDES:
        raise ValidationError(
            f"Invalid side '{side}'. Must be one of: {', '.join(VALID_SIDES)}"
        )
    return side


def validate_order_type(order_type: str) -> str:
    order_type = order_type.strip().upper()
    if order_type not in VALID_ORDER_TYPES:
        raise ValidationError(
            f"Invalid order type '{order_type}'. Must be one of: {', '.join(VALID_ORDER_TYPES)}"
        )
    return order_type


def validate_quantity(quantity: float) -> float:
    if quantity <= 0:
        raise ValidationError(
            f"Quantity must be greater than 0. Got: {quantity}"
        )
    return round(quantity, 8)


def validate_price(price: Optional[float], field_name: str = "price") -> float:
    if price is None:
        raise ValidationError(
            f"'{field_name}' is required for this order type."
        )
    if price <= 0:
        raise ValidationError(
            f"'{field_name}' must be greater than 0. Got: {price}"
        )
    return round(price, 8)


def validate_order_params(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float] = None,
    stop_price: Optional[float] = None,
) -> dict:
    """
    Validate all order parameters and return a cleaned dict.
    Raises ValidationError with a clear message on any failure.
    """
    cleaned = {
        "symbol": validate_symbol(symbol),
        "side": validate_side(side),
        "order_type": validate_order_type(order_type),
        "quantity": validate_quantity(quantity),
    }

    if cleaned["order_type"] == "LIMIT":
        cleaned["price"] = validate_price(price, "price")

    if cleaned["order_type"] == "STOP_LIMIT":
        cleaned["price"] = validate_price(price, "price")
        cleaned["stop_price"] = validate_price(stop_price, "stop_price")

    return cleaned