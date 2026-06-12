"""
Order Placement Module for the Binance Futures Trading Bot.

This module acts as the business logic layer between the CLI interface
and the Binance API client. It:
- Accepts validated order parameters.
- Delegates the API call to BinanceClient.
- Logs all order activity.
- Returns a structured result for display by the CLI.

Design note: This module should NOT perform input validation (that's
validators.py) and should NOT handle CLI output (that's utils.py /
cli.py). It is purely concerned with the order placement workflow.
"""

from typing import Any, Dict, Optional

from bot.client import BinanceClient
from bot.exceptions import (
    APIError,
    AuthenticationError,
    InvalidSymbolError,
    NetworkError,
    OrderPlacementError,
    TradingBotError,
)
from bot.logging_config import get_logger

logger = get_logger(__name__)


class OrderManager:
    """
    High-level order placement manager.

    Wraps BinanceClient and provides a clean interface for the CLI.
    Logs all activity and translates results into a consistent format.

    Attributes:
        client (BinanceClient): The underlying API client instance.
    """

    def __init__(self, client: Optional[BinanceClient] = None) -> None:
        """
        Initialise the OrderManager with a BinanceClient instance.

        Args:
            client (Optional[BinanceClient]): Pre-built client (for testing).
                    If None, a new BinanceClient is created using .env credentials.
        """
        self.client = client or BinanceClient()
        logger.info("OrderManager initialised.")

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
    ) -> Dict[str, Any]:
        """
        Place a futures order and return the structured API response.

        This is the primary public method called by the CLI after all
        inputs have been validated.

        Args:
            symbol     (str)           : Trading symbol (e.g., 'BTCUSDT').
            side       (str)           : 'BUY' or 'SELL'.
            order_type (str)           : 'MARKET' or 'LIMIT'.
            quantity   (float)         : Order size.
            price (Optional[float])    : Limit price; None for MARKET orders.

        Returns:
            Dict[str, Any]: Parsed order response with the following keys:
                - orderId        (str)  : Exchange-assigned order ID
                - symbol         (str)  : Trading symbol
                - side           (str)  : BUY or SELL
                - type           (str)  : MARKET or LIMIT
                - status         (str)  : Order status (e.g., FILLED, NEW)
                - executedQty    (str)  : Filled quantity
                - avgPrice       (str)  : Average fill price (or '0' for pending)
                - raw            (dict) : Full raw API response

        Raises:
            OrderPlacementError : If the exchange rejects the order.
            InvalidSymbolError  : If the symbol is not found.
            AuthenticationError : If API credentials are invalid.
            NetworkError        : On connectivity failures.
            APIError            : For other API-level errors.
        """
        logger.info(
            "Order request received | symbol=%s side=%s type=%s qty=%s price=%s",
            symbol, side, order_type, quantity, price,
        )

        try:
            raw_response = self.client.place_futures_order(
                symbol=symbol,
                side=side,
                order_type=order_type,
                quantity=quantity,
                price=price,
            )

            parsed = self._parse_response(raw_response)
            logger.info("Order placed successfully | orderId=%s status=%s",
                        parsed["orderId"], parsed["status"])
            return parsed

        except (
            OrderPlacementError,
            InvalidSymbolError,
            AuthenticationError,
            NetworkError,
            APIError,
        ) as exc:
            # Log with full details; re-raise for the CLI to handle display
            logger.error(
                "Order failed | %s: %s",
                type(exc).__name__, exc,
            )
            raise

        except Exception as exc:
            # Catch-all for unexpected errors; wrap in TradingBotError
            msg = "An unexpected error occurred while placing the order."
            logger.exception("Unexpected error during order placement: %s", exc)
            raise TradingBotError(msg, details=str(exc)) from exc

    @staticmethod
    def _parse_response(raw: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract and normalise key fields from the raw Binance API response.

        Binance may return different field names or missing fields depending
        on order type and status. This method handles those edge cases.

        Args:
            raw (dict): The raw API response dictionary.

        Returns:
            dict: Normalised response with guaranteed keys for display.
        """
        # avgPrice is '0' for LIMIT orders that aren't yet filled
        avg_price = raw.get("avgPrice") or raw.get("price") or "0"

        return {
            "orderId":       str(raw.get("orderId", "N/A")),
            "symbol":        raw.get("symbol", "N/A"),
            "side":          raw.get("side", "N/A"),
            "type":          raw.get("type", "N/A"),
            "status":        raw.get("status", "N/A"),
            "executedQty":   raw.get("executedQty", "0"),
            "avgPrice":      avg_price,
            "clientOrderId": raw.get("clientOrderId", "N/A"),
            "updateTime":    raw.get("updateTime", None),
            "raw":           raw,  # Keep the full response for logging
        }
