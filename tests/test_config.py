from decimal import Decimal
import unittest

from tradebot.config import Settings


class SettingsTests(unittest.TestCase):
    def test_validates_risk_and_period_settings(self) -> None:
        Settings().validate()
        with self.assertRaises(ValueError):
            Settings(max_position_fraction=Decimal("0")).validate()
        with self.assertRaises(ValueError):
            Settings(fast_sma=50, slow_sma=20).validate()
        with self.assertRaises(ValueError):
            Settings(interval="3m").validate()


if __name__ == "__main__":
    unittest.main()
