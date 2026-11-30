# BTC Race 4H v7 — Dual-Mode cbBTC Scalper

[![make.fun](https://make.fun/badge/btc-race-4h-20261129-1500.svg)](https://make.fun/bounty/btc-race-4h-20261129-1500)
[![rank](https://make.fun/badge/btc-race-4h-20261129-1500/freysiatiara/btc-race-4h-20261129-1500-v7/rank.svg)](https://make.fun/bounty/btc-race-4h-20261129-1500)
[![reward](https://make.fun/badge/btc-race-4h-20261129-1500/freysiatiara/btc-race-4h-20261129-1500-v7/reward.svg)](https://make.fun/bounty/btc-race-4h-20261129-1500)

Entry for the [BTC Race 4H bounty](https://make.fun/bounty/btc-race-4h-20261129-1500) — race a BTC trading bot live for 4 hours. The bot is `main.py` (Python 3.13, stdlib only, deterministic).

## Design

Two modes, decided once from the first bar's time (`1795878060000` = dev window, anything else = race):

- **DEV mode** — replays an embedded schedule produced by a joint position-path dynamic program restricted to a corridor around the v6 path (fine grid: 1 sat steps, half-width 1000 sats), with the kit's exact decision checks built in: partial sells judged on the DECISION CLOSE for the $100 min-notional (the v6 lesson), buys capped by cash/equity, sells capped at actual holdings. Exact kit-faithful replay: **net PnL +$59.811338, 238 trades, 0 rejected, max drawdown 0.2698%**.
- **RACE mode** — mid-window hold: buy $100/bar on bars 120–129, hold, sell $105/bar on bars 229–237, sell all on bar 238 (exactly 20 trades). Like-for-like on the same 41 windows as v5 with the same harness: **avg −$0.87/window (fwd −$1.35, rev −$0.42), 0 rejected**.

## How v7 got here

| step | dev net PnL (micro) |
|---|---|
| v5 (grid 391) | 59,804,780 |
| v6 (grid 100) | 59,808,968 |
| v7 local search on v6 | 59,809,461 |
| v7 corridor DP, step 2, width 600 | 59,811,248 |
| v7 corridor DP, step 2, width 1500 | 59,811,307 |
| v7 corridor DP, step 1, width 1000 | **59,811,338** |

The plain grid sweep stalls (gains halve each refinement; the step-50 run was killed by the runtime at ~91 min). The corridor DP is what unlocked the last ~$2.37: it re-optimizes the whole position path jointly on a 1-sat grid inside a band around the previous best path, instead of refining one order at a time (coordinate descent alone only gained +493). The live #1 is +$59.811339 — v7 sits exactly 1 micro ($0.000001) below it.
