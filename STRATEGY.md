# STRATEGY.md — BTC Ledger bot v2

## The problem

The bot starts with 1 BTC of paper money and trades ETH, SOL and RAY against
BTC on 15-minute candles. Every trade pays a 0.3% fee and must be at least
20% of total holdings. The score is the final BTC times one minus the worst
drawdown, so a strategy must both gain and avoid giving gains back. The
practice window (2026-12-01 → 2026-12-04) is flat and choppy for its first
~230 steps and then rallies ~10% in all three assets: the expensive mistakes
there are churning in the chop (fees + whipsaws) and exiting the rally early.

## The bot (v2)

v1 (equal 33% split across ETH/SOL/RAY) scored 1.059257. v2 keeps v1's
entry and exit rules but reweights the allocation by risk-adjusted return,
on closes quoted in BTC, in integer pBTC (no floats):

1. **Enter — 24-candle Donchian breakout.** When a candle closes above the
   highest close of the previous 24 candles (6 hours), buy a
   risk-weighted share of total holdings: **ETH 60%, RAY 35%**. SOL is
   skipped: it returns the least of the three assets in the practice
   window (+7.1% vs +9.5% ETH and +9.9% RAY) while carrying a mid-sized
   drawdown, so holding it only dilutes the score. The two buys total
   95%, leaving 5% in BTC as a buffer so the second buy can never be
   rejected for insufficient BTC. A 6-hour breakout is slow enough that
   the chop's false highs rarely trigger it, but fast enough to catch a
   real regime move within a few candles of its start.
2. **Exit — 5% trailing stop.** Track the highest close since entry; when
   a candle closes more than 5% below it, sell **100%**. The usual
   pullbacks inside a trend are 2–3%, so the stop rides them out, but a
   genuine reversal is cut before it can carve a deep drawdown into the
   score.
3. **Otherwise hold.** No other signal, no re-entry rule beyond the
   breakout itself: after an exit the bot buys again only on a fresh
   24-candle high.

Why the weights: ETH is the best risk-adjusted asset (strong return with
the smallest drawdown, 1.81%), so it carries the largest share; RAY has
the highest return but also the deepest drawdown (4.73%), so it gets a
moderate share that lifts the final balance without letting its drawdown
dominate the portfolio. The split sits in a flat neighborhood (RAY 25–45%
all score within 0.003 of each other, and the same allocation scores
1.067–1.070 across lookbacks 12, 24 and 48), so it is not a sharp
overfit peak. The 100% deployment (RAY 35% + ETH 65%) was rejected even
though it scored slightly higher on one lookback: it is fragile, because
a small gain between the two buys pushes the second order over the
available balance and it gets rejected (verified: it breaks on lookbacks
12 and 48). The 95% total is the robust choice.

## What was tried and rejected (practice window)

A local simulator replicating the kit's ledger exactly (verified: it
reproduces the kit momentum baseline's grade to the pBTC, and v1's
1.059257 exactly) was used to test families before the bot was written:

- Per-candle momentum (the kit baseline): score 0.621 — churns 440 trades.
- EMA crossovers (6/24 through 12/96): 0.95–0.98 — whipsawed in the chop.
- Per-candle and z-score mean reversion: 0.72–1.03 — fees eat the edge.
- Breakout with a tight (1.5–3%) trailing stop: 1.01–1.02 — exits the rally
  on its normal pullbacks and churns re-entering.
- Breakout with a breakdown exit (close below the recent low): 0.90–1.02
  — 16–64 trades of whipsaw on 15-minute noise.
- Momentum filter (enter only on a strong move): 1.02–1.05 — buys too late.
- Pyramiding and add-on-new-high: 1.04–1.06 — adds fire before the chop
  and raise the drawdown more than the final balance.
- Partial take-profit: 1.03–1.05 — sells winners early, adds fees.
- Stall exit (sell when the trend stalls): 1.00–1.06 — whipsaws or never
  fires.
- Buy-and-hold all three assets: 1.054 — solid, but it also holds through
  a falling window, where the breakout bot stays in BTC.
- Equal-weight breakout (v1, 33/33/33): 1.059257.

The chosen rule scored **1.067330** on the practice window (final 1.086802
BTC, worst drawdown 1.79%, 2 trades, 0 rejected decisions), verified both
in the simulator and by running `main.py` itself as a subprocess on the
same candles. The final window is unseen; the design is kept simple and
defensive on purpose — few trades, no leverage, a stop that caps the
drawdown — rather than tuned to the practice window's exact turns.

## Determinism and limits

- Prices are compared as Python integers parsed from the candle strings.
- The bot tracks its own fills: an order decided on a line fills at the
  next candle's open, so it counts as filled only when the asset's next
  line closes exactly 15 minutes later; a later line means the order was
  rejected (no candle at the next step) and nothing changed.
- No network, no wall clock, no file reads, no randomness. The same
  candles always give the same decisions; the simulator reproduces the
  run exactly.
