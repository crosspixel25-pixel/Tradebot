from enum import Enum
from math import fsum
from typing import Sequence


class Signal(Enum):
    BUY = "BUY"
    SELL = "SELL"
    HOLD = "HOLD"


def moving_average_crossover(closes: Sequence[float], fast_period: int, slow_period: int) -> Signal:
    if fast_period < 2 or slow_period <= fast_period:
        raise ValueError("Periods must satisfy 2 <= fast < slow")
    if len(closes) < slow_period + 1:
        return Signal.HOLD
    if any(price <= 0 for price in closes):
        raise ValueError("Closing prices must be positive")

    previous = closes[:-1]
    previous_fast = fsum(previous[-fast_period:]) / fast_period
    previous_slow = fsum(previous[-slow_period:]) / slow_period
    current_fast = fsum(closes[-fast_period:]) / fast_period
    current_slow = fsum(closes[-slow_period:]) / slow_period

    if previous_fast <= previous_slow and current_fast > current_slow:
        return Signal.BUY
    if previous_fast >= previous_slow and current_fast < current_slow:
        return Signal.SELL
    return Signal.HOLD
