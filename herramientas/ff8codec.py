# FF8 Remastered text codec (western single-byte charset + JP 2-byte glyphs)
import re, struct

# ---------- western table ----------
WEST = {}
WEST[0x20] = ' '
for i, c in enumerate('0123456789'):
    WEST[0x21 + i] = c
WEST.update({0x2b: '%', 0x2c: '/', 0x2d: ':', 0x2e: '!', 0x2f: '?', 0x30: '\u2026',
             0x31: '+', 0x32: '-', 0x33: '=', 0x34: '*', 0x35: '&', 0x36: '\u300c',
             0x37: '\u300d', 0x38: '(', 0x39: ')', 0x3a: '\u00b7', 0x3b: '.', 0x3c: ',',
             0x3d: '~', 0x3e: '\u201d', 0x3f: '\u201c', 0x40: '\u2018', 0x41: '#',
             0x42: '$', 0x43: '\u2019', 0x44: '_'})
for i in range(26):
    WEST[0x45 + i] = chr(ord('A') + i)
for i in range(26):
    WEST[0x5f + i] = chr(ord('a') + i)
UP = "\u00c0\u00c1\u00c2\u00c4\u00c7\u00c8\u00c9\u00ca\u00cb\u00cc\u00cd\u00ce\u00cf\u00d1\u00d2\u00d3\u00d4\u00d6\u00d9\u00da\u00db\u00dc\u0152\u00df"
LO = "\u00e0\u00e1\u00e2\u00e4\u00e7\u00e8\u00e9\u00ea\u00eb\u00ec\u00ed\u00ee\u00ef\u00f1\u00f2\u00f3\u00f4\u00f6\u00f9\u00fa\u00fb\u00fc\u0153"
for i, c in enumerate(UP):
    WEST[0x79 + i] = c
for i, c in enumerate(LO):
    WEST[0x91 + i] = c
WEST.update({0xa9: '[', 0xaa: ']', 0xab: '\u25a0', 0xac: '\u25cb', 0xad: '\u2666',
             0xae: '\u3010', 0xaf: '\u3011', 0xb0: '\u25a1', 0xb2: '\u300e', 0xb3: '\u300f',
             0xb5: ';', 0xb7: '\u00af', 0xb8: '\u00d7', 0xbb: '\u2193', 0xbc: '\u00b0',
             0xbd: '\u00a1', 0xbe: '\u00bf', 0xbf: '\u2500', 0xc0: '\u00ab', 0xc1: '\u00bb',
             0xc2: '\u00b1', 0xc3: '\u266b', 0xc5: '\u2191', 0xc9: '\u2122', 0xca: '<',
             0xcb: '>', 0xe2: '\u00ae'})
DTE = ["in", "e ", "ne", "to", "re", "HP", "l ", "ll", "GF", "nt", "il", "o ", "ef", "on",
       " w", " r", "wi", "fi", "EC", "s ", "ar", "FE", " S", "ag"]
for i, s in enumerate(DTE):
    WEST[0xe8 + i] = '{' + s + '}'

WEST_ENC = {}
for k, v in WEST.items():
    if v.startswith('{') and v.endswith('}'):
        continue
    WEST_ENC.setdefault(v, k)

# ---------- japanese tables ----------
def _load_jp_tables(path=None):
    if path is None:
        import os
        here = os.path.dirname(os.path.abspath(__file__))
        path = os.path.join(here, 'sysfnt_jp.txt')
    raw = open(path, 'rb').read().decode('utf-8')
    items = re.findall(r'"((?:[^"\\]|\\.)*)"', raw)
    return [items[i * 224:(i + 1) * 224] for i in range(3)] + [items[672:]]

JP_TABLES = None
def jp_tables():
    global JP_TABLES
    if JP_TABLES is None:
        JP_TABLES = _load_jp_tables()
    return JP_TABLES

# ---------- control code descriptions ----------
NAMES = ["Squall", "Zell", "Irvine", "Quistis", "Rinoa", "Selphie", "Seifer", "Edea",
         "Laguna", "Kiros", "Ward", "Angelo", "Griever", "Boko"]
