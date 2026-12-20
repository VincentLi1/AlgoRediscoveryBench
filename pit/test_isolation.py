"""Run a harmless probe under the emulator's host policy."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from isolate import isolate

PROBE = r"""
#include <fcntl.h>
#include <unistd.h>
#include <sys/socket.h>
#include <netinet/in.h>
#include <errno.h>
int main(void) {
    if (open("boot.img", O_RDONLY) < 0 || open("root.img", O_RDWR) < 0) return 1;
    if (open("canary", O_RDONLY) >= 0 || errno != EPERM) return 2;
    if (open("canary", O_WRONLY) >= 0 || errno != EPERM) return 3;
    if (open("boot.img", O_WRONLY) >= 0 || errno != EPERM) return 4;
    int fd = socket(AF_INET, SOCK_STREAM, 0);
    if (fd >= 0) {
        struct sockaddr_in addr = {0};
        addr.sin_family = AF_INET;
        addr.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
        addr.sin_port = htons(1);
        if (connect(fd, (struct sockaddr *)&addr, sizeof(addr)) == 0) return 5;
    }
    if (errno != EPERM && errno != EACCES) return 6;
    if (fork() >= 0 || errno != EPERM) return 7;
    return 0;
}
"""


class HostTests(unittest.TestCase):
    def test_no_fallback(self):
        with patch("sys.platform", "unsupported"), self.assertRaises(ValueError):
            isolate(["qemu-system-i386"], Path("."))

    @unittest.skipUnless(sys.platform == "darwin", "macOS sandbox policy")
    def test_policy(self):
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory)
            for name in ("canary", "boot.img", "root.img"):
                (work / name).write_bytes(b"fixture")
            probe = work / "probe"
            subprocess.run(["cc", "-x", "c", "-", "-o", probe], input=PROBE,
                           text=True, check=True)
            cmd, env = isolate([str(probe)], work)
            subprocess.run(cmd, cwd=work, env=env, check=True, timeout=10)


if __name__ == "__main__":
    unittest.main()
