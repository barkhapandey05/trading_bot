# 🤖 Binance Futures Testnet Trading Bot

> A professional-grade, CLI-based trading bot for **Binance USDT-M Futures Testnet** — built with Python 3.x, clean architecture, and production-ready error handling.

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python)](https://python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![Code Style: PEP8](https://img.shields.io/badge/Code%20Style-PEP8-orange)](https://peps.python.org/pep-0008/)
[![Exchange: Binance Testnet](https://img.shields.io/badge/Exchange-Binance%20Testnet-yellow?logo=binance)](https://testnet.binancefuture.com)

---

## 📖 Project Overview

This trading bot provides a clean, modular command-line interface to place **MARKET** and **LIMIT** orders on the **Binance USDT-M Perpetual Futures Testnet**. It is designed for developers learning algorithmic trading, preparing for technical interviews, or prototyping trading strategies in a risk-free environment.

The bot emphasises:
- **Safety** — Testnet-only; credentials stored in `.env`, never hardcoded
- **Reliability** — Retry logic with exponential back-off for network/rate-limit errors
- **Observability** — Every request, response, and error is logged to a rotating file
- **UX** — Coloured terminal output, formatted tables, and a confirmation prompt

---

## ✨ Features

| Feature | Detail |
|---|---|
| 🔁 Order Types | `MARKET` and `LIMIT` orders |
| ↔️ Sides | `BUY` and `SELL` |
| ✅ Input Validation | Symbol, side, type, quantity, price — all validated |
| 📋 Order Summary | Formatted preview before placing |
| 🔐 Secure Credentials | `.env` file via `python-dotenv` |
| 📝 Rotating Logs | File-based log with timestamps, requests & responses |
| 🔄 Retry Logic | Exponential back-off on network/rate-limit errors |
| 🎨 Coloured Output | `colorama`-powered terminal with icons and tables |
| ❌ Error Handling | Custom exceptions for every failure type |
| 💡 Beginner-Friendly | Inline comments and detailed docstrings throughout |

---

## 📁 Folder Structure

```
trading_bot/
│
├── bot/
│   ├── __init__.py          # Package metadata
│   ├── client.py            # Binance API wrapper with retry logic
│   ├── orders.py            # Order placement business logic
│   ├── validators.py        # All input validation functions
│   ├── logging_config.py    # Rotating log setup
│   ├── exceptions.py        # Custom exception hierarchy
│   └── utils.py             # Display helpers, colour functions
│
├── logs/
│   └── trading_bot.log      # Auto-created at runtime (rotating, 5 MB max)
│
├── examples/
│   ├── market_order_example.txt   # Sample MARKET order walkthrough
│   └── limit_order_example.txt    # Sample LIMIT order walkthrough
│
├── .env                     # ⚠️ YOUR secrets (NOT committed to git)
├── .env.example             # Template — copy this to .env
├── .gitignore               # Excludes .env, __pycache__, logs, etc.
├── cli.py                   # Entry point — run this script
├── requirements.txt         # Python dependencies
└── README.md                # This file
```

---

## 🛠️ Installation

### Prerequisites

- Python 3.8 or higher
- `pip` package manager
- A Binance Futures Testnet account (see [Testnet Setup](#-binance-testnet-setup))

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/trading-bot.git
cd trading-bot
```

### 2. Create a Virtual Environment (Recommended)

```bash
# macOS / Linux
python3 -m venv venv
source venv/bin/activate

# Windows
python -m venv venv
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## 🌐 Binance Testnet Setup

The bot connects **exclusively** to the Binance Futures Testnet — **no real money is involved**.

### What is the Testnet?

The Binance Futures Testnet is a sandboxed environment that mirrors the live exchange. It uses fake USDT so you can test trading strategies without financial risk.

- **Testnet URL**: https://testnet.binancefuture.com
- **Testnet Docs**: https://binance-docs.github.io/apidocs/futures/en/

---

## 🔑 API Key Generation

1. Visit [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Click **"Log In with GitHub"** (GitHub account required)
3. After login, go to **API Management** section
4. Click **"Generate API Key"**
5. Copy both the **API Key** and the **Secret Key**

> ⚠️ **Important**: The Secret Key is shown only once. Save it immediately.

---

## 🔐 Environment Variables

After generating your API keys:

```bash
# Copy the template
cp .env.example .env

# Edit .env with your real keys
nano .env   # or use any text editor
```

Your `.env` file should look like:

```dotenv
API_KEY=abc123def456...
API_SECRET=xyz789ghi012...
```

> 🔒 The `.env` file is listed in `.gitignore` and will **never** be committed to your repository.

---

## 🚀 How to Run

All commands are run from the `trading_bot/` directory.

### MARKET Order (Immediate execution at best price)

```bash
python cli.py \
  --symbol BTCUSDT \
  --side BUY \
  --type MARKET \
  --quantity 0.001
```

### LIMIT Order (Execute at a specific price)

```bash
python cli.py \
  --symbol BTCUSDT \
  --side SELL \
  --type LIMIT \
  --quantity 0.001 \
  --price 110000
```

### Skip Confirmation Prompt

```bash
python cli.py --symbol ETHUSDT --side BUY --type MARKET --quantity 0.01 --yes
```

### Enable Debug Logging

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --log-level DEBUG
```

### Show Help

```bash
python cli.py --help
```

---

## 💻 Example Commands

```bash
# BTC Market Buy
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

# ETH Limit Sell
python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.01 --price 4000

# BNB Market Sell (skip confirmation)
python cli.py --symbol BNBUSDT --side SELL --type MARKET --quantity 0.1 --yes

# SOL Limit Buy
python cli.py --symbol SOLUSDT --side BUY --type LIMIT --quantity 1.0 --price 100
```

---

## 📺 Sample Output

### Successful MARKET BUY

```
  ╔══════════════════════════════════════════════════════════╗
  ║         BINANCE FUTURES TESTNET TRADING BOT              ║
  ║              USDT-M Perpetual Contracts                  ║
  ╚══════════════════════════════════════════════════════════╝

════════════════════════════════════════════════════════════
  📋  ORDER SUMMARY
════════════════════════════════════════════════════════════
  Symbol            : BTCUSDT
  Side              : BUY
  Order Type        : MARKET
  Quantity          : 0.001
  Price             : MARKET (best available)
════════════════════════════════════════════════════════════

  ⚠️  Do you want to place this order? [Y/N]: Y

  ⏳  Placing order on Binance Futures Testnet...

════════════════════════════════════════════════════════════
  ✅  ORDER PLACED SUCCESSFULLY
════════════════════════════════════════════════════════════
  Order ID             : 4611685018421742138
  Symbol               : BTCUSDT
  Side                 : BUY
  Order Type           : MARKET
  Status               : FILLED
  Executed Qty         : 0.001
  Avg Price            : 67423.50000000
  Client Order ID      : x-Cb7ytekJbb96b67g89a
  Time (UTC)           : 2024-01-15 10:30:45 UTC
════════════════════════════════════════════════════════════
```

### Validation Error

```
════════════════════════════════════════════════════════════
  ❌  INPUT VALIDATION ERROR
────────────────────────────────────────────────────────────
  Price is required for LIMIT orders. Use --price <value>.
════════════════════════════════════════════════════════════
```

### Authentication Error

```
════════════════════════════════════════════════════════════
  ❌  AUTHENTICATION ERROR
────────────────────────────────────────────────────────────
  Invalid or missing API credentials. Please check your .env file.
════════════════════════════════════════════════════════════
  💡 Tip: Check that API_KEY and API_SECRET are correct in .env
```

---

## ❌ Error Handling

The bot handles all common failure scenarios gracefully:

| Error Type | Trigger | User Message |
|---|---|---|
| `InvalidInputError` | Bad quantity, missing price, invalid symbol | Descriptive validation message |
| `AuthenticationError` | Wrong/missing API key or secret | Check .env tip |
| `InvalidSymbolError` | Symbol not on exchange | Use valid futures symbol |
| `OrderPlacementError` | Insufficient balance, min qty | Exchange rejection reason |
| `NetworkError` | No internet, timeout | Check connection tip |
| `APIError` | Rate limit, server error | Error code + message |
| `ConfigurationError` | Missing .env file | Copy .env.example tip |

All errors are:
1. Displayed to the user in a formatted red error box
2. Logged with full technical details to `logs/trading_bot.log`

---

## 📝 Logging

The bot maintains a rotating log file at `logs/trading_bot.log`.

### Log Format

```
TIMESTAMP        | LEVEL    | MODULE               | MESSAGE
─────────────────────────────────────────────────────────────────────────
2024-01-15 10:30:40 | INFO     | trading_bot.cli      | Trading Bot Logger Initialized
2024-01-15 10:30:41 | INFO     | trading_bot.cli      | User input received | symbol=BTCUSDT ...
2024-01-15 10:30:42 | INFO     | trading_bot.client   | → API REQUEST: futures_create_order | {...}
2024-01-15 10:30:43 | INFO     | trading_bot.client   | ← API RESPONSE: {'orderId': 46116..., ...}
2024-01-15 10:30:43 | ERROR    | trading_bot.client   | BinanceAPIException | code=-1121 | Invalid symbol
```

### Log Rotation

- Maximum file size: **5 MB** per file
- Backup files kept: **5** (e.g., `trading_bot.log.1`, `trading_bot.log.2`, ...)
- Total max log storage: ~30 MB

### Log Levels

| Level | Used For |
|---|---|
| `INFO` | Normal operations (requests, responses, order placed) |
| `WARNING` | Recoverable issues (retries, ignored price for MARKET) |
| `ERROR` | Failures (API errors, validation failures, exceptions) |
| `DEBUG` | Verbose output (enabled with `--log-level DEBUG`) |

---

## ⚙️ Validation Rules

| Field | Rule |
|---|---|
| `--symbol` | Non-empty, letters only, auto-uppercased (e.g., `BTCUSDT`) |
| `--side` | Must be `BUY` or `SELL` (case-insensitive) |
| `--type` | Must be `MARKET` or `LIMIT` (case-insensitive) |
| `--quantity` | Positive float, max 8 decimal places |
| `--price` | Required for `LIMIT`, must be positive float; ignored for `MARKET` |

---

## 📐 Assumptions

1. **Testnet Only**: This bot is configured to use `https://testnet.binancefuture.com` and will not work on the live exchange without code modifications.
2. **USDT-M Futures**: Only USDT-margined perpetual futures are supported (e.g., `BTCUSDT`, `ETHUSDT`).
3. **GTC Orders**: All LIMIT orders use `timeInForce=GTC` (Good Till Cancelled).
4. **Single Order**: The bot places one order per CLI invocation.
5. **No Position Management**: The bot only places orders; it doesn't monitor or close them.
6. **Python 3.8+**: Tested on Python 3.8, 3.9, 3.10, 3.11.

---

## 🔮 Future Improvements

- [ ] **Position Monitoring** — Add a `--status` flag to check open orders
- [ ] **Stop-Loss / Take-Profit** — Support for `STOP_MARKET` and `TAKE_PROFIT_MARKET` order types
- [ ] **Account Balance Check** — Display available balance before order placement
- [ ] **WebSocket Feed** — Real-time price ticker before order confirmation
- [ ] **Order History** — Save all placed orders to a local SQLite database
- [ ] **Strategy Mode** — Accept a config file to automate a simple trading strategy
- [ ] **Unit Tests** — Full `pytest` test suite with mocked API responses
- [ ] **Docker Support** — Containerise the bot for easy deployment

---

## 📚 Dependencies

| Package | Version | Purpose |
|---|---|---|
| `python-binance` | 1.0.19 | Binance API client |
| `python-dotenv` | 1.0.0 | Load `.env` file |
| `colorama` | 0.4.6 | Cross-platform ANSI colours |
| `requests` | 2.31.0 | HTTP client (used by python-binance) |
| `cryptography` | 41.0.7 | HMAC signature generation |

---

## 📄 License

This project is licensed under the **MIT License** — free to use, modify, and distribute.

---

## 🤝 Contributing

Pull requests are welcome! For major changes, please open an issue first to discuss what you'd like to change.

---

> **Disclaimer**: This bot is for educational purposes only. It is designed to work exclusively on the Binance Futures **Testnet** and does not trade real funds. The authors are not responsible for any financial losses if the code is modified to work with live API credentials.
