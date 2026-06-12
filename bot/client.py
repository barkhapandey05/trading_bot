"""
Binance API Client Wrapper for the Futures Testnet Trading Bot.

This module wraps the python-binance Client to:
- Connect to the Binance Futures Testnet endpoints.
- Add retry logic with exponential back-off for transient errors.
- Translate library/HTTP exceptions into our custom exception hierarchy.
- Log every API request and response for full auditability.

The class BinanceClient is the single point of contact with the exchange.
All other modules that need to call Binance import from here.
"""

import time
from typing import Any, Dict, Optional

import requests
from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException

from bot.exceptions import (
    APIError,
    AuthenticationError,
    InvalidSymbolError,
    NetworkError,
    OrderPlacementError,
)
from bot.logging_config import get_logger
from bot.utils import get_env_variable

logger = get_logger(__name__)

# ──────────────────────────────────────────────
# Binance Futures Testnet Base URLs
# ──────────────────────────────────────────────
FUTURES_TESTNET_BASE_URL = "https://testnet.binancefuture.com"
FUTURES_TESTNET_STREAM_URL = "wss://stream.binancefuture.com"

# ──────────────────────────────────────────────
# Retry Configuration
# ──────────────────────────────────────────────
MAX_RETRIES = 3          # Maximum number of retry attempts
RETRY_DELAY = 2.0        # Initial delay in seconds between retries
RETRY_BACKOFF = 2.0      # Multiplier applied to delay on each retry
REQUEST_TIMEOUT = 10     # HTTP request timeout in seconds

# Binance API error codes that indicate transient/retriable errors
RETRIABLE_ERROR_CODES = {-1003, -1021}  # Rate limit, timestamp issues


