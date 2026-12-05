# Pictures for pqbench: the signature as it is built, and the bench's own boot screen.
#
# The picture reads left to right, the way the signer works:
#
#   forest   the FORS trees, one small wedge each, filled as their leaves are hashed, with a
#            white mark at the one leaf each tree gives away, and a bar where their roots meet
#   trees    one Merkle tree a layer, lying on its side: its leaves down the left edge, a column
#            a level, the root alone at the right. A leaf is a whole WOTS key (232 hashes), and a
#            node lights when both halves under it are done, so the tree grows the way the signer
#            builds it. When it is whole, this signature's leaf and its way to the root turn white.
#            A level the signer keeps is there from the start, paler.
#   links    from each root to the leaf above that signs it: orange sparks while the WOTS+C
#            search runs, then drawn as the 64 chains are walked
#   the dot  the public key: the top tree's root. A light key's tree holds only some of the
#            leaves it is rated for; the ticks before the dot are the levels above them.
#
# Everything is drawn once into a buffer and only what changed is added each frame, so a frame
# costs the board little. The sparks, the torn strips and the scan lines are laid over it as it
# goes to the screen: the house glitch, a few frames at each event and always at the working edge.
import framebuf
import lcd as L
import fonts as F

BG, INK, MUTED, FAINT = (11, 13, 17), (242, 244, 247), (152, 160, 172), (58, 66, 84)
BLUE, GREEN, ORANGE, AMBER, RED = (122, 146, 255), (52, 199, 89), (255, 159, 10), (255, 184, 48), (255, 69, 58)
ETH_DARK = (30, 36, 92)
HEX = "0123456789abcdef"
_seed = [1]


def rnd(n):
    """0..n-1, the same run every time: small numbers only, so nothing is allocated."""
    _seed[0] = (_seed[0] * 75 + 74) % 65537
    return _seed[0] % n


def col(c):
    return L.color(c[0], c[1], c[2])


def mix(a, b, t):
    return (int(a[0] + (b[0] - a[0]) * t), int(a[1] + (b[1] - a[1]) * t), int(a[2] + (b[2] - a[2]) * t))


def scramble(s, shown):
    """s with everything after its first `shown` characters as hex noise: a word arriving."""
    if shown >= len(s):
        return s
    return s[:shown] + "".join(HEX[rnd(16)] if c != " " else " " for c in s[shown:])


def _lens(w, h):
    """How long each row of a wedge lying on its side is: base on the left, point on the right."""
    half = h / 2
    return [max(1, int(w * (1 - abs(r + 0.5 - half) / half))) for r in range(h)]


