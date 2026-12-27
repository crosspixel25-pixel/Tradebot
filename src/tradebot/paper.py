from dataclasses import dataclass
from datetime import date, datetime, timezone
from decimal import Decimal

from tradebot.config import Settings
from tradebot.strategy import Signal


@dataclass(frozen=True)
class Fill:
    side: Signal
    quantity: Decimal
    price: Decimal
    fee: Decimal
    realized_pnl: Decimal


class PaperBroker:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.cash = settings.starting_quote
        self.quantity = Decimal("0")
        self.cost_basis = Decimal("0")
        self._session_date: date | None = None
        self._session_start_equity = settings.starting_quote

    def equity(self, mark_price: Decimal) -> Decimal:
        return self.cash + self.quantity * mark_price

    def process(
        self,
        signal: Signal,
        market_price: Decimal,
        session_date: date | None = None,
    ) -> tuple[Fill | None, str]:
        if market_price <= 0:
            raise ValueError("Market price must be positive")

        today = session_date or datetime.now(timezone.utc).date()
        if today != self._session_date:
            self._session_date = today
            self._session_start_equity = self.equity(market_price)

        if signal is Signal.BUY:
            if self.quantity > 0:
                return None, "buy skipped: a paper position is already open"
            equity = self.equity(market_price)
            daily_floor = self._session_start_equity * (Decimal("1") - self.settings.daily_loss_limit)
            if equity <= daily_floor:
                return None, "buy skipped: daily paper loss limit reached"

            cap = equity * self.settings.max_position_fraction
            slippage = self.settings.slippage_bps / Decimal("10000")
            fee_rate = self.settings.fee_bps / Decimal("10000")
            fill_price = market_price * (Decimal("1") + slippage)
            quantity = min(self.cash / (fill_price * (Decimal("1") + fee_rate)), cap / fill_price)
            if quantity <= 0:
                return None, "buy skipped: no paper cash available"
            gross = quantity * fill_price
            fee = gross * fee_rate
            self.cash -= gross + fee
            self.quantity = quantity
            self.cost_basis = gross + fee
            return Fill(Signal.BUY, quantity, fill_price, fee, Decimal("0")), "paper buy filled"

        if signal is Signal.SELL:
            if self.quantity <= 0:
                return None, "sell skipped: no paper position is open"
            slippage = self.settings.slippage_bps / Decimal("10000")
            fee_rate = self.settings.fee_bps / Decimal("10000")
            fill_price = market_price * (Decimal("1") - slippage)
            gross = self.quantity * fill_price
            fee = gross * fee_rate
            proceeds = gross - fee
            realized_pnl = proceeds - self.cost_basis
            fill = Fill(Signal.SELL, self.quantity, fill_price, fee, realized_pnl)
            self.cash += proceeds
            self.quantity = Decimal("0")
            self.cost_basis = Decimal("0")
            return fill, "paper sell filled"

        return None, "no action"