class BinanceClient:
    """
    Thread-safe wrapper around the python-binance futures client.

    Provides:
    - Automatic connection to Binance Futures Testnet
    - Retry logic with exponential back-off
    - Unified exception translation
    - Full request/response logging

    Usage:
        client = BinanceClient()
        response = client.place_futures_order(
            symbol="BTCUSDT",
            side="BUY",
            order_type="MARKET",
            quantity=0.001,
        )
    """

    def __init__(self) -> None:
        """
        Initialise the Binance client using credentials from environment variables.

        Reads API_KEY and API_SECRET from the .env file (loaded by cli.py
        before this class is instantiated).

        Raises:
            ConfigurationError : If API_KEY or API_SECRET are missing.
            AuthenticationError: If credentials are rejected by the exchange.
        """
        self._api_key: str = get_env_variable("API_KEY")
        self._api_secret: str = get_env_variable("API_SECRET")

        logger.info("Initialising Binance Futures Testnet client...")
        self._client = self._create_client()
        logger.info("Binance client initialised successfully.")

    def _create_client(self) -> Client:
        """
        Instantiate the python-binance Client pointed at the Testnet.

        Returns:
            Client: Configured python-binance Client instance.

        Raises:
            AuthenticationError: If the API key/secret are invalid.
            NetworkError       : If the testnet is unreachable.
        """
        try:
            client = Client(
                api_key=self._api_key,
                api_secret=self._api_secret,
                requests_params={"timeout": REQUEST_TIMEOUT},
            )

            # Point the futures endpoints at the testnet
            client.FUTURES_URL = FUTURES_TESTNET_BASE_URL + "/fapi"
            client.FUTURES_TESTNET = True

            # Override the base URLs on the underlying session
            client.API_URL = FUTURES_TESTNET_BASE_URL
            client.session.headers.update(
                {"X-MBX-APIKEY": self._api_key}
            )

            logger.info("Futures Testnet URL set to: %s", FUTURES_TESTNET_BASE_URL)
            return client

        except BinanceAPIException as exc:
            self._handle_binance_api_exception(exc, context="client initialisation")

        except requests.exceptions.ConnectionError as exc:
            msg = "Cannot connect to Binance Futures Testnet. Check your internet connection."
            logger.error("Network error during client init: %s", exc)
            raise NetworkError(msg, details=str(exc)) from exc

        except requests.exceptions.Timeout as exc:
            msg = "Connection to Binance Futures Testnet timed out. Try again later."
            logger.error("Timeout during client init: %s", exc)
            raise NetworkError(msg, details=str(exc)) from exc

    def place_futures_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
    ) -> Dict[str, Any]:
        """
        Place a new order on Binance Futures Testnet with retry logic.

        Constructs the appropriate payload for MARKET or LIMIT orders,
        submits it, and returns the exchange response.

        Args:
            symbol     (str)           : Trading symbol (e.g., 'BTCUSDT').
            side       (str)           : 'BUY' or 'SELL'.
            order_type (str)           : 'MARKET' or 'LIMIT'.
            quantity   (float)         : Amount to trade.
            price (Optional[float])    : Limit price (required for LIMIT orders).

        Returns:
            Dict[str, Any]: Raw API response dictionary from Binance.

        Raises:
            OrderPlacementError : If the order could not be placed.
            InvalidSymbolError  : If the symbol is not found on the exchange.
            AuthenticationError : If credentials are invalid at order time.
            NetworkError        : On connection/timeout failures.
            APIError            : For other Binance API errors.
        """
        params = self._build_order_params(symbol, side, order_type, quantity, price)
        logger.info("Placing order | params: %s", params)

        return self._execute_with_retry(self._submit_order, params)

    # ──────────────────────────────────────────────
    # Private Helpers
    # ──────────────────────────────────────────────

    def _build_order_params(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float],
    ) -> Dict[str, Any]:
        """
        Build the order parameter dictionary for the Binance API call.

        Args:
            symbol     : Trading pair symbol.
            side       : BUY or SELL.
            order_type : MARKET or LIMIT.
            quantity   : Trade quantity.
            price      : Limit price, or None for market orders.

        Returns:
            dict: Parameter dictionary ready to pass to the API.
        """
        params: Dict[str, Any] = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
        }

        if order_type == "LIMIT":
            params["price"] = price
            params["timeInForce"] = "GTC"  # Good Till Cancelled

        logger.debug("Built order params: %s", params)
        return params

    def _submit_order(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Call the Binance Futures create_order API and return the response.

        Args:
            params (dict): Order parameter dictionary.

        Returns:
            dict: Raw API response.

        Raises:
            Various custom exceptions depending on the error type.
        """
        try:
            logger.info("→ API REQUEST: futures_create_order | %s", params)
            response = self._client.futures_create_order(**params)
            logger.info("← API RESPONSE: %s", response)
            return response

        except BinanceAPIException as exc:
            self._handle_binance_api_exception(exc, context="order placement")

        except BinanceRequestException as exc:
            msg = f"Request to Binance API failed: {exc.message}"
            logger.error("BinanceRequestException: %s", exc)
            raise APIError(msg, details=str(exc)) from exc

        except requests.exceptions.ConnectionError as exc:
            msg = "Lost connection to Binance Futures Testnet. Check your internet."
            logger.error("ConnectionError during order: %s", exc)
            raise NetworkError(msg, details=str(exc)) from exc

        except requests.exceptions.Timeout as exc:
            msg = "Order request timed out. The exchange may be slow – check order status manually."
            logger.error("Timeout during order: %s", exc)
            raise NetworkError(msg, details=str(exc)) from exc

    def _execute_with_retry(self, func, *args, **kwargs) -> Any:
        """
        Execute a callable with exponential back-off retry logic.

        Retries on retriable Binance error codes (rate limits, timestamp skew)
        and transient network errors. Non-retriable errors are raised immediately.

        Args:
            func     : The callable to execute.
            *args    : Positional arguments forwarded to func.
            **kwargs : Keyword arguments forwarded to func.

        Returns:
            Any: Return value of func on success.

        Raises:
            Any exception raised by func after all retries are exhausted.
        """
        delay = RETRY_DELAY
        last_exception = None

        for attempt in range(1, MAX_RETRIES + 1):
            try:
                return func(*args, **kwargs)

            except NetworkError as exc:
                last_exception = exc
                if attempt < MAX_RETRIES:
                    logger.warning(
                        "Network error on attempt %d/%d. Retrying in %.1fs... | %s",
                        attempt, MAX_RETRIES, delay, exc.message,
                    )
                    time.sleep(delay)
                    delay *= RETRY_BACKOFF
                else:
                    logger.error("All %d retry attempts exhausted.", MAX_RETRIES)
                    raise

            except APIError as exc:
                # Only retry on specific error codes
                if hasattr(exc, "status_code") and exc.status_code in RETRIABLE_ERROR_CODES:
                    last_exception = exc
                    if attempt < MAX_RETRIES:
                        logger.warning(
                            "Retriable API error (code=%s) on attempt %d/%d. Retrying in %.1fs...",
                            exc.status_code, attempt, MAX_RETRIES, delay,
                        )
                        time.sleep(delay)
                        delay *= RETRY_BACKOFF
                        continue
                raise  # Non-retriable API errors re-raised immediately

            except Exception:
                raise  # Auth, validation, and other errors are not retried

        raise last_exception  # type: ignore[misc]

    @staticmethod
    def _handle_binance_api_exception(exc: BinanceAPIException, context: str = "") -> None:
        """
        Translate a BinanceAPIException into an appropriate custom exception.

        This centralised handler maps Binance error codes to our exception
        hierarchy so callers never need to import from python-binance.

        Args:
            exc     (BinanceAPIException): The original exception.
            context (str)               : Description of where the error occurred.

        Raises:
            AuthenticationError : For error codes -2014, -2015, -1111.
            InvalidSymbolError  : For error code -1121.
            OrderPlacementError : For order-specific failures (-2010, -1013, etc.).
            APIError            : For all other Binance API errors.
        """
        code = exc.code
        message = exc.message
        ctx = f" during {context}" if context else ""

        logger.error(
            "BinanceAPIException%s | code=%s | message=%s | status=%s",
            ctx, code, message, exc.status_code,
        )

        # ── Authentication errors ────────────────────────────────
        if code in (-2014, -2015, -1111):
            raise AuthenticationError(
                "Invalid or missing API credentials. Please check your .env file.",
                details=f"code={code} | {message}",
            ) from exc

        # ── Invalid symbol ───────────────────────────────────────
        if code == -1121:
            raise InvalidSymbolError(
                f"Symbol not found on Binance Futures Testnet. "
                f"Please verify the symbol is listed (e.g., BTCUSDT, ETHUSDT).",
                details=f"code={code} | {message}",
            ) from exc

        # ── Order-specific errors ────────────────────────────────
        if code in (-2010, -1013, -1111, -4003):
            raise OrderPlacementError(
                f"Order was rejected by the exchange: {message}",
                details=f"code={code}",
            ) from exc

        # ── General API error ────────────────────────────────────
        raise APIError(
            f"Binance API error: {message}",
            status_code=code,
            details=f"HTTP status={exc.status_code}",
        ) from exc

    def test_connection(self) -> bool:
        """
        Ping the Binance Futures Testnet to verify connectivity.

        Returns:
            bool: True if the ping succeeds, False otherwise.
        """
        try:
            self._client.futures_ping()
            logger.info("Testnet connectivity check passed.")
            return True
        except Exception as exc:
            logger.warning("Testnet connectivity check failed: %s", exc)
            return False
