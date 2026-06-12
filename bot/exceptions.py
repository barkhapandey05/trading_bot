"""
Custom Exception Classes for the Binance Futures Trading Bot.

This module defines all custom exceptions used throughout the bot.
Separating exceptions into dedicated classes allows for:
- Granular error handling
- User-friendly messages
- Detailed logging of technical errors
"""


class TradingBotError(Exception):
    """
    Base exception class for all trading bot errors.
    All custom exceptions inherit from this class.
    """

    def __init__(self, message: str, details: str = "") -> None:
        """
        Initialize the base trading bot exception.

        Args:
            message (str): User-friendly error message.
            details (str): Technical details for logging (optional).
        """
        self.message = message
        self.details = details
        super().__init__(self.message)

    def __str__(self) -> str:
        if self.details:
            return f"{self.message} | Details: {self.details}"
        return self.message


class AuthenticationError(TradingBotError):
    """
    Raised when API key or secret is invalid or missing.

    Scenarios:
    - Missing API_KEY or API_SECRET in .env
    - Invalid or expired API credentials
    - IP restriction violation
    """
    pass


class InvalidSymbolError(TradingBotError):
    """
    Raised when a trading symbol is invalid or not found on Binance.

    Scenarios:
    - Symbol not listed on Binance Futures
    - Typo in symbol name (e.g., 'BTCUSD' instead of 'BTCUSDT')
    """
    pass


class InvalidInputError(TradingBotError):
    """
    Raised when user-provided input fails validation checks.

    Scenarios:
    - Negative or zero quantity
    - Missing price for LIMIT orders
    - Invalid order side or type
    """
    pass


class OrderPlacementError(TradingBotError):
    """
    Raised when an order fails to be placed on the exchange.

    Scenarios:
    - Insufficient balance
    - Minimum quantity not met
    - Exchange temporarily unavailable
    """
    pass


class NetworkError(TradingBotError):
    """
    Raised when network-related failures occur.

    Scenarios:
    - Connection timeout
    - DNS resolution failure
    - SSL certificate errors
    """
    pass


class APIError(TradingBotError):
    """
    Raised for general Binance API errors not covered by other exceptions.

    Scenarios:
    - Rate limit exceeded (HTTP 429)
    - Server-side errors (HTTP 5xx)
    - Malformed API responses
    """

    def __init__(self, message: str, status_code: int = 0, details: str = "") -> None:
        """
        Initialize the API error with optional HTTP status code.

        Args:
            message (str): User-friendly error message.
            status_code (int): HTTP status code from the API response.
            details (str): Technical details for logging.
        """
        self.status_code = status_code
        super().__init__(message, details)


class ConfigurationError(TradingBotError):
    """
    Raised when the bot's configuration is invalid or incomplete.

    Scenarios:
    - Missing .env file
    - Missing required environment variables
    - Malformed configuration values
    """
    pass