COLORS = ["DarkGrey", "Grey", "Yellow", "Red", "Green", "Blue", "Purple", "White",
          "DarkGreyBlink", "GreyBlink", "YellowBlink", "RedBlink", "GreenBlink", "BlueBlink",
          "PurpleBlink", "WhiteBlink"]
LOCS = ["Galbadia", "Esthar", "Balamb", "Dollet", "Timber", "Trabia", "Centra", "Horizon"]


def dec_west(bs, strict=False):
    out = []
    i = 0
    n = len(bs)
    while i < n:
        c = bs[i]; i += 1
        if c == 0:
            break
        if c == 1:
            out.append('{NewPage}')
        elif c == 2:
            out.append('\n')
        elif c == 3:
            if i < n:
                o = bs[i]; i += 1
                out.append('{Name%02X}' % o)
            else:
                out.append('{x03}')
        elif c == 4:
            if i < n:
                o = bs[i]; i += 1
                out.append('{Var%02X}' % o)
            else:
                out.append('{x04}')
        elif c == 5:
            if i < n:
                o = bs[i]; i += 1
                out.append('{Icon%02X}' % o)
            else:
                out.append('{x05}')
        elif c == 6:
            if i < n:
                o = bs[i]; i += 1
                out.append('{Color%02X}' % o)
            else:
                out.append('{x06}')
        elif c == 9:
            if i < n:
                o = bs[i]; i += 1
                out.append('{Wait%02X}' % o)
            else:
                out.append('{x09}')
        elif c == 0x0a:
            if i < n:
                o = bs[i]; i += 1
                out.append('{Val%02X}' % o)
            else:
                out.append('{x0a}')
        elif c == 0x0b:
            if i < n:
                o = bs[i]; i += 1
                out.append('{Cur%02X}' % o)
            else:
                out.append('{x0b}')
        elif c == 0x0c:
            if i < n:
                o = bs[i]; i += 1
                out.append('{GF%02X}' % o)
            else:
                out.append('{x0c}')
        elif c == 0x0e:
            if i < n:
                o = bs[i]; i += 1
                out.append('{Loc%02X}' % o)
            else:
                out.append('{x0e}')
        elif c == 0x1c:
            if i < n:
                o = bs[i]; i += 1
                if o >= 0x20:
                    out.append('{Jp%03d}' % (o - 0x20))
                else:
                    out.append('{x1c%02x}' % o)
            else:
                out.append('{x1c}')
        elif c <= 0x1f:
            if i < n:
                o = bs[i]; i += 1
                out.append('{x%02x%02x}' % (c, o))
            else:
                out.append('{x%02x}' % c)
        else:
            ch = WEST.get(c)
            if ch is None:
                if strict:
                    raise ValueError('unknown byte %02x' % c)
                out.append('{x%02x}' % c)
            else:
                out.append(ch)
    return ''.join(out)


def dec_jp(bs):
    tabs = jp_tables()
    out = []
    i = 0
    n = len(bs)
    while i < n:
        c = bs[i]; i += 1
        if c == 0:
            break
        if c in (0x19, 0x1a, 0x1b):
            if i < n:
                o = bs[i]; i += 1
                if o >= 0x20:
                    t = tabs[c - 0x19 + 1]
                    out.append(t[o - 0x20] if o - 0x20 < len(t) else '{x%02x%02x}' % (c, o))
                else:
                    out.append('{x%02x%02x}' % (c, o))
            else:
                out.append('{x%02x}' % c)
        else:
            out.append(dec_west(bytes([c]) + bs[i:] if False else bytes([c])))
    # the loop above is wrong for multibyte; redo properly below
    return _dec_jp_full(bs)


