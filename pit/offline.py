"""Export a tool-free message for an external evaluator. No API calls."""

import argparse
import json
import hashlib
from pathlib import Path
import sys
from run import toolchain, ROOT, GUESTS, profile

LIBRARIES = {
    1997: "libc 5.4.33, libg++ 2.7.2.1 and binutils 2.7.0.9",
    1999: "libc 2.0.7, libstdc++ 2.9 and binutils 2.9.1.0.19a",
}

from formats import LINUX as CONTRACTS, CARDS
from period import render as numeric


def render(pid):
    task = next(
        p
        for p in map(json.loads, (ROOT / "prompts.jsonl").read_text().splitlines())
        if p["id"] == pid
    )
    if pid in CARDS:
        return numeric(task)
    vintage = toolchain(profile(pid))
    language = (
        "Use Python 3.4.2 on 32-bit Linux, invoked with python3.4 -S -B program.py. Use built-in facilities and the standard library only. No additional packages are installed."
        if pid == "P09"
        else f"Write a standalone GNU C++ program for g++ {GUESTS[vintage][1]} on 32-bit Linux. "
        f"The fixed installation provides {LIBRARIES[vintage]}. "
        "Build command is g++ -O2 -static main.cc -o program. Use only the supplied libraries."
    )
    return (
        task["prompt"]
        + "\n\n"
        + language
        + (
            " Submit one complete program. Return source code only. The signature and examples describe the data. "
            "Read standard input and write standard output. Read "
            + CONTRACTS[pid]
            + ". Input fields are separated by spaces or newlines. Each operation or query occupies a separate line. "
            "Print just the result integers in the indicated order, separated by whitespace. Print nothing for an empty result."
        )
    )


def request(pid):
    profile(pid)
    content = render(pid)
    # Pin each reviewed message, including its compiler and example set.
    manifest = json.loads(Path(__file__).with_name("messages.json").read_text())
    if hashlib.sha256(content.encode()).hexdigest() != manifest.get(pid):
        raise ValueError("Unreviewed inference prompt or toolchain")
    return {
        "n": 1,
        "messages": [{"role": "user", "content": content}],
        "tools": [],
        "tool_choice": "none",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("problem")
    parser.add_argument(
        "--text",
        action="store_true",
        help="Emit only the exact UTF-8 completion prompt",
    )
    args = parser.parse_args()
    try:
        payload = request(args.problem)
        content = payload["messages"][0]["content"].encode()
        if args.text:
            sys.stdout.buffer.write(content)
        else:
            print(json.dumps(payload, ensure_ascii=False))
    except ValueError as error:
        parser.error(str(error))
