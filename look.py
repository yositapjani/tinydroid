"""look.py <font> <script> <sequence of code points in hex> ...: which lookups of GSUB touch these characters or what becomes of them"""
import struct, sys
d = open(sys.argv[1], 'rb').read(); u16 = lambda o: struct.unpack_from('>H', d, o)[0]; u32 = lambda o: struct.unpack_from('>I', d, o)[0]
b0 = u32(12) if d[:4] == b'ttcf' else 0
T = {d[b0 + 12 + 16 * i:b0 + 16 + 16 * i].decode(): u32(b0 + 20 + 16 * i) for i in range(u16(b0 + 4))}
print('====', sys.argv[1], len(d), 'bytes,', ' '.join(T)); c = T['cmap']; subs = {}
for i in range(u16(c + 2)): subs[(u16(c + 4 + 8 * i), u16(c + 6 + 8 * i))] = c + u32(c + 8 + 8 * i)
print('cmap', {k: u16(v) for k, v in subs.items()})
def gid(ch):
    for o in subs.values():
        f = u16(o)
        if f == 12:
            for i in range(u32(o + 12)):
                a, b, g = struct.unpack_from('>III', d, o + 16 + 12 * i)
                if a <= ch <= b: return g + ch - a
        elif f == 4 and ch < 65536:
            n = u16(o + 6) // 2
            for i in range(n):
                if ch <= u16(o + 14 + 2 * i):
                    s = u16(o + 16 + 2 * n + 2 * i)
                    if ch < s: break
                    q = o + 16 + 6 * n + 2 * i; r = u16(q); dl = u16(o + 16 + 4 * n + 2 * i)
                    g = (ch + dl) & 65535 if r == 0 else u16(q + r + 2 * (ch - s))
                    if r and g: g = (g + dl) & 65535
                    if g: return g
                    break
    return 0
def cov(o):
    if u16(o) == 1: return {u16(o + 4 + 2 * i): i for i in range(u16(o + 2))}
    r = {}
    for i in range(u16(o + 2)):
        a, b, s = struct.unpack_from('>HHH', d, o + 4 + 6 * i)
        for x in range(a, b + 1): r[x] = s + x - a
    return r
nh = u16(T['hhea'] + 34); adv = lambda g: u16(T['hmtx'] + 4 * min(g, nh - 1)); upem = u16(T['head'] + 18)
g = T['GSUB']; sl, fl, ll = g + u16(g + 4), g + u16(g + 6), g + u16(g + 8); want = sys.argv[2]; feats = {}
for i in range(u16(sl)):
    t = d[sl + 2 + 6 * i:sl + 6 + 6 * i].decode(); s = sl + u16(sl + 6 + 6 * i); q = s + u16(s) if u16(s) else 0
    l = [u16(q + 6 + 2 * k) for k in range(u16(q + 4))] if q else []; print('script', t, 'required', q and u16(q + 2), 'features', ' '.join(d[fl + 2 + 6 * f:fl + 6 + 6 * f].decode() for f in l), 'languages', [d[s + 4 + 6 * k:s + 8 + 6 * k].decode() for k in range(u16(s + 2))])
    if t == want:
        for f in l: o = fl + u16(fl + 6 + 6 * f); feats.setdefault(d[fl + 2 + 6 * f:fl + 6 + 6 * f].decode(), []).extend(u16(o + 4 + 2 * k) for k in range(u16(o + 2)))
print('lookups of', want, feats)
def real(l): return [(u16(s + 2), s + u32(s + 4)) if u16(l) == 7 else (u16(l), s) for s in (l + u16(l + 6 + 2 * k) for k in range(u16(l + 4)))]
at = lambda i: ll + u16(ll + 2 + 2 * i)
gd = T.get('GDEF'); classes = gd + u16(gd + 4) if gd and u16(gd + 4) else 0
def cls(g):
    if not classes: return None
    if u16(classes) == 1: s = u16(classes + 2); return u16(classes + 6 + 2 * (g - s)) if s <= g < s + u16(classes + 4) else 0
    for i in range(u16(classes + 2)):
        a, b, k = struct.unpack_from('>HHH', d, classes + 4 + 6 * i)
        if a <= g <= b: return k
    return 0
for seq in sys.argv[3:]:
    ch = [int(x, 16) for x in seq.split('+')]; gs = [gid(x) for x in ch]; print('---', seq, 'glyphs', [(x, adv(x) / upem, cls(x)) for x in gs]); known = {x: {x} for x in gs}
    for round_ in range(3):
        for i in range(u16(ll)):
            for t, s in real(at(i)):
                allg = set().union(*known.values())
                if t == 1:
                    co = cov(s + u16(s + 2))
                    for x in allg:
                        if x in co:
                            y = (x + u16(s + 4)) & 65535 if u16(s) == 1 else u16(s + 6 + 2 * co[x])
                            for k in known: known[k] |= {y} if x in known[k] else set()
    print('   and their other forms', {k: sorted(v) for k, v in known.items()}); allg = set().union(*known.values())
    for i in range(u16(ll)):
        l = at(i); names = [n for n, v in feats.items() if i in v]
        for t, s in real(l):
            if t == 4:
                co = cov(s + u16(s + 2))
                for x in allg:
                    if x not in co: continue
                    ls = s + u16(s + 6 + 2 * co[x])
                    for j in range(u16(ls)):
                        y = ls + u16(ls + 2 + 2 * j); comp = [u16(y + 4 + 2 * q) for q in range(u16(y + 2) - 1)]
                        if all(z in allg for z in comp): print('   lookup', i, names, 'flag', u16(l + 2), 'ligature', [x] + comp, '->', u16(y))
            elif t in (5, 6):
                f = u16(s)
                if f == 3 and t == 6:
                    o = s + 2; lists = []
                    for _ in range(3): n = u16(o); lists.append([cov(s + u16(o + 2 + 2 * k)) for k in range(n)]); o += 2 + 2 * n
                    if lists[1] and any(x in lists[1][0] for x in allg): print('   lookup', i, names, 'flag', u16(l + 2), 'chain 3: before', [any(x in q for x in allg) for q in lists[0]], 'input', [any(x in q for x in allg) for q in lists[1]], 'after', [any(x in q for x in allg) for q in lists[2]], 'then', [(u16(o + 2 + 4 * k), u16(o + 4 + 4 * k)) for k in range(u16(o))])
                else:
                    co = cov(s + u16(s + 2)); hit = [x for x in allg if x in co]
                    if hit: print('   lookup', i, names, 'flag', u16(l + 2), 'context type', t, 'format', f, 'covers', hit)
            elif t in (2, 3):
                hit = [x for x in allg if x in cov(s + u16(s + 2))]
                if hit: print('   lookup', i, names, 'type', t, 'covers', hit)
