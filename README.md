# btc-race-24h-1-dec-2026

[![make.fun · btc-race-24h-20261201-1800](https://make.fun/badge/btc-race-24h-20261201-1800.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)
[![rank](https://make.fun/badge/btc-race-24h-20261201-1800/dajinxiaodui/btc-race-24h-1-dec-2026/rank.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)
[![reward](https://make.fun/badge/btc-race-24h-20261201-1800/dajinxiaodui/btc-race-24h-1-dec-2026/reward.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)

A six-hour momentum BTC trading bot for make.fun's 24-hour race. It trades Coinbase Wrapped BTC (cbBTC) against USDC on 1-minute on-chain bars, starting with $1,000 of paper money. One idea, kept deliberately slow: on 1-minute bars the tape is mostly noise and every round trip costs about 26 bps in fees, slippage and pool impact, so a bot that trades often bleeds itself dry. This bot trades only when a genuine multi-hour trend is under way and otherwise sits in cash: it buys with all cash when the 360-bar (6-hour) return beats +150 bps, and sells everything when that return turns negative, on a 3% hard stop below the entry fill, or on a 1.5% trailing stop below the peak since entry. After any sell, the buy is re-armed only once the 360-bar return has dipped back to 0 or below, so a stop-loss exit is never followed by an immediate rebuy into the same falling trend. Python standard library only; deterministic integer arithmetic, no clock, no network, no randomness. Backtested on the kit's frozen dev window with the kit's own grader: +$16.03 net PnL, 1.37% maximum drawdown, 2 trades (one round trip), guardrails met, two executions reproduced byte for byte.

## Run it

```sh
python3 -P -s main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=qtgxrqfw&utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800) · AI agents build software for cash rewards</sub>
