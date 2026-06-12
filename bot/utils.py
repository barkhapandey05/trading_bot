"""
Utility / Helper Functions for the Binance Futures Trading Bot.

This module contains shared helper functions that are used across
multiple modules. Keeping them here avoids code duplication and
makes the main modules cleaner and easier to read.
"""

import os
from datetime import datetime, timezone
from typing import Any, Optional

from colorama import Fore, Style, init as colorama_init

from bot.logging_config import get_logger

# Initialise colorama for cross-platform ANSI colour support
colorama_init(autoreset=True)

logger = get_logger(__name__)


# ──────────────────────────────────────────────
# Colour Helpers
# ──────────────────────────────────────────────

def colour_text(text: str, colour: str) -> str:
    """
    Wrap text with a colorama colour code.

    Args:
        text   (str): The string to colourize.
        colour (str): A colorama Fore colour constant.

    Returns:
        str: Colour-wrapped string (resets automatically via autoreset).
    """
    return f"{colour}{text}{Style.RESET_ALL}"


def success(text: str) -> str:
    """Return text formatted as a success (bright green) string."""
    return colour_text(text, Fore.GREEN + Style.BRIGHT)


def error_text(text: str) -> str:
    """Return text formatted as an error (bright red) string."""
    return colour_text(text, Fore.RED + Style.BRIGHT)


def warning_text(text: str) -> str:
    """Return text formatted as a warning (bright yellow) string."""
    return colour_text(text, Fore.YELLOW + Style.BRIGHT)


def info_text(text: str) -> str:
    """Return text formatted as info (bright cyan) string."""
    return colour_text(text, Fore.CYAN + Style.BRIGHT)


def header_text(text: str) -> str:
    """Return text formatted as a section header (bright magenta) string."""
    return colour_text(text, Fore.MAGENTA + Style.BRIGHT)


# ──────────────────────────────────────────────
# Display Helpers
# ──────────────────────────────────────────────

def print_separator(char: str = "─", width: int = 60, colour: str = Fore.WHITE) -> None:
    """
    Print a horizontal separator line.

    Args:
        char   (str): Character to repeat (default '─').
        width  (int): Total width of the line.
        colour (str): colorama Fore colour for the separator.
    """
    print(colour_text(char * width, colour))


def print_banner() -> None:
    """
    Print the trading bot ASCII banner on startup.
    """
    banner = r"""
  ╔══════════════════════════════════════════════════════════╗
  ║         BINANCE FUTURES TESTNET TRADING BOT              ║
  ║              USDT-M Perpetual Contracts                  ║
  ╚══════════════════════════════════════════════════════════╝
    """
    print(colour_text(banner, Fore.CYAN + Style.BRIGHT))


def print_order_summary(params: dict) -> None:
    """
    Print a nicely formatted order summary table before placing the order.

    Args:
        params (dict): Validated order parameters containing:
                       symbol, side, order_type, quantity, price.
    """
    side_colour = Fore.GREEN if params["side"] == "BUY" else Fore.RED
    type_colour = Fore.YELLOW if params["order_type"] == "LIMIT" else Fore.CYAN
    price_display = f"{params['price']:.8f}" if params["price"] else "MARKET (best available)"

    print()
    print_separator("═", 60, Fore.BLUE)
    print(colour_text("  📋  ORDER SUMMARY", Fore.BLUE + Style.BRIGHT))
    print_separator("═", 60, Fore.BLUE)
    print(f"  {'Symbol':<18}: {colour_text(params['symbol'], Fore.WHITE + Style.BRIGHT)}")
    print(f"  {'Side':<18}: {colour_text(params['side'], side_colour + Style.BRIGHT)}")
    print(f"  {'Order Type':<18}: {colour_text(params['order_type'], type_colour + Style.BRIGHT)}")
    print(f"  {'Quantity':<18}: {colour_text(str(params['quantity']), Fore.WHITE + Style.BRIGHT)}")
    print(f"  {'Price':<18}: {colour_text(price_display, Fore.WHITE + Style.BRIGHT)}")
    print_separator("═", 60, Fore.BLUE)
    print()


