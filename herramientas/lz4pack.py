import struct

def lz4_compress(src):
    n = len(src)
    out = bytearray()
    table = {}
    i = 0
    anchor = 0
    MFLIMIT = 12
    while i + 4 <= n:
        key = src[i:i + 4]
        ref = table.get(key)
        table[key] = i
        if ref is not None and 0 < i - ref <= 65535:
            ml = 4
            maxml = min(n - i, 65535 + 4)
            # ref < i (offset > 0) y ml < n - i, asi que ref + ml < n: nunca se
            # sale de src aunque el match se solape con lo ya emitido
            while ml < maxml and src[ref + ml] == src[i + ml]:
                ml += 1
            lit = i - anchor
            token_pos = len(out)
            out.append(0)
            if lit >= 15:
                out[token_pos] = 0xF0
                l = lit - 15
                while l >= 255:
                    out.append(255); l -= 255
                out.append(l)
            else:
                out[token_pos] = lit << 4
            out += src[anchor:i]
            off = i - ref
            out.append(off & 0xFF); out.append(off >> 8)
            mlc = ml - 4
            if mlc >= 15:
                out[token_pos] |= 0x0F
                l = mlc - 15
                while l >= 255:
                    out.append(255); l -= 255
                out.append(l)
            else:
                out[token_pos] |= mlc
            i += ml
            anchor = i
            continue
        i += 1
    lit = n - anchor
    token_pos = len(out)
    out.append(0)
    if lit >= 15:
        out[token_pos] = 0xF0
        l = lit - 15
        while l >= 255:
            out.append(255); l -= 255
        out.append(l)
    else:
        out[token_pos] = lit << 4
    out += src[anchor:]
    return bytes(out)


def pack_lz4_entry(data):
    blk = lz4_compress(data)
    return struct.pack('<I', 12 + len(blk)) + b'4ZL_' + struct.pack('<I', len(data)) + blk


def build_raw_archive(names, datas):
    """names: list[str]; datas: list[bytes] or list[(size,off,comp) marker]"""
    fi = bytearray()
    fs = bytearray()
    for d in datas:
        off = len(fs)
        fi += struct.pack('<III', len(d), off, 0)
        fs += d
    fl = ''.join(n + '\r\n' for n in names).encode('cp1252')
    return bytes(fi), fl, bytes(fs)
