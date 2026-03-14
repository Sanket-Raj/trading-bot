# Binance Futures Testnet Trading Bot

A clean, production-grade Python CLI application for placing orders on the **Binance Futures Testnet (USDT-M)**. Supports Market, Limit, and Stop-Limit orders with structured logging, full error handling, and rich terminal output.

---

## Features

- Place **MARKET**, **LIMIT**, and **STOP-LIMIT** orders via CLI
- Supports both **BUY** and **SELL** sides
- Input validation with clear error messages
- Structured logging to `logs/trading_bot.log` (requests, responses, errors)
- API key security — keys are redacted in all logs
- `--dry-run` flag to preview orders without placing them
- Rich terminal output with formatted tables

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py          # version info
│   ├── client.py            # Binance API client (auth, signing, requests)
│   ├── orders.py            # order placement logic
│   ├── validators.py        # input validation
│   └── logging_config.py   # logging setup
├── cli.py                   # CLI entry point (Typer)
├── logs/                    # log files written here
├── .env.example             # template for credentials
├── .gitignore
├── requirements.txt
└── README.md
```

---

## Setup

### 1. Get Testnet API Credentials

1. Go to [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Click **Login with GitHub** to sign in
3. Navigate to **API Key** section in the dashboard
4. Click **Generate** — copy both the API Key and Secret Key immediately (secret shown only once)

### 2. Clone and Install

```bash
git clone https://github.com/YOUR_USERNAME/trading-bot.git
cd trading-bot

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt
```

### 3. Configure Credentials

```bash
cp .env.example .env
```

Open `.env` and fill in your keys:

```
BINANCE_API_KEY=your_api_key_here
BINANCE_SECRET_KEY=your_secret_key_here
```

---

## How to Run

### Market Order

```bash
python cli.py market BTCUSDT BUY 0.001
python cli.py market ETHUSDT SELL 0.01
```

### Limit Order

```bash
python cli.py limit BTCUSDT BUY 0.001 --price 60000
python cli.py limit BTCUSDT SELL 0.001 --price 70000 --tif IOC
```

### Stop-Limit Order (Bonus)

```bash
python cli.py stop-limit BTCUSDT BUY 0.001 --stop-price 65000 --price 64900
python cli.py stop-limit BTCUSDT SELL 0.001 --stop-price 60000 --price 60100
```

### Dry Run (preview without placing)

```bash
python cli.py market BTCUSDT BUY 0.001 --dry-run
python cli.py limit BTCUSDT BUY 0.001 --price 60000 --dry-run
```

### Help

```bash
python cli.py --help
python cli.py market --help
python cli.py limit --help
python cli.py stop-limit --help
```

---

## Example Output

```
╭─────── Order Request ───────╮
│ Symbol    │ BTCUSDT         │
│ Side      │ BUY             │
│ Type      │ MARKET          │
│ Quantity  │ 0.001           │
╰─────────────────────────────╯

Placing order...

╭─────── Order Response ──────╮
│ Order ID     │ 3842910      │
│ Symbol       │ BTCUSDT      │
│ Side         │ BUY          │
│ Type         │ MARKET       │
│ Status       │ FILLED       │
│ Orig Qty     │ 0.001        │
│ Executed Qty │ 0.001        │
│ Avg Price    │ 64823.50     │
╰─────────────────────────────╯

✅  Order placed successfully!
```

---

## Assumptions

- All orders are placed on **Binance Futures Testnet (USDT-M)** — not the live exchange
- Base URL: `https://testnet.binancefuture.com`
- Credentials are loaded from a `.env` file in the project root
- Stop-Limit orders use Binance's `STOP` type with both `price` and `stopPrice` params
- `timeInForce` defaults to `GTC` (Good Till Cancelled) for Limit and Stop-Limit orders
- Log files rotate at 5 MB, keeping 3 backups

---

## Log File

All API requests, responses, and errors are logged to `logs/trading_bot.log`.

```
2024-01-15 10:23:01 | DEBUG    | trading_bot.client | REQUEST | method=POST endpoint=/fapi/v1/order params={...}
2024-01-15 10:23:01 | DEBUG    | trading_bot.client | RESPONSE | status=200 body={...}
2024-01-15 10:23:01 | INFO     | trading_bot.orders | MARKET_ORDER_RESULT | {'orderId': 3842910, ...}
```

API keys are always redacted in logs: `X-MBX-APIKEY: ***REDACTED***`