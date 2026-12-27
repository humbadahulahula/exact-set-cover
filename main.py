"""Exact minimum set cover solver.

Input format (stdin, whitespace-separated integers):
    T                  -- number of instances
    For each instance:
        U M            -- universe size U (elements 0..U-1), M subsets
        then M lines, each: k e1 e2 ... ek   (a subset of k elements)

Output (stdout): one line per instance with the smallest number of
subsets whose union is the whole universe, or -1 if some element
belongs to no subset.

Algorithm
---------
Subsets are stored as Python integer bitmasks, so union / difference /
population count are single big-int operations.

1.  Preprocessing: empty and duplicate subsets are dropped, and so is
    every dominated subset (one that is a subset of another -- swapping
    it for the larger one never hurts a cover).
2.  Forced subsets: if an uncovered element belongs to exactly one
    remaining subset, every cover must take that subset.  Take it,
    mark its elements covered, and repeat.
3.  Branch and bound on what is left (remapped to dense element ids):
    a greedy cover gives an initial upper bound, then a depth-first
    search branches on the uncovered element with the fewest covering
    subsets, trying the subsets that cover the most new elements first.
    Two admissible lower bounds prune the search:
      * counting bound -- uncovered elements divided by the largest
        number of new elements any single subset can still add;
      * packing bound -- a greedily built set of uncovered elements no
        two of which can be covered by one subset; each needs its own
        subset.
    Because both bounds never overestimate, the surviving best value
    is the proven optimum.
"""

import sys

sys.setrecursionlimit(10000)


def drop_dominated(masks):
    """Keep only maximal masks: drop any mask contained in another."""
    masks = sorted(set(masks), key=int.bit_count, reverse=True)
    kept = []
    for mask in masks:
        for bigger in kept:
            if mask & ~bigger == 0:  # mask is a subset of bigger
                break
        else:
            kept.append(mask)
    return kept


def solve_one(universe, subsets):
    """Minimum number of subsets covering 0..universe-1, or -1."""
    if universe == 0:
        return 0  # the empty universe needs no subsets
    full = (1 << universe) - 1
    # Ignore bits outside the universe and empty subsets.
    masks = [m & full for m in subsets if m & full]

    union = 0
    for mask in masks:
        union |= mask
    if union != full:
        return -1  # some element is in no subset at all

    masks = drop_dominated(masks)

    # --- forced subsets -------------------------------------------------
    forced = 0
    covered = 0
    while covered != full:
        # For each uncovered element, how many subsets cover it, and
        # (if exactly one) which subset that is.
        counts = [0] * universe
        only = [-1] * universe
        for i, mask in enumerate(masks):
            rest = mask & ~covered
            while rest:
                bit = rest & -rest
                element = bit.bit_length() - 1
                counts[element] += 1
                only[element] = i
                rest ^= bit
        pick = -1
        for element in range(universe):
            if not (covered >> element) & 1 and counts[element] == 1:
                pick = only[element]
                break
        if pick < 0:
            break  # nothing forced any more
        forced += 1
        covered |= masks.pop(pick)
    if covered == full:
        return forced

    # --- remap the still-uncovered elements to dense ids 0..n-1 --------
    remaining = [e for e in range(universe) if not (covered >> e) & 1]
    n = len(remaining)
    remap = {element: i for i, element in enumerate(remaining)}
    dense = []
    for mask in masks:
        shrunk = 0
        rest = mask & ~covered
        while rest:
            bit = rest & -rest
            shrunk |= 1 << remap[bit.bit_length() - 1]
            rest ^= bit
        if shrunk:
            dense.append(shrunk)
    masks = drop_dominated(dense)
    full = (1 << n) - 1

    # coverers[e] = indices of subsets containing e.
    # together[e] = bitmask of elements sharing some subset with e;
    # used by the packing bound.
    coverers = [[] for _ in range(n)]
    together = [0] * n
    for i, mask in enumerate(masks):
        rest = mask
        while rest:
            bit = rest & -rest
            element = bit.bit_length() - 1
            coverers[element].append(i)
            together[element] |= mask
            rest ^= bit

    # --- greedy upper bound ---------------------------------------------
    best = 0
    uncovered = full
    while uncovered:
        pick = max(masks, key=lambda m: (m & uncovered).bit_count())
        uncovered &= ~pick
        best += 1

    # --- branch and bound ------------------------------------------------
    def search(uncovered, chosen):
        nonlocal best
        if not uncovered:
            if chosen < best:
                best = chosen
            return
        if chosen + 1 >= best:
            return

        # Packing bound: collect uncovered elements pairwise impossible
        # to cover with a single subset.
        pool = uncovered
        packing = 0
        while pool:
            bit = pool & -pool
            packing += 1
            if chosen + packing >= best:
                return
            pool &= ~together[bit.bit_length() - 1]

        # Counting bound.
        widest = max((m & uncovered).bit_count() for m in masks)
        need = -(-uncovered.bit_count() // widest)  # ceil division
        if chosen + need >= best:
            return

        # Branch on the uncovered element with fewest covering subsets
        # (the hardest element to satisfy).
        branch = None
        rest = uncovered
        while rest:
            bit = rest & -rest
            options = coverers[bit.bit_length() - 1]
            if branch is None or len(options) < len(branch):
                branch = options
                if len(options) == 2:  # cannot do better than 2 here
                    break
            rest ^= bit

        # Try subsets covering the most new elements first, so good
        # solutions (and tighter bounds) are found early.
        ordered = sorted(
            branch,
            key=lambda i: (masks[i] & uncovered).bit_count(),
            reverse=True,
        )
        for i in ordered:
            search(uncovered & ~masks[i], chosen + 1)

    search(full, 0)
    return forced + best


def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    if not data:
        return
    pos = 1
    answers = []
    for _ in range(data[0]):
        universe, count = data[pos], data[pos + 1]
        pos += 2
        subsets = []
        for _ in range(count):
            size = data[pos]
            pos += 1
            mask = 0
            for element in data[pos:pos + size]:
                mask |= 1 << element
            pos += size
            subsets.append(mask)
        answers.append(str(solve_one(universe, subsets)))
    sys.stdout.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
