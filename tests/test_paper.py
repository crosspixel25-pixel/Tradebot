from datetime import date
from decimal import Decimal
import unittest

from tradebot.config import Settings
from tradebot.paper import PaperBroker
from tradebot.strategy import Signal


class PaperBrokerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.settings = Settings(
            starting_quote=Decimal("1000"),
            max_position_fraction=Decimal("0.05"),
            daily_loss_limit=Decimal("0.01"),
            fee_bps=Decimal("10"),
            slippage_bps=Decimal("5"),
        )
        self.broker = PaperBroker(self.settings)

    def test_buy_is_capped_and_sell_records_net_pnl(self) -> None:
        buy, status = self.broker.process(Signal.BUY, Decimal("100"), date(2026, 1, 1))
        self.assertEqual(status, "paper buy filled")
        self.assertIsNotNone(buy)
        assert buy is not None
        self.assertLessEqual(buy.quantity * buy.price, Decimal("50"))

        sell, status = self.broker.process(Signal.SELL, Decimal("110"), date(2026, 1, 1))
        self.assertEqual(status, "paper sell filled")
        self.assertIsNotNone(sell)
        assert sell is not None
        self.assertGreater(sell.realized_pnl, 0)
        self.assertEqual(self.broker.quantity, 0)

    def test_duplicate_buy_is_rejected(self) -> None:
        self.broker.process(Signal.BUY, Decimal("100"), date(2026, 1, 1))
        fill, status = self.broker.process(Signal.BUY, Decimal("101"), date(2026, 1, 1))
        self.assertIsNone(fill)
        self.assertIn("already open", status)

    def test_daily_loss_limit_blocks_new_buys(self) -> None:
        self.broker.process(Signal.BUY, Decimal("100"), date(2026, 1, 1))
        self.broker.process(Signal.SELL, Decimal("70"), date(2026, 1, 1))
        fill, status = self.broker.process(Signal.BUY, Decimal("100"), date(2026, 1, 1))
        self.assertIsNone(fill)
        self.assertIn("daily paper loss limit", status)


if __name__ == "__main__":
    unittest.main()
