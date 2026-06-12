"""
CLI Entry Point for the Binance Futures Testnet Trading Bot.

This is the main script that the user runs from the command line.
It ties together all the bot modules into a complete workflow:

1. Parse command-line arguments (argparse)
2. Load credentials from .env (python-dotenv)
3. Validate all inputs (validators.py)
4. Display a formatted order summary (utils.py)
5. Ask for user confirmation
6. Place the order via OrderManager (orders.py)
7. Display the result or a friendly error message

Usage:
    # Market order
    python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

    # Limit order
    python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 110000

Run with -h / --help for full argument reference.
"""

import argparse
import sys
from typing import Optional

from colorama import Fore, Style
from dotenv import load_dotenv

# Load .env before importing modules that read env vars
load_dotenv()

# ── Internal imports (after dotenv loaded) ─────────────────────────────────────
from bot.exceptions import (
    APIError,
    AuthenticationError,
    ConfigurationError,
    InvalidInputError,
    InvalidSymbolError,
    NetworkError,
    OrderPlacementError,
    TradingBotError,
)
from bot.logging_config import get_logger, setup_logging
from bot.orders import OrderManager
from bot.utils import (
    colour_text,
    error_text,
    header_text,
    info_text,
    print_banner,
    print_error_box,
    print_order_response,
    print_order_summary,
    print_separator,
    success,
    warning_text,
)
from bot.validators import validate_all_inputs

# Initialise logging as early as possible
setup_logging(log_level="INFO")
logger = get_logger(__name__)


# ──────────────────────────────────────────────
# Argument Parser
# ──────────────────────────────────────────────

def build_argument_parser() -> argparse.ArgumentParser:
    """
    Build and return the CLI argument parser.

    Defines all accepted flags, their types, and help strings.
    Note: Required/optional interdependencies (e.g., --price for LIMIT)
    are handled in the validation layer, not here, to provide
    better error messages.

    Returns:
        argparse.ArgumentParser: Configured parser instance.
    """
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description=(
            "╔══════════════════════════════════════════════╗\n"
            "║  Binance Futures Testnet Trading Bot (USDT-M) ║\n"
            "╚══════════════════════════════════════════════╝\n\n"
            "Place MARKET or LIMIT orders on Binance Futures Testnet."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  Market BUY:\n"
            "    python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001\n\n"
            "  Limit SELL:\n"
            "    python cli.py --symbol BTCUSDT --side SELL --type LIMIT "
            "--quantity 0.001 --price 110000\n"
        ),
    )

    parser.add_argument(
        "--symbol",
        type=str,
        required=True,
        metavar="SYMBOL",
        help="Trading pair symbol (e.g., BTCUSDT, ETHUSDT). Case-insensitive.",
    )
    parser.add_argument(
        "--side",
        type=str,
        required=True,
        choices=["BUY", "SELL", "buy", "sell"],
        metavar="SIDE",
        help="Order side: BUY or SELL.",
    )
    parser.add_argument(
        "--type",
        dest="order_type",
        type=str,
        required=True,
        choices=["MARKET", "LIMIT", "market", "limit"],
        metavar="TYPE",
        help="Order type: MARKET or LIMIT.",
    )
    parser.add_argument(
        "--quantity",
        type=str,
        required=True,
        metavar="QTY",
        help="Order quantity (positive decimal, e.g., 0.001).",
    )
    parser.add_argument(
        "--price",
        type=str,
        required=False,
        default=None,
        metavar="PRICE",
        help="Limit price (required for LIMIT orders, ignored for MARKET).",
    )
    parser.add_argument(
        "--log-level",
        type=str,
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Set the logging verbosity level (default: INFO).",
    )
    parser.add_argument(
        "--yes", "-y",
        action="store_true",
        default=False,
        help="Skip the confirmation prompt and place the order immediately.",
    )

    return parser


# ──────────────────────────────────────────────
# Confirmation Prompt
# ──────────────────────────────────────────────

def ask_confirmation() -> bool:
    """
    Prompt the user to confirm before placing the order.

    Returns:
        bool: True if user confirms (Y/y), False if they cancel (N/n).
    """
    print_separator("─", 60, Fore.YELLOW)
    prompt = colour_text(
        "  ⚠️  Do you want to place this order? [Y/N]: ",
        Fore.YELLOW + Style.BRIGHT,
    )

    while True:
        try:
            answer = input(prompt).strip().upper()
        except (KeyboardInterrupt, EOFError):
            print()  # Newline after ^C
            return False

        if answer in ("Y", "YES"):
            return True
        if answer in ("N", "NO", ""):
            return False

        print(warning_text("  Please enter Y (yes) or N (no)."))


