"""
Input Validation Module for the Binance Futures Trading Bot.

All user-supplied CLI arguments are validated here before being
passed to the API client. Validation errors raise InvalidInputError
with descriptive messages.

Validation Rules:
- Symbol   : Non-empty string, uppercase letters only (e.g., BTCUSDT)
- Side     : Must be 'BUY' or 'SELL'
- Type     : Must be 'MARKET' or 'LIMIT'
- Quantity : Positive float, maximum 8 decimal places
- Price    : Positive float, required for LIMIT orders only
"""

import re
from typing import Optional

from bot.exceptions import InvalidInputError
from bot.logging_config import get_logger

logger = get_logger(__name__)

# ──────────────────────────────────────────────
# Constants
# ──────────────────────────────────────────────
VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT"}

# Binance symbols: 2-20 uppercase letters (e.g., BTCUSDT, ETHUSDT)
SYMBOL_PATTERN = re.compile(r"^[A-Z]{2,20}$")

MAX_DECIMAL_PLACES = 8


def validate_symbol(symbol: str) -> str:
    """
    Validate and normalise a trading symbol.

    Converts to uppercase, strips whitespace, then checks against the
    expected pattern for Binance Futures symbols.

    Args:
        symbol (str): Raw symbol string from CLI input.

    Returns:
        str: Normalised, uppercase symbol (e.g., 'BTCUSDT').

    Raises:
        InvalidInputError: If the symbol is empty or doesn't match
                           the expected format.
    """
    if not symbol or not symbol.strip():
        msg = "Symbol cannot be empty."
        logger.error("Validation failed – symbol: %s", msg)
        raise InvalidInputError(msg)

    normalised = symbol.strip().upper()

    if not SYMBOL_PATTERN.match(normalised):
        msg = (
            f"Invalid symbol '{normalised}'. "
            "Symbol must contain only uppercase letters (e.g., BTCUSDT, ETHUSDT)."
        )
        logger.error("Validation failed – symbol: %s", msg)
        raise InvalidInputError(msg)

    logger.info("Symbol validated: %s", normalised)
    return normalised


def validate_side(side: str) -> str:
    """
    Validate the order side.

    Args:
        side (str): Raw side string from CLI input ('buy', 'SELL', etc.).

    Returns:
        str: Normalised uppercase side ('BUY' or 'SELL').

    Raises:
        InvalidInputError: If side is not 'BUY' or 'SELL'.
    """
    if not side or not side.strip():
        msg = "Order side cannot be empty."
        logger.error("Validation failed – side: %s", msg)
        raise InvalidInputError(msg)

    normalised = side.strip().upper()

    if normalised not in VALID_SIDES:
        msg = (
            f"Invalid order side '{normalised}'. "
            f"Must be one of: {', '.join(sorted(VALID_SIDES))}."
        )
        logger.error("Validation failed – side: %s", msg)
        raise InvalidInputError(msg)

    logger.info("Order side validated: %s", normalised)
    return normalised


def validate_order_type(order_type: str) -> str:
    """
    Validate the order type.

    Args:
        order_type (str): Raw order type string ('market', 'LIMIT', etc.).

    Returns:
        str: Normalised uppercase order type ('MARKET' or 'LIMIT').

    Raises:
        InvalidInputError: If order type is not 'MARKET' or 'LIMIT'.
    """
    if not order_type or not order_type.strip():
        msg = "Order type cannot be empty."
        logger.error("Validation failed – order_type: %s", msg)
        raise InvalidInputError(msg)

    normalised = order_type.strip().upper()

    if normalised not in VALID_ORDER_TYPES:
        msg = (
            f"Invalid order type '{normalised}'. "
            f"Must be one of: {', '.join(sorted(VALID_ORDER_TYPES))}."
        )
        logger.error("Validation failed – order_type: %s", msg)
        raise InvalidInputError(msg)

    logger.info("Order type validated: %s", normalised)
    return normalised


