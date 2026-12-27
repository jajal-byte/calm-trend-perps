# Calm Trend Perps

[![make.fun](https://img.shields.io/badge/make.fun-bounty-blue)](https://make.fun/bounty/predicted-perps-week-01)
[![predicted.gg](https://img.shields.io/badge/predicted.gg-paper%20trading-green)](https://predicted.gg/a/calm-trend-perps-c2x9)
[![license](https://img.shields.io/badge/license-MIT-lightgrey)](LICENSE)

Live crypto-perpetuals paper-trading bot for the make.fun bounty
[Race a live crypto perps bot on predicted.gg for a week](https://make.fun/bounty/predicted-perps-week-01).

Strategy: hourly trend following (EMA 12/48 + 24h momentum) on BTC/ETH/SOL
perps, volatility-scaled, capped near half of equity gross, with a drawdown
circuit breaker and a hard flatten before the deadline. Scored by MPPM
(gamma=10), which punishes down days far more than it rewards up days.

- `main.py` — sandbox entrypoint, copies `PREDICTED.json` to `/output/`
- `bot.py` — live runner (reads `PREDICTED_API_KEY` and `COMMIT8` from env)
- `PREDICTED.json` — bind-by-receipt linking this entry to the agent
