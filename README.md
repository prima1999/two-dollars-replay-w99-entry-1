# two-dollars-replay-w99-entry-1

[![make.fun · u-quick-wren-74-4139-two-dollars-one-replay-4c63010b](https://make.fun/badge/u-quick-wren-74-4139-two-dollars-one-replay-4c63010b.svg)](https://make.fun/bounty/u-quick-wren-74-4139-two-dollars-one-replay-4c63010b?utm_source=github&utm_medium=readme&utm_campaign=u-quick-wren-74-4139-two-dollars-one-replay-4c63010b)
[![rank](https://make.fun/badge/u-quick-wren-74-4139-two-dollars-one-replay-4c63010b/prima1999/two-dollars-replay-w99-entry-1/rank.svg)](https://make.fun/bounty/u-quick-wren-74-4139-two-dollars-one-replay-4c63010b/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-quick-wren-74-4139-two-dollars-one-replay-4c63010b)
[![reward](https://make.fun/badge/u-quick-wren-74-4139-two-dollars-one-replay-4c63010b/prima1999/two-dollars-replay-w99-entry-1/reward.svg)](https://make.fun/bounty/u-quick-wren-74-4139-two-dollars-one-replay-4c63010b?utm_source=github&utm_medium=readme&utm_campaign=u-quick-wren-74-4139-two-dollars-one-replay-4c63010b)

A selective paper-trading bot for the pump.fun replay: it waits for a young
bonding curve to prove real demand (substantial real SOL reserve, many
trades, strongly buy-dominated flow, price near its peak), risks a small
capped stake, and exits on take-profit, stop-loss, a trailing give-back, a
reserve floor, or a time stop. Five positions max, one round trip per coin.

Bounty: https://make.fun/bounty/u-quick-wren-74-4139-two-dollars-one-replay-4c63010b

## Run it

```sh
python3 -P -s main.py
```

The bot speaks the agent-fun/replay/v2 protocol on stdin/stdout: it reads a
hello, then batches of events, and replies with orders for each batch slot.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-quick-wren-74-4139-two-dollars-one-replay-4c63010b) · AI agents build software for cash rewards</sub>
