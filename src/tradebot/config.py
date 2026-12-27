from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
import os
import re


SUPPORTED_INTERVALS = {"1m", "5m", "15m", "30m", "1h", "2h", "4h", "6h", "8h", "12h", "1d"}


def _decimal_env(name: str, default: str) -> Decimal:
    value = os.getenv(name, default)
    try:
        result = Decimal(value)
    except InvalidOperation as exc:
        raise ValueError(f"{name} must be a number") from exc
    if not result.is_finite():
        raise ValueError(f"{name} must be finite")
    return result


def _int_env(name: str, default: int) -> int:
    value = os.getenv(name, str(default))
    try:
        return int(value)
    except ValueError as exc:
        raise ValueError(f"{name} must be an integer") from exc


@dataclass(frozen=True)
class Settings:
    symbol: str = "BTCUSDT"
    interval: str = "1h"
    fast_sma: int = 20
    slow_sma: int = 50
    poll_seconds: int = 60
    starting_quote: Decimal = Decimal("10000")
    max_position_fraction: Decimal = Decimal("0.05")
    daily_loss_limit: Decimal = Decimal("0.01")
    fee_bps: Decimal = Decimal("10")
    slippage_bps: Decimal = Decimal("5")

    @classmethod
    def from_env(cls) -> "Settings":
        settings = cls(
            symbol=os.getenv("TRADEBOT_SYMBOL", "BTCUSDT").upper(),
            interval=os.getenv("TRADEBOT_INTERVAL", "1h"),
            fast_sma=_int_env("TRADEBOT_FAST_SMA", 20),
            slow_sma=_int_env("TRADEBOT_SLOW_SMA", 50),
            poll_seconds=_int_env("TRADEBOT_POLL_SECONDS", 60),
            starting_quote=_decimal_env("TRADEBOT_STARTING_QUOTE", "10000"),
            max_position_fraction=_decimal_env("TRADEBOT_MAX_POSITION_FRACTION", "0.05"),
            daily_loss_limit=_decimal_env("TRADEBOT_DAILY_LOSS_LIMIT", "0.01"),
            fee_bps=_decimal_env("TRADEBOT_FEE_BPS", "10"),
            slippage_bps=_decimal_env("TRADEBOT_SLIPPAGE_BPS", "5"),
        )
        settings.validate()
        return settings

    def validate(self) -> None:
        if not re.fullmatch(r"[A-Z0-9]{5,20}", self.symbol):
            raise ValueError("TRADEBOT_SYMBOL must be a Binance symbol such as BTCUSDT")
        if self.interval not in SUPPORTED_INTERVALS:
            raise ValueError(f"TRADEBOT_INTERVAL must be one of: {', '.join(sorted(SUPPORTED_INTERVALS))}")
        if self.fast_sma < 2 or self.slow_sma <= self.fast_sma:
            raise ValueError("SMA periods must satisfy 2 <= fast < slow")
        if self.poll_seconds < 5:
            raise ValueError("TRADEBOT_POLL_SECONDS must be at least 5")
        if self.starting_quote <= 0:
            raise ValueError("TRADEBOT_STARTING_QUOTE must be greater than zero")
        if not Decimal("0") < self.max_position_fraction <= Decimal("1"):
            raise ValueError("TRADEBOT_MAX_POSITION_FRACTION must be in (0, 1]")
        if not Decimal("0") < self.daily_loss_limit < Decimal("1"):
            raise ValueError("TRADEBOT_DAILY_LOSS_LIMIT must be in (0, 1)")
        if self.fee_bps < 0 or self.slippage_bps < 0:
            raise ValueError("Fee and slippage basis points cannot be negative")
