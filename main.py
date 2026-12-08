#!/usr/bin/env python3
"""0/1 Knapsack Blitz solver — exact, fastest-per-case method selection.

Reads /input/<id>.in, writes /output/<id>.out (file I/O, not stdin/stdout).
Python 3.13 stdlib only. For local runs:  python3 main.py [input] [output]

Per case the solver:
  1. keeps only usable items (weight <= W) with value > 0,
  2. if every usable item fits (total weight <= W) answers their total value,
  3. otherwise picks the cheapest exact method the case's bound allows:
       - DP over capacities  (cost ~ n * W), with a top-k-per-weight cut when
         there are far more items than capacity, and a Pareto-frontier attempt
         (aborted to DP if the frontier grows past 384 pairs) for wide cases
       - DP over values     (cost ~ n * total value)
       - meet-in-the-middle (cost ~ 2 ** (n / 2)), for n <= 30
       - Pareto frontier     (fallback; guaranteed bounds make it unreachable)
"""

import os
import sys
from bisect import bisect_right
from itertools import accumulate

INF = 1 << 62
FRONTIER_ABORT = 384


def dp_capacity(items, W):
    """Max value with weight <= W. dp[c] = best value using capacity c."""
    dp = [0] * (W + 1)
    for w, v in items:
        # RHS is evaluated before the assignment, so dp on the right is the
        # previous row. One list comprehension per item (C-speed loop).
        dp[w:] = [a if a >= (c := b + v) else c
                  for a, b in zip(dp[w:], dp)]
    return dp[W]


def dp_value(items, W, total_v):
    """dp[x] = min weight achieving exactly value x; answer via suffix-min."""
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    for w, v in items:
        dp[v:] = [a if a <= (c := b + w) else c
                  for a, b in zip(dp[v:], dp)]
    # suffix minimum: suff[x] = min weight to reach value >= x (non-decreasing)
    suff = list(accumulate(reversed(dp), min))[::-1]
    return bisect_right(suff, W) - 1


def topk_by_weight(items, W):
    """At most W//w items of weight w can ever be taken: keep the best ones.

    Safe: any feasible solution holds <= W//w items of weight w, and swapping
    them for the highest-valued ones of that weight never hurts.
    """
    by = {}
    for w, v in items:
        if w in by:
            by[w].append(v)
        else:
            by[w] = [v]
    out = []
    for w, vs in by.items():
        k = W // w
        if len(vs) > 1:
            vs.sort(reverse=True)
        if len(vs) > k:
            vs = vs[:k]
        out.extend((w, v) for v in vs)
    return out


def frontier_or_none(items, W):
    """Sparse exact DP. Returns the answer, or None if the frontier outgrows
    FRONTIER_ABORT (caller then falls back to DP over capacities)."""
    fr = [(0, 0)]
    for w, v in items:
        cand = [(ww + w, vv + v) for ww, vv in fr if ww + w <= W]
        merged = []
        i = j = 0
        n1, n2 = len(fr), len(cand)
        while i < n1 or j < n2:
            if j == n2 or (i < n1 and fr[i][0] <= cand[j][0]):
                p = fr[i]
                i += 1
            else:
                p = cand[j]
                j += 1
            if merged and merged[-1][0] == p[0]:
                if p[1] > merged[-1][1]:
                    merged[-1] = p
            elif not merged or p[1] > merged[-1][1]:
                merged.append(p)
        fr = merged
        if len(fr) > FRONTIER_ABORT:
            return None
    return fr[-1][1] if fr else 0


def meet_in_middle(items, W):
    """Exact meet-in-the-middle for n <= 30."""
    h = len(items) // 2
    left, right = items[:h], items[h:]

    def subsets(part):
        res = [(0, 0)]
        for w, v in part:
            res += [(w + ww, v + vv) for ww, vv in res]
        return res

    a = [p for p in subsets(left) if p[0] <= W]
    a.sort()
    aw, av = [], []
    best = -1
    for w, v in a:  # keep Pareto-optimal (weight asc, value strictly up)
        if v > best:
            best = v
            aw.append(w)
            av.append(v)
    ans = 0
    br = bisect_right
    for w, v in [p for p in subsets(right) if p[0] <= W]:
        i = br(aw, W - w) - 1
        if i >= 0:
            tot = v + av[i]
            if tot > ans:
                ans = tot
    return ans


def dp_capacity_raw(items, W):
    """DP over capacities with the usable/value>0 filter inline.

    Fast path for tiny cases (n <= 24, W <= 256): avoids building the
    filtered list and the sums/method selection in solve_case.
    """
    dp = [0] * (W + 1)
    for w, v in items:
        if w > W or v == 0:
            continue
        dp[w:] = [a if a >= (c := b + v) else c
                  for a, b in zip(dp[w:], dp)]
    return dp[W]


def solve_case(items, W):
    """items: list of (weight, value) raw; returns optimal total value."""
    if len(items) <= 24 and W <= 256:
        return dp_capacity_raw(items, W)
    usable = []
    sum_w = 0
    sum_v = 0
    for w, v in items:
        if w <= W and v > 0:
            usable.append((w, v))
            sum_w += w
            sum_v += v
    n = len(usable)
    if n == 0 or W == 0:
        return 0
    if sum_w <= W:  # bound (4): everything fits
        return sum_v

    cap_cost = n * W
    val_cost = n * sum_v
    if n <= 30:
        mitm_cost = (1 << (n // 2 + 1)) * 24
        if mitm_cost < cap_cost and mitm_cost < val_cost:
            return meet_in_middle(usable, W)
    if cap_cost <= val_cost:
        if cap_cost > 4_000_000 and val_cost <= 4_000_000:
            return dp_value(usable, W, sum_v)
        if n > 1000 and W < n:
            usable = topk_by_weight(usable, W)
            n = len(usable)
        if W >= 1000 and n >= 40:
            ans = frontier_or_none(usable, W)
            if ans is not None:
                return ans
        return dp_capacity(usable, W)
    if val_cost <= 4_000_000:
        return dp_value(usable, W, sum_v)
    if cap_cost <= 4_000_000:
        return dp_capacity(usable, W)
    # Guaranteed bounds make this unreachable; exact fallback regardless.
    if n <= 34:
        return meet_in_middle(usable, W)
    ans = frontier_or_none(usable, W)
    return dp_capacity(usable, W) if ans is None else ans


def main(argv):
    if len(argv) >= 3:
        in_path, out_path = argv[1], argv[2]
    else:
        in_dir = argv[1] if len(argv) >= 2 else "/input"
        names = [f for f in os.listdir(in_dir) if f.endswith(".in")]
        names.sort()
        in_path = os.path.join(in_dir, names[0])
        out_dir = "/output"
        os.makedirs(out_dir, exist_ok=True)
        out_path = os.path.join(out_dir, names[0][:-3] + ".out")

    with open(in_path, "rb") as f:
        nums = list(map(int, f.read().split()))

    pos = 0
    t = nums[pos]
    pos += 1
    out = []
    for _ in range(t):
        n_raw = nums[pos]
        W = nums[pos + 1]
        pos += 2
        it = iter(nums[pos:pos + 2 * n_raw])
        items = list(zip(it, it))
        pos += 2 * n_raw
        out.append(str(solve_case(items, W)))

    with open(out_path, "w") as f:
        f.write("\n".join(out))
        f.write("\n")


if __name__ == "__main__":
    main(sys.argv)
