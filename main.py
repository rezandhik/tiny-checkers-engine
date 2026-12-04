import json, os, sys, urllib.request
ENV = os.environ.get("MAKEFUN_ENV_URL") or sys.exit("MAKEFUN_ENV_URL is not set")
E = 0x0F0F0F0F; O = 0xF0F0F0F0; NA = 0xFEFEFEFE; NH = 0x7F7F7F7F; M32 = 0xFFFFFFFF
FARB = 0xF0000000; FARW = 0xF
NODES = 0; LIMIT = 30000; REMAIN = 9000000; TT = {}

def ur(x): return ((x & E & NH) << 4 | (x & O & NH) << 5) & M32
def ul(x): return ((x & E & NA) << 3 | (x & O & NA) << 4) & M32
def dr(x): return ((x & E & NH) >> 4 | (x & O & NH) >> 3)
def dl(x): return ((x & E & NA) >> 5 | (x & O & NA) >> 4)
S = (ur, ul, dr, dl)

def jc(b, U, T, black, path, caps, out, king):
    em = ~(U | T | b) & M32
    dirs = (0, 1, 2, 3) if king else (0, 1) if black else (2, 3)
    found = False
    for d in dirs:
        m = S[d](b) & T
        if m:
            l = S[d](m) & em
            if l:
                found = True
                ls = l.bit_length() - 1
                nc = caps | m
                if not king and (l & (FARB if black else FARW)):
                    out.append((path + (ls,), nc))
                else:
                    jc(l, U, T ^ m, black, path + (ls,), nc, out, king)
    if not found and len(path) > 1:
        out.append((path, caps))

def gen(U, T, KU, KT, black, caps_only=False):
    em = ~(U | T) & M32
    men = U & ~KU
    if black:
        c = (ur(ur(men) & T) | ul(ul(men) & T)) & em
    else:
        c = (dr(dr(men) & T) | dl(dl(men) & T)) & em
    c |= (ur(ur(KU) & T) | ul(ul(KU) & T) | dr(dr(KU) & T) | dl(dl(KU) & T)) & em
    if c:
        out = []
        m = men
        while m:
            b = m & -m; m ^= b
            jc(b, U ^ b, T, black, (b.bit_length() - 1,), 0, out, False)
        k = KU
        while k:
            b = k & -k; k ^= b
            jc(b, U ^ b, T, black, (b.bit_length() - 1,), 0, out, True)
        return out
    if caps_only:
        return []
    out = []
    if black:
        t1 = ur(men) & em; t2 = ul(men) & em
        inv = (dl, dr)
    else:
        t1 = dr(men) & em; t2 = dl(men) & em
        inv = (ul, ur)
    for t, f in ((t1, inv[0]), (t2, inv[1])):
        while t:
            l = t & -t; t ^= l
            out.append((((f(l).bit_length() - 1), l.bit_length() - 1), 0))
    for t, f in ((ur(KU) & em, dl), (ul(KU) & em, dr), (dr(KU) & em, ul), (dl(KU) & em, ur)):
        while t:
            l = t & -t; t ^= l
            out.append((((f(l).bit_length() - 1), l.bit_length() - 1), 0))
    return out

def apply(path, caps, U, T, KU, KT, black):
    frm, to = path[0], path[-1]
    fb, tb = 1 << frm, 1 << to
    wk = KU & fb
    crown = (not wk) and (tb & (FARB if black else FARW))
    U2 = (U ^ fb) | tb
    KU2 = (KU & ~fb) | (tb if (wk or crown) else 0)
    T2 = T ^ caps
    KT2 = KT & ~caps
    return T2, U2, KT2, KU2, not black

def adv(x, up):
    a = (x & 0xFFFF0000).bit_count() * 4 + (x & 0xFF00FF00).bit_count() * 2 + (x & 0xF0F0F0F0).bit_count()
    return a if up else x.bit_count() * 7 - a

def ev(U, T, KU, KT, black):
    um = U & ~KU; tm = T & ~KT
    s = (um.bit_count() - tm.bit_count()) * 100 + (KU.bit_count() - KT.bit_count()) * 175
    s += (adv(um, black) - adv(tm, not black)) * 5
    if black:
        s += (um & 0xF).bit_count() * 8 - (tm >> 28).bit_count() * 8
    else:
        s += (um >> 28).bit_count() * 8 - (tm & 0xF).bit_count() * 8
    s += (KU & 0xFFFF00).bit_count() * 3 - (KT & 0xFFFF00).bit_count() * 3
    n = (U | T).bit_count()
    if n <= 12:
        s = s * (100 + (12 - n) * 4) // 100
    return s

def has_quiet(U, T, KU, black):
    em = ~(U | T) & M32
    men = U & ~KU
    f = (ur(men) | ul(men)) if black else (dr(men) | dl(men))
    g = ur(KU) | ul(KU) | dr(KU) | dl(KU)
    return (f | g) & em != 0

def qs(U, T, KU, KT, black, alpha, beta, ply):
    stand = ev(U, T, KU, KT, black)
    if stand >= beta:
        return beta
    if stand > alpha:
        alpha = stand
    if ply > 60:
        return alpha
    caps = gen(U, T, KU, KT, black, caps_only=True)
    if not caps:
        if not has_quiet(U, T, KU, black):
            return -99999 + ply
        return alpha
    caps.sort(key=lambda mv: -mv[1].bit_count())
    for path, cp in caps:
        U2, T2, KU2, KT2, b2 = apply(path, cp, U, T, KU, KT, black)
        s = -qs(U2, T2, KU2, KT2, b2, -beta, -alpha, ply + 1)
        if s > alpha:
            alpha = s
            if alpha >= beta:
                return beta
    return alpha

