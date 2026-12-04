# STRATEGY.md — BTC Ledger bot

## The problem

The bot starts with 1 BTC of paper money and trades ETH, SOL and RAY against
BTC on 15-minute candles. Every trade pays a 0.3% fee and must be at least
20% of total holdings. The score is the final BTC times one minus the worst
drawdown, so a strategy must both gain and avoid giving gains back. The
practice window (2026-12-01 → 2026-12-04) is flat and choppy for its first
~230 steps and then rallies ~10% in all three assets: the expensive mistakes
there are churning in the chop (fees + whipsaws) and exiting the rally early.

## The bot

One rule per asset, on closes quoted in BTC, in integer pBTC (no floats):

1. **Enter — 24-candle Donchian breakout.** When a candle closes above the
   highest close of the previous 24 candles (6 hours), buy **33%** of total
   holdings. 33% is chosen so all three assets can deploy at once
   (33 + 33 + 33 = 99%) without any buy being rejected for insufficient BTC.
   A 6-hour breakout is slow enough that the chop's false highs rarely
   trigger it, but fast enough to catch a real regime move within a few
   candles of its start.
2. **Exit — 5% trailing stop.** Track the highest close since entry; when a
   candle closes more than 5% below it, sell **100%**. The usual pullbacks
   inside a trend are 2–3%, so the stop rides them out, but a genuine
   reversal is cut before it can carve a deep drawdown into the score.
3. **Otherwise hold.** No other signal, no re-entry rule beyond the breakout
   itself: after an exit the bot buys again only on a fresh 24-candle high.

## What was tried and rejected (practice window)

A local simulator replicating the kit's ledger exactly (verified: it
reproduces the kit momentum baseline's grade to the pBTC) was used to test
families before the bot was written:

- Per-candle momentum (the kit baseline): score 0.621 — churns 440 trades.
- EMA crossovers (6/24 through 12/96): 0.95–0.98 — whipsawed in the chop.
- Per-candle and z-score mean reversion: 0.72–1.03 — fees eat the edge.
- Breakout with a tight (1.5–3%) trailing stop: 1.01–1.02 — exits the rally
  on its normal pullbacks and churns re-entering.
- Buy-and-hold all three assets: 1.054 — solid, but it also holds through a
  falling window, where the breakout bot stays in BTC.
- Cross-asset confirmation (enter only when 2–3 assets break out together)
  and pyramid adds: 1.05–1.06 — no gain over the plain breakout.

The chosen rule scored **1.059257** on the practice window (final 1.086008
BTC, worst drawdown 2.46%, 3 trades, 0 rejected decisions), better than
buy-and-hold on both halves of the window (chop half 0.984 vs 0.975, rally
half 1.058 vs 1.053), with its parameters sitting in a flat neighborhood
(12–48 candle lookback and 4–7% stop all score 1.05–1.06), so the result is
not a sharp overfit peak. The final window is unseen; the design is kept
simple and defensive on purpose — few trades, no leverage, a stop that caps
the drawdown — rather than tuned to the practice window's exact turns.

## Determinism and limits

- Prices are compared as Python integers parsed from the candle strings.
- The bot tracks its own fills: an order decided on a line fills at the next
  candle's open, so it counts as filled only when the asset's next line
  closes exactly 15 minutes later; a later line means the order was rejected
  (no candle at the next step) and nothing changed.
- No network, no wall clock, no file reads, no randomness. The same candles
  always give the same decisions; the kit grader reproduces the run byte for
  byte over two executions.