def validate_quantity(quantity: str) -> float:
    """
    Validate the order quantity.

    Checks that quantity is a positive float with at most 8 decimal places.

    Args:
        quantity (str): Raw quantity string from CLI input.

    Returns:
        float: Parsed, positive quantity value.

    Raises:
        InvalidInputError: If quantity is not a positive number.
    """
    if not quantity or not str(quantity).strip():
        msg = "Quantity cannot be empty."
        logger.error("Validation failed – quantity: %s", msg)
        raise InvalidInputError(msg)

    try:
        qty = float(str(quantity).strip())
    except (ValueError, TypeError):
        msg = f"Quantity '{quantity}' is not a valid number. Please enter a positive decimal number."
        logger.error("Validation failed – quantity: %s", msg)
        raise InvalidInputError(msg)

    if qty <= 0:
        msg = f"Quantity must be a positive number. Got: {qty}"
        logger.error("Validation failed – quantity: %s", msg)
        raise InvalidInputError(msg)

    # Check decimal places
    qty_str = str(quantity).strip()
    if "." in qty_str:
        decimal_places = len(qty_str.split(".")[1])
        if decimal_places > MAX_DECIMAL_PLACES:
            msg = (
                f"Quantity '{qty}' has too many decimal places ({decimal_places}). "
                f"Maximum allowed: {MAX_DECIMAL_PLACES}."
            )
            logger.error("Validation failed – quantity: %s", msg)
            raise InvalidInputError(msg)

    logger.info("Quantity validated: %s", qty)
    return qty


def validate_price(price: Optional[str], order_type: str) -> Optional[float]:
    """
    Validate the order price based on the order type.

    - LIMIT orders: price is required and must be a positive number.
    - MARKET orders: price is ignored (returns None with a warning log).

    Args:
        price (Optional[str]): Raw price string from CLI input, or None.
        order_type (str): The validated order type ('MARKET' or 'LIMIT').

    Returns:
        Optional[float]: Validated price for LIMIT orders, None for MARKET.

    Raises:
        InvalidInputError: If LIMIT order is missing price, or price is invalid.
    """
    order_type_upper = order_type.strip().upper()

    # MARKET orders don't need a price
    if order_type_upper == "MARKET":
        if price is not None:
            logger.warning(
                "Price '%s' provided for MARKET order – it will be ignored.", price
            )
        return None

    # LIMIT orders must have a price
    if price is None or not str(price).strip():
        msg = "Price is required for LIMIT orders. Use --price <value>."
        logger.error("Validation failed – price: %s", msg)
        raise InvalidInputError(msg)

    try:
        p = float(str(price).strip())
    except (ValueError, TypeError):
        msg = f"Price '{price}' is not a valid number. Please enter a positive decimal number."
        logger.error("Validation failed – price: %s", msg)
        raise InvalidInputError(msg)

    if p <= 0:
        msg = f"Price must be a positive number. Got: {p}"
        logger.error("Validation failed – price: %s", msg)
        raise InvalidInputError(msg)

    logger.info("Price validated: %s", p)
    return p


def validate_all_inputs(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: Optional[str] = None,
) -> dict:
    """
    Run all validations in sequence and return a clean, validated params dict.

    This is the single entry-point for validation used by the CLI and
    order modules.

    Args:
        symbol     (str): Trading symbol (e.g., 'BTCUSDT').
        side       (str): Order side ('BUY' or 'SELL').
        order_type (str): Order type ('MARKET' or 'LIMIT').
        quantity   (str): Order quantity as a string.
        price (Optional[str]): Order price as a string (required for LIMIT).

    Returns:
        dict: Validated and normalised parameters:
              {
                  'symbol'    : str,
                  'side'      : str,
                  'order_type': str,
                  'quantity'  : float,
                  'price'     : float | None,
              }

    Raises:
        InvalidInputError: On the first validation failure encountered.
    """
    logger.info(
        "Starting input validation | symbol=%s side=%s type=%s qty=%s price=%s",
        symbol, side, order_type, quantity, price,
    )

    validated_symbol = validate_symbol(symbol)
    validated_side = validate_side(side)
    validated_type = validate_order_type(order_type)
    validated_qty = validate_quantity(quantity)
    validated_price = validate_price(price, validated_type)

    params = {
        "symbol": validated_symbol,
        "side": validated_side,
        "order_type": validated_type,
        "quantity": validated_qty,
        "price": validated_price,
    }

    logger.info("All inputs validated successfully: %s", params)
    return params
