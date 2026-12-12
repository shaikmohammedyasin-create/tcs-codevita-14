# Problem A: ShareMarket Magic

## Overview
Simulate a single-stock limit order book supporting limit orders, market orders, cancellations, in-place or re-queued modifications, nested state rollbacks, and delayed cash settlement across discrete ticks. After all commands execute, output the total seller turnover (net of basis-point fees) and a weighted wealth digest modulo `998244353`.

## Approach & Data Structures
- **Order Book (`buy_h`, `sell_h`, `active`):** Two `heapq` priority queues (`(-price, seq, oid)` for buys and `(price, seq, oid)` for sells) enforce price-time priority, paired with an `active` dictionary for $O(1)$ lookups and lazy deletion using monotonic sequence IDs (`next_seq`).
- **Undo-Log Rollback (`undo`, `saves`):** Instead of copying the entire market state on every `Save`, mutations append compact inverse operations to an `undo` stack and `Save` pushes stack checkpoints; `Rollback` replays inverse deltas back to the latest checkpoint while preserving global `next_oid`.
- **Delayed Settlement (`pending`):** Trades credit/debit `pending` buckets keyed by due tick (`tick + 1 + sett`) and transfer settled amounts into `cash` only when `Tick` reaches that tick.

## Edge Cases Handled
- **Global Order IDs:** Limit order IDs are never rolled back or reused after `Rollback`.
- **No Self-Trade:** Opposite-side waiting orders from the same trader are cancelled without trading or changing `last_price`, only when price-compatible.
- **In-Place vs. Re-Placed `Change`:** Quantity reductions at the same price preserve queue position (`seq`), whereas price changes or quantity increases re-enter matching with the same `orderId`.
- **Unsettled & Negative Wealth:** Only settled `cash` contributes to the digest, and negative wealth values wrap cleanly into `[0, 998244352]`.

## Complexity
- **Time Complexity:** $O(N \log N)$ across $N$ commands ($N \le 100$), with $O(1)$ amortized per mutation/undo step.
- **Space Complexity:** $O(N + T)$ for $T$ traders ($T \le 30$) and undo records.

## How to Run
```bash
python3 sharemarket_magic.py < input.txt
```
