import json
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import urlopen


BINANCE_API = "https://api.binance.com/api/v3/klines"


def fetch_closed_closes(symbol: str, interval: str, limit: int, timeout: float = 10.0) -> list[float]:
    query = urlencode({"symbol": symbol, "interval": interval, "limit": limit})
    request_url = f"{BINANCE_API}?{query}"
    try:
        with urlopen(request_url, timeout=timeout) as response:
            payload = json.loads(response.read())
    except (HTTPError, URLError, TimeoutError) as exc:
        raise RuntimeError(f"Binance market-data request failed: {exc}") from exc
    except json.JSONDecodeError as exc:
        raise RuntimeError("Binance returned invalid JSON") from exc

    if not isinstance(payload, list):
        raise RuntimeError(f"Binance returned an unexpected response: {payload}")

    now_ms = int(time.time() * 1000)
    closes: list[float] = []
    for candle in payload:
        if not isinstance(candle, list) or len(candle) < 7:
            raise RuntimeError("Binance returned a malformed candle")
        try:
            close_time_ms = int(candle[6])
            close = float(candle[4])
        except (TypeError, ValueError) as exc:
            raise RuntimeError("Binance returned invalid candle values") from exc
        if close_time_ms < now_ms:
            if close <= 0:
                raise RuntimeError("Binance returned a non-positive closing price")
            closes.append(close)
    return closes
