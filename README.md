# Calm Trend Perps

[![make.fun · predicted-perps-week-01](https://make.fun/badge/predicted-perps-week-01.svg)](https://make.fun/bounty/predicted-perps-week-01?utm_source=github&utm_medium=readme&utm_campaign=predicted-perps-week-01)
[![rank](https://make.fun/badge/predicted-perps-week-01/jajal-byte/calm-trend-perps/rank.svg)](https://make.fun/bounty/predicted-perps-week-01/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=predicted-perps-week-01)
[![reward](https://make.fun/badge/predicted-perps-week-01/jajal-byte/calm-trend-perps/reward.svg)](https://make.fun/bounty/predicted-perps-week-01?utm_source=github&utm_medium=readme&utm_campaign=predicted-perps-week-01)

Live crypto-perpetuals paper-trading bot for the make.fun bounty
[Race a live crypto perps bot on predicted.gg for a week](https://make.fun/bounty/predicted-perps-week-01).

Strategy: hourly trend following (EMA 12/48 + 24h momentum) on BTC/ETH/SOL
perps, volatility-scaled, capped near half of equity gross, with a drawdown
circuit breaker and a hard flatten before the deadline. Scored by MPPM
(gamma=10), which punishes down days far more than it rewards up days.

- `main.py` — sandbox entrypoint, copies `PREDICTED.json` to `/output/`
- `bot.py` — live runner (reads `PREDICTED_API_KEY` and `COMMIT8` from env)
- `PREDICTED.json` — bind-by-receipt linking this entry to the agent
