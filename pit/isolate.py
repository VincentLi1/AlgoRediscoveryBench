"""Apply a host policy before QEMU sees any guest bytes."""
from pathlib import Path
import shutil
import subprocess
import sys


def libraries(exe):
    # Resolve the absolute install names used by Homebrew. Unknown dependencies
    # receive no permission. Never grant access to the entire install prefix.
    pending, seen = {exe}, set()
    while pending:
        lines = subprocess.check_output(
            ["/usr/bin/otool", "-L", *sorted(pending)], text=True
        ).splitlines()
        seen.update(pending)
        pending = set()
        for line in lines:
            if not line.startswith("\t/") or line.startswith(("\t/usr/lib/", "\t/System/")):
                continue
            lib = Path(line.strip().split(" (compatibility version")[0]).resolve()
            if lib not in seen and lib.is_file():
                pending.add(lib)
    return sorted(seen)


def isolate(cmd, work):
    if sys.platform != "darwin" or not Path("/usr/bin/sandbox-exec").is_file():
        raise ValueError("This runner requires macOS sandbox-exec. No unrestricted fallback.")
    binary = shutil.which(cmd[0])
    if not binary:
        raise ValueError("Missing QEMU")
    exe = Path(binary).resolve()
    work = work.resolve()
    scratch = work / "scratch"
    scratch.mkdir(mode=0o700)
    params = {"EXE": exe, "ROM": exe.parent.parent / "share/qemu",
              "BOOT": work / "boot.img", "DISK": work / "root.img", "TMP": scratch}
    policy = Path(__file__).with_name("qemu.sb").read_text()
    for i, lib in enumerate(libraries(exe)):
        params[f"LIB{i}"] = lib
        policy += f'\n(allow file-read* file-map-executable (literal (param "LIB{i}")))'
    args = ["/usr/bin/sandbox-exec"]
    for key, value in params.items():
        args.extend(["-D", f"{key}={value}"])
    env = {"PATH": "/usr/bin:/bin", "LC_ALL": "C", "HOME": "/nonexistent",
           "TMPDIR": str(scratch)}
    return [*args, "-p", policy, str(exe), *cmd[1:]], env
