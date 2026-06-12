#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────────────────────
# setup.sh — Quick setup script for the Binance Futures Trading Bot
# ─────────────────────────────────────────────────────────────────────────────
# Usage: bash setup.sh
# ─────────────────────────────────────────────────────────────────────────────

set -e  # Exit on any error

echo ""
echo "  ╔══════════════════════════════════════════════════════════╗"
echo "  ║         BINANCE FUTURES TESTNET TRADING BOT              ║"
echo "  ║                    Setup Script                          ║"
echo "  ╚══════════════════════════════════════════════════════════╝"
echo ""

# ── Check Python version ──────────────────────────────────────────────────────
echo "  [1/5] Checking Python version..."
PYTHON_VERSION=$(python3 --version 2>&1)
echo "        Found: $PYTHON_VERSION"

# ── Create virtual environment ────────────────────────────────────────────────
echo "  [2/5] Creating virtual environment..."
if [ -d "venv" ]; then
    echo "        venv/ already exists — skipping creation."
else
    python3 -m venv venv
    echo "        Created venv/"
fi

# ── Activate virtual environment ──────────────────────────────────────────────
echo "  [3/5] Activating virtual environment..."
source venv/bin/activate
echo "        Activated."

# ── Install dependencies ──────────────────────────────────────────────────────
echo "  [4/5] Installing dependencies from requirements.txt..."
pip install -r requirements.txt --quiet
echo "        All packages installed."

# ── Set up .env ────────────────────────────────────────────────────────────────
echo "  [5/5] Checking .env configuration..."
if [ -f ".env" ]; then
    echo "        .env found — skipping copy."
else
    cp .env.example .env
    echo "        Created .env from .env.example"
    echo ""
    echo "  ⚠️  ACTION REQUIRED: Edit .env and add your Binance Testnet API keys:"
    echo "       API_KEY=your_testnet_api_key_here"
    echo "       API_SECRET=your_testnet_secret_key_here"
    echo ""
    echo "  Get your keys at: https://testnet.binancefuture.com → API Management"
fi

# ── Done ───────────────────────────────────────────────────────────────────────
echo ""
echo "  ✅  Setup complete!"
echo ""
echo "  ─────────────────────────────────────────────────────────────"
echo "  Next steps:"
echo "    1. Edit .env with your Testnet API keys"
echo "    2. Activate the virtualenv: source venv/bin/activate"
echo "    3. Run the bot:"
echo "       python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001"
echo "  ─────────────────────────────────────────────────────────────"
echo ""
