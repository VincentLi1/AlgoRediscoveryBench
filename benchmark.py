"""Browse AlgoRediscoveryBench prompts and check the local dataset with Python 3."""
import argparse
from collections import Counter
from html import unescape
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent


def records(name):
    return [json.loads(line) for line in (ROOT / name).read_text(encoding="utf-8").splitlines()]


def check(condition, message):
    if not condition:
        raise ValueError(message)


def solver_message(pid):
    import sys
    sys.path.insert(0, str(ROOT / "pit"))
    from offline import request
    return request(pid)["messages"][0]["content"]


def validate(prompts):
    cases = records("public-tests.jsonl")
    key = json.loads((ROOT / "key.json").read_text(encoding="utf-8"))["problems"]
    pages = (ROOT / "problems.html").read_text(encoding="utf-8")
    copied = re.findall(r"<textarea hidden>(.*?)</textarea>", pages, re.S)
    check([unescape(x) for x in copied] == [solver_message(p["id"]) for p in prompts], "HTML mismatch")
    ids = {p["id"] for p in prompts}
    check(len(ids) == len(prompts) == len(key) == 30, "Expected 30 unique problems")
    check(ids == {k["id"] for k in key}, "Key mismatch")
    check(Counter(k["era"] for k in key) == {"Classic": 15, "Modern": 15}, "Era split")
    check(all((k["year"] <= 1999) == (k["era"] == "Classic") for k in key), "Year mismatch")
    check(len({t["case_id"] for t in cases}) == len(cases) == 150, "Expected 150 unique cases")
    for p in prompts:
        pid = p["id"]
        tests = [t for t in cases if t["problem_id"] == pid]
        check(len(tests) == 5 and all(t["visibility"] == "public" for t in tests), pid)
        check(len({json.dumps(t["arguments"]) for t in tests}) == 5, pid)
        examples = re.findall(r"Arguments in order = (.*?)\nOutput = (.*?)\n", p["prompt"])
        parsed = [{"arguments": json.loads(a), "output": json.loads(b)} for a, b in examples]
        check(parsed == p["public_tests"] == [
            {"arguments": t["arguments"], "output": t["output"]} for t in tests
        ], f"{pid} examples disagree")
        check(p["time"] in p["prompt"] and p["space"] in p["prompt"], pid)
    print("Verified 30 prompts, 15 classic and 15 modern, with 150 public cases.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["list", "show", "check"])
    parser.add_argument("id", nargs="?")
    args = parser.parse_args()
    prompts = records("prompts.jsonl")
    if args.action == "show":
        for problem in prompts:
            if problem["id"] == args.id:
                print(solver_message(problem["id"]))
                return
        parser.error("Choose an ID from P01 through P30.")
    if args.id:
        parser.error("Only show takes an ID.")
    if args.action == "list":
        for problem in prompts:
            print(problem["id"], problem["title"])
    else:
        validate(prompts)


if __name__ == "__main__":
    main()
