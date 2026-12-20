"""Normalize the known ext2 layout after the last host-side disk write."""
from datetime import datetime, timezone
import mmap
import struct


def epoch(year):
    return int(datetime(year, 12, 29, tzinfo=timezone.utc).timestamp())


def normalize(disk, year, audit=False):
    ceiling = epoch(year)
    with open(disk, 'rb' if audit else 'r+b') as f, mmap.mmap(
            f.fileno(), 0, access=mmap.ACCESS_READ if audit else mmap.ACCESS_WRITE) as b:
        def get(pos, fmt='I'):
            return struct.unpack_from('<'+fmt, b, pos)[0]

        def set_field(pos, value, fmt='I'):
            if audit:
                if get(pos, fmt) != value:
                    raise ValueError(f"Unexpected ext2 metadata at {pos}")
            else:
                struct.pack_into('<'+fmt, b, pos, value)

        sb = 1024
        if (get(sb+56, 'H') != 0xef53 or get(sb+24) or get(sb+20) != 1
                or get(sb+88, 'H') != 128 or any(get(sb+x) for x in (92,96,100))):
            raise ValueError("Expected plain ext2, 1 KiB blocks and 128-byte inodes")
        blocks, bpg, ipg = (get(sb+x) for x in (4,32,40))
        groups = (blocks - 1 + bpg - 1) // bpg
        if not ipg or blocks*1024 != len(b) or get(sb) != groups*ipg:
            raise ValueError("Unexpected filesystem geometry")
        count = 0
        for g in range(groups):
            copy = (1+g*bpg)*1024
            if get(copy+56,'H') != 0xef53:
                raise ValueError("Missing ext2 superblock copy")
            # Last mount, write, check and creation, including backup superblocks.
            for field in (44,48,64,264):
                set_field(copy+field, ceiling)
            table = get(2048+32*g+8)*1024
            for i in range(ipg):
                inode = table + 128*i
                if get(inode,'H'):
                    count += 1
                for offset in (8,12,16,20):
                    pos = inode + offset
                    if get(pos)>ceiling:
                        set_field(pos,ceiling)
                # Remove host ownership, setuid and setgid bits.
                for offset in (2,24,120,122):
                    set_field(inode+offset,0,'H')
                set_field(inode,get(inode,'H') & ~0o6000,'H')
        if count < 1:
            raise ValueError("Empty guest image")
        return count
