"""Bedrock .brarchive parser/builder (reverse-engineered format).

Format (verified against ui.brarchive / textures/ui.brarchive):
  header 16 bytes: magic[8] + u32 entry_count + u32 version(=1)
  directory: entry_count slots x 256 bytes starting at offset 16:
      byte 0     : filename length (u8)
      bytes 1..  : filename (zero-padded)
      u32 @248   : data offset relative to data_start
      u32 @252   : data size
  data: file contents concatenated in slot order.
Rebuilding an unmodified archive must reproduce the original byte-for-byte
(header preserved verbatim, zero padding).
"""
import struct


def parse(data: bytes):
    assert len(data) >= 16
    count = struct.unpack_from("<I", data, 8)[0]
    version = struct.unpack_from("<I", data, 12)[0]
    slots = []
    for k in range(count):
        off = 16 + k * 256
        nl = data[off]
        name = data[off + 1:off + 1 + nl].decode()
        rel, size = struct.unpack_from("<II", data, off + 248)
        slots.append([name, rel, size])
    data_start = 16 + count * 256
    files = {}
    gaps = []  # padding bytes after each file (to next file / EOF)
    for idx, (name, rel, size) in enumerate(slots):
        files[name] = data[data_start + rel:data_start + rel + size]
        end = data_start + rel + size
        nxt = data_start + slots[idx + 1][1] if idx + 1 < len(slots) else len(data)
        gaps.append(data[end:nxt])
    return {"header": data[:16], "count": count, "version": version,
            "slots": slots, "files": files, "data_start": data_start, "gaps": gaps}


def build(arch, files: dict) -> bytes:
    """Rebuild archive from parsed arch (for header/count/order) with replaced file contents."""
    out = bytearray()
    out += arch["header"]
    dir_start = len(out)
    out += b"\x00" * (arch["count"] * 256)
    offsets = {}
    rel = 0
    body = bytearray()
    for idx, (name, _rel, _size) in enumerate(arch["slots"]):
        content = files[name]
        offsets[name] = (rel, len(content))
        body += content
        rel += len(content)
        gap = arch["gaps"][idx] if "gaps" in arch else b""
        body += gap
        rel += len(gap)
    for k, (name, _r, _s) in enumerate(arch["slots"]):
        off = dir_start + k * 256
        nb = name.encode()
        out[off] = len(nb)
        out[off + 1:off + 1 + len(nb)] = nb
        o, s = offsets[name]
        struct.pack_into("<II", out, off + 248, o, s)
    out += body
    return bytes(out)


def patch(data: bytes, replacements: dict) -> bytes:
    """Surgical patch: replace file contents inside an archive.

    Splices new content at each target's data offset and shifts the
    relative offsets of all subsequent non-zero entries by the size delta.
    Everything else (header, directory padding, orphan/zero-size slots and
    their data) stays byte-identical. Replacements are applied from the
    last file backwards so earlier offsets stay valid during splicing.
    """
    arch = parse(data)
    slots = arch["slots"]  # [name, rel, size]
    ds = arch["data_start"]
    by_name = {n: i for i, (n, _, _) in enumerate(slots)}
    out = bytearray(data)
    # current rel per slot (mutated as splices shift tails)
    cur_rel = [r for _, r, _ in slots]
    cur_size = [s for _, _, s in slots]
    for name in sorted(replacements, key=lambda n: cur_rel[by_name[n]], reverse=True):
        idx = by_name[name]
        new = replacements[name]
        start = ds + cur_rel[idx]
        old_size = cur_size[idx]
        delta = len(new) - old_size
        out[start:start + old_size] = new
        cur_size[idx] = len(new)
        if delta != 0:
            for j in range(idx + 1, len(slots)):
                if cur_size[j] != 0 or cur_rel[j] != 0:
                    cur_rel[j] += delta
    # rewrite directory offset/size fields
    for k, (name, _r, _s) in enumerate(slots):
        off = 16 + k * 256
        struct.pack_into("<II", out, off + 248, cur_rel[k], cur_size[k])
    return bytes(out)
