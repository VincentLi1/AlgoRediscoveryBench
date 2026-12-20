"""Run a trusted standalone GNU C++ program in a disposable historical guest."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import selectors
import re
import shutil
import subprocess
import sys
import struct
import tempfile
import time

if __package__:
    from .image import normalize
    from .isolate import isolate
else:
    from image import normalize
    from isolate import isolate

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
GUESTS = {1997: ("2.0.30", "2.7.2.1"), 1999: ("2.0.36", "egcs-2.91.66")}


def profile(pid):
    tasks = json.loads((ROOT / "key.json").read_text())["problems"]
    task = next((x for x in tasks if x["id"] == pid), None)
    if task is None:
        raise ValueError("Unknown problem")
    return task["year"] - 1


def toolchain(year):
    eligible = [v for v in GUESTS if v <= year]
    if not eligible:
        raise ValueError(f"No compatible guest available by {year}")
    return max(eligible)


def hardware(year):
    for first, cpu, ram in [
        (2017, "Haswell", 256),
        (2013, "SandyBridge", 256),
        (2008, "core2duo", 256),
        (2002, "pentium3", 256),
        (1997, "pentium", 128),
    ]:
        if year >= first:
            return cpu, ram
    raise ValueError("No Linux hardware for this date")


def execute(*args, data=None):
    return subprocess.run(
        args, input=data, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True
    ).stdout


def prepare(year, temp, cache, *, fetch=False):
    kernel, _ = GUESTS[year]
    lock = json.loads((HERE / f"{year}.json").read_text())
    root = temp / "root"
    root.mkdir()
    cache.mkdir(parents=True, exist_ok=True)
    for name, (url, digest) in lock.items():
        package = cache / (name + ".deb")
        if not package.exists():
            if not fetch:
                raise ValueError(
                    f"Missing {name}. Run python3 pit/run.py --prepare before offline evaluation."
                )
            execute(
                "curl",
                "-q",
                "-fsSL",
                "--retry",
                "2",
                "--max-time",
                "90",
                "--proto",
                "=https",
                "-o",
                temp / "download",
                url,
            )
            if hashlib.sha256((temp / "download").read_bytes()).hexdigest() != digest:
                raise ValueError(f"Archive mismatch for {name}")
            shutil.copyfile(temp / "download", package)
        if hashlib.sha256(package.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Cache mismatch for {name}")
        execute(
            "tar",
            "-xzf",
            "-",
            "-C",
            root,
            data=execute("ar", "p", package, "data.tar.gz"),
        )
    for directory in ("dev", "tmp", "build", "jail"):
        (root / directory).mkdir(exist_ok=True)
    if year == 1997:
        (root / "lib/ld-linux.so.1").symlink_to("ld-linux.so.1.8.12")
    image = bytearray((root / "boot" / ("vmlinuz-" + kernel)).read_bytes())
    # Linux 2.0 boot sector: mount the disposable IDE root read/write, no partition.
    image[498:500] = b"\x00\x00"
    image[508:510] = b"\x00\x03"
    (temp / "boot.img").write_bytes(image.ljust(1474560, b"\0"))
    return root


if __package__:
    from .verdict import Rejected
else:
    from verdict import Rejected


class ProgramFailure(Rejected):
    def __init__(self, reason, cpu_ms, signal, code):
        super().__init__(f"{reason}: {cpu_ms} ms CPU, signal {signal}, exit {code}")
        self.reason, self.cpu_ms, self.signal, self.code = reason, cpu_ms, signal, code


def run(
    year, source, stdin, cache, timeout=60, *, cpu_seconds=0, memory_mib=0, metrics=None
):
    if any(
        type(v) is not int or not 0 <= v <= maximum
        for v, maximum in [(cpu_seconds, 3600), (memory_mib, 2048)]
    ):
        raise ValueError("Invalid guest resource limits")
    batch = isinstance(stdin, list)
    inputs = stdin if batch else [stdin]
    if not inputs:
        raise ValueError("Empty batch")
    vintage = toolchain(year)
    kernel, version = GUESTS[vintage]
    with tempfile.TemporaryDirectory() as work:
        temp = Path(work)
        root = prepare(vintage, temp, cache / str(vintage))
        (root / "build/main.cc").write_bytes(source)
        with (root / "input").open("wb") as stream:
            for data in inputs:
                stream.write(struct.pack("<I", len(data)))
                stream.write(data)
        shutil.copyfile(HERE / "guest.cc", root / "guest.cc")
        for private in ("input", "guest.cc"):
            (root / private).chmod(0o600)
        init = root / "sbin/init"
        init.write_text(f"""#!/bin/bash
export PATH=/bin:/sbin:/usr/bin
insmod /lib/modules/{kernel}/misc/serial.o
exec >/dev/ttyS0 2>&1
cd /
g++ -v
if g++ -DCASES={len(inputs)} -DYEAR={year} -DCPU_SECONDS={cpu_seconds} -DMEMORY_MIB={memory_mib} /guest.cc -o /guard && /guard
then
    echo
    echo ARB_STATUS_0
