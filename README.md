# BTC Ledger — Donchian Breakout Bot (v2)

[![make.fun](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![rank](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/Mastomy2/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4-entry/rank.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![reward](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/Mastomy2/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4-entry/reward.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)

A trading bot for the [BTC Ledger](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
bounty on make.fun. It starts with 1 BTC of paper money, trades ETH and RAY
against BTC on 15-minute candles, and is scored on the BTC it finishes
with times one minus its worst drawdown. v2 reweights v1's equal split into
a risk-weighted allocation (ETH 60%, RAY 35%, SOL skipped) — see
`STRATEGY.md`.

## Strategy

Per asset, on 15-minute candles quoted in BTC (see `STRATEGY.md`):

- **Enter:** the candle closes above the highest close of the previous 24
  candles (6 hours). Buy a risk-weighted share of total holdings:
  ETH 60%, RAY 35%. SOL is not traded.
- **Exit:** the candle closes more than 5% below the highest close since
  entry. Sell the whole position.
- **Otherwise hold.** Every trade pays 0.3%, so the bot only trades on a
  confirmed 6-hour breakout and otherwise stays in BTC.

## Run

```sh
python3 -P -s main.py
```

`main.py` is the entrypoint: it reads one JSON candle per line on stdin and
writes one decision (`{"action":"hold"}` or `{"action":"buy","pct":60}` or
`{"action":"sell","pct":100}`) per line on stdout. Standard library only —
no network, no clock, no files, no randomness.

## Local grade (dev window)

Graded with an exact replica of the kit's ledger on the practice window
(288 steps, 2026-12-01 → 2026-12-04), and verified end-to-end by running
`main.py` itself as a subprocess on the same candles:

- **Score: 1,067,330,000,000 pBTC (1.067330 BTC)** — v1 scored 1.059257
- Final BTC: 1.086802 · worst drawdown: 1.79% · trades: 2 · 0 rejected
  decisions · the subprocess run reproduces the simulator's score exactly.

## License

MIT — see `LICENSE`.
