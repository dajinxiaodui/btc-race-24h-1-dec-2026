"""Six-hour momentum BTC bot for make.fun btc-race-24h-20261201-1800.

Trades Coinbase Wrapped BTC (cbBTC) against USDC on 1-minute on-chain bars,
starting with $1,000 of paper money. One idea, kept deliberately slow: on
1-minute bars the tape is mostly noise and every round trip costs about
26 bps in fees, slippage and pool impact, so a bot that trades often bleeds
itself dry. This bot therefore trades only when a genuine multi-hour trend
is under way and otherwise sits in cash.

Rule, in full:
- Track the close of every CBBTC bar. Once 360 closes (6 hours) exist,
  compute the 360-bar return in basis points, in integers.
- Flat: buy with all cash when the 360-bar return is above +150 bps.
- Long: sell the whole position when the 360-bar return turns negative,
  or when the close falls 3% below the fill price of the entry (hard stop),
  or 1.5% below the highest close seen since entry (trailing stop).
- After any sell, the buy is re-armed only once the 360-bar return has
  dipped back to 0 or below: a stop-loss exit must not be followed by an
  immediate rebuy into the same falling trend at another round trip's cost.
- Nothing else trades. No order is sent on a warm-up batch or on a batch
  that carries no CBBTC bar.

Everything is integer arithmetic, no wall clock, no network, no randomness,
no environment reads, so two runs on the same bars answer identically.
Standard library only; the wire protocol is the kit's shim in vendor/.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

SYMBOL = "CBBTC"
LOOKBACK = 360          # bars: 6 hours of 1-minute bars
BUY_THRESHOLD_BPS = 150  # buy only when the 6-hour return beats +150 bps
SELL_THRESHOLD_BPS = 0   # sell once the 6-hour return turns negative
HARD_STOP_BPS = 300      # sell 3% below the entry fill price
TRAIL_STOP_BPS = 150     # sell 1.5% below the highest close since entry
MAX_SLIPPAGE_BPS = 300   # orders are rejected past this move from the close

# Closes seen so far, newest last; entry fill price and running peak, ints.
# need_reset blocks a rebuy until the 360-bar return has cooled to <= 0
# after a sell (see the re-arm rule in the docstring).
closes = []
entry_price = 0
peak_price = 0
need_reset = False


def on_batch(state, batch):
    global entry_price, peak_price, need_reset

    # A filled buy sets the entry and the peak from its real fill price.
    for fill in batch.get("fills", []):
        if fill.get("symbol") == SYMBOL and fill.get("status") == "filled":
            if fill.get("side") == "buy":
                entry_price = int(fill["price"])
                peak_price = int(fill["price"])
            elif fill.get("side") == "sell":
                entry_price = 0
                peak_price = 0

    # Find this batch's CBBTC bar; a minute with no bar is skipped, not guessed.
    bar = None
    for b in batch.get("bars", []):
        if b.get("symbol") == SYMBOL:
            bar = b
            break
    if bar is None:
        return []

    close = int(bar["c"])
    closes.append(close)
    if peak_price > 0 and close > peak_price:
        peak_price = close

    if state.warming_up:
        return []
    if len(closes) <= LOOKBACK:
        return []

    old = closes[-1 - LOOKBACK]
    ret_bps = (close - old) * 10000 // old

    holding = state.positions.get(SYMBOL)
    qty = holding.qty if holding is not None else 0

    if qty == 0:
        if ret_bps <= SELL_THRESHOLD_BPS:
            need_reset = False
        if (not need_reset and ret_bps > BUY_THRESHOLD_BPS
                and state.cash > 1000000):
            return [{
                "side": "buy",
                "symbol": SYMBOL,
                "notional_quote_units": state.cash,
                "max_slippage_bps": MAX_SLIPPAGE_BPS,
            }]
        return []

    # Long: momentum gone, hard stop, or trailing stop. Every sell disarms
    # the buy until the momentum reset above re-arms it.
    if ret_bps < SELL_THRESHOLD_BPS:
        need_reset = True
        return [{
            "side": "sell",
            "symbol": SYMBOL,
            "qty": qty,
            "max_slippage_bps": MAX_SLIPPAGE_BPS,
        }]
    if entry_price > 0 and close * 10000 <= entry_price * (10000 - HARD_STOP_BPS):
        need_reset = True
        return [{
            "side": "sell",
            "symbol": SYMBOL,
            "qty": qty,
            "max_slippage_bps": MAX_SLIPPAGE_BPS,
        }]
    if peak_price > 0 and close * 10000 <= peak_price * (10000 - TRAIL_STOP_BPS):
        need_reset = True
        return [{
            "side": "sell",
            "symbol": SYMBOL,
            "qty": qty,
            "max_slippage_bps": MAX_SLIPPAGE_BPS,
        }]
    return []


makefun_bars.run(on_batch)
