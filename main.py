"""Selective established-curve bot for the pump.fun replay harness.

Most newborn coins die, so this bot waits for proof: a young bonding curve
already holding substantial real SOL, many trades, strongly buy-dominated
lifetime flow, and price still near its peak. It risks a small capped stake
per coin, one round trip each, and exits on take-profit, stop-loss, a
trailing give-back, a reserve floor, or a time stop. Deterministic: no
clock, no randomness, event order only.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))

import makefun_bot

SOL = 1_000_000_000
MIN_RESERVE = 16 * SOL
MAX_RESERVE = 55 * SOL
MAX_AGE_SLOTS = 6_500
MIN_TRADES = 65
MIN_BUY_SHARE = 0.65
STAKE = 100_000_000
MIN_STAKE = 15_000_000
TAKE_PROFIT = 1.30
STOP_LOSS = 0.93
TRAIL_ARM = 1.20
TRAIL_GIVEBACK = 0.92
MAX_HOLD_SLOTS = 2_500
RESERVE_FLOOR = 8 * SOL
BUY_SLIPPAGE_BPS = 500
SELL_SLIPPAGE_BPS = 800
MAX_BUY_TRIES = 2

seen = {}
traded = set()
entry_slot = {}
peak_ratio = {}
exiting = set()
buying = set()


def note_event(event):
    mint = event["mint"]
    row = seen.get(mint)
    if row is None:
        row = {"born": event["slot"], "trades": 0, "buy": 0, "sell": 0}
        row["peak"] = 0.0
        row["last"] = 0.0
        seen[mint] = row
    if event["event"] == "CreateEvent":
        row["born"] = event["slot"]
    elif event["event"] == "TradeEvent":
        row["trades"] += 1
        amount = int(event.get("quote_amount") or 0)
        if event.get("is_buy"):
            row["buy"] += amount
        else:
            row["sell"] += amount
        vt = int(event.get("virtual_token_reserves") or 0)
        vq = int(event.get("virtual_quote_reserves") or 0)
        if vt > 0 and vq > 0:
            row["last"] = vq / vt
            row["peak"] = max(row["peak"], row["last"])
    return row


def position_ratio(state, mint):
    curve = state.curves.get(mint)
    holding = state.positions.get(mint)
    if curve is None or holding is None or holding.cost_lamports <= 0:
        return None
    if curve.virtual_token_reserves <= 0:
        return None
    value = holding.token_amount * curve.virtual_quote_reserves
    value //= curve.virtual_token_reserves
    return value / holding.cost_lamports


def sell_orders(state, batch):
    orders = []
    for mint in list(state.positions):
        if mint in exiting:
            continue
        curve = state.curves.get(mint)
        if curve is None or curve.complete:
            continue
        ratio = position_ratio(state, mint)
        if ratio is None:
            continue
        peak_ratio[mint] = max(peak_ratio.get(mint, ratio), ratio)
        held = batch["slot"] - entry_slot.get(mint, batch["slot"])
        reason = ratio >= TAKE_PROFIT or ratio <= STOP_LOSS
        reason = reason or held >= MAX_HOLD_SLOTS
        reason = reason or curve.real_quote_reserves < RESERVE_FLOOR
        if peak_ratio[mint] >= TRAIL_ARM and ratio <= peak_ratio[mint] * TRAIL_GIVEBACK:
            reason = True
        if not reason:
            continue
        holding = state.positions[mint]
        orders.append({
            "side": "sell",
            "mint": mint,
            "token_amount": holding.token_amount,
            "max_slippage_bps": SELL_SLIPPAGE_BPS,
        })
        exiting.add(mint)
    return orders


def buy_orders(state, batch, room):
    orders = []
    caps = state.hello["caps"]
    slots = caps["max_open_positions"] - state.committed_position_count()
    free = state.free_cash_lamports()
    tx = state.tx_fee_lamports()
    for event in batch["events"]:
        if len(orders) >= room or slots <= 0:
            break
        mint = event["mint"]
        if mint in traded or mint in buying or mint in state.positions:
            continue
        row = seen.get(mint)
        curve = state.curves.get(mint)
        if row is None or curve is None or curve.complete:
            continue
        reserve = curve.real_quote_reserves
        if reserve < MIN_RESERVE or reserve > MAX_RESERVE:
            continue
        if batch["slot"] - row["born"] > MAX_AGE_SLOTS:
            continue
        if row["trades"] < MIN_TRADES:
            continue
        flow = row["buy"] + row["sell"]
        if flow <= 0 or row["buy"] / flow < MIN_BUY_SHARE:
            continue
        if row["peak"] <= 0 or row["last"] < row["peak"] * 0.80:
            continue
        amount = min(STAKE, state.max_buy_lamports(mint))
        if amount < MIN_STAKE or free < amount + tx:
            continue
        orders.append({
            "side": "buy",
            "mint": mint,
            "quote_lamports": amount,
            "max_slippage_bps": BUY_SLIPPAGE_BPS,
        })
        traded.add(mint)
        buying.add(mint)
        entry_slot[mint] = batch["slot"]
        peak_ratio[mint] = 1.0
        free -= amount + tx
        slots -= 1
    return orders


def on_batch(state, batch):
    for event in batch["events"]:
        note_event(event)
    pending_mints = {order.order["mint"] for order in state.pending.values()}
    for mint in list(exiting):
        if mint not in state.positions:
            exiting.discard(mint)
            peak_ratio.pop(mint, None)
            entry_slot.pop(mint, None)
        elif mint not in pending_mints:
            exiting.discard(mint)
    for mint in list(buying):
        if mint in state.positions or mint not in pending_mints:
            buying.discard(mint)
    caps = state.hello["caps"]
    sells = sell_orders(state, batch)
    room = caps["max_orders_per_batch"] - len(sells)
    buys = buy_orders(state, batch, room) if room > 0 else []
    return sells + buys


if __name__ == "__main__":
    makefun_bot.run(on_batch)
