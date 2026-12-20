"""Compile and grade P13 on a simulated IBM 704."""

import argparse
import re
from count704 import instrument
from verdict import Rejected, integers
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from run import HERE, ROOT, profile

sys.path.insert(0, str(ROOT))
from heldout import accepts, load_pack

CACHE = ROOT / ".pit-cache/ibm704"
MAX_N, MAX_M = 1000, 2000


def assets(fetch=False):
    files = {}
    for name, (url, digest) in json.loads((HERE / "ibm704.json").read_text()).items():
        path = CACHE / name
        if fetch:
            data = subprocess.check_output(
                [
                    "curl",
                    "-q",
                    "-fsS",
                    "--proto",
                    "=https",
                    "--max-time",
                    "60",
                    "--retry",
                    "2",
                    url,
                ]
            )
        elif path.is_file():
            data = path.read_bytes()
        else:
            raise ValueError("Run python3 pit/ibm704.py --prepare first")
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f"Archive mismatch for {name}")
        if fetch:
            CACHE.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        files[name] = data
    files["Sim704.exe"] = instrument(files.pop("Sim704.tar.gz"))
    return files


def invoke(work, program, *args):
    binary = shutil.which("mono")
    if not binary or not Path("/usr/bin/sandbox-exec").is_file():
        raise ValueError("Requires Mono and macOS sandbox-exec")
    exe = Path(binary).resolve()
    prefix = exe.parent.parent
    command = [
        "/usr/bin/sandbox-exec",
        "-D",
        f"EXE={exe}",
        "-D",
        f"TMP={work}",
        "-D",
        f"LIB={prefix/'lib'}",
        "-D",
        f"ETC={prefix/'etc/mono'}",
        "-f",
        HERE / "ibm704.sb",
        exe,
        program + ".exe",
        *args,
    ]
    return subprocess.check_output(
        command,
        cwd=work,
        timeout=60,
        stdin=subprocess.DEVNULL,
        stderr=subprocess.STDOUT,
        env={"HOME": str(work), "TMPDIR": str(work), "LC_ALL": "C"},
    )


def build(files, source):
    if not source.isascii() or any(
        len(row) > 72 or b"\t" in row for row in source.splitlines()
    ):
        raise Rejected("Use ASCII fixed-form cards in columns 1 through 72")
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp).resolve()
        for name, data in files.items():
            (work / name).write_bytes(data)
        (work / "main.f").write_bytes(source)
        invoke(work, "Punch", "main.f", "SourceDeck.cbn")
        log = invoke(work, "Sim704", "F2.xml")
        if b"HTR 77777" not in log or b"HALT at 0035" not in log:
            raise Rejected("FORTRAN II compilation did not finish normally")
        if not (work / "Punched.cbn").is_file():
            raise Rejected("FORTRAN II produced no object deck")
        invoke(work, "CleanDeck", "Punched.cbn", "program.cbn")
        deck = (work / "program.cbn").read_bytes()
        if not deck or len(deck) % 160:
            raise Rejected("Incomplete object deck")
        return deck


def cards(args):
    n, edges, s, t = args
    if not (2 <= n <= MAX_N and 1 <= len(edges) <= MAX_M):
        raise ValueError("Outside the IBM 704 task limits")

    def row(*fields):
        return "".join(f"{x:5d}" for x in fields) + "\n"

    data = row(n, len(edges), s + 1, t + 1)
    for u, v, w in edges:
        data += row(
            u + 1, v + 1, *(w // base % 1000 for base in (10**9, 10**6, 1000, 1))
        )
    return data.encode("ascii")


def execute_deck(files, deck, data, metrics=None):
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp).resolve()
        for name in ("Sim704.exe", "Tools704.dll", "Punch.exe", "Run.xml"):
            (work / name).write_bytes(files[name])
        (work / "input.txt").write_bytes(data)
        invoke(work, "Punch", "input.txt", "input.cbn")
        (work / "PunchedInp.cbn").write_bytes(deck + (work / "input.cbn").read_bytes())
        log = invoke(work, "Sim704", "Run.xml")
        if b"HPR 00000" not in log:
            raise Rejected("Abnormal halt")
        steps = int(re.findall(rb"ARB_STEPS (\d+)", log)[-1])
        if metrics is not None:
            metrics["steps"] = steps
        printer = work / "LP.txt"
        return integers(printer.read_bytes()) if printer.exists() else []


def evaluate(files, deck, args, metrics=None):
    values = execute_deck(files, deck, cards(args), metrics)
    if values == [-1]:
        return [-1, []]
    if len(values) < 6 or any(not 0 <= x < 1000 for x in values[:4]):
        raise Rejected("Invalid line printer output")
    total = 0
    for digit in values[:4]:
        total = total * 1000 + digit
    return [total, [x - 1 for x in values[4:]]]


def cases(private):
    for line in (ROOT / "public-tests.jsonl").read_text().splitlines():
        case = json.loads(line)
        if case["problem_id"] == "P13":
            yield case["case_id"], case["arguments"], case["output"]
    if private:
        for case in load_pack(ROOT / ".heldout", "P13"):
            yield "private", case["arguments"], case["output"]
        return
    # A 999-edge optimal path with stale entries and repeated carries.
    n = MAX_N
    edges = [[i, i + 1, 999999999] for i in range(n - 1)]
    edges += [[i, 0, 0] for i in range(1, n)]
    edges += [[2, 1, 0], [3, 1, 0]]
    yield "bounded chain", [n, edges, 0, n - 1], [(n - 1) * 999999999, list(range(n))]
    # Force many pending alternatives before settling the target.
    edges = [[0, i, i] for i in range(1, n)]
    edges += [[i, n - 1, 1000000000 - i] for i in range(1, n - 1)]
    edges += [[1, 0, 0], [2, 0, 0], [3, 0, 0]]
    yield "bounded fan", [n, edges, 0, n - 1], [n - 1, [0, n - 1]]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepare", action="store_true")
    parser.add_argument("--private", action="store_true")
    parser.add_argument("--submission", type=Path, help="Reviewed fixed-form source")
    args = parser.parse_args()
    if args.prepare and (args.submission or args.private):
        parser.error("Preparation is separate from offline evaluation")
    files = assets(args.prepare)
    if args.prepare:
        print("Verified IBM 704 simulator, card tools and FORTRAN II system tape")
        return
    if profile("P13") != 1958:
        raise ValueError("Unexpected P13 date")
    deck = build(files, (args.submission or ROOT / "refs/P13.f").read_bytes())
    count = 0
    for label, inputs, expected in cases(args.private):
        metrics = {}
        actual = evaluate(files, deck, inputs, metrics)
        if metrics["steps"] > 20000000:
            raise SystemExit(f"Step limit exceeded on {label}")
        if not accepts("P13", inputs, expected, actual):
            raise ValueError(f"Incorrect result on {label}")
        if label != "private":
            print(label, metrics["steps"], "steps PASS", flush=True)
        count += 1
    print(
        count,
        "checks passed",
        "ACCEPTED" if args.private else "public and calibration only",
    )


if __name__ == "__main__":
    main()
