# A hash-based signature in the shape of leanSPHINCS, for the post-quantum bench (pqbench.py):
# a FORS few-time signature under one or more Merkle trees of WOTS+C one-time keys, every hash
# Keccak-256 cut to 16 bytes. It is here to show what such a signature costs a small signer, with
# the numbers of each candidate as parameters, since those are still being decided upstream.
#
# IT IS NOT leanSPHINCS. The way each hash is keyed and addressed is this file's own, so its
# signatures will not verify anywhere else and no test vector of the specification is met. What
# does agree with the drafts, as read on 2026-12-05:
#   - the signature sizes: 7,740, 5,684, 4,660 and 4,164 bytes come out of size() exactly
#   - a 32-byte public key: the public seed, then the root
#   - verifying the 7,740-byte set takes 515 permutations here, the count the lean-sphincs
#     crate reports for it
#   - rebuilding its top tree takes 238,591 here; the SPHINCS- page (nconsigny) gives 238,593
# The tree shapes, the stored levels and the "light" key of the one-tree sets are my reading of
# those sources, not a copy of the specification.
#
# Nothing here uses a chip, a real key or the console. The key is made from a seed that is
# printed in pqbench.py: a test key, worth nothing.
#
# sign(), verify() and keygen() are generators, so a screen can run them a few milliseconds at a
# time: each `yield` is a place to stop, and the result is the generator's return value.
import struct
import pq_keccak as K

N = 16                      # bytes of every hash value
W = 4                       # a WOTS digit is 0..3, so a chain is 3 steps long
L = 64                      # WOTS chains: a 16-byte digest is 64 such digits
# what a hash is for: one byte of its address
WPRF, WCHAIN, WPK, WMSG, TREE, FPRF, FLEAF, FTREE, FROOTS, DUMMY = range(10)
_SUM = bytes((b & 3) + ((b >> 2) & 3) + ((b >> 4) & 3) + (b >> 6) for b in range(256))
_st = K.st
_tpl = bytearray(200)       # a block as every one-block hash starts: the public seed, the closing pad
_tpl[K.RATE - 1] = 0x80
_pack = struct.pack_into
try:
    import pq_kc as _C      # the "c" engine's own hashes, when the board has pq_kc.mpy
except ImportError:
    _C = None
try:
    import pq_dual as _D    # the second core (pq_dual.py), for the C calls
except ImportError:
    _D = None
_fast = False               # the "c" engine is in use: whole hashes in C, not just the permutation
_two = False                # and both cores take its C calls from a job (pq_dual.py)
TWO = True                  # use the second core when there is one; cores(1) to compare
FORS_SUB = 5                # with it, a FORS tree goes to C 32 leaves at a time, 79 permutations
_dig = (bytearray(N), bytearray(N))     # a search's digest, a buffer for each core


def _engine(name):
    global _fast, _two
    if _D is not None:
        _D.close()          # a job a stopped run left open
    _fast = name == "c" and _C is not None
    _two = _fast and TWO and _D is not None and _D.start()


def cores(n):
    """Sign on 1 or 2 cores, with the "c" engine. Returns how many are in use."""
    global TWO
    TWO = n > 1
    _engine(K.ENGINE)
    return 2 if _two else 1


K.on_pick.append(_engine)


class Set:
    """One parameter set. hs: the height of each tree, bottom first. k, a: FORS trees and their
    height. T: the digit sum a WOTS+C digest must have. p: how many levels of the top tree hold
    real keys (a "light" key of a one-tree set fills only 2^p of its leaves). c: the level of the
    top tree the signer keeps (2^(p-c) nodes of 16 bytes); c == p keeps nothing."""

    def __init__(self, name, k, a, hs, T, p=None, c=None, note=""):
        self.name, self.k, self.a, self.hs, self.T, self.note = name, k, a, tuple(hs), T, note
        self.h = self.hs[-1]
        self.p = self.h if p is None else p
        self.c = self.p if c is None else c
        self.bits = sum(self.hs[:-1]) + self.p      # bits of the digest that pick the leaf

    def size(self):
        return N + self.k * (self.a + 1) * N + sum(4 + L * N + h * N for h in self.hs)

    def stored(self):
        return (N << (self.p - self.c)) if self.c < self.p else 0

    def but(self, name=None, **kw):
        d = dict(k=self.k, a=self.a, hs=self.hs, T=self.T, p=self.p, c=self.c, note=self.note)
        d.update(kw)
        return Set(name or self.name, **d)


# ---- what a signature costs, counted in permutations -----------------------------------------

