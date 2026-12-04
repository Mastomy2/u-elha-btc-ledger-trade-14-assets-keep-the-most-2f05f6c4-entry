# BTC Ledger — Donchian Breakout Bot

[![make.fun](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![rank](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/Mastomy2/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4-entry/rank.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![reward](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/Mastomy2/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4-entry/reward.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)

A trading bot for the [BTC Ledger](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
bounty on make.fun. It starts with 1 BTC of paper money, trades ETH, SOL and
RAY against BTC on 15-minute candles, and is scored on the BTC it finishes
with times one minus its worst drawdown.

## Strategy

Per asset, on 15-minute candles quoted in BTC (see `STRATEGY.md`):

- **Enter:** the candle closes above the highest close of the previous 24
  candles (6 hours). Buy 33% of total holdings.
- **Exit:** the candle closes more than 5% below the highest close since
  entry. Sell the whole position.
- **Otherwise hold.** Every trade pays 0.3%, so the bot only trades on a
  confirmed 6-hour breakout and otherwise stays in BTC.

## Run

```sh
python3 -P -s main.py
```

`main.py` is the entrypoint: it reads one JSON candle per line on stdin and
writes one decision (`{"action":"hold"}` or `{"action":"buy","pct":33}` or
`{"action":"sell","pct":100}`) per line on stdout. Standard library only —
no network, no clock, no files, no randomness.

## Local grade (dev window)

Graded with the kit's own grader on the practice window (288 steps,
2026-12-01 → 2026-12-04):

- **Score: 1,059,257,004,446 pBTC (1.059257 BTC)**
- Final BTC: 1.086008 · worst drawdown: 2.46% · trades: 3 (one per asset) ·
  0 rejected decisions · reproduced byte for byte over two executions.

## License

MIT — see `LICENSE`.