class Abort(Exception):
    pass

def search(U, T, KU, KT, black, depth, alpha, beta, ply):
    global NODES
    NODES += 1
    if NODES > LIMIT:
        raise Abort
    key = (U, T, KU, KT, black)
    ent = TT.get(key)
    if ent and ent[0] >= depth:
        d0, flag, val, bm = ent
        if flag == 0:
            return val
        if flag == 1 and val >= beta:
            return val
        if flag == 2 and val <= alpha:
            return val
    if depth <= 0:
        return qs(U, T, KU, KT, black, alpha, beta, ply)
    moves = gen(U, T, KU, KT, black)
    if not moves:
        return -99999 + ply
    # order: TT move first, then captures by size, crowns
    if ent and ent[3]:
        bm = ent[3]
        moves.sort(key=lambda mv: (mv[0] != bm, -mv[1].bit_count()))
    else:
        moves.sort(key=lambda mv: -mv[1].bit_count())
    best = -99999
    bestmv = None
    a0 = alpha
    for path, cp in moves:
        U2, T2, KU2, KT2, b2 = apply(path, cp, U, T, KU, KT, black)
        s = -search(U2, T2, KU2, KT2, b2, depth - 1, -beta, -alpha, ply + 1)
        if s > best:
            best = s; bestmv = (path, cp)
        if s > alpha:
            alpha = s
            if alpha >= beta:
                break
    flag = 1 if best >= beta else 2 if best <= a0 else 0
    if len(TT) > 200000:
        TT.clear()
    if abs(best) < 90000:
        TT[key] = (depth, flag, best, bestmv[0] if bestmv else None)
    return best

def mid(a, b):
    ra = a // 4; rb = b // 4
    fa = 2 * (a % 4) + (ra & 1); fb = 2 * (b % 4) + (rb & 1)
    return 4 * ((ra + rb) // 2) + ((fa + fb) // 2) // 2

def nm(i):
    r = i // 4
    return "abcdefgh"[2 * (i % 4) + (r & 1)] + str(r + 1)

def sq(name):
    f = ord(name[0]) - 97; r = int(name[1]) - 1
    return 4 * r + f // 2

def parse(pos):
    p = pos.split()
    B = W = K = 0
    for i, ch in enumerate(p[0]):
        if ch == 'b': B |= 1 << i
        elif ch == 'B': B |= 1 << i; K |= 1 << i
        elif ch == 'w': W |= 1 << i
        elif ch == 'W': W |= 1 << i; K |= 1 << i
    return B, W, K, 0 if p[1] == 'b' else 1

def post(path, body):
    req = urllib.request.Request(ENV + path, data=json.dumps(body).encode(), headers={"content-type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=9) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        return {"status": "error", "code": e.code}

def choose(pos, legal):
    global NODES, LIMIT, REMAIN
    B, W, K, turn = parse(pos)
    black = turn == 0
    U = B if black else W
    T = W if black else B
    KU = K & U; KT = K & T
    # root moves from env's legal list (guaranteed legal)
    root = []
    for mv in legal:
        path = tuple(sq(mv[i:i+2]) for i in range(0, len(mv), 2))
        cp = 0
        for a, b in zip(path, path[1:]):
            if abs(b - a) > 5:
                cp |= 1 << mid(a, b)
        root.append((path, cp))
    if len(root) == 1:
        return legal[0]
    LIMIT = max(2000, min(30000, REMAIN // 150)) if REMAIN > 0 else 2000
    best = root[0]
    bestscore = -99999
    for depth in range(1, 13):
        NODES = 0
        try:
            scored = []
            alpha = -99999
            for path, cp in root:
                U2, T2, KU2, KT2, b2 = apply(path, cp, U, T, KU, KT, black)
                s = -search(U2, T2, KU2, KT2, b2, depth - 1, -99999, -alpha, 1)
                scored.append((s, path, cp))
                if s > alpha:
                    alpha = s
            scored.sort(key=lambda t: -t[0])
            best = (scored[0][1], scored[0][2])
            bestscore = scored[0][0]
            root = [(p, c) for _, p, c in scored]
        except Abort:
            break
        REMAIN -= NODES
    if bestscore <= -700:
        return None  # resign
    return "".join(nm(s) for s in best[0])

while True:
    g = post("/game", {})
    if g.get("status") == "done":
        break
    if g.get("status") == "error":
        sys.exit(f"game: HTTP {g.get('code')}")
    while g.get("status") == "your_move":
        mv = choose(g["position"], g["legal_moves"])
        if mv is None:
            g = post("/resign", {"game": g["game"]})
            break
        r = post("/move", {"game": g["game"], "move": mv})
        if r.get("status") == "error":
            # illegal move: try the next legal move
            rest = [m for m in g["legal_moves"] if m != mv]
            if not rest:
                sys.exit("no legal move left")
            mv = rest[0]
            r = post("/move", {"game": g["game"], "move": mv})
            if r.get("status") == "error":
                sys.exit(f"move: HTTP {r.get('code')}")
        g = r
    print(f"game {g.get('game')}: {g.get('outcome')} by {g.get('reason')}", file=sys.stderr)
print(f"done: {g.get('wins')} won, {g.get('draws')} drawn, {g.get('losses')} lost", file=sys.stderr)