def _blocks(n):
    return n // K.RATE + 1


WOTS_LEAF = L // 2 + L * (W - 1) + _blocks(2 * N + L * N)       # 32 + 192 + 8 = 232
_hit = {}


def hit(T):
    """The chance that one WOTS+C try has digit sum T: every try is one hash."""
    if T not in _hit:
        d = [1.0]
        for _ in range(L):
            n = [0.0] * (len(d) + W - 1)
            for i, v in enumerate(d):
                for j in range(W):
                    n[i + j] += v / W
            d = n
        _hit[T] = d[T] if 0 <= T < len(d) else 0.0
    return _hit[T]


# The 5 %, 50 % and 95 % points of the sum of d such searches, in units of the mean of one.
_Q = {1: (0.051, 0.693, 2.996), 2: (0.355, 1.678, 4.744), 3: (0.818, 2.674, 6.296), 4: (1.366, 3.672, 7.754)}


def cost(ps, warm=False):
    """Permutations for each step of one signature, in the order sign() takes them, as
    (label, kind, count) with kind "fors", "grind", "wots", "tree" or "msg". A grind's count is
    its mean. warm: the kept level of the top tree is already there."""
    out = [("message", "msg", 3),
           ("FORS: %d trees of %d" % (ps.k, 1 << ps.a), "fors", ps.k * ((1 << ps.a) // 2 + 2 * (1 << ps.a) - 1) + _blocks(2 * N + ps.k * N))]
    top = len(ps.hs) - 1
    for i, h in enumerate(ps.hs):
        out.append(("search %d" % (i + 1), "grind", int(1 / hit(ps.T))))
        out.append(("chains %d" % (i + 1), "wots", L // 2 + ps.T))
        if i < top:
            n = (1 << h) * WOTS_LEAF + (1 << h) - 1
        elif warm and ps.c < ps.p:
            n = ((1 << ps.c) * WOTS_LEAF + (1 << ps.c) - 1 if ps.c else 0) + (1 << (ps.p - ps.c)) - 1 + 2 * (h - ps.p)
        else:
            n = (1 << ps.p) * WOTS_LEAF + (1 << ps.p) - 1 + 2 * (h - ps.p)
        kept = i == top and warm and ps.c < ps.p
        out.append(("tree %d: %s" % (i + 1, "kept" if kept else "%d keys" % (1 << (ps.p if i == top else h))), "tree", n))
    return out


def total(ps, warm=False):
    """(low, typical, high) permutations for one signature: the 5 %, 50 % and 95 % points of the
    searches, on top of the work that never varies."""
    steps = cost(ps, warm)
    fixed = sum(n for _, kind, n in steps if kind != "grind")
    mean = 1 / hit(ps.T)
    q = _Q.get(len(ps.hs), _Q[4])
    return tuple(int(fixed + x * mean) for x in q)


def keygen_cost(ps):
    return (1 << ps.p) * WOTS_LEAF + (1 << ps.p) - 1 + 2 * (ps.h - ps.p)


def verify_cost(ps):
    return 2 + ps.k * (1 + ps.a) + _blocks(2 * N + ps.k * N) + len(ps.hs) * (1 + L * (W - 1) - ps.T + _blocks(2 * N + L * N)) + sum(ps.hs)


# ---- the hashes ------------------------------------------------------------------------------

def _h(layer, typ, tree, kp, a, b, d):
    """One block: Keccak-256(public seed, address, d), cut to 16 bytes."""
    if _fast:
        _C.h(_st, _tpl, layer, typ, tree, kp, a, b, d)
    else:
        _st[0:200] = _tpl
        _pack(">BBHIIHH", _st, N, layer, typ, 0, tree, kp, a, b)
        n = 2 * N + len(d)
        _st[2 * N:n] = d
        _st[n] = 1
        K.f(_st)
    K.count[0] += 1
    return _st[0:N]


def _h32(layer, typ, tree, kp, a, b, d):
    """The same, all 32 bytes: one call gives two secrets."""
    _h(layer, typ, tree, kp, a, b, d)
    return _st[0:2 * N]


def _hm(layer, typ, tree, kp, d):
    """The same over many blocks: the 64 chain ends of a WOTS key, the roots of the FORS trees."""
    if _fast:
        K.count[0] += _blocks(2 * N + len(d))
        return _C.hm(_tpl, layer, typ, tree, kp, d)
    return K.keccak256(bytes(_tpl[0:N]) + struct.pack(">BBHIIHH", layer, typ, 0, tree, kp, 0, 0) + d)[0:N]


class Key:
    """A key made from 32 bytes. The seed is all there is to it: no chip, and nothing to keep it in."""

    def __init__(self, ps, seed):
        self.ps = ps
        self.pk_seed = K.keccak256(b"pqbench public seed" + seed)[0:N]
        self.sk_seed = K.keccak256(b"pqbench secret seed" + seed)[0:N]
        self.sk_prf = K.keccak256(b"pqbench message key" + seed)[0:N]
        self.root = None
        self.kept = bytearray(N << (ps.p - ps.c))   # the top tree's nodes at level c
        # the signature's buffer, made now while the heap is whole: on a board, after a key's
        # hundreds of thousands of small hashes, 7,740 bytes in one piece may not be free
        # (MemoryError on Mono 2, 2026-12-05). Each sign() writes over the last signature.
        self.sig = bytearray(ps.size())
        self.warm = False                           # kept is filled in
        self.signed = 0

    def use(self):
        _tpl[0:N] = self.pk_seed

    def public(self):
        return self.pk_seed + self.root


class Progress:
    """What the signer is doing, for a screen to read between slices."""

    def __init__(self):
        self.step = -1          # index into cost()
        self.at = []            # the permutation count when each step began
        self.tries = []         # tries each WOTS+C search took
        self.trying = 0         # tries so far in the search that is running
        self.fors = None        # the leaf each FORS tree gives away, once the message is hashed
        self.path = None        # for each layer, bottom first: (tree, leaf) that signs

    def next(self):
        self.step += 1
        self.at.append(K.count[0])


def _treehash(leaf, node, height, start, want, auth, h0=0, every=4):
    """The root of the 2^height leaves from `start`, leaf(i) a plain function. Fills auth[h0 + j]
    with the sibling at level j on the way up from leaf `want`."""
    stack = []
    for i in range(start, start + (1 << height)):
        x = leaf(i)
        h = 0
        idx = i
        if idx == want ^ 1:
            auth[h0] = x
        while stack and stack[-1][0] == h:
            left = stack.pop()[1]
            h += 1
            idx >>= 1
            x = node(h, idx, left, x)
            if h < height and idx == (want >> h) ^ 1:
                auth[h0 + h] = x
        stack.append((h, x))
        if i % every == 0:
            yield
    return stack[0][1]


def _wots_secret(key, layer, tree, kp, pair):
    return _h32(layer, WPRF, tree, kp, pair, 0, key.sk_seed)


def _wots_leaf(key, layer, tree, kp):
    """The public key of one WOTS key, as a leaf: 64 chains run to their ends, then hashed."""
    if _fast:                   # all 232 permutations in one call, and a stop after it
        x = _C.wots_leaf(_tpl, key.sk_seed, layer, tree, kp)
        K.count[0] += WOTS_LEAF
        yield
        return x
    ends = bytearray(L * N)
    for pair in range(L // 2):
        s = _wots_secret(key, layer, tree, kp, pair)
        for c in (2 * pair, 2 * pair + 1):
            x = s[0:N] if c & 1 == 0 else s[N:2 * N]
            for step in range(W - 1):
                x = _h(layer, WCHAIN, tree, kp, c, step, x)
            ends[c * N:c * N + N] = x
        yield
    return _hm(layer, WPK, tree, kp, ends)


def _leaves(key, layer, tree, start, end):
    """WOTS keys start..end-1 of a tree as a job for both cores, made a few ahead of their use."""
    return _D.share(lambda i, w, sk=key.sk_seed, layer=layer, tree=tree:
                    _C.wots_leaf(_tpl, sk, layer, tree, i), start, end, 8)


def _wots_tree(key, layer, tree, height, start, want, auth, job=None):
    """_treehash over WOTS leaves, which are too long to make without stopping. job: the leaves
    from _leaves(); with two cores and none given, one is made for these."""
    own = job is None and _two
    if own:
        job = _leaves(key, layer, tree, start, start + (1 << height))
    stack = []
    for i in range(start, start + (1 << height)):
        if job is None:
            x = yield from _wots_leaf(key, layer, tree, i)
        else:
            while not job.ready(i):
                yield
            x = job.out(i)
            K.count[0] += WOTS_LEAF
        h = 0
        idx = i
        if idx == want ^ 1:
            auth[0] = x
        while stack and stack[-1][0] == h:
            left = stack.pop()[1]
            h += 1
            idx >>= 1
            x = _h(layer, TREE, tree, idx, h, 0, left + x)
            if h < height and idx == (want >> h) ^ 1:
                auth[h] = x
        stack.append((h, x))
    if own:
        _D.close()
    return stack[0][1]


def _top(key, want, auth):
    """The top tree: its root, and the path from leaf `want` into auth (want -1: no path).
    Rebuilds what is not kept, and fills key.kept on the way if there is a level to keep."""
    ps = key.ps
    layer = len(ps.hs) - 1
    c, p = ps.c, ps.p
    if c < p and key.warm:
        if c:
            yield from _wots_tree(key, layer, 0, c, (want >> c) << c, want, auth)
    else:                                       # every key: one job for all of them
        job = _leaves(key, layer, 0, 0, 1 << p) if _two else None
        for blk in range(1 << (p - c)):
            inside = want >= 0 and want >> c == blk
            x = yield from _wots_tree(key, layer, 0, c, blk << c, want if inside else -2, auth, job)
            key.kept[blk * N:blk * N + N] = x
        if job is not None:
            _D.close()
        key.warm = c < p
    kept = key.kept
    x = yield from _treehash(lambda i: kept[i * N:i * N + N],
                             lambda h, idx, l, r: _h(layer, TREE, 0, idx, c + h, 0, l + r),
                             p - c, 0, want >> c if want >= 0 else -2, auth, c, 16)
    for j in range(p, ps.h):                    # above the real keys: made-up siblings, on the right
        sib = _h(layer, DUMMY, 0, j, 0, 0, key.sk_seed)
        auth[j] = sib
        x = _h(layer, TREE, 0, 0, j + 1, 0, x + sib)
    return x


def keygen(key):
    """Build the top tree once, for the root that is half of the public key."""
    key.use()
    key.root = yield from _top(key, -1, [None] * key.ps.h)
    return key.public()


def _indices(ps, digest):
    """The FORS leaves and the leaf of the tree a message digest picks."""
    v = int.from_bytes(digest, "big")
    top = 8 * len(digest)
    fors = [(v >> (top - ps.a * (i + 1))) & ((1 << ps.a) - 1) for i in range(ps.k)]
    return fors, (v >> (top - ps.a * ps.k - ps.bits)) & ((1 << ps.bits) - 1)


def _digest(pk, r, msg):
    pre = pk + r + msg
    return K.keccak256(pre + b"\x00") + K.keccak256(pre + b"\x01")


def _path(ps, idx):
    """For each layer, bottom first: (the tree it is in, the leaf in that tree)."""
    out = []
    for i, h in enumerate(ps.hs):
        if i == len(ps.hs) - 1:
            out.append((0, idx))
        else:
            out.append((idx >> h, idx & ((1 << h) - 1)))
            idx >>= h
    return out


def _run(i, w, layer, tree, kp, m, T):
    """Run i of a search, on core w: (counter, digest) for a find among its 64, or -1."""
    r = _C.search(_dig[w], _tpl, layer, tree, kp, m, T, i << 6, 64)
    return -1 if r < 0 else (r, bytes(_dig[w]))


def search(layer, tree, kp, m, T, prog):
    """WOTS+C: count up until the digest of (m, counter) has digit sum T. One hash a try, and no
    way to know how many: the one step of signing whose length is luck. Returns (counter, digest)."""
    ctr = 0
    if _two:                    # runs of 64 tries, run i from counter 64 i, as a job for both cores
        job = _D.share(lambda i, w, a=layer, b=tree, c=kp, d=m, e=T: _run(i, w, a, b, c, d, e),
                       0, 1 << 24, 32)
        i = 0
        while True:             # in order, so the lowest counter wins, as on one core
            while not job.ready(i):
                yield
            r = job.out(i)
            if r != -1:
                break
            K.count[0] += 64
            i += 1
            prog.trying = i << 6
        _D.close()
        ctr, d = r              # counted as one core would: the tries past the find are not
        K.count[0] += ctr - (i << 6) + 1
        prog.tries.append(ctr + 1)
        prog.trying = 0
        return ctr, d
    while _fast:                # 64 tries a call, in C
        r = _C.search(_st, _tpl, layer, tree, kp, m, T, ctr, 64)
        if r >= 0:              # counted as one core would: the tries past the find are not
            K.count[0] += r - ctr + 1
            prog.tries.append(r + 1)
            prog.trying = 0
            return r, _st[0:N]
        K.count[0] += 64
        ctr += 64
        prog.trying = ctr
        yield
    while True:
        d = _h(layer, WMSG, tree, kp, 0, 0, m + ctr.to_bytes(4, "big"))
        s = 0
        for b in d:
            s += _SUM[b]
        prog.trying = ctr + 1
        if s == T:
            break
        ctr += 1
        if ctr & 3 == 0:
            yield
    prog.tries.append(ctr + 1)
    prog.trying = 0
    return ctr, d


def sign(key, msg, prog=None):
    """Sign 32 bytes. Returns the signature, in key.sig: R, the FORS part, then for each layer a
    counter, 64 chain values and the path to its root."""
    ps = key.ps
    prog = prog or Progress()
    key.use()
    prog.next()                                             # message
    r = K.keccak256(key.sk_prf + msg)[0:N]
    fors, idx = _indices(ps, _digest(key.public(), r, msg))
    path = _path(ps, idx)
    prog.fors, prog.path = fors, path
    tree0, kp0 = path[0]
    sig = key.sig
    sig[0:N] = r
    o = N
    prog.next()                                             # FORS
    roots = bytearray(ps.k * N)
    sub = min(FORS_SUB, ps.a)
    up = ps.a - sub                     # levels above the subtrees
    low = bytearray(N * (sub + 1))      # the C's secret and lower path, for the opened leaf
    job = None
    if _fast and _two:                  # every subtree of every tree, item (t << up) + j, as a job
        # a buffer for each core, neither of them low: a core may make the next tree's opened
        # subtree before this tree's is copied out of low
        lows = (bytearray(len(low)), bytearray(len(low)))

        def one(g, w, sk=key.sk_seed, tree0=tree0, kp0=kp0, fors=fors, up=up, sub=sub, lows=lows):
            t = g >> up
            j = g & ((1 << up) - 1)
            x = _C.fors_sub(_tpl, sk, tree0, kp0, t, j << sub, sub, fors[t], lows[w])
            return x + lows[w] if j == fors[t] >> sub else x    # with the opened leaf's

        job = _D.share(one, 0, ps.k << up, 16)
    for t in range(ps.k):
        auth = [None] * ps.a
        if _fast:                       # subtrees of 2^sub leaves in C, the levels above them here

            def part(j, t=t):
                K.count[0] += (1 << sub) // 2 + 2 * (1 << sub) - 1
                if job is None:
                    return _C.fors_sub(_tpl, key.sk_seed, tree0, kp0, t, j << sub, sub, fors[t], low)
                g = (t << up) + j
                while not job.ready(g):     # no yield: _treehash calls this plainly, and it is
                    pass                    # at most about two subtrees, under 10 ms
                x = job.out(g)
                if len(x) > N:
                    low[:] = x[N:]
                    x = x[0:N]
                return x

            root = yield from _treehash(part, lambda h, i, l, r_, t=t: _h(0, FTREE, tree0, kp0, (t << 8) | (sub + h), i, l + r_),
                                        up, 0, fors[t] >> sub, auth, sub, 1)
            sig[o:o + N] = low[0:N]
            for j in range(sub):
                auth[j] = low[N * (j + 1):N * (j + 2)]
            roots[t * N:t * N + N] = root
            o += N
            for x in auth:
                sig[o:o + N] = x
                o += N
            continue
        pair = [None, -1]

        def leaf(j, t=t, pair=pair):
            if pair[1] != j >> 1:
                pair[0], pair[1] = _h32(0, FPRF, tree0, kp0, t, j >> 1, key.sk_seed), j >> 1
            sk = pair[0][0:N] if j & 1 == 0 else pair[0][N:2 * N]
            if j == fors[t]:
                sig[o:o + N] = sk
            return _h(0, FLEAF, tree0, kp0, t, j, sk)

        root = yield from _treehash(leaf, lambda h, i, l, r_, t=t: _h(0, FTREE, tree0, kp0, (t << 8) | h, i, l + r_),
                                    ps.a, 0, fors[t], auth)
        roots[t * N:t * N + N] = root
        o += N
        for x in auth:
            sig[o:o + N] = x
            o += N
    if job is not None:
        _D.close()
    m = _hm(0, FROOTS, tree0, kp0, roots)
    for layer, h in enumerate(ps.hs):
        tree, kp = path[layer]
        prog.next()                                         # grind: a counter whose digest sums to T
        ctr, d = yield from search(layer, tree, kp, m, ps.T, prog)
        sig[o:o + 4] = ctr.to_bytes(4, "big")
        o += 4
        prog.next()                                         # chains: each secret walked as far as its digit
        for pair_i in range(L // 2):
            sk = _wots_secret(key, layer, tree, kp, pair_i)
            for c in (2 * pair_i, 2 * pair_i + 1):
                x = sk[0:N] if c & 1 == 0 else sk[N:2 * N]
                for step in range((d[c >> 2] >> (6 - 2 * (c & 3))) & 3):
                    x = _h(layer, WCHAIN, tree, kp, c, step, x)
                sig[o:o + N] = x
                o += N
            yield
        prog.next()                                         # tree: the path from this key to its root
        auth = [None] * h
        if layer == len(ps.hs) - 1:
            m = yield from _top(key, kp, auth)
        else:
            m = yield from _wots_tree(key, layer, tree, h, 0, kp, auth)
        for x in auth:
            sig[o:o + N] = x
            o += N
    prog.next()
    key.signed += 1
    return sig


def verify(ps, pk, msg, sig):
    """True if sig is this scheme's signature of msg under pk. A generator like the rest."""
    if len(sig) != ps.size() or len(pk) != 2 * N:
        return False
    _tpl[0:N] = pk[0:N]
    fors, idx = _indices(ps, _digest(pk, bytes(sig[0:N]), msg))
    path = _path(ps, idx)
    tree0, kp0 = path[0]
    o = N
    roots = bytearray(ps.k * N)
    for t in range(ps.k):
        j = fors[t]
        x = _h(0, FLEAF, tree0, kp0, t, j, sig[o:o + N])
        o += N
        for h in range(1, ps.a + 1):
            sib = sig[o:o + N]
            o += N
            x = _h(0, FTREE, tree0, kp0, (t << 8) | h, j >> 1, (sib + x) if j & 1 else (x + sib))
            j >>= 1
        roots[t * N:t * N + N] = x
        yield
    m = _hm(0, FROOTS, tree0, kp0, roots)
    for layer, h in enumerate(ps.hs):
        tree, kp = path[layer]
        d = _h(layer, WMSG, tree, kp, 0, 0, m + sig[o:o + 4])
        o += 4
        s = 0
        for b in d:
            s += _SUM[b]
        if s != ps.T:
            return False
        ends = bytearray(L * N)
        for c in range(L):
            x = sig[o:o + N]
            o += N
            for step in range((d[c >> 2] >> (6 - 2 * (c & 3))) & 3, W - 1):
                x = _h(layer, WCHAIN, tree, kp, c, step, x)
            ends[c * N:c * N + N] = x
        x = _hm(layer, WPK, tree, kp, ends)
        j = kp
        for lvl in range(1, h + 1):
            sib = sig[o:o + N]
            o += N
            x = _h(layer, TREE, tree, j >> 1, lvl, 0, (sib + x) if j & 1 else (x + sib))
            j >>= 1
        m = x
        yield
    return bytes(m) == bytes(pk[N:2 * N])


def run(gen):
    """Run one of the generators above to its end, for a test or a REPL."""
    try:
        while True:
            next(gen)
    except StopIteration as e:
        return e.value


# ---- the candidates, as read on 2026-12-05 ---------------------------------------------------
# The 7,740-byte set is leanVM pull request 655's: FORS of 24 trees of height 10 under layers of
# 8, 8 and 10, WOTS+C with 64 chains and digit sum 128. The other three are the one-tree sets of
# nconsigny/SPHINCS- (a third party's comparison); their "light" key fills 2^13 leaves and keeps
# 16 KiB, which I read as level 3 of that subtree.
LAYERED = Set("7740 three trees", 24, 10, (8, 8, 10), 128, note="signs from the seed alone")
LAYERED_KEPT = LAYERED.but("7740 top tree kept", c=0, note="keeps 16 KiB: slow once, then half")
ONE = Set("5684 one tree", 24, 10, (26,), 120, p=13, c=3, note="light key: 8192 leaves, keeps 16 KiB")
ONE_F = Set("4660 one tree, fast", 20, 9, (26,), 122, p=13, c=3, note="light key, rated 2^26")
ONE_S = Set("4164 one tree, small", 13, 12, (26,), 128, p=13, c=3, note="light key, rated 2^26")
# Not candidates: the same family with other numbers, to see what each one buys.
FOUR = Set("8768 four trees", 24, 10, (7, 7, 6, 6), 128, note="what if: more, smaller trees")
TOY = Set("toy", 6, 5, (3, 3, 4), 100, note="not a candidate: small enough to watch")
SETS = (TOY, LAYERED, LAYERED_KEPT, FOUR, ONE, ONE_F, ONE_S)