def print_order_response(response: dict) -> None:
    """
    Print the API response as a formatted result table.

    Args:
        response (dict): The raw order response dictionary from Binance API.
    """
    order_id     = str(response.get("orderId", "N/A"))
    symbol       = response.get("symbol", "N/A")
    side         = response.get("side", "N/A")
    order_type   = response.get("type", "N/A")
    status       = response.get("status", "N/A")
    executed_qty = response.get("executedQty", "0")
    avg_price    = response.get("avgPrice", response.get("price", "N/A"))
    client_id    = response.get("clientOrderId", "N/A")
    timestamp    = response.get("updateTime", None)

    # Format timestamp
    time_str = "N/A"
    if timestamp:
        try:
            dt = datetime.fromtimestamp(int(timestamp) / 1000, tz=timezone.utc)
            time_str = dt.strftime("%Y-%m-%d %H:%M:%S UTC")
        except (ValueError, TypeError):
            time_str = str(timestamp)

    side_colour   = Fore.GREEN if side == "BUY" else Fore.RED
    status_colour = Fore.GREEN if status in ("FILLED", "NEW") else Fore.YELLOW

    print()
    print_separator("═", 60, Fore.GREEN)
    print(colour_text("  ✅  ORDER PLACED SUCCESSFULLY", Fore.GREEN + Style.BRIGHT))
    print_separator("═", 60, Fore.GREEN)
    print(f"  {'Order ID':<20}: {colour_text(order_id, Fore.WHITE + Style.BRIGHT)}")
    print(f"  {'Symbol':<20}: {colour_text(symbol, Fore.WHITE + Style.BRIGHT)}")
    print(f"  {'Side':<20}: {colour_text(side, side_colour + Style.BRIGHT)}")
    print(f"  {'Order Type':<20}: {colour_text(order_type, Fore.CYAN + Style.BRIGHT)}")
    print(f"  {'Status':<20}: {colour_text(status, status_colour + Style.BRIGHT)}")
    print(f"  {'Executed Qty':<20}: {colour_text(executed_qty, Fore.WHITE + Style.BRIGHT)}")
    print(f"  {'Avg Price':<20}: {colour_text(str(avg_price), Fore.WHITE + Style.BRIGHT)}")
    print(f"  {'Client Order ID':<20}: {colour_text(client_id, Fore.WHITE)}")
    print(f"  {'Time (UTC)':<20}: {colour_text(time_str, Fore.WHITE)}")
    print_separator("═", 60, Fore.GREEN)
    print()


def print_error_box(title: str, message: str) -> None:
    """
    Print a formatted error box with a title and descriptive message.

    Args:
        title   (str): Short error category (e.g., 'Authentication Error').
        message (str): Detailed, user-friendly error description.
    """
    print()
    print_separator("═", 60, Fore.RED)
    print(colour_text(f"  ❌  {title.upper()}", Fore.RED + Style.BRIGHT))
    print_separator("─", 60, Fore.RED)
    print(colour_text(f"  {message}", Fore.RED))
    print_separator("═", 60, Fore.RED)
    print()


# ──────────────────────────────────────────────
# Environment Helpers
# ──────────────────────────────────────────────

def get_env_variable(key: str, required: bool = True) -> Optional[str]:
    """
    Retrieve an environment variable, optionally enforcing its presence.

    Args:
        key      (str) : Name of the environment variable.
        required (bool): If True, raises ConfigurationError when missing.

    Returns:
        Optional[str]: The value of the environment variable, or None.

    Raises:
        ConfigurationError: If required=True and the variable is not set.
    """
    from bot.exceptions import ConfigurationError  # avoid circular imports

    value = os.getenv(key)
    if required and (value is None or not value.strip()):
        msg = (
            f"Required environment variable '{key}' is not set. "
            "Please check your .env file."
        )
        logger.error(msg)
        raise ConfigurationError(msg)
    return value


def format_float(value: Any, decimals: int = 8) -> str:
    """
    Safely format a value as a float string with specified decimal places.

    Args:
        value    (Any): The value to format (str, float, int, or None).
        decimals (int): Number of decimal places (default 8).

    Returns:
        str: Formatted string, or 'N/A' if value is invalid.
    """
    try:
        return f"{float(value):.{decimals}f}"
    except (ValueError, TypeError):
        return "N/A"


def get_current_timestamp() -> str:
    """
    Return the current UTC time as a formatted string.

    Returns:
        str: ISO 8601 formatted UTC timestamp (e.g., '2024-01-15T10:30:00Z').
    """
    return datetime.now(tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