# ──────────────────────────────────────────────
# Main Workflow
# ──────────────────────────────────────────────

def run(args: argparse.Namespace) -> int:
    """
    Execute the complete order placement workflow.

    Steps:
    1. Validate all CLI arguments.
    2. Display order summary.
    3. Ask for confirmation (unless --yes flag is set).
    4. Place the order.
    5. Display the result.

    Args:
        args (argparse.Namespace): Parsed CLI arguments.

    Returns:
        int: Exit code (0 = success, 1 = failure).
    """
    # ── Step 1: Validate inputs ────────────────────────────────────────────────
    logger.info(
        "User input received | symbol=%s side=%s type=%s qty=%s price=%s",
        args.symbol, args.side, args.order_type, args.quantity, args.price,
    )

    try:
        params = validate_all_inputs(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
        )
    except InvalidInputError as exc:
        print_error_box("Input Validation Error", exc.message)
        logger.error("Input validation failed: %s", exc)
        return 1

    # ── Step 2: Display order summary ──────────────────────────────────────────
    print_order_summary(params)

    # ── Step 3: Confirmation ───────────────────────────────────────────────────
    if not args.yes:
        confirmed = ask_confirmation()
        if not confirmed:
            print()
            print(warning_text("  ⚠️  Order cancelled by user."))
            print()
            logger.info("Order cancelled by user.")
            return 0
    else:
        logger.info("--yes flag set; skipping confirmation prompt.")

    print()
    print(info_text("  ⏳  Placing order on Binance Futures Testnet..."))
    print()

    # ── Step 4: Place order ────────────────────────────────────────────────────
    try:
        manager = OrderManager()
        response = manager.place_order(
            symbol=params["symbol"],
            side=params["side"],
            order_type=params["order_type"],
            quantity=params["quantity"],
            price=params["price"],
        )
    except AuthenticationError as exc:
        print_error_box("Authentication Error", exc.message)
        print(info_text("  💡 Tip: Check that API_KEY and API_SECRET are correct in .env"))
        logger.error("Authentication error: %s", exc)
        return 1

    except InvalidSymbolError as exc:
        print_error_box("Invalid Symbol", exc.message)
        print(info_text(
            "  💡 Tip: Only USDT-M perpetual futures symbols are supported "
            "(e.g., BTCUSDT, ETHUSDT)"
        ))
        logger.error("Invalid symbol: %s", exc)
        return 1

    except OrderPlacementError as exc:
        print_error_box("Order Placement Failed", exc.message)
        logger.error("Order placement error: %s", exc)
        return 1

    except NetworkError as exc:
        print_error_box("Network Error", exc.message)
        print(info_text("  💡 Tip: Check your internet connection and try again."))
        logger.error("Network error: %s", exc)
        return 1

    except ConfigurationError as exc:
        print_error_box("Configuration Error", exc.message)
        print(info_text("  💡 Tip: Copy .env.example to .env and fill in your API credentials."))
        logger.error("Configuration error: %s", exc)
        return 1

    except APIError as exc:
        print_error_box("API Error", exc.message)
        logger.error("API error (code=%s): %s", exc.status_code, exc)
        return 1

    except TradingBotError as exc:
        print_error_box("Unexpected Error", exc.message)
        logger.error("TradingBotError: %s", exc)
        return 1

    except Exception as exc:
        print_error_box(
            "Unexpected Error",
            "An unexpected error occurred. Please check the log file for details.",
        )
        logger.exception("Unhandled exception: %s", exc)
        return 1

    # ── Step 5: Display result ─────────────────────────────────────────────────
    print_order_response(response)
    logger.info("Order workflow completed successfully.")
    return 0


# ──────────────────────────────────────────────
# Entry Point
# ──────────────────────────────────────────────

def main() -> None:
    """
    Parse arguments and run the trading bot workflow.
    Exits with code 0 on success, 1 on failure.
    """
    print_banner()

    parser = build_argument_parser()
    args = parser.parse_args()

    # Update log level if user specified --log-level
    import logging
    logging.getLogger("trading_bot").setLevel(
        getattr(logging, args.log_level.upper(), logging.INFO)
    )

    exit_code = run(args)
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
