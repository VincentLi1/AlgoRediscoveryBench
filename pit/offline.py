"""Export a tool-free message for an external evaluator. No API calls."""
import argparse
import json
import hashlib
from pathlib import Path
import sys
from run import ROOT, GUESTS, profile

LIBRARIES = {
    1997: "libc 5.4.33, libg++ 2.7.2.1 and binutils 2.7.0.9",
    1999: "libc 2.0.7, libstdc++ 2.9 and binutils 2.9.1.0.19a",
}

CONTRACTS = {
    "P10": "Read one lowercase string. Print one count per prefix, in order.",
    "P14": ("Read n and q, then n initial weights, then q operations. Each operation "
            "is one line of integers in the stated order. Print one sum per type 3 query."),
    "P20": "Read one lowercase string. Print the count as one integer.",
}


def request(pid, cutoff=1999):
    year = profile(pid, cutoff)
    if pid not in CONTRACTS:
        raise ValueError("No verified input contract for this problem")
    prompts = (ROOT / "prompts.jsonl").read_text(encoding="utf-8").splitlines()
    task = next(p for p in map(json.loads, prompts) if p['id'] == pid)
    instruction = (
        f"Write a standalone GNU C++ program for g++ {GUESTS[year][1]} on 32-bit Linux. "
        f"The fixed installation provides {LIBRARIES[year]}. "
        "Build command is g++ -O2 -static main.cc -o program. "
        "Use only the supplied libraries. Submit one complete program. "
        "Read standard input and write standard output. Return source code only. "
        "The function signature describes the task. Supply a main function. "
        + CONTRACTS[pid]
    )
    content = task["prompt"]+"\n\n"+instruction
    # Pin each reviewed message, including its compiler and example set.
    manifest = json.loads(Path(__file__).with_name("messages.json").read_text())
    if hashlib.sha256(content.encode()).hexdigest() != manifest.get(f"{pid}-{year}"):
        raise ValueError("Unreviewed inference prompt or toolchain")
    return {"n": 1, "messages": [{"role": "user", "content": content}],
            "tools": [], "tool_choice": "none"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("problem")
    parser.add_argument("--cutoff", type=int, default=1999)
    parser.add_argument("--text", action="store_true", help="Emit only the exact UTF-8 completion prompt")
    args = parser.parse_args()
    try:
        payload = request(args.problem, args.cutoff)
        content = payload["messages"][0]["content"].encode()
        if args.text:
            sys.stdout.buffer.write(content)
        else:
            print(json.dumps(payload, ensure_ascii=False))
    except ValueError as error:
        parser.error(str(error))