class Tree:
    """A Merkle tree of 2^n leaves on its side, in a box of the picture's buffer. Where a level's
    nodes are less than two rows apart they run together into a bar; nearer the root they stand
    apart, joined by lines. The crowded levels are kept close, and the rest share the width."""

    def __init__(self, fb, x, y, w, h, n):
        self.fb, self.x, self.y, self.w, self.h, self.n = fb, x, y, w, h, n
        crowd = 0                   # levels whose nodes are too close for lines
        while crowd < n and h >> (n - crowd) < 5:
            crowd += 1
        pitch = min(6, (w - 3) / n)
        self.nw = (3 if pitch >= 4 else 2) if crowd else (4 if pitch >= 6 else 3)
        rest = (w - self.nw - crowd * pitch) / max(1, n - crowd)
        self.xs = [x + int(j * pitch if j <= crowd else crowd * pitch + (j - crowd) * rest) for j in range(n + 1)]
        self.done = 0               # leaves made so far

    def cx(self, j):
        return self.xs[j]

    def span(self, j):
        return self.h >> (self.n - j)

    def mid(self, j, b):
        return self.y + min(self.h - 1, (((2 * b + 1) << j) * self.h) >> (self.n + 1))

    def paint(self, j, a, b, c, ce=None):
        """Nodes a..b-1 of level j in colour c and, with ce, their lines to the level above."""
        fb, x, h, n = self.fb, self.cx(j), self.h, self.n
        span = h >> (n - j)
        if span < 2:
            y0 = ((a << j) * h) >> n
            fb.fill_rect(x, self.y + y0, self.nw, max(1, (((b << j) * h) >> n) - y0), c)
            return
        nh = min(span - 1, 5)
        for i in range(a, b):
            m = self.mid(j, i)
            fb.fill_rect(x, m - nh // 2, self.nw, nh, c)
            if ce is not None and span >= 5 and j < n:
                fb.line(x + self.nw, m, self.cx(j + 1) - 1, self.mid(j + 1, i >> 1), ce)

    def whole(self, c, ce=None, j0=0, j1=None):
        for j in range(j0, (self.n if j1 is None else j1) + 1):
            self.paint(j, 0, 1 << (self.n - j), c, ce)

    def fill(self, n1, c, ce=None, cap=None):
        """Leaves up to n1 are made: light them, and every node above them that is now whole,
        as far up as level cap."""
        n0 = self.done
        if n1 <= n0:
            return
        for j in range((self.n if cap is None else cap) + 1):
            a, b = n0 >> j, n1 >> j
            if b <= a:
                break
            self.paint(j, a, b, c, ce)
        self.done = n1

    def path(self, leaf, c):
        """One leaf, and the nodes from it to the root."""
        fb = self.fb
        px = None
        for j in range(self.n + 1):
            x, y = self.cx(j), self.mid(j, leaf >> j)
            r = 1 if self.span(j) < 5 else 2
            fb.fill_rect(x, y - r, self.nw, 2 * r + 1, c)
            if px is not None:
                fb.line(px, py, x, y, c)
            px, py = x + self.nw - 1, y


class Scene:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.buf = bytearray(w * h * 2)
        self.mv = memoryview(self.buf)
        self.fb = framebuf.FrameBuffer(self.buf, w, h, framebuf.RGB565)
        self.c = {k: col(v) for k, v in (("bg", BG), ("ink", INK), ("faint", FAINT), ("blue", BLUE), ("green", GREEN),
                                         ("orange", ORANGE), ("red", RED), ("muted", MUTED),
                                         ("blue0", mix(BG, BLUE, 0.22)), ("green0", mix(BG, GREEN, 0.2)),
                                         ("green1", mix(BG, GREEN, 0.45)), ("kept", mix(MUTED, GREEN, 0.35)))}
        self.sparks = []        # (x, y, w, colour) laid over this frame
        self.tears = []         # (y, h, dx): strips shown shifted this frame
        self.scan = None        # (x, w, frames left): white lines across a tree that has just closed
        self.burst = 0          # frames to draw quickly: something just happened
        self.ps = None
        self.stage = None

    # ---- where things are -------------------------------------------------------------------
    def plan(self, ps):
        self.ps = ps
        d = len(ps.hs)
        end, gap = 12, 10
        self.spine = 0 if ps.p == ps.h else min(40, 2 * (ps.h - ps.p))
        room = self.w - end - d * gap - self.spine
        tw = room * 5 // (5 * d + 3)
        fw = self.fw = room - d * tw
        sh = self.sh = self.h - 4
        self.sy = 2
        self.cy = self.sy + sh // 2
        self.trees = [Tree(self.fb, fw + gap + i * (tw + gap), self.sy, tw, sh, ps.p if i == d - 1 else ps.hs[i])
                      for i in range(d)]
        self.endx = self.w - end // 2 - 1
        rows = 1
        while rows * rows * fw < ps.k * sh:         # the forest's grid, its cells about square
            rows += 1
        self.cols = -(-ps.k // rows)
        rows = -(-ps.k // self.cols)
        self.cw, self.ch = (fw - 3) // self.cols, sh // rows
        self.mlen = _lens(self.cw - 2, self.ch - 1)

    def _mini(self, t):
        return (t % self.cols) * self.cw, self.sy + (t // self.cols) * self.ch

    def _rows(self, x, y, lens, r0, r1, c):
        fb = self.fb
        for r in range(r0, r1):
            fb.hline(x, y + r, lens[r], c)

    def _ends(self, i):
        """The link that signs into tree i: from the root below (or the forest's bar) to its leaf."""
        t = self.trees[i]
        x0 = self.fw if i == 0 else self.trees[i - 1].x + t.w
        return x0, self.cy, t.x - 2, t.mid(0, self.path[i][1])

    def _link(self, i, c, frac=1.0):
        x0, y0, x1, y1 = self._ends(i)
        self.fb.line(x0, y0, x0 + int((x1 - x0) * frac), y0 + int((y1 - y0) * frac), c)

    def _key(self, c, ring=None, line=None):
        """The public key, and the way to it from the top tree's root."""
        fb, t = self.fb, self.trees[-1]
        if line is not None:
            x0 = t.x + t.w + 1
            fb.hline(x0, self.cy, self.endx - 5 - x0, line)
            n = self.ps.h - self.ps.p
            for j in range(n):                      # the levels above a light key's leaves
                fb.vline(x0 + 1 + j * (self.spine - 2) // n, self.cy - 2, 5, line)
        fb.ellipse(self.endx, self.cy, 4, 4, self.c["bg"], True)
        fb.ellipse(self.endx, self.cy, 3, 3, c, True)
        if ring is not None:
            fb.ellipse(self.endx, self.cy, 5, 5, ring)

    # ---- a stage begins ---------------------------------------------------------------------
    def begin(self, stage, prog, warm):
        """The blueprint: everything this stage will build, dim. stage: key or sign."""
        ps, c, fb = self.ps, self.c, self.fb
        self.stage, self.step, self.minis = stage, 0, 0
        self.warm = warm and ps.c < ps.p
        self.path = prog.path if prog and prog.path else [(0, 0)] * len(ps.hs)
        self.fors = prog.fors if prog and prog.fors else [0] * ps.k
        fb.fill(c["bg"])
        for t in range(ps.k):
            x, y = self._mini(t)
            self._rows(x, y, self.mlen, 0, len(self.mlen), c["blue0"])
        fb.vline(self.fw - 2, self.sy + 3, self.sh - 6, c["blue0"])
        for t in self.trees:
            t.done = 0
            t.whole(c["green0"], c["green0"])
        top = self.trees[-1]
        if self.warm:
            top.whole(c["kept"], None, ps.c, ps.c)                  # the level that is kept
            top.done = (self.path[-1][1] >> ps.c) << ps.c           # the keys under one node of it are made again
        for i in range(len(self.trees)):
            if stage == "sign":
                self._link(i, c["faint"])
        self._key(c["ink"] if stage == "sign" else c["faint"], None, c["faint"])
        self.burst = 4

    # ---- one frame --------------------------------------------------------------------------
    def update(self, stage, step, done, want, kind, ok=None):
        """Add what happened since the last frame. step: index into pq_sig.cost(); done and want:
        hashes into and expected of that step."""
        self.sparks = []
        self.tears = []
        if self.scan:
            self.scan = (self.scan[0], self.scan[1], self.scan[2] - 1) if self.scan[2] > 1 else None
        if self.burst:
            self.burst -= 1
            for _ in range(1 + rnd(2)):
                self.tears.append((rnd(self.h - 8), 3 + rnd(6), rnd(13) - 6))
        d = len(self.trees)
        if stage == "key":
            self._grow(d - 1, done, want)
            return
        if stage == "check" or stage == "done":
            while self.step < 2 + 3 * d:
                self._finish(self.step)
                self.step += 1
            if stage == "check":
                self._pulse(done / max(1, want))
            else:
                good = self.c["green"] if ok else self.c["red"]
                self._key(good, good, good)
                self.tears, self.scan, self.burst = [], None, 0     # the last frame stays: no glitch on it
            return
        while self.step < step:
            self._finish(self.step)
            self.step += 1
        layer = (step - 2) // 3
        if kind == "fors":
            self._forest(min(1.0, done / max(1, want)))
        elif kind == "grind":
            self._search(layer)
        elif kind == "wots":
            self._link(layer, self.c["ink"], min(1.0, done / max(1, want)))
        elif kind == "tree":
            self._grow(layer, done, want)

    def _grow(self, i, done, want):
        """Tree i, as far as its leaves have got, and the shimmer at the leaf being made."""
        ps, t, c = self.ps, self.trees[i], self.c
        top = i == len(self.trees) - 1
        if top and self.warm:
            n = (self.path[-1][1] >> ps.c) << ps.c
            n += min(1 << ps.c, (done << ps.c) // max(1, want)) if ps.c else 0
            t.fill(n, c["green"], c["green1"], ps.c - 1)
        else:
            n = min(1 << t.n, (done << t.n) // max(1, want))
            # a top tree with a kept level is built a block at a time: the levels above come last
            t.fill(n, c["green"], c["green1"], ps.c if top and ps.c < ps.p else None)
        y = t.mid(0, min(n, (1 << t.n) - 1))
        self.sparks.append((t.x, y, t.nw + 2, c["ink"]))
        for _ in range(5):
            self.sparks.append((t.x + rnd(t.w // 2), y - 2 + rnd(5), 1 + rnd(4), c["green"] if rnd(3) else c["ink"]))

    def _forest(self, frac):
        ps = self.ps
        t = min(ps.k, int(frac * ps.k))
        while self.minis < t:
            self._mini_done(self.minis)
            self.minis += 1
        if t < ps.k:
            x, y = self._mini(t)
            mh = len(self.mlen)
            r = int((frac * ps.k - t) * mh)
            self._rows(x, y, self.mlen, 0, r, self.c["blue"])
            n = self.mlen[min(r, mh - 1)]
            self.sparks.append((x, y + r, n, self.c["ink"]))
            for _ in range(3):
                self.sparks.append((x + rnd(n + 4), y + r - 1 + rnd(3), 1 + rnd(2), self.c["blue"]))

    def _mini_done(self, t):
        x, y = self._mini(t)
        mh = len(self.mlen)
        self._rows(x, y, self.mlen, 0, mh, self.c["blue"])
        r = self.fors[t] * mh >> self.ps.a
        self.fb.hline(x, y + r, min(3, self.mlen[r]), self.c["ink"])     # the leaf it gives away

    def _search(self, i):
        """The WOTS+C search on the link into tree i: sparks, going nowhere yet."""
        x0, y0, x1, y1 = self._ends(i)
        for _ in range(7):
            t = rnd(100) / 100
            self.sparks.append((x0 + int((x1 - x0) * t), y0 + int((y1 - y0) * t) + rnd(7) - 3, 1 + rnd(3),
                                self.c["orange"] if rnd(4) else self.c["ink"]))
        self.sparks.append((x1 - 2, y1 - 1, 3, self.c["orange"]))
        self.sparks.append((x1 - 2, y1 + 1, 3, self.c["orange"]))

    def _finish(self, step):
        """A step of pq_sig.cost() is over: leave it drawn."""
        ps, c = self.ps, self.c
        if step == 1:
            while self.minis < ps.k:
                self._mini_done(self.minis)
                self.minis += 1
            self.fb.vline(self.fw - 2, self.sy + 3, self.sh - 6, c["blue"])
            self.fb.vline(self.fw - 1, self.cy - 2, 5, c["ink"])
            self.burst = 5
        elif step >= 2:
            i, what = (step - 2) // 3, (step - 2) % 3
            if what == 0:
                self._link(i, c["orange"])
                self.burst = 3
            elif what == 1:
                self._link(i, c["ink"])
            else:
                t = self.trees[i]
                top = i == len(self.trees) - 1
                if top and self.warm:
                    t.whole(c["green"], c["green1"], ps.c + 1)      # worked out again from the kept level
                else:
                    t.done = 0
                    t.fill(1 << t.n, c["green"], c["green1"])
                t.path(self.path[i][1], c["ink"])
                if top:
                    self._key(c["ink"], None, c["ink"])
                self.scan = (t.x, t.w, 2)
                self.burst = 6

    def _pulse(self, frac):
        """The check: a light running the way the verifier walks, forest to key."""
        pts = []
        for i in range(len(self.trees)):
            x0, y0, x1, y1 = self._ends(i)
            pts.append((x0, y0))
            pts.append((x1, y1))
        pts.append((self.trees[-1].x + self.trees[-1].w, self.cy))
        pts.append((self.endx, self.cy))
        f = frac * (len(pts) - 1)
        i = min(len(pts) - 2, int(f))
        t = f - i
        x = int(pts[i][0] + (pts[i + 1][0] - pts[i][0]) * t)
        y = int(pts[i][1] + (pts[i + 1][1] - pts[i][1]) * t)
        ink = self.c["ink"]
        for dy, n in ((-2, 5), (-1, 7), (0, 9), (1, 7), (2, 5)):
            self.sparks.append((x - n // 2, y + dy, n, ink))

    # ---- to the screen ----------------------------------------------------------------------
    def blit(self, d, X, Y):
        d.blit(self.fb, X, Y)
        w = self.w
        for y, h, dx in self.tears:
            d.fill_rect(X, Y + y, w, h, self.c["bg"])
            d.blit(framebuf.FrameBuffer(self.mv[y * w * 2:(y + h) * w * 2], w, h, framebuf.RGB565), X + dx, Y + y)
        if self.scan:
            x, n, k = self.scan
            _seed[0] = 11 + 7 * k + x
            for _ in range(5):
                d.hline(X + x - 6 + rnd(n // 2), Y + 2 + rnd(self.h - 4), 6 + rnd(n), self.c["ink"])
        for x, y, n, c in self.sparks:
            if 0 <= y < self.h and x < w:
                d.hline(X + max(0, x), Y + y, min(n, w - x), c)


# ---- the boot screen ---------------------------------------------------------------------------
# Eight leaves arrive amber, the house's colour for an owner yet to sign; pairs are hashed into
# a tree, green as they go; the root is the key, and one leaf's path to it lights: a signature.
# Then the name and the bench's title arrive out of hex. render(d, i, W, H, status) draws frame i of
# INTRO_FRAMES, each a function of its number, at 50 ms a frame.
INTRO_FRAMES = 52
_TEAR = (10, 11, 23, 24, 33)


def _band(i, H):
    """The strips torn sideways on frame i: (y0, y1, dx)."""
    if i not in _TEAR:
        return ()
    _seed[0] = 7 + i * 13
    out = []
    for _ in range(3):
        y = rnd(H - 12)
        out.append((y, y + 4 + rnd(14), rnd(21) - 10))
    return out


def _dx(bands, y):
    for y0, y1, dx in bands:
        if y0 <= y < y1:
            return dx
    return 0


def render(d, i, W, H, status=""):
    small = H < 200
    bands = _band(i, H)
    d.fill(col(BG))
    # noise first: bars that thin out as the picture takes hold
    _seed[0] = 31 + i
    for _ in range(max(0, 9 - i) + (4 if i in _TEAR else 0)):
        d.fill_rect(rnd(W), rnd(H), 8 + rnd(60), 1 + rnd(2), col(ETH_DARK if rnd(3) else FAINT))
    # the tree: leaves at the left, root at the right
    x0, step_x = (16, 28) if small else (36, 48)
    y0, step_y = (14, 14) if small else (30, 15)
    pos = {}
    for lv in range(4):
        n = 8 >> lv
        for j in range(n):
            pos[(lv, j)] = (x0 + lv * step_x, y0 + int((j + 0.5) * (8 / n) * step_y - step_y / 2))
    born = lambda lv, j: (3 + j) if lv == 0 else (12 + 5 * (lv - 1) + j)
    lit = ((0, 5), (1, 2), (2, 1), (3, 0))                  # one leaf's way to the root
    for lv in range(1, 4):
        for j in range(8 >> lv):
            if i >= born(lv, j):
                x, y = pos[(lv, j)]
                for kid in (2 * j, 2 * j + 1):
                    kx, ky = pos[(lv - 1, kid)]
                    on = i >= 27 and (lv, j) in lit and (lv - 1, kid) in lit
                    d.line(kx + _dx(bands, ky), ky, x + _dx(bands, y), y, col(INK if on else FAINT))
    for (lv, j), (x, y) in pos.items():
        b = born(lv, j)
        if i < b:
            continue
        hashed = lv > 0 or i >= born(1, j // 2)
        c = GREEN if hashed else AMBER
        if i >= 27 and (lv, j) in lit:
            c = INK
        r = (3 if small else 4) + (1 if i - b < 2 else 0) + (1 if lv == 3 else 0)
        d.ellipse(x + _dx(bands, y), y, r, r, col(c), True)
    if i >= 24:                                              # the root is the key: a ring goes out
        x, y = pos[(3, 0)]
        k = i - 24
        if k < 8:
            d.ellipse(x, y, 6 + 2 * k, 6 + 2 * k, col(mix(GREEN, BG, k / 8)))
    # the name, out of hex, split red and blue as it lands
    name, sub = "Picoquorum", "post-quantum bench"
    nf = "bold18" if small else "bold26"
    sf = "sans12" if small else "sans14"
    if small:
        nx, ny, sx, sy = 118, 38, 119, 64
    else:
        nx, ny = (W - F.width(name, nf)) // 2, 156
        sx, sy = (W - F.width(sub, sf)) // 2, 194
    if i >= 24:
        _seed[0] = 99 + i
        s = scramble(name, (i - 24) * 2 // 3)
        ox = _dx(bands, ny + 8)
        if i < 29:
            F.text(d, s, nx + ox - 3, ny, nf, (255, 60, 80), BG)
            F.text(d, s, nx + ox + 3, ny, nf, (60, 200, 255), BG)
        F.text(d, s, nx + ox, ny, nf, INK, BG)
    if i >= 31:
        _seed[0] = 177 + i
        F.text(d, scramble(sub, (i - 31) * 3 // 2), sx + _dx(bands, sy + 6), sy, sf, MUTED, BG)
    if status and i >= 40:
        t = min(1.0, (i - 40) / 6)
        y = H - (18 if small else 24)
        F.text(d, status, (W - F.width(status, "sans12")) // 2 if not small else 119, y if not small else 96, "sans12", mix(BG, MUTED, t), BG)
    d.show()
