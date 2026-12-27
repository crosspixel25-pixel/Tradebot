import unittest

from tradebot.strategy import Signal, moving_average_crossover


class StrategyTests(unittest.TestCase):
    def test_detects_upward_crossover(self) -> None:
        self.assertIs(
            moving_average_crossover([5, 4, 3, 2, 1, 2, 3], fast_period=2, slow_period=3),
            Signal.BUY,
        )

    def test_detects_downward_crossover(self) -> None:
        self.assertIs(
            moving_average_crossover([1, 2, 3, 4, 5, 4, 3], fast_period=2, slow_period=3),
            Signal.SELL,
        )

    def test_insufficient_closes_produce_hold(self) -> None:
        self.assertIs(moving_average_crossover([1, 2, 3], 2, 3), Signal.HOLD)

    def test_rejects_invalid_periods(self) -> None:
        with self.assertRaises(ValueError):
            moving_average_crossover([1, 2, 3], 3, 3)


if __name__ == "__main__":
    unittest.main()
