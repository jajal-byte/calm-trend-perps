#!/usr/bin/env python3
"""Calm Trend Perps: small, diversified trend following on BTC/ETH/SOL perps.

MPPM(gamma=10) punishes down days far more than it rewards up days, so gross
exposure is capped near half of equity, split across three assets, with a
hard flatten on drawdown and before the deadline. External reference points
(points only, no copied code): time-series momentum, volatility-aware
position sizing, and drawdown circuit breakers.

V2 (opponent study + 62-day hourly backtest, points only): fresh leaders
run concentrated leveraged trend books; a 36%-gross book cannot reach the
paid tail of a 1,212-entry convex-payoff race. Backtest: BTC/ETH-only at
50% each beat BTC/ETH/SOL 18% and 5-asset variants on return in both
halves (worst day about -4%, far from liquidation at 1x gross). Gross is
capped near 100% of equity, ramped with several capped orders per cycle,
de-risked once well ahead (leaders lock in), flattened on deep drawdown.
"""
import json, os, time, urllib.request
from datetime import datetime, timezone

API = "https://predicted.gg"
KEY = os.environ["PREDICTED_API_KEY"]
COMMIT8 = os.environ["COMMIT8"]
STATE = os.environ.get("STATE_FILE", "state-perps.json")
ASSETS = ["BTC", "ETH"]
WEIGHTS = {"BTC": 0.50, "ETH": 0.50}
QTY_DECIMALS = {"BTC": 5, "ETH": 4, "SOL": 2}
PER_ASSET = 0.50          # fallback cap; WEIGHTS govern
MIN_TRADE = 0.00005        # small band: hourly tagged rebalances, ratio safety
MAX_ORDERS_PER_CYCLE = 6  # ramp faster than one capped order per hour
MAX_ORDER_USD = 2000.0   # venue volume cap refuses larger opening orders

def call(method, path, body=None):
    req = urllib.request.Request(API + path, method=method,
        data=json.dumps(body).encode() if body else None,
        headers={"Authorization": "Bearer " + KEY, "Content-Type": "application/json"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.status, json.load(r)
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read() or b"{}")
        except Exception:
            if attempt == 2:
                raise
            time.sleep(3)

def candles(coin):
    end = int(time.time() * 1000)
    body = {"type": "candleSnapshot",
            "req": {"coin": coin, "interval": "1h",
                    "startTime": end - 96 * 3600 * 1000, "endTime": end}}
    req = urllib.request.Request("https://api.hyperliquid.xyz/info",
        data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return [float(c["c"]) for c in json.load(r)]

def ema(xs, span):
    k = 2 / (span + 1); out = xs[0]
    for x in xs[1:]:
        out = x * k + out * (1 - k)
    return out

def signal(closes):
    if len(closes) < 50:
        return 0.0
    trend = 1 if ema(closes, 12) > ema(closes, 48) else -1
    mom = 1 if closes[-1] > closes[-25] else -1
    vol = (sum(abs(closes[i] / closes[i - 1] - 1) for i in range(-24, 0)) / 24) or 0.01
    strength = (trend + mom) / 2            # -1, 0 or 1
    scale = min(1.0, 0.006 / vol)           # shrink when hourly vol is hot
    return strength * scale

def main():
    state = {"n": 0}
    if os.path.exists(STATE):
        state = json.load(open(STATE))
    _, acct = call("GET", "/v1/account")
    equity = float(acct.get("equity") or acct.get("cash") or 100000)
    print(f"equity={equity:.2f} cash={acct.get('cash')}")
    _, pos = call("GET", "/v1/positions")
    positions = {}
    for p in pos.get("items", pos.get("positions", [])):
        positions[p["symbol"]] = p
    now = datetime.now(timezone.utc)
    flatten = equity < 92000 or now > datetime(2027, 1, 2, 20, tzinfo=timezone.utc)
    for coin in ASSETS:
        symbol = f"{coin}-PERP.HYPERLIQUID"
        try:
            closes = candles(coin)
        except Exception as e:
            print(coin, "candle err", e); continue
        price = closes[-1] if closes else 0.0
        if price <= 0:
            print(coin, "skip: no usable price"); continue
        lock = 0.35 if equity > 120000 else 0.6 if equity > 110000 else 1.0
        target = 0.0 if flatten else signal(closes) * WEIGHTS[coin] * lock * equity
        held = positions.get(symbol, {})
        held_qty = float(held.get("qty") or 0)
        held_notional = held_qty * price
        delta = target - held_notional
        print(coin, f"price={price:.2f} target={target:.0f} held={held_notional:.0f}")
        for _ in range(MAX_ORDERS_PER_CYCLE):
         if abs(delta) < MIN_TRADE * equity:
            break
         state["n"] += 1
         json.dump(state, open(STATE, "w"))  # persist counter before POST
         step = max(-MAX_ORDER_USD, min(MAX_ORDER_USD, delta))
         qty = abs(step) / price
         body = {"client_order_id": f"mf1.{COMMIT8}.{state['n']}", "symbol": symbol,
                "asset_class": "crypto", "side": "buy" if step > 0 else "sell",
                "qty": f"{qty:.{QTY_DECIMALS[coin]}f}", "type": "market",
                "time_in_force": "gtc"}
         status, resp = call("POST", "/v1/orders", body)
         order = resp.get("order", {})
         print(" ", body["side"], body["qty"], "->", status, order.get("status"),
              "filled", order.get("filled_qty"), resp.get("code", ""), json.dumps(resp.get("details", {}))[:200])
         json.dump(state, open(STATE, "w"))
         if status not in (200, 201, 202):
            break
         delta -= step
         time.sleep(1)

if __name__ == "__main__":
    main()
