"""Aggregate independently graded, complete attempts by task and era."""

import argparse
from collections import defaultdict
import json
from math import comb
from pathlib import Path
from statistics import mean
from benchmark import ROOT, check, prompt_hashes


def estimate(n, c, k):
    check(
        1 <= k <= n and 0 <= c <= n, "Require 1 <= k <= attempts and valid pass counts"
    )
    return 1 - comb(n - c, k) / comb(n, k)


def summarize(rows, k, partial=False):
    key = json.loads((ROOT / "key.json").read_text())["problems"]
    eras = {t["id"]: t["era"] for t in key}
    prompts = {True: prompt_hashes(), False: prompt_hashes(True)}
    attempts = defaultdict(dict)
    packs = {}
    settings = set()
    for row in rows:
        pid = row["problem"]
        shown = row.get("complexity_shown", True)
        check(type(shown) is bool, "Invalid complexity setting")
        check(
            pid in eras and row["prompt_sha256"] == prompts[shown][pid],
            "Unknown task or prompt version",
        )
        check(
            row["cases"] == 80 and type(row["passed"]) is bool, "Missing full verdict"
        )
        track = row["track"]
        check(
            track in ("private", "custom") or track.startswith("local-"),
            "Unknown evaluation track",
        )
        settings.add((row["model"], track, shown))
        check(
            packs.setdefault(pid, row["pack_sha256"]) == row["pack_sha256"],
            "Mixed test packs",
        )
        index = row["sample"]
        check(
            type(index) is int and index >= 1 and index not in attempts[pid],
            "Invalid or duplicate sample",
        )
        attempts[pid][index] = row["passed"]
    check(
        len(settings) == 1,
        "Expected one model, track and complexity setting in a nonempty directory",
    )
    check(
        partial or attempts.keys() == eras.keys(),
        "Expected all 30 tasks. Use --partial for a subset.",
    )
    n = len(next(iter(attempts.values())))
    check(
        all(set(samples) == set(range(1, n + 1)) for samples in attempts.values()),
        "Use the same consecutive sample numbers starting at 1 for every task",
    )
    model, track, shown = settings.pop()
    tasks = {
        pid: estimate(n, sum(samples.values()), k)
        for pid, samples in sorted(attempts.items())
    }
    groups = {}
    for era in ("Classic", "Modern"):
        values = [v for pid, v in tasks.items() if eras[pid] == era]
        if values:
            groups[era] = mean(values)
    return dict(
        model=model,
        complexity_shown=shown,
        track=track,
        coverage=len(tasks),
        attempts_per_task=n,
        k=k,
        **{"pass@k": mean(tasks.values())},
        by_era=groups,
        by_task=tasks
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--k", type=int, default=1)
    parser.add_argument("--partial", action="store_true")
    args = parser.parse_args()
    try:
        rows = [
            json.loads(p.read_text()) for p in sorted(args.directory.glob("*.json"))
        ]
        print(json.dumps(summarize(rows, args.k, args.partial), indent=2))
    except (OSError, KeyError, TypeError, ValueError) as error:
        parser.error(str(error))
