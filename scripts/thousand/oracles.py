"""Build isolated, reproducible brute-force checks for selected courses."""
from itertools import combinations
import json
from pathlib import Path
from random import Random


ROOT = Path(__file__).resolve().parents[2]
CACHE = ROOT / ".cache/1000"
SEED = 20261212
EXTRA = 18


def segments(nums):
    for i in range(len(nums)):
        for j in range(i + 1, len(nums) + 1):
            yield nums[i:j]


def subsequences(values):
    for size in range(1, len(values) + 1):
        yield from combinations(values, size)


def reachable_maximum(nums):
    # Enumerate the entire state graph of legal one-unit transfers.
    pending = [tuple(nums)]
    seen = set(pending)
    best = max(nums)
    while pending:
        current = pending.pop()
        best = min(best, max(current))
        for i in range(1, len(current)):
            if current[i] == 0:
                continue
            state = list(current)
            state[i] -= 1
            state[i - 1] += 1
            key = tuple(state)
            if key not in seen:
                pending.append(key)
                seen.add(key)
    return best


def ends(s, k):
    return min((i + len(s) - j
                for i in range(len(s) + 1)
                for j in range(i, len(s) + 1)
                if all((s[:i] + s[j:]).count(c) >= k for c in "abc")),
               default=-1)


def matchings(nums):
    # Every index is either unused or paired once with a subsequent index.
    if len(nums) < 2:
        yield ()
        return
    yield from matchings(nums[1:])
    for j in range(1, len(nums)):
        for rest in matchings(nums[1:j] + nums[j + 1:]):
            yield ((nums[0], nums[j]),) + rest


ORACLES = {
    2300: lambda spells, potions, success: [
        sum(s * p >= success for p in potions) for s in spells],
    2302: lambda nums, k: sum(sum(part) * len(part) < k for part in segments(nums)),
    2311: lambda s, k: max(len(t) for t in subsequences(s) if int("".join(t), 2) <= k),
    2370: lambda s, k: max(len(t) for t in subsequences(s)
                           if all(abs(ord(x) - ord(y)) <= k for x, y in zip(t, t[1:]))),
    2439: reachable_maximum,
    2516: ends,
    2537: lambda nums, k: sum(sum(a == b for a, b in combinations(part, 2)) >= k
                              for part in segments(nums)),
    2560: lambda nums, k: min(max(nums[i] for i in indices)
                              for indices in subsequences(range(len(nums)))
                              if len(indices) >= k and
                              all(j > i + 1 for i, j in zip(indices, indices[1:]))),
    2563: lambda nums, lower, upper: sum(lower <= a + b <= upper
                                         for a, b in combinations(nums, 2)),
    2576: lambda nums: max(2 * len(pairs) for pairs in matchings(nums)
                           if all(2 * min(a, b) <= max(a, b) for a, b in pairs)),
    2597: lambda nums, k: sum(all(abs(a - b) != k for a, b in combinations(t, 2))
                              for t in subsequences(nums)),
    2616: lambda nums, p: min(max((abs(a - b) for a, b in pairs), default=0)
                              for pairs in matchings(nums) if len(pairs) == p),
}


def sample(number, rng):
    r = rng.randint
    n = r(1, 8)
    nums = [r(1, 10) for _ in range(n)]
    if number == 2300:
        potions = [r(1, 10) for _ in range(r(1, 8))]
        return dict(spells=nums, potions=potions,
                    success=rng.choice([rng.choice(nums) * rng.choice(potions), r(1, 101)]))
    if number == 2302:
        part = rng.choice(list(segments(nums)))
        return dict(nums=nums, k=sum(part) * len(part) + r(0, 1))
    if number == 2311:
        return dict(s="".join(rng.choices("01", k=r(4, 11))), k=r(1, 31))
    if number == 2370:
        return dict(s="".join(rng.choices("abcdefxyz", k=r(3, 10))),
                    k=rng.choice([0, 1, 2, 3, 15, 23, 25]))
    if number == 2439:
        return dict(nums=[r(0, 3) for _ in range(r(2, 5))])
    if number == 2516:
        s = "".join(rng.choices("abc", k=r(6, 14)))
        return dict(s=s, k=r(0, min(s.count(c) for c in "abc") + 1))
    if number == 2537:
        return dict(nums=[r(1, 3) for _ in range(r(3, 10))], k=r(1, 5))
    if number == 2560:
        return dict(nums=nums, k=r(1, (n + 1) // 2))
    if number == 2563:
        lower, upper = sorted([r(-12, 12), r(-12, 12)])
        return dict(nums=[x - 5 for x in nums], lower=lower, upper=upper)
    if number == 2576:
        return dict(nums=nums)
    if number == 2597:
        return dict(nums=nums, k=r(1, 5))
    if number == 2616:
        return dict(nums=nums, p=r(0, n // 2))
    raise ValueError(number)


def augment(course):
    number = course["number"]
    solve = ORACLES[number]
    rng = Random(SEED + number)
    tests = course["tests"]
    seen = [course["defaultInput"]]
    for case in tests:
        actual = solve(**case["input"])
        if actual != case["expected"]:
            raise ValueError(f"#{number}: {case} disagrees with brute force ({actual})")
        seen.append(case["input"])
    for i in range(1, EXTRA + 1):
        data = sample(number, rng)
        while data in seen:
            data = sample(number, rng)
        seen.append(data)
        tests.append({"input": data, "expected": solve(**data), "name": f"穷举对照 {i:02d}"})


def main():
    sources = {}
    for folder in (CACHE / "new", ROOT / "content/problems"):
        for file in sorted(folder.glob("*.json")):
            course = json.loads(file.read_text(encoding="utf-8"))
            if course["number"] in ORACLES:
                sources.setdefault(course["number"], (file.name, course))
        if len(sources) == len(ORACLES):
            break
    missing = ORACLES.keys() - sources.keys()
    if missing:
        raise FileNotFoundError(f"Missing courses: {sorted(missing)}")
    output = CACHE / "oracles"
    output.mkdir(exist_ok=True, parents=True)
    for number, (filename, course) in sorted(sources.items()):
        augment(course)
        (output / filename).write_text(
            json.dumps(course, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"#{number}: {len(course['tests'])} tests (+{EXTRA})")


if __name__ == "__main__":
    main()
