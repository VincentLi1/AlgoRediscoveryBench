"""P20 positive and negative controls in the same historical profile."""
from concurrent.futures import ThreadPoolExecutor
import argparse
import json
from pathlib import Path
from run import ROOT, profile, run, ProgramFailure

REF = (ROOT / "refs/P20.cc").read_bytes()
SLOW = (ROOT / "controls/P20.cc").read_bytes()
PROGRAMS = {"reference": REF, "rolling": SLOW, "table": b"#define FULL_TABLE\n"+SLOW}
YEAR = profile("P20")


def cases(submission=False):
    tests = [json.loads(line) for line in (ROOT/"public-tests.jsonl").read_text().splitlines()]
    public = [t for t in tests if t["problem_id"] == "P20"]
    if len(public) != 3:
        raise ValueError("Expected three P20 public cases")
    for test in public:
        for name in (("submission",) if submission else ("reference", "rolling", "table")):
            yield test["case_id"], name, test["arguments"][0], test["output"], 3, 16, "pass"
    # In a repeating abc string, each length has min(3, n-length+1) distinct substrings.
    for n, label, names, seconds, mib, outcomes in [
        (100000, "time", ("reference", "rolling"), 3, 64, ("pass", "time limit")),
        (3200, "space", ("reference", "table"), 3, 16, ("pass", "allocation failed")),
        (3200, "relaxed", ("table",), 3, 64, ("pass",)),
        (100000, "relaxed", ("rolling",), 180, 64, ("pass",)),
    ]:
        if submission:
            if label == "relaxed":
                continue
            names, outcomes = ("submission",), ("pass",)
        for name, outcome in zip(names, outcomes):
            yield label, name, ("abc"*n)[:n], 3*n-3, seconds, mib, outcome


def evaluate(case):
    label, name, text, expected, seconds, mib, target = case
    metrics = {}
    try:
        out = run(YEAR, PROGRAMS[name], (text+"\n").encode(), ROOT/".pit-cache",
                  timeout=max(120, seconds+60), cpu_seconds=seconds, memory_mib=mib, metrics=metrics)
        actual = "pass" if out.split() == [str(expected).encode()] else "wrong answer"
    except ProgramFailure as err:
        actual = err.reason
        if name == "table" and err.code == 42 and not err.signal:
            actual = "allocation failed"
    print(f"{label:8} {name:10} n={len(text):6} {seconds}s {mib:2}MiB "
          f"{metrics['cpu_ms']:5}ms {actual} (expected {target})", flush=True)
    return actual == target


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, choices=(1,2,3), default=1)
    parser.add_argument("--stress-only", action="store_true")
    parser.add_argument("--submission", type=Path, help="Check a trusted P20 program instead of running calibration")
    args = parser.parse_args()
    if args.submission:
        PROGRAMS["submission"] = args.submission.read_bytes()
    tests = [t for t in cases(args.submission is not None) if not args.stress_only or not t[0].startswith("P20-")]
    with ThreadPoolExecutor(args.jobs) as pool:
        results = list(pool.map(evaluate, tests))
    if not all(results):
        if args.submission:
            raise SystemExit("Submission failed")
        raise SystemExit("Unexpected outcome. Check this host's calibration.")
    print(f"{len(results)} outcomes verified")
