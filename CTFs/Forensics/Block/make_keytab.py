#!/usr/bin/env python3
"""Build a Wireshark-friendly keytab (RC4-HMAC) from NT hashes.

Usage: python3 make_keytab.py user:nthash [user:nthash ...]
Writes: block.keytab
"""
import struct
import sys

REALM = b"BLOCK.THM"


def counted(data):
    return struct.pack(">H", len(data)) + data


def entry(user, nthash):
    body = struct.pack(">H", 1) + counted(REALM) + counted(user.encode())
    body += struct.pack(">IIB", 1, 0, 1)  # name type, timestamp, kvno
    body += struct.pack(">H", 23) + counted(bytes.fromhex(nthash))  # 23 = RC4-HMAC
    body += struct.pack(">I", 1)  # 32-bit kvno
    return struct.pack(">i", len(body)) + body


if len(sys.argv) < 2:
    sys.exit(__doc__)

with open("block.keytab", "wb") as f:
    f.write(b"\x05\x02")  # keytab format version
    for arg in sys.argv[1:]:
        f.write(entry(*arg.split(":", 1)))
