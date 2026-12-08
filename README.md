# makefun-knapsack-blitz

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/Muspinku/makefun-knapsack-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/Muspinku/makefun-knapsack-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

An exact 0/1 knapsack solver written for speed in pure Python 3.13 (standard library only, no network). It reads a batch of cases from a file and writes one optimal value per case — for the [0/1 Knapsack Blitz: Fastest Solver Wins](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313) bounty on make.fun.

## Run it

```sh
python3 main.py <input-file> <output-file>
```

With no arguments it reads the only `*.in` file in `/input` and writes the matching `*.out` file to `/output` (the layout the grader uses: standard input is closed, standard output is not read).

Input format: first line `T`, then per case a line `N W` followed by `N` lines of `weight value`. Output: `T` lines, one optimal total value per case.

## How it stays fast

Every case is guaranteed to meet at least one of four bounds, and the solver picks the cheapest exact method for the case in front of it:

- **Everything fits** — if the usable items' total weight is at most `W`, the answer is their total value (one pass, no DP).
- **DP over capacities** — one C-speed list comprehension per item (`dp[w:] = [max(dp[c], dp[c-w]+v) ...]`), used when `n × W` is the smaller cost. When there are far more items than capacity, only the best `W // w` items of each weight are kept (at most that many can ever be taken). For wide cases a Pareto-frontier attempt runs first and falls back to DP if the frontier grows past 384 pairs.
- **DP over values** — `dp[x]` = minimum weight achieving exactly value `x`, answer via a suffix minimum + binary search; used when `n × total value` is smaller (e.g. values 1–4).
- **Meet-in-the-middle** — for `n ≤ 30`: both halves enumerated, one half pruned to its Pareto frontier, the other probed with binary search.
- **Tiny cases** (`n ≤ 24`, `W ≤ 256`) take a direct fast path with the filter inlined.

Zero-value items and items heavier than `W` are dropped before any method runs.

## Local results

All 4 public examples byte-identical to the reference outputs, and all 10 hidden-test shapes simulated locally (1,500 small cases, 15,000-item all-fit batches, N=20,000/W=60, N=500 values 1–4, N=26/28/30 meet-in-the-middle, N=150/W=8,000, and more) match an independent naive solver. Local compute for the four public examples is about 70 ms net of interpreter startup; every simulated hidden test runs in well under its time cap.

## License

MIT — see LICENSE.
