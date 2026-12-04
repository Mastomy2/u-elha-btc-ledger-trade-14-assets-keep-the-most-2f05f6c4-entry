#!/usr/bin/env python3
"""BTC Ledger bot: Donchian breakout with a trailing stop.

Strategy, per asset (ETH, SOL, RAY quoted in BTC), on 15-minute candles:
  - Enter: the candle closes above the highest close of the previous 24
    candles (6 hours). Buy 33% of total holdings. 33% lets all three assets
    deploy at once (33 + 33 + 33 = 99% of holdings) without any buy being
    rejected for insufficient BTC.
  - Exit: the candle closes more than 5% below the highest close seen since
    entry. Sell 100% (the whole position). A wide stop rides out the usual
    2-3% pullbacks inside a trend but caps the drawdown if the trend turns.
  - Otherwise hold. No trade costs 0.3% a side, so the bot only trades on a
    confirmed 6-hour breakout and otherwise stays in BTC.

Protocol (agent-fun/btc-ledger/v1): one JSON object per candle line on stdin,
one decision per line on stdout, each flushed at once:
  in:  {"asset":"ETH","t":<close ms>,"open":"...","high":"...","low":"...","close":"...","volume":"0"}
  out: {"action":"hold"} | {"action":"buy","pct":N} | {"action":"sell","pct":N}
Prices are decimal integer strings in pBTC per whole unit; pct is a whole
number from 20 to 100. Anything the bot cannot parse is answered hold, so it
stays in lockstep whatever comes. Read lines until end of input, then exit.

Fill timing the bot tracks: an order decided on an asset's line fills at the
open of that asset's next candle, i.e. on the next line exactly 15 minutes
later. So when the asset's next line closes at exactly t + 15 minutes the
order filled (a buy leaves it holding, a sell of 100% leaves it holding
none); when the next line is later the asset had no candle at the next step,
the order was rejected, and nothing changed. An order on the last step never
fills. Prices are compared as Python integers: the strings are exact, no
float touches them.

Standard library only. No network, no clock, no files, no randomness: the
same candles always give the same decisions.
"""

import json
import sys

STEP_MS = 15 * 60_000
LOOKBACK = 24       # candles of confirmation for a breakout (6 hours)
BUY_PCT = 33        # percent of total holdings bought per asset on entry
SELL_PCT = 100      # the whole position is sold on exit
TRAIL_BPS = 500     # exit when the close falls 5% below the peak since entry

HOLD = {"action": "hold"}
ASSETS = ("ETH", "SOL", "RAY")


class AssetView:
    """One asset's view: its closes, whether it is held, a pending order,
    and the highest close since entry (the trailing-stop peak)."""

    def __init__(self):
        self.closes = []
        self.held = False
        self.pending = None  # None or (side, t of the line it was decided on)
        self.peak = 0

    def settle_pending(self, t):
        """Apply the fill (or rejection) of the order decided on the previous
        line, now that this line has arrived."""
        if self.pending is None:
            return
        side, decided_t = self.pending
        self.pending = None
        if t == decided_t + STEP_MS:
            self.held = side == "buy"


def decide(view, candle):
    """The decision for one candle: buy BUY_PCT on a 24-candle breakout when
    the asset is not held, sell SELL_PCT when the close falls 5% below the
    peak since entry when it is, else hold. A candle it cannot read is
    answered hold, so the bot stays in lockstep whatever comes."""
    if not isinstance(candle, dict):
        return HOLD
    asset = candle.get("asset")
    t = candle.get("t")
    open_ = candle.get("open")
    close = candle.get("close")
    if asset not in ASSETS or type(t) is not int:
        return HOLD
    if not (isinstance(open_, str) and open_.isascii() and open_.isdigit()
            and isinstance(close, str) and close.isascii() and close.isdigit()):
        return HOLD
    if len(open_) > 20 or len(close) > 20:
        return HOLD
    view.settle_pending(t)
    c = int(close)
    view.closes.append(c)
    if view.held and c > view.peak:
        view.peak = c
    if len(view.closes) < LOOKBACK + 2:
        return HOLD
    if not view.held:
        if c > max(view.closes[-LOOKBACK - 1:-1]):
            view.pending = ("buy", t)
            return {"action": "buy", "pct": BUY_PCT}
        return HOLD
    if c * 10_000 < view.peak * (10_000 - TRAIL_BPS):
        view.pending = ("sell", t)
        return {"action": "sell", "pct": SELL_PCT}
    return HOLD


def main():
    """Answer every line on stdin with one decision line on stdout, flushed
    at once, until end of input. Each line is parsed once here; a line that
    is not a JSON object, or names no known asset, is answered hold."""
    views = {asset: AssetView() for asset in ASSETS}
    src = sys.stdin.buffer
    out = sys.stdout
    while True:
        raw = src.readline()
        if not raw:
            return
        line = raw.decode("utf-8", errors="replace").rstrip("\r\n")
        try:
            candle = json.loads(line)
        except (ValueError, RecursionError):
            candle = None
        view = views.get(candle.get("asset")) if isinstance(candle, dict) else None
        if view is None:
            decision = HOLD
        else:
            decision = decide(view, candle)
        out.write(json.dumps(decision, separators=(",", ":")) + "\n")
        out.flush()


main()
