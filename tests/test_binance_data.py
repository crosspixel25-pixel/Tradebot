import json
from unittest import TestCase
from unittest.mock import MagicMock, patch

from tradebot.binance_data import fetch_closed_closes


class _Response:
    def __init__(self, payload: list[list[object]]) -> None:
        self.payload = payload

    def __enter__(self) -> "_Response":
        return self

    def __exit__(self, *args: object) -> None:
        return None

    def read(self) -> bytes:
        return json.dumps(self.payload).encode()


class BinanceDataTests(TestCase):
    @patch("tradebot.binance_data.time.time", return_value=100)
    @patch("tradebot.binance_data.urlopen")
    def test_ignores_candle_that_is_still_open(
        self, mock_urlopen: MagicMock, _mock_time: MagicMock
    ) -> None:
        mock_urlopen.return_value = _Response(
            [
                [0, "0", "0", "0", "99.5", "0", 99_999],
                [0, "0", "0", "0", "100.5", "0", 100_001],
            ]
        )
        self.assertEqual(fetch_closed_closes("BTCUSDT", "1h", 2), [99.5])


if __name__ == "__main__":
    import unittest

    unittest.main()
