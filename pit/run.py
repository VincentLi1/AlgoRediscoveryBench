"""Run a trusted standalone GNU C++ program in a disposable historical guest."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import selectors
import shutil
import subprocess
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
GUESTS = {1997: ("2.0.30", "2.7.2.1"), 1999: ("2.0.36", "egcs-2.91.66")}


def profile(pid, cutoff=1999):
    tasks = json.loads((ROOT / "key.json").read_text())["problems"]
    task = next((x for x in tasks if x["id"] == pid), None)
    if task is None:
        raise ValueError("Unknown problem")
    year = task["year"]
    limit = min(cutoff, year - 1)
    eligible = [y for y in GUESTS if y <= limit]
    if not eligible:
        raise ValueError(f"{pid} needs a guest from {limit} or earlier. No compatible guest.")
    return max(eligible)


def execute(*args, data=None):
    return subprocess.run(args, input=data, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          check=True).stdout


def prepare(year, temp, cache):
    kernel, version = GUESTS[year]
    lock = json.loads((HERE / f"{year}.json").read_text())
    root = temp / "root"
    root.mkdir()
    cache.mkdir(parents=True, exist_ok=True)
    for name, (url, digest) in lock.items():
        package = cache / (name + ".deb")
        if not package.exists():
            execute("curl", "-fsSL", "--retry", "2", "--max-time", "90",
                    "--proto", "=https", "-o", temp / "download", url)
            if hashlib.sha256((temp / "download").read_bytes()).hexdigest() != digest:
                raise ValueError(f"Archive mismatch for {name}")
            shutil.copyfile(temp / "download", package)
        if hashlib.sha256(package.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Cache mismatch for {name}")
        execute("tar", "-xzf", "-", "-C", root, data=execute("ar", "p", package, "data.tar.gz"))
    for directory in ("dev", "tmp", "work"):
        (root / directory).mkdir(exist_ok=True)
    if year == 1997:
        (root / "lib/ld-linux.so.1").symlink_to("ld-linux.so.1.8.12")
    image = bytearray((root / "boot" / ("vmlinuz-" + kernel)).read_bytes())
    # Linux 2.0 boot sector: mount the disposable IDE root read/write, no partition.
    image[498:500] = b"\x00\x00"
    image[508:510] = b"\x00\x03"
    (temp / "boot.img").write_bytes(image.ljust(1474560, b"\0"))
    return root


def run(year, source, stdin, cache, timeout=60):
    kernel, version = GUESTS[year]
    with tempfile.TemporaryDirectory() as work:
        temp = Path(work)
        root = prepare(year, temp, cache / str(year))
        (root / "work/main.cc").write_bytes(source)
        (root / "work/input").write_bytes(stdin)
        init = root / "sbin/init"
        init.write_text(f"""#!/bin/bash
export PATH=/bin:/sbin:/usr/bin
insmod /lib/modules/{kernel}/misc/serial.o
exec >/dev/ttyS0 2>&1
cd /work
g++ -v
if g++ -O2 main.cc -o program
then
    echo ARB_START
    ./program <input 2>/dev/null
    status=$?
    echo
    echo ARB_STATUS_$status
else
    echo ARB_COMPILE_ERROR
fi
while :; do :; done
""")
        init.chmod(0o755)
        # Do not expose host timestamps on input files.
        epoch = 851990400 if year == 1997 else 915148800
        for path in [*root.rglob("*"), root]:
            if path.lstat().st_mtime > epoch:
                os.utime(path, (epoch, epoch), follow_symlinks=False)
        disk = temp / "root.img"
        execute("mke2fs", "-q", "-F", "-t", "ext2", "-O", "none", "-b", "1024",
                "-I", "128", "-d", root, disk, "131072")
        execute("debugfs", "-w", disk, data=b"cd /dev\nmknod console c 4 0\nmknod ttyS0 c 4 64\nmknod null c 1 3\nmknod tty1 c 4 1\n")
        cmd = ["qemu-system-i386", "-no-user-config", "-machine", "pc", "-cpu", "pentium",
               "-m", "256", "-nic", "none", "-boot", "a", "-drive",
               "file=boot.img,format=raw,if=floppy,readonly=on", "-drive",
               "file=root.img,format=raw,if=ide", "-display", "none", "-serial", "stdio",
               "-monitor", "none", "-rtc", f"base={year}-12-30T12:00:00", "-no-reboot"]
        with subprocess.Popen(cmd, cwd=temp, stdin=subprocess.DEVNULL,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT) as vm:
            try:
                deadline = time.monotonic() + timeout
                log = bytearray()
                with selectors.DefaultSelector() as sel:
                    sel.register(vm.stdout, selectors.EVENT_READ)
                    while sel.select(max(0, deadline-time.monotonic())):
                        chunk = os.read(vm.stdout.fileno(), 65536)
                        if not chunk or len(log) > 16000000 or time.monotonic() >= deadline:
                            break
                        log.extend(chunk)
                        if b'ARB_STATUS_' in log[-128:] and log.endswith(b'\n'):
                            break
                        if b'ARB_COMPILE_ERROR' in log[-128:]:
                            break
            finally:
                if vm.poll() is None:
                    vm.kill()
        log = bytes(log).replace(b'\r\n', b'\n')
        if (b'gcc version '+version.encode()) not in log or not log.endswith(b'ARB_STATUS_0\n'):
            raise ValueError(f"Guest failed or timed out. Operator log: {log[-1200:]!r}")
        return log.split(b'ARB_START\n', 1)[1].rsplit(b'\nARB_STATUS_', 1)[0]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("problem")
    parser.add_argument("source", type=Path)
    parser.add_argument("--cutoff", type=int, default=1999)
    parser.add_argument("--cache", type=Path, default=ROOT / ".pit-cache")
    args = parser.parse_args()
    try:
        year = profile(args.problem, args.cutoff)
        sys.stdout.buffer.write(run(year, args.source.read_bytes(), sys.stdin.buffer.read(), args.cache))
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        parser.error(str(error))
