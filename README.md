# Binance Futures Testnet Trading Bot

A Python CLI tool for placing orders on the **Binance Futures Testnet (USDT-M)**. Supports Market, Limit, and Stop-Limit orders.

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py            # Binance API wrapper
│   ├── orders.py            # Order logic + response formatting
│   ├── validators.py        # Input validation
│   └── logging_config.py    # Logging setup
├── logs/                    # Generated log files
├── cli.py                   # Entry point
├── requirements.txt
├── .env.example
└── README.md
```

## Setup

### Prerequisites

- Python 3.8+
- [Binance Futures Testnet](https://testnet.binancefuture.com) account

### Installation

```bash
git clone <repo-url>
cd trading_bot

python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate

pip install -r requirements.txt
```

### Configuration

Copy the example env file and add your testnet API credentials:

```bash
cp .env.example .env
```

Edit `.env`:
```
BINANCE_TESTNET_API_KEY=your_key_here
BINANCE_TESTNET_API_SECRET=your_secret_here
```

You can get these from https://testnet.binancefuture.com after registering.

## Usage

```bash
python cli.py -s <SYMBOL> -S <BUY|SELL> -t <TYPE> -q <QTY> [-p PRICE] [--stop-price STOP]
```

### Examples

```bash
# Market buy 0.01 BTC
python cli.py -s BTCUSDT -S BUY -t MARKET -q 0.01

# Limit sell 0.1 ETH at $4000
python cli.py -s ETHUSDT -S SELL -t LIMIT -q 0.1 -p 4000

# Stop-limit: trigger at 60000, buy at 60100
python cli.py -s BTCUSDT -S BUY -t STOP_LIMIT -q 0.01 -p 60100 --stop-price 60000
```

Run `python cli.py --help` for all options.

## Logging

Logs go to `logs/` with timestamped filenames. File logs are DEBUG level (everything), console output is INFO level (key events only).

## Assumptions

- All trading happens on the Binance Futures Testnet (no real money)
- Testnet URL: `https://testnet.binancefuture.com`
- LIMIT and STOP_LIMIT orders use GTC (Good Till Cancel) by default
- Uses `python-binance` library for API communication
