import logging
import time
from decimal import Decimal

from tradebot.binance_data import fetch_closed_closes
from tradebot.config import Settings
from tradebot.paper import PaperBroker
from tradebot.strategy import Signal, moving_average_crossover


LOG = logging.getLogger("tradebot")


def run_cycle(settings: Settings, broker: PaperBroker) -> str:
    closes = fetch_closed_closes(settings.symbol, settings.interval, settings.slow_sma + 2)
    if not closes:
        return "No closed candles returned; waiting."
    signal = moving_average_crossover(closes, settings.fast_sma, settings.slow_sma)
    market_price = Decimal(str(closes[-1]))
    fill, status = broker.process(signal, market_price)
    summary = (
        f"{settings.symbol} {settings.interval} close={market_price:.8f} "
        f"signal={signal.value} status={status} "
        f"paper_equity={broker.equity(market_price):.2f} quote"
    )
    if fill:
        summary += (
            f" fill={fill.side.value} qty={fill.quantity:.8f} "
            f"price={fill.price:.8f} fee={fill.fee:.4f}"
        )
        if fill.side is Signal.SELL:
            summary += f" realized_pnl={fill.realized_pnl:.4f}"
    return summary


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    settings = Settings.from_env()
    broker = PaperBroker(settings)
    LOG.info(
        "Starting paper-only bot for %s (%s), SMA %d/%d. No account access or live orders.",
        settings.symbol,
        settings.interval,
        settings.fast_sma,
        settings.slow_sma,
    )

    try:
        while True:
            try:
                LOG.info(run_cycle(settings, broker))
            except RuntimeError as exc:
                LOG.error("%s", exc)
            time.sleep(settings.poll_seconds)
    except KeyboardInterrupt:
        LOG.info("Stopped.")


if __name__ == "__main__":
    main()
