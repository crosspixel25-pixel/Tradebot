# Tradebot

A paper-trading starter for an automated Binance spot strategy. It reads public
Binance candles and simulates a moving-average crossover strategy locally.

**This project does not place orders and is not ready for live trading.** The
sample strategy is educational and has no demonstrated trading edge. Paper
results do not predict live results; fees, slippage, outages, and market risk
can materially change outcomes.

## Run

Requires Python 3.11 or newer. No third-party packages are needed.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
tradebot
```

## Browser preview

Serve the repository and open the standalone paper dashboard:

```bash
python3 -m http.server 8080
```

Then visit `http://localhost:8080/dashboard.html`. The page requests public
Binance candles when you click **Run paper test**. It does not connect to an
account or place orders. Its simulated balance is kept only until you refresh
the page.

The bot defaults to BTCUSDT candles on the 1-hour interval. Configure it with
environment variables before starting:

| Variable | Default | Meaning |
| --- | --- | --- |
| `TRADEBOT_SYMBOL` | `BTCUSDT` | Binance spot market symbol, e.g. `ETHUSDT` |
| `TRADEBOT_INTERVAL` | `1h` | Candle interval |
| `TRADEBOT_FAST_SMA` | `20` | Fast simple-moving-average period |
| `TRADEBOT_SLOW_SMA` | `50` | Slow simple-moving-average period |
| `TRADEBOT_POLL_SECONDS` | `60` | Delay between public-data polls |
| `TRADEBOT_STARTING_QUOTE` | `10000` | Simulated starting balance |
| `TRADEBOT_MAX_POSITION_FRACTION` | `0.05` | Maximum simulated position as a fraction of equity |
| `TRADEBOT_DAILY_LOSS_LIMIT` | `0.01` | Stop opening positions after this daily equity loss |
| `TRADEBOT_FEE_BPS` | `10` | Simulated fee in basis points per fill |
| `TRADEBOT_SLIPPAGE_BPS` | `5` | Simulated adverse price movement per fill |

For example:

```bash
TRADEBOT_SYMBOL=ETHUSDT TRADEBOT_INTERVAL=4h tradebot
```

The simulator starts with a fresh in-memory balance each run. It does not
persist positions or trade history. Stop it with Ctrl+C.

## Safety and next steps

- This initial version only uses Binance's public market-data endpoint. It
  does not accept API keys, connect to an account, or submit any order.
- Do not add exchange credentials to the repository. A live adapter would need
  separate implementation and review, secure secret handling, exchange-side
  protective orders, restart-safe position tracking, and testnet verification.
- The daily loss limit and position cap apply only to this in-memory paper
  simulator; they are not guarantees and must not be treated as live safeguards.
- The moving-average crossover is an unvalidated example, not financial advice
  or a claim of profitability.

Run the test suite:

```bash
python -m unittest discover -s tests -v
```
# real-money
