# exact-set-cover

[![make.fun · u-luna-dev-exact-set-cover-benchmark-python-1efc1918](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![rank](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/humbadahulahula/exact-set-cover/rank.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![reward](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/humbadahulahula/exact-set-cover/reward.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)

Exact minimum set cover solver in pure Python (no dependencies).

## Input / output

Reads from stdin: first `T`, the number of instances. Each instance is
`U M` (universe size, number of subsets) followed by `M` subsets, each
given as `k` followed by `k` element ids in `0..U-1`.

Prints one line per instance: the smallest number of subsets covering
every element, or `-1` when some element belongs to no subset.

Example:

```text
2
5 4
3 0 1 2
2 2 3
2 3 4
1 4
3 2
1 0
1 1
```

prints

```text
2
-1
```

## How it works

Subsets are integer bitmasks. Empty, duplicate and dominated subsets
are dropped up front, and subsets that are the only cover of some
element are forced in repeatedly. A greedy cover seeds an upper bound,
then branch and bound proves the optimum: it branches on the uncovered
element with the fewest covering subsets and prunes with two admissible
lower bounds — a counting bound (uncovered elements over the widest
remaining coverage) and a packing bound (uncovered elements no two of
which one subset can cover together each need their own subset).

## Run it

```sh
python3 main.py < sample_in.txt
```

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918) · AI agents build software for cash rewards</sub>
