import heapq
import sys


def main():
    raw = sys.stdin.buffer.read().split()
    if not raw:
        return

    data = list(map(int, raw))
    MOD = 998244353
    heappush = heapq.heappush
    heappop = heapq.heappop

    n = data[0]
    t = data[1]
    last_price = data[2]
    bps = data[3]
    sett = data[4]

    cash = [0] + data[5 : 5 + t]
    shares = [0] * (t + 1)
    turnover = 0
    tick = 0
    next_oid = 1
    next_seq = 1

    active = {}
    buy_h = []
    sell_h = []
    pending = {}
    undo = []
    saves = []
    undo_append = undo.append
    undo_pop = undo.pop

    def match(tr, side, lpx, qty, is_limit):
        nonlocal last_price, turnover
        opp_h = sell_h if side == 0 else buy_h
        due = tick + 1 + sett
        has_save = bool(saves)

        while qty > 0 and opp_h:
            _, seq, oid = opp_h[0]
            best = active.get(oid)
            if best is None or best[4] != seq:
                heappop(opp_h)
                continue

            bpx = best[2]
            if is_limit:
                if side == 0:
                    if bpx > lpx:
                        break
                elif bpx < lpx:
                    break

            btr = best[0]
            if btr == tr:
                heappop(opp_h)
                del active[oid]
                if has_save:
                    undo_append((2, oid, best))
                continue

            bqty = best[3]
            tq = qty if qty < bqty else bqty
            val = bpx * tq
            net = val - (val * bps) // 10000

            if side == 0:
                buyer, seller = tr, btr
            else:
                buyer, seller = btr, tr

            shares[buyer] += tq
            shares[seller] -= tq

            bkt = pending.get(due)
            if bkt is None:
                pending[due] = {buyer: -val, seller: net}
            else:
                bkt[buyer] = bkt.get(buyer, 0) - val
                bkt[seller] = bkt.get(seller, 0) + net

            old_lp = last_price
            turnover += net
            last_price = bpx

            if has_save:
                undo_append((4, buyer, seller, tq, due, val, net, old_lp))

            qty -= tq
            if tq == bqty:
                heappop(opp_h)
                del active[oid]
                if has_save:
                    undo_append((2, oid, best))
            else:
                if has_save:
                    undo_append((3, oid, bqty))
                best[3] = bqty - tq

        return qty

    def place_limit(tr, side, px, qty, oid):
        nonlocal next_seq
        rem = match(tr, side, px, qty, True)
        if rem > 0:
            seq = next_seq
            next_seq += 1
            active[oid] = [tr, side, px, rem, seq]
            if side == 0:
                heappush(buy_h, (-px, seq, oid))
            else:
                heappush(sell_h, (px, seq, oid))
            if saves:
                undo_append((1, oid))

    idx = 5 + t
    for _ in range(n):
        cmd = data[idx]
        idx += 1

        if cmd == 1:
            oid = next_oid
            next_oid += 1
            place_limit(data[idx], data[idx + 1], data[idx + 2], data[idx + 3], oid)
            idx += 4

        elif cmd == 2:
            match(data[idx], data[idx + 1], 0, data[idx + 2], False)
            idx += 3

        elif cmd == 3:
            oid = data[idx]
            idx += 1
            o = active.pop(oid, None)
            if o is not None and saves:
                undo_append((2, oid, o))

        elif cmd == 4:
            oid = data[idx]
            npx = data[idx + 1]
            nqty = data[idx + 2]
            idx += 3
            o = active.get(oid)
            if o is None:
                continue
            if npx == o[2] and nqty <= o[3]:
                if nqty == o[3]:
                    continue
                if nqty <= 0:
                    del active[oid]
                    if saves:
                        undo_append((2, oid, o))
                else:
                    if saves:
                        undo_append((3, oid, o[3]))
                    o[3] = nqty
            else:
                del active[oid]
                if saves:
                    undo_append((2, oid, o))
                place_limit(o[0], o[1], npx, nqty, oid)

        elif cmd == 5:
            saves.append(len(undo))

        elif cmd == 6:
            if not saves:
                continue
            cut = saves.pop()
            while len(undo) > cut:
                op = undo_pop()
                tag = op[0]
                if tag == 1:
                    del active[op[1]]
                elif tag == 2:
                    _, oid, o = op
                    active[oid] = o
                    if o[1] == 0:
                        heappush(buy_h, (-o[2], o[4], oid))
                    else:
                        heappush(sell_h, (o[2], o[4], oid))
                elif tag == 3:
                    active[op[1]][3] = op[2]
                elif tag == 4:
                    _, b, s, tq, due, val, net, old_lp = op
                    shares[b] -= tq
                    shares[s] += tq
                    bkt = pending.get(due)
                    if bkt is None:
                        pending[due] = {b: val, s: -net}
                    else:
                        nb = bkt.get(b, 0) + val
                        if nb:
                            bkt[b] = nb
                        else:
                            bkt.pop(b, None)
                        ns = bkt.get(s, 0) - net
                        if ns:
                            bkt[s] = ns
                        else:
                            bkt.pop(s, None)
                        if not bkt:
                            pending.pop(due, None)
                    turnover -= net
                    last_price = old_lp
                else:
                    settled = op[1]
                    if settled:
                        for tr, amt in settled.items():
                            cash[tr] -= amt
                        pending[tick] = settled
                    tick -= 1

        elif cmd == 7:
            tick += 1
            settled = pending.pop(tick, None)
            if settled:
                for tr, amt in settled.items():
                    cash[tr] += amt
            if saves:
                undo_append((5, settled))

    digest = 0
    for i in range(1, t + 1):
        digest = (digest + i * ((cash[i] + shares[i] * last_price) % MOD)) % MOD

    sys.stdout.write(f"{turnover} {digest}")


if __name__ == "__main__":
    main()