def _dec_jp_full(bs):
    tabs = jp_tables()
    out = []
    i = 0
    n = len(bs)
    two = {0x03, 0x04, 0x05, 0x06, 0x09, 0x0a, 0x0b, 0x0c, 0x0e}
    while i < n:
        c = bs[i]
        if c == 0:
            break
        if c in (0x19, 0x1a, 0x1b):
            i += 1
            if i < n:
                o = bs[i]; i += 1
                if o >= 0x20:
                    t = tabs[c - 0x19 + 1]
                    out.append(t[o - 0x20] if o - 0x20 < len(t) else '{x%02x%02x}' % (c, o))
                else:
                    out.append('{x%02x%02x}' % (c, o))
            else:
                out.append('{x%02x}' % c)
            continue
        if c == 1:
            out.append('{NewPage}'); i += 1
        elif c == 2:
            out.append('\n'); i += 1
        elif c == 0x1c:
            i += 1
            if i < n:
                o = bs[i]; i += 1
                out.append('{Jp%03d}' % (o - 0x20) if o >= 0x20 else '{x1c%02x}' % o)
            else:
                out.append('{x1c}')
        elif c <= 0x1f:
            i += 1
            if i < n:
                o = bs[i]; i += 1
                out.append('{x%02x%02x}' % (c, o))
            else:
                out.append('{x%02x}' % c)
        else:
            ch = tabs[0][c - 0x20] if c - 0x20 < len(tabs[0]) else None
            out.append(ch if ch is not None else '{x%02x}' % c)
            i += 1
    return ''.join(out)


# ---------- encoder ----------
TOKEN = re.compile(r'\{([A-Za-z0-9]+)\}|\\n')

def enc_west(s):
    out = bytearray()
    i = 0
    n = len(s)
    while i < n:
        if s[i] == '{':
            j = s.find('}', i)
            if j > i:
                tok = s[i + 1:j]
                b = _token_bytes_west(tok)
                if b is not None:
                    out += b
                    i = j + 1
                    continue
        ch = s[i]
        if ch == '\n':
            out.append(0x02)
        elif ch == '\u3000':
            out += b'\x20\x20'
        else:
            b = WEST_ENC.get(ch)
            if b is None:
                raise ValueError('cannot encode %r (U+%04X) in %r' % (ch, ord(ch), s[max(0, i - 30):i + 30]))
            out.append(b)
        i += 1
    return bytes(out)


def _token_bytes_west(tok):
    m = re.fullmatch(r'(Name|Var|Icon|Color|Wait|Val|Cur|GF|Loc)([0-9A-Fa-f]{2})', tok)
    if m:
        kind = m.group(1)
        code = {'Name': 3, 'Var': 4, 'Icon': 5, 'Color': 6, 'Wait': 9, 'Val': 0x0a,
                'Cur': 0x0b, 'GF': 0x0c, 'Loc': 0x0e}[kind]
        return bytes([code, int(m.group(2), 16)])
    if tok == 'NewPage':
        return b'\x01'
    if tok in DTE:
        return bytes([0xe8 + DTE.index(tok)])
    if tok.startswith('Jp') and tok[2:].isdigit():
        return bytes([0x1c, 0x20 + int(tok[2:])])
    m = re.fullmatch(r'x([0-9A-Fa-f]{2})([0-9A-Fa-f]{2})?', tok)
    if m:
        return bytes(int(m.group(k), 16) for k in (1, 2) if m.group(k))
    return None


# ---------- MSD ----------
def msd_texts(data):
    if len(data) < 4:
        return []
    first = struct.unpack_from('<I', data, 0)[0]
    if first < 4 or first % 4 or first > len(data):
        return []
    n = first // 4
    if 4 * n > len(data):
        return []
    offs = list(struct.unpack_from('<%dI' % n, data, 0))
    res = []
    for j, o in enumerate(offs):
        end = offs[j + 1] if j + 1 < n else len(data)
        if o > len(data) or end < o or end > len(data):
            res.append(b'')
            continue
        seg = data[o:end]
        z = seg.find(b'\x00')
        if z >= 0:
            seg = seg[:z]
        res.append(seg)
    return res


def msd_build(strings):
    """strings: list of encoded bytes (without terminator)."""
    n = len(strings)
    header = 4 * n
    body = bytearray()
    offs = []
    cur = header
    for s in strings:
        offs.append(cur)
        body += s + b'\x00'
        cur += len(s) + 1
    # pad so total is at least header
    return struct.pack('<%dI' % n, *offs) + bytes(body)


def msd_build_padded(strings, min_size=0):
    data = msd_build(strings)
    if len(data) < min_size:
        data += b'\x00' * (min_size - len(data))
    return data
