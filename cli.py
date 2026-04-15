"""CLI entry point for the Binance Futures Testnet trading bot."""

import sys
import os
import click
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from rich import box

from bot.logging_config import setup_logging
from bot.client import BinanceTestnetClient
from bot.orders import place_order, format_order_response
from bot.validators import ValidationError

# fix windows unicode issues
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

console = Console(force_terminal=True)
logger = setup_logging()


def show_banner():
    banner = Text()
    banner.append(">> ", style="yellow bold")
    banner.append("Binance Futures Testnet Trading Bot", style="cyan bold")
    banner.append(" <<", style="yellow bold")
    console.print(Panel(banner, box=box.DOUBLE_EDGE, style="blue"))


def show_request_summary(symbol, side, order_type, quantity, price, stop_price):
    """Display what we're about to send."""
    table = Table(title="Order Request", box=box.ROUNDED,
                  title_style="bold magenta", show_header=False, pad_edge=True)
    table.add_column("Field", style="cyan", width=14)
    table.add_column("Value", style="white bold")

    color = "green" if side == "BUY" else "red"
    table.add_row("Symbol", symbol)
    table.add_row("Side", f"[{color}]{side}[/{color}]")
    table.add_row("Type", order_type)
    table.add_row("Quantity", str(quantity))
    if price is not None:
        table.add_row("Price", str(price))
    if stop_price is not None:
        table.add_row("Stop Price", str(stop_price))

    console.print(table)
    console.print()


def show_result(data, ok=True):
    """Display the order response from Binance."""
    title = "[+] Order Placed Successfully" if ok else "[X] Order Failed"
    style = "green" if ok else "red"

    table = Table(title=title, box=box.ROUNDED, title_style=f"bold {style}",
                  show_header=False, pad_edge=True)
    table.add_column("Field", style="cyan", width=14)
    table.add_column("Value", style="white bold")

    status_colors = {"NEW": "yellow", "FILLED": "green",
                     "PARTIALLY_FILLED": "blue", "CANCELED": "red"}

    for key, val in data.items():
        if val is None or val == "N/A":
            continue
        label = key.replace("_", " ").title()
        # colorize some fields
        if key == "side":
            c = "green" if val == "BUY" else "red"
            val = f"[{c}]{val}[/{c}]"
        elif key == "status" and val in status_colors:
            c = status_colors[val]
            val = f"[{c}]{val}[/{c}]"
        table.add_row(label, str(val))

    console.print(table)


@click.command()
@click.option("--symbol", "-s", required=True, help="Trading pair (e.g. BTCUSDT)")
@click.option("--side", "-S", required=True,
              type=click.Choice(["BUY", "SELL"], case_sensitive=False), help="BUY or SELL")
@click.option("--type", "-t", "order_type", required=True,
              type=click.Choice(["MARKET", "LIMIT", "STOP_LIMIT"], case_sensitive=False),
              help="MARKET, LIMIT, or STOP_LIMIT")
@click.option("--quantity", "-q", required=True, type=float, help="Order quantity")
@click.option("--price", "-p", type=float, default=None, help="Limit price (for LIMIT/STOP_LIMIT)")
@click.option("--stop-price", "-sp", type=float, default=None, help="Trigger price (for STOP_LIMIT)")
def main(symbol, side, order_type, quantity, price, stop_price):
    """Place orders on Binance Futures Testnet (USDT-M).

    \b
    Examples:
      python cli.py -s BTCUSDT -S BUY -t MARKET -q 0.01
      python cli.py -s ETHUSDT -S SELL -t LIMIT -q 0.5 -p 2500
      python cli.py -s BTCUSDT -S BUY -t STOP_LIMIT -q 0.01 -p 60100 --stop-price 60000
    """
    show_banner()
    side = side.upper()
    order_type = order_type.upper()

    show_request_summary(symbol, side, order_type, quantity, price, stop_price)

    # connect
    try:
        with console.status("[cyan]Connecting to Binance Futures Testnet...[/]", spinner="dots"):
            client = BinanceTestnetClient()
    except ValueError as e:
        console.print(f"[red bold]Config Error:[/] {e}")
        logger.error("Config: %s", e)
        sys.exit(1)
    except Exception as e:
        console.print(f"[red bold]Connection Error:[/] {e}")
        logger.error("Connection failed: %s", e)
        sys.exit(1)

    # place order
    try:
        with console.status("[cyan]Placing order...[/]", spinner="dots"):
            response = place_order(client, symbol, side, order_type,
                                   quantity, price, stop_price)

        show_result(format_order_response(response))
        console.print("\n[green][OK] Order submitted. Check logs/ for details.[/]\n")

    except ValidationError as e:
        console.print(f"\n[red bold]Validation Error:[/] {e}\n")
        logger.error("Validation: %s", e)
        sys.exit(1)
    except Exception as e:
        console.print(f"\n[red bold]Order Failed:[/] {e}\n")
        logger.error("Order failed: %s", e, exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
