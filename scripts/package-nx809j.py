#!/usr/bin/env python3
"""Repackage a known NX809J Orange State overlay with a locally built EFI."""
import argparse
import hashlib
from pathlib import Path
import struct
import zlib

MAGIC = b"GBLP1\0\0\0"
FOOTER = b"GBLP1END"
SIZE = 3145728
KNOWN = {
    "333e434e4477c07195bed5bc7558d6f347d007071ee280d5e7ccf68fa1cef727": (1376728, 688128),
    "eb07da101651d0206e531b5b71947e9d4a5df9806a7d21dae43426485db1b16d": (1376728, 688128),
    "e3691453b1124a62203d5fe5ca41b8d2d6b244c8fc14e37a35f550cd91fb49c5": (1413656, 724992),
    "d79f2bbdbc1fa2c5ed31fa40fbc9a2a9702c59679d5afca65e621d9bcb1ce3fb": (1413656, 724992),
}
def sha(data):
    return hashlib.sha256(data).digest()
def require(test, message):
    if not test:
        raise ValueError(message)
def align(n):
    return (n + 15) & ~15

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--efi", type=Path, required=True)
    p.add_argument("--template", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    raw = args.template.read_bytes()
    require(sha(raw).hex() in KNOWN, "unrecognized template; use the known NX809J working image or exact backup")
    end, start = KNOWN[sha(raw).hex()]
    payload = raw[start:end]
    magic, version, hsize, flags, total, count, crc = struct.unpack_from("<8sHHIIII", payload)
    require((magic, version, hsize, flags) == (MAGIC, 1, 28, 1), "unexpected header")
    require(total == len(payload) and payload[-8:] == FOOTER and zlib.crc32(payload[:24]) == crc, "bad container")
    require(count in (3, 4), "unexpected entry count")
    entries = {}
    for i in range(count):
        typ, fl, off, n, reserved, digest = struct.unpack_from("<HHIII32s", payload, 28 + 48*i)
        require(not fl and not reserved and typ not in entries and off >= align(28+48*count) and off%16 == 0 and off+n <= total-8, "bad entry")
        data = payload[off:off+n]
        require(sha(data) == digest, "entry hash failure")
        entries[typ] = data
    manifest = struct.pack("<4sHH8x", b"GMAN", 1, 2)
    require(set(entries) in ({1, 2, 16}, {1, 2, 16, 32}) and len(entries[16]) == 120, "wrong profile")
    require(32 not in entries or entries[32] == manifest, "unexpected manifest")
    entries[32] = manifest
    offset = align(28 + 48*len(entries))
    records = []
    for typ, data in sorted(entries.items()):
        records.append((typ, offset, data))
        offset = align(offset + len(data))
    out = bytearray(offset + 8)
    struct.pack_into("<8sHHIIII", out, 0, MAGIC, 1, 28, 1, len(out), len(records), 0)
    struct.pack_into("<I", out, 24, zlib.crc32(out[:24]))
    for i, (typ, offset, data) in enumerate(records):
        struct.pack_into("<HHIII32s", out, 28+48*i, typ, 0, offset, len(data), 0, sha(data))
        out[offset:offset+len(data)] = data
    out[-8:] = FOOTER
    efi = args.efi.read_bytes()
    require(efi[:2] == b"MZ" and len(efi) >= 64, "not PE EFI")
    pe = struct.unpack_from("<I", efi, 60)[0]
    require(pe+24 <= len(efi) and efi[pe:pe+4] == b"PE\0\0" and struct.unpack_from("<H", efi, pe+4)[0] == 0xaa64, "not AArch64 EFI")
    require(b"gbl-chainload-nx809j" in efi, "not NX809J build")
    image = efi + out
    require(len(image) <= SIZE, "image exceeds known EFISP capacity")
    with args.out.open("xb") as f:
        f.write(image)
    print(f"{args.out}: {len(image)} bytes; SHA256={sha(image).hex()}")
if __name__ == "__main__":
    main()
