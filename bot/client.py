"""Binance Futures Testnet client wrapper."""

import logging
import os

from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException
from dotenv import load_dotenv

logger = logging.getLogger("trading_bot")

TESTNET_BASE_URL = "https://testnet.binancefuture.com"


class BinanceTestnetClient:
    """Wrapper around python-binance configured for Futures Testnet (USDT-M)."""

    def __init__(self, api_key=None, api_secret=None):
        load_dotenv()

        self.api_key = api_key or os.getenv("BINANCE_TESTNET_API_KEY")
        self.api_secret = api_secret or os.getenv("BINANCE_TESTNET_API_SECRET")

        if not self.api_key or not self.api_secret:
            raise ValueError(
                "API credentials missing. Set BINANCE_TESTNET_API_KEY and "
                "BINANCE_TESTNET_API_SECRET in .env or pass them directly."
            )

        logger.debug("Connecting to Binance Futures Testnet...")
        self.client = Client(self.api_key, self.api_secret, testnet=True)
        self.client.FUTURES_URL = TESTNET_BASE_URL + "/fapi"
        logger.info("Binance Futures Testnet client initialised successfully.")

    def get_account_info(self):
        """Fetch futures account details (balances, positions, etc)."""
        try:
            info = self.client.futures_account()
            logger.debug("Account balance: %s", info.get("totalWalletBalance"))
            return info
        except (BinanceAPIException, BinanceRequestException) as e:
            logger.error("Failed to fetch account info: %s", e)
            raise

    def place_market_order(self, symbol, side, quantity):
        """Place a MARKET order - executes immediately at current price."""
        logger.info("Placing MARKET %s %s qty=%s", side, symbol, quantity)
        try:
            resp = self.client.futures_create_order(
                symbol=symbol, side=side, type="MARKET", quantity=quantity,
            )
            logger.info("Order placed - orderId: %s", resp.get("orderId"))
            logger.debug("Response: %s", resp)
            return resp
        except BinanceAPIException as e:
            logger.error("API error [%s]: %s", e.code, e.message)
            raise
        except BinanceRequestException as e:
            logger.error("Network error: %s", e)
            raise

    def place_limit_order(self, symbol, side, quantity, price):
        """Place a LIMIT order with GTC (good till cancel)."""
        logger.info("Placing LIMIT %s %s qty=%s @ %s", side, symbol, quantity, price)
        try:
            resp = self.client.futures_create_order(
                symbol=symbol, side=side, type="LIMIT",
                quantity=quantity, price=price, timeInForce="GTC",
            )
            logger.info("Order placed - orderId: %s", resp.get("orderId"))
            logger.debug("Response: %s", resp)
            return resp
        except BinanceAPIException as e:
            logger.error("API error [%s]: %s", e.code, e.message)
            raise
        except BinanceRequestException as e:
            logger.error("Network error: %s", e)
            raise

    def place_stop_limit_order(self, symbol, side, quantity, price, stop_price):
        """Place a STOP order - triggers at stop_price, then executes as limit at price."""
        logger.info("Placing STOP_LIMIT %s %s qty=%s price=%s stop=%s",
                     side, symbol, quantity, price, stop_price)
        try:
            resp = self.client.futures_create_order(
                symbol=symbol, side=side, type="STOP",
                quantity=quantity, price=price,
                stopPrice=stop_price, timeInForce="GTC",
            )
            logger.info("Order placed - orderId: %s", resp.get("orderId"))
            logger.debug("Response: %s", resp)
            return resp
        except BinanceAPIException as e:
            logger.error("API error [%s]: %s", e.code, e.message)
            raise
        except BinanceRequestException as e:
            logger.error("Network error: %s", e)
            raise

    def get_symbol_price(self, symbol):
        """Get current mark price for a symbol."""
        try:
            ticker = self.client.futures_mark_price(symbol=symbol)
            return float(ticker["markPrice"])
        except (BinanceAPIException, BinanceRequestException) as e:
            logger.error("Error fetching price for %s: %s", symbol, e)
            raise