else
    echo ARB_FAILURE
fi
while :; do :; done
""")
        init.chmod(0o700)
        disk = temp / "root.img"
        execute(
            "mke2fs",
            "-q",
            "-F",
            "-t",
            "ext2",
            "-O",
            "none",
            "-b",
            "1024",
            "-I",
            "128",
            "-d",
            root,
            disk,
            "131072",
        )
        execute(
            "debugfs",
            "-w",
            disk,
            data=b"cd /dev\nmknod console c 4 0\nmknod ttyS0 c 4 64\nmknod null c 1 3\nmknod tty1 c 4 1\n",
        )
        normalize(disk, year)
        normalize(disk, year, audit=True)
        cpu, ram = hardware(year)
        cmd = [
            "qemu-system-i386",
            "-no-user-config",
            "-machine",
            "pc",
            "-cpu",
            cpu,
            "-m",
            str(ram),
            "-nic",
            "none",
            "-boot",
            "a",
            "-drive",
            "file=boot.img,format=raw,if=floppy,readonly=on",
            "-drive",
            "file=root.img,format=raw,if=ide",
            "-display",
            "none",
            "-serial",
            "stdio",
            "-monitor",
            "none",
            "-rtc",
            f"base={year}-12-30T12:00:00,clock=vm",
            "-no-reboot",
        ]
        cmd, env = isolate(cmd, temp)
        with subprocess.Popen(
            cmd,
            cwd=temp,
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
        ) as vm:
            try:
                deadline = time.monotonic() + timeout
                log = bytearray()
                with selectors.DefaultSelector() as sel:
                    sel.register(vm.stdout, selectors.EVENT_READ)
                    while sel.select(max(0, deadline - time.monotonic())):
                        chunk = os.read(vm.stdout.fileno(), 65536)
                        if (
                            not chunk
                            or len(log) > 24000000
                            or time.monotonic() >= deadline
                        ):
                            break
                        log.extend(chunk)
                        if log.endswith((b"ARB_STATUS_0\r\n", b"ARB_STATUS_0\n")):
                            break
                        if log.endswith((b"ARB_FAILURE\r\n", b"ARB_FAILURE\n")):
                            break
            finally:
                if vm.poll() is None:
                    vm.kill()
        log = bytes(log).replace(b"\r\n", b"\n")
        if (b"gcc version " + version.encode()) not in log or not log.endswith(
            b"ARB_STATUS_0\n"
        ):
            raise ValueError(
                "Guest compilation, execution, or clock check failed or timed out"
            )
        if b"ARB_COMPILE_ERROR\n" in log:
            raise Rejected("Compilation failed")
        return parse_results(log, len(inputs), cpu_seconds, metrics, batch)


def parse_results(log, count, cpu_seconds, metrics, batch):
    pos = log.find(b"ARB_USAGE_")
    results = []
    times = []
    for _ in range(count):
        usage = re.compile(rb"ARB_USAGE_([0-9]+)_([0-9]+)_(-?[0-9]+)\n").match(log, pos)
        if not usage:
            raise ValueError("Missing guest accounting")
        ms, sig, code = map(int, usage.groups())
        times.append(ms)
        if metrics is not None:
            metrics["cpu_ms"] = max(times)
            metrics["case_ms"] = times
        if cpu_seconds and (
            ms > cpu_seconds * 1000 or (sig == 24 and ms >= cpu_seconds * 1000)
        ):
            raise ProgramFailure("time limit", ms, sig, code)
        if sig or code:
            raise ProgramFailure("program error", ms, sig, code)
        header = re.compile(rb"ARB_BYTES_([0-9]+)\n").match(log, usage.end())
        if not header:
            raise ValueError("Missing result length")
        pos = header.end() + int(header[1])
        results.append(log[header.end() : pos])
    if log[pos:] != b"\nARB_STATUS_0\n":
        raise ValueError("Guest output length mismatch")
    return results if batch else results[0]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--prepare", action="store_true", help="Download and verify packages only"
    )
    parser.add_argument("problem", nargs="?")
    parser.add_argument("source", type=Path, nargs="?")
    parser.add_argument("--cache", type=Path, default=ROOT / ".pit-cache")
    args = parser.parse_args()
    try:
        if args.prepare:
            if args.problem or args.source:
                parser.error("Cannot prepare archives during evaluation")
            for year in GUESTS:
                with tempfile.TemporaryDirectory() as work:
                    prepare(year, Path(work), args.cache / str(year), fetch=True)
                print(f"Verified {year} archive")
            sys.exit(0)
        if not args.problem or not args.source:
            parser.error("Provide a problem and source or use --prepare")
        year = profile(args.problem)
        sys.stdout.buffer.write(
            run(year, args.source.read_bytes(), sys.stdin.buffer.read(), args.cache)
        )
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        parser.error(str(error))
