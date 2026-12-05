# pqbench: what a post-quantum signature costs this board, on its own screen.
#
# Ethereum's drafts propose a hash-based signature for accounts, leanSPHINCS. Signing one is
# Keccak run some hundred thousand times, and the numbers that set how many are still being
# decided. This bench times Keccak on the board it runs on, lists each candidate with what it would
# cost here, and signs for real with a signature of the same shape (pq_sig.py: the shape and the
# sizes of the drafts, NOT their specification), drawing it as it is built (pq_art.py), so the
# time is measured, not quoted. One step, the WOTS+C search, takes as long as luck has it: the
# lottery screen shows only that.
#
# It is a sketch, in no firmware image. It uses no chip, no network and no real key: the key is
# made from SEED below, which is public. It is not the console and signs nothing for a Safe.
#
# Emulator: tools/emu run pqbench        Board: tools/emu ship pqbench
# console-rp and Mono: pqbench_rp.py says how.
#   240x240 (the dev console):  up/down pick a set, A sign, B the lottery, left/right the Keccak
#                               engine, Y back or stop, X quit
#   240x135, three buttons:     D0 next set, D1 sign, D1 held the lottery, D2 back or stop,
#                               D2 at the list the Keccak engine
#   When a signature is done:   D0 (or up/down) turns the page, picture or numbers; D1 or A again
# Over the REPL: pqbench.act("go"), pqbench.R (the run), pqbench.HIST, pqbench.stop().
# For pictures (tools/pqgifs): pqbench.boot(i) draws frame i of the boot screen, and
# pqbench.reel(i, n) frame i of a replay with no hashing (see reel).
import time, gc, math
import board
import lcd as L
import fonts
import pq_hw as HW
import pq_keccak as K
import pq_sig as S
import pq_art as A

SEED = b"picoquorum pqbench test seed 001"      # public, so this key is worth nothing
SMALL_KEY = 6       # a one-tree set's "light" key fills 2^13 leaves: 1.9 million hashes to make.
                    # The bench makes one of 2^SMALL_KEY and says so. None: make the real one.
INTRO = True        # the boot screen first (any key skips it)
PERIOD = 30         # ms between ticks
SLICE = 26          # ms of each tick given to hashing

W, H = HW.size()
SMALL = H < 200
DRAW_MS = 300 if SMALL else 500     # the screen is redrawn this often while something runs
FAST_MS = 90                        # and this often for a few frames after something happens
PIC_H = 58 if SMALL else 100
BG, PANEL, WHITE, GREY, DIM = (11, 13, 17), (26, 31, 44), (242, 244, 247), (152, 160, 172), (92, 99, 112)
BLUE, GREEN, ORANGE, RED, PALE = (122, 146, 255), (52, 199, 89), (255, 159, 10), (255, 69, 58), (200, 210, 230)
KIND = {"fors": BLUE, "grind": ORANGE, "wots": PALE, "tree": GREEN, "msg": GREY}
ACT = {"up": "prev", "down": "next", "A": "go", "press": "go", "B": "alt", "Y": "back", "X": "quit",
       "left": "eng", "right": "eng", "D0": "next", "D1": "go", "D1L": "alt", "D2": "back"}

d = None            # the screen
keys = None
timer = None
SC = None           # the picture (pq_art.Scene)
view = "intro"      # intro, home, run, done, lot
sel = 1             # index into S.SETS
page = 0            # of the done screen: 0 the picture, 1 the numbers
job = None          # the generator being run a slice at a time
eff = {}            # engine -> hashes a second the signer really gets, screen and all
KEYS = {}           # set name -> pq_sig.Key
HIST = {}           # set name -> [(ms, hashes, kept)] for each signature made
dirty = True
drawn = 0
intro_i = 0
fx = 0              # frames left of a screen's arrival: the done screen lands split, out of hex
fake = []           # actions pushed by act(), taken by tick like key presses
error = None


class Run:
    """One press of Sign: make the key if there is none, sign, check."""

    def __init__(self, ps):
        self.model = ps                 # the set as listed
        self.ps = runnable(ps)          # the set as run
        self.stage = ""                 # key (only if there is none yet), sign, check, done
        self.plan = []
        self.prog = None
        self.t0 = time.ticks_ms()       # start of this stage
        self.ms = {}                    # stage -> how long it took
        self.hashes = {}                # stage -> permutations
        self.kept = False
        self.ok = None
        self.sig = None
        self.msg = b""
        self.samples = [(self.t0, 0)]
        self.scene = ""                 # the stage the picture was last begun for
        # as of the frame being drawn (look()): ms into the stage, hashes done, hashes a second,
        # the step and how far into it, and when the step last changed
        self.now = self.n = self.rate = self.step = self.done = 0
        self.since = self.age = 0       # when the step changed, and how long ago in 60 ms
        self.reel = False               # a replay: nothing hashed, nothing timed

    def enter(self, stage, plan):
        now = time.ticks_ms()
        if self.stage:
            self.ms[self.stage] = time.ticks_diff(now, self.t0)
            self.hashes[self.stage] = K.count[0]
        self.stage, self.plan, self.t0 = stage, plan, now
        self.samples = [(now, 0)]
        self.step = -1
        K.count[0] = 0


R = None
LOT = None          # the lottery: {"T", "prog", "all": [tries], "mean"}


def runnable(ps):
    if SMALL_KEY is not None and ps.p > 10 and ps.c < ps.p:
        return ps.but(p=SMALL_KEY)
    return ps


# ---- words and numbers ---------------------------------------------------------------------

def num(n):
    if n >= 1000000:
        return "%d.%02dM" % (n // 1000000, n % 1000000 // 10000)
    if n >= 10000:
        return "%dK" % ((n + 500) // 1000)
    return comma(n)


def comma(n):
    s = str(int(n))
    out = ""
    while len(s) > 3:
        out = "," + s[-3:] + out
        s = s[:-3]
    return s + out


def dur(ms):
    s = ms / 1000
    if s < 10:
        return "%.1f s" % s
    if s < 60:
        return "%d s" % s
    if s < 3600:
        return "%d:%02d" % (s // 60, s % 60)
    return "%d h %02d" % (s // 3600, s % 3600 // 60)


def clock(ms):
    return "%02d:%02d.%d" % (ms // 60000, ms // 1000 % 60, ms // 100 % 10)


def speed():
    return eff.get(K.ENGINE) or 1


def text(s, x, y, font="sans14", fg=WHITE, bg=BG):
    return fonts.text(d, s, x, y, font, fg, bg)


def right(s, x, y, font="sans14", fg=WHITE, bg=BG):
    fonts.text(d, s, x - fonts.width(s, font), y, font, fg, bg)


def centre(s, y, font="sans14", fg=WHITE):
    fonts.text(d, s, (W - fonts.width(s, font)) // 2, y, font, fg, BG)


def col(c):
    return L.color(c[0], c[1], c[2])


def dimmed(c):
    return L.color(c[0] // 4 + 8, c[1] // 4 + 8, c[2] // 4 + 8)


def col_of(kind):
    return KIND[kind] if kind != "msg" else WHITE


# ---- the job -------------------------------------------------------------------------------

def calibrate():
    """Hashes a second through the signer's own hash, and the share of each tick it gets."""
    S._tpl[0:S.N] = bytes(S.N)
    x = bytes(S.N)
    n = 0
    t0 = time.ticks_ms()
    while time.ticks_diff(time.ticks_ms(), t0) < 300:
        x = S._h(0, S.WCHAIN, 0, 0, 0, 0, x)
        n += 1
    eff[K.ENGINE] = n * 1000 / time.ticks_diff(time.ticks_ms(), t0) * 0.9


def sign_job(run):
    ps = run.ps
    key = KEYS.get(ps.name)
    if key is None:
        key = KEYS[ps.name] = S.Key(ps, SEED)
    if key.root is None:
        run.enter("key", [("making the key: %s leaves" % comma(1 << ps.p), "tree", S.keygen_cost(ps))])
        SC.begin("key", None, False)
        run.scene = "key"
        yield from S.keygen(key)
    gc.collect()
    run.kept = key.warm
    run.msg = K.keccak256(b"pqbench message %d" % (key.signed + len(HIST.get(ps.name, ()))))
    run.prog = S.Progress()
    run.enter("sign", S.cost(ps, key.warm))
    run.sig = yield from S.sign(key, run.msg, run.prog)
    run.enter("check", [("checking the signature", "msg", S.verify_cost(ps))])
    run.ok = yield from S.verify(ps, key.public(), run.msg, run.sig)
    run.enter("done", [])
    n, ms = run.hashes["sign"], run.ms["sign"]
    HIST.setdefault(ps.name, []).append((ms, n, run.kept))
    if ms > 2000:
        eff[K.ENGINE] = n * 1000 / ms        # from now on, estimate with what was measured
    run.sig = len(run.sig)
    SC.update("done", 0, 0, 1, "msg", run.ok)
    gc.collect()


def lot_job(lot):
    S._tpl[0:S.N] = b"pqbench lottery!"
    n = 0
    while True:
        m = K.keccak256(b"lottery %d" % n)[0:S.N]
        yield from S.search(0, 0, n, m, lot["T"], lot["prog"])
        lot["all"].append(lot["prog"].tries.pop())
        n += 1


def start_sign():
    global R, job, view, page
    R = Run(S.SETS[sel])
    SC.plan(R.ps)
    job = sign_job(R)
    view, page = "run", 0


def start_lot():
    global LOT, job, view
    T = S.SETS[sel].T
    LOT = {"T": T, "prog": S.Progress(), "all": [], "mean": 1 / S.hit(T), "t0": time.ticks_ms()}
    K.count[0] = 0
    job = lot_job(LOT)
    view = "lot"


def act(a):
    """One action by name: prev, next, go, alt, back, eng, quit. Keys become these (ACT)."""
    fake.append(a)


def do(a):
    global sel, view, job, dirty, page, fx
    dirty, fx = True, 0
    if a == "quit":
        stop()
    elif view == "intro":
        view = "home"
    elif view == "home":
        if a == "next":
            sel = (sel + 1) % len(S.SETS)
        elif a == "prev":
            sel = (sel - 1) % len(S.SETS)
        elif a == "go":
            start_sign()
        elif a == "alt":
            start_lot()
        elif a == "eng" or (a == "back" and SMALL):
            names = sorted(K.RATES)
            K.pick(names[(names.index(K.ENGINE) + 1) % len(names)])
            if K.ENGINE not in eff:
                calibrate()
    elif view == "done" and a == "go":
        start_sign()
    elif view == "done" and a in ("next", "prev"):
        page = 1 - page
    elif a == "back":
        if view == "run" and R.stage == "key":
            KEYS.pop(R.ps.name, None)       # a half-made key is no key
        job = None
        view = "home"


def engine():
    """The engine's name, and "x2" when the second core signs too (pq_dual.py)."""
    return K.ENGINE + (" x2" if S._two else "")


def engine_line():
    return ("%s: %s hashes/s" if SMALL else "Keccak: %s, %s a second") % (engine(), comma(K.RATES[K.ENGINE]))


def boot(i):
    """Frame i of the boot screen; past its end, the last."""
    d.frames(A.render, d, min(i, A.INTRO_FRAMES - 1), W, H, engine_line())


def pick(name):
    """Pick a set by a part of its name: pick("four trees")."""
    global sel, dirty
    sel = [i for i, s in enumerate(S.SETS) if name in s.name][0]
    dirty = True


def tick(_):
    global job, view, dirty, drawn, error, intro_i, fx
    try:
        for k in keys.pressed():
            if k in ACT:
                do(ACT[k])
        while fake:
            do(fake.pop(0))
        if timer is None:
            return
        now = time.ticks_ms()
        if view == "intro":
            if time.ticks_diff(now, drawn) >= 50:
                boot(intro_i)
                drawn = now
                intro_i += 1
                if intro_i >= A.INTRO_FRAMES + 14:
                    view, dirty = "home", True
            return
        if job:
            try:
                while time.ticks_diff(time.ticks_ms(), now) < SLICE:
                    next(job)
            except StopIteration:
                job = None
                if view == "run":
                    view, fx = "done", 7
                dirty = True
        now = time.ticks_ms()
        every = FAST_MS if fx or (view == "run" and SC.burst) else DRAW_MS
        if dirty or ((job or fx) and time.ticks_diff(now, drawn) >= every):
            draw()
            dirty = False
            drawn = now
            if fx:
                fx -= 1
    except Exception as e:
        import sys
        sys.print_exception(e)
        error = e
        stop()
        try:                        # say why on the screen, not just a blank one
            say(("stopped: %r" % e)[:36])
        except Exception:
            pass


# ---- the screens ---------------------------------------------------------------------------

def header(title, tag="", big=False):
    text(title, 6, 1 if SMALL else 4 if big else 6, "bold18" if big and not SMALL else "bold14")
    if tag:
        right(tag, W - 6, 3 if SMALL else 9, "sans12", GREY)


def estimate(ps):
    """(typical ms, low ms, high ms) for one signature of ps on this board, as now measured."""
    lo, mid, hi = S.total(ps, ps.c < ps.p)
    r = speed()
    return mid * 1000 / r, lo * 1000 / r, hi * 1000 / r


def card(ps, y):
    """What the picked set costs, in three lines."""
    lo, mid, hi = S.total(ps, ps.c < ps.p)
    r = speed()
    text("%s hashes, %s to %s" % (num(mid), dur(lo * 1000 / r), dur(hi * 1000 / r)), 6, y, "sans12", WHITE)
    first = "key %s" % dur(S.keygen_cost(ps) * 1000 / r)
    if ps.c < ps.p and len(ps.hs) > 1:
        first = "first %s" % dur(S.total(ps)[1] * 1000 / r)
    text("%s, check %s, keeps %s" % (first, dur(S.verify_cost(ps) * 1000 / r), num(ps.stored()) if ps.stored() else "nothing"),
         6, y + 14, "sans12", GREY)
    text(ps.note, 6, y + 28, "sans12", DIM)


def draw_home():
    ps = S.SETS[sel]
    header("Post-quantum bench", "%d/%d" % (sel + 1, len(S.SETS)) if SMALL else "", True)
    y = 21 if SMALL else 28
    text("Keccak: %s, %s a second" % (engine(), comma(K.RATES[K.ENGINE])), 6, y, "sans12", GREY)
    if not SMALL:
        right("to sign here, about", W - 6, y, "sans12", DIM)
    if SMALL:
        text(ps.name, 6, 38, "bold18", WHITE)
        right(dur(estimate(ps)[0]), W - 6, 62, "bold14", BLUE)
        text("to sign here, about", 6, 64, "sans12", GREY)
        card(ps, 82)
        return
    for i, s in enumerate(S.SETS):
        y = 48 + 21 * i
        bg = PANEL if i == sel else BG
        if i == sel:
            d.fill_rect(0, y - 1, W, 21, col(PANEL))
        text(s.name, 6, y, "sans14", WHITE if i == sel else GREY, bg)
        right(dur(estimate(s)[0]), W - 6, y + 1, "mono13", BLUE if i == sel else GREY, bg)
    card(ps, 197)


def bar(plan, step, done, y, h):
    """The steps of a plan as one bar, each as wide as its share of the work. Steps before `step`
    are lit; the one at `step` as far as `done` of its hashes (a search: as far as the chance
    that it would have ended by now)."""
    total = sum(n for _, _, n in plan) or 1
    x = 6.0
    for i, (label, kind, n) in enumerate(plan):
        w = max(2.0, (W - 12) * n / total)
        x0, x1 = int(x), min(W - 6, int(x + w))
        c = KIND[kind]
        d.fill_rect(x0, y, max(1, x1 - x0 - 1), h, dimmed(c))
        if i < step:
            f = 1
        elif i == step:
            f = 1 - 2.718 ** (-done / max(1, n)) if kind == "grind" else min(1, done / max(1, n))
        else:
            f = 0
        if f:
            d.fill_rect(x0, y, max(1, int((x1 - x0 - 1) * f)), h, col(c))
        x += w


def left_ms(run):
    """About how long is left of this stage."""
    todo = 0
    for i, (_, kind, n) in enumerate(run.plan):
        if i == run.step:
            todo += n if kind == "grind" else max(0, n - run.done)
        elif i > run.step:
            todo += n
    return todo * 1000 / max(1, run.rate)


def look():
    """Take the run's numbers once for the frame, and add to the picture what happened since the
    last: a frame is painted a strip at a time (lcd.py), and every strip must agree."""
    run = R
    now = time.ticks_ms()
    run.now = time.ticks_diff(now, run.t0)
    run.n = n = K.count[0]
    run.samples.append((now, n))
    while len(run.samples) > 2 and time.ticks_diff(now, run.samples[1][0]) > 3000:
        run.samples.pop(0)
    t1, n1 = run.samples[0]
    run.rate = (n - n1) * 1000 / time.ticks_diff(now, t1) if time.ticks_diff(now, t1) > 500 else speed()
    step = max(0, run.prog.step) if run.prog and run.stage == "sign" else 0
    if step != run.step:
        run.step, run.since = step, now
    run.age = time.ticks_diff(now, run.since) // 60
    run.done = n - (run.prog.at[-1] if run.stage == "sign" and run.prog.at else 0)
    if not run.plan:
        return
    label, kind, want = run.plan[min(step, len(run.plan) - 1)]
    if run.stage == "sign" and run.scene != "sign" and run.prog.path:
        SC.begin("sign", run.prog, run.kept)        # the leaves this signature uses are known now
        run.scene = "sign"
    if run.scene == run.stage or (run.stage == "check" and run.scene == "sign"):
        SC.update(run.stage, step, run.done, want, kind)


def took(tries, end=""):
    """ "searches took 19,832, 9,607", in thousands if that is too long for the line."""
    for f in (comma, num):
        s = "searches took " + ", ".join(f(t) for t in tries) + end
        if fonts.width(s, "sans12") <= W - 12:
            break
    return s


def words(run):
    """The line that says what the signer is doing, arriving out of hex when the step changes, and
    the line under it."""
    label, kind, want = run.plan[min(run.step, len(run.plan) - 1)] if run.plan else ("", "msg", 1)
    if kind == "grind":
        what = "%s: try %s" % (label, comma(run.prog.trying))
        more = "one try in %s ends it" % comma(1 / S.hit(run.ps.T))
    else:
        what = label if run.stage != "sign" else "%s, %d%%" % (label, min(99, 100 * run.done // max(1, want)))
        more = ""
        if run.prog and run.prog.tries:
            more = took(run.prog.tries)
        elif run.ps is not run.model:
            more = "small key: %s of %s leaves" % (comma(1 << run.ps.p), comma(1 << run.model.p))
    if run.age < len(label):
        A._seed[0] = 1 + (run.n + run.age) % 251
        what = A.scramble(what, run.age)
    return what, more, kind


def draw_run():
    run = R
    what, more, kind = words(run)
    total = sum(c for _, _, c in run.plan)
    big = clock(run.now)
    stats = "%s of %s, %s/s, %s left" % (comma(run.n), num(total), comma(run.rate), dur(left_ms(run)))
    if run.reel:
        big, stats = comma(run.n), "of %s hashes. A replay: not timed" % comma(REEL["total"])
    header(run.ps.name, "replay" if run.reel and not SMALL else "")
    if SMALL:
        right(big, W - 6, 1, "bold14", WHITE)
        SC.blit(d, 6, 20)
        bar(run.plan, run.step, run.done, 81, 4)
        text(what, 6, 87, "sans14", col_of(kind))
        text(stats, 6, 105, "sans12", GREY)
        text(more, 6, 119, "sans12", ORANGE if kind == "grind" else DIM)
        return
    centre(big, 22, "bold26" if run.reel else "monob28")
    SC.blit(d, 6, 62)
    bar(run.plan, run.step, run.done, 166, 6)
    text(what, 6, 176, "bold14", col_of(kind))
    text(stats, 6, 197, "sans12", GREY)
    text(more, 6, 211, "sans12", ORANGE if kind == "grind" else DIM)
    if not run.reel:
        text("Y stops", 6, 225, "sans12", DIM)


def history(name, y, rows):
    """The last signatures of this set as bars, each as long as the time it took: blue signed
    from the seed alone, green with the top tree kept."""
    hist = HIST.get(name, ())[-rows:]
    if not hist:
        return
    top = max(ms for ms, _, _ in hist)
    for i, (ms, n, kept) in enumerate(hist):
        w = max(2, int((W - 70) * ms / top))
        d.fill_rect(6, y + i * 16, w, 13, col(GREEN if kept else BLUE))
        text(dur(ms), 10 + w, y + i * 16 - 2, "sans12", GREY)


def land(s, x, y, font, fg):
    """Big words arriving: red and blue apart for the first frames, as the boot screen's name."""
    k = fx - 4
    if k > 0:
        text(s, x - k, y, font, (255, 60, 80))
        text(s, x + k, y, font, (60, 200, 255))
    text(s, x, y, font, fg)


def draw_done():
    run = R
    ps = run.ps
    ms, n = run.ms["sign"], run.hashes["sign"]
    count = len(HIST.get(ps.name, ()))
    size = "%s bytes, %s hashes" % (comma(run.sig), comma(n))
    tries = took(run.prog.tries, " tries")
    if run.reel:
        big, good, said, short, tag = comma(n), BLUE, "a replay: counted, not timed", "a replay", "replay"
        check, size = "nothing signed", "%s bytes, %s hashes to check" % (comma(run.sig), comma(run.hashes["check"]))
    else:
        big, good, tag = clock(ms), GREEN if run.ok else RED, "signature %d" % count
        said, short = ("signed and checked", "verified") if run.ok else ("DID NOT VERIFY", "NOT VERIFIED")
        check = "check %s" % dur(run.ms["check"])
    A._seed[0] = 5 + fx
    said = A.scramble(said, (7 - fx) * 4 if fx else 99)
    header(ps.name, "" if SMALL else tag)
    if SMALL:
        land(big, 6, 17, "bold26" if run.reel else "monob28", good)
        right(short, W - 6, 20, "sans12", good)
        right(check, W - 6, 36, "sans12", GREY)
        if page == 0:
            SC.blit(d, 6, 57)
            text(size, 6, 117, "sans12", WHITE)
        else:
            text(size, 6, 58, "sans12", WHITE)
            text(tries, 6, 74, "sans12", ORANGE)
            history(ps.name, 96, 2)
        return
    bf = "bold26" if run.reel else "monob28"         # monob28 has the clock's characters only
    land(big, (W - fonts.width(big, bf)) // 2, 22, bf, good)
    if page == 0:
        SC.blit(d, 6, 62)
        centre(said, 166, "bold14", good)
        text(size, 6, 189, "sans12", WHITE)
        text(tries, 6, 203, "sans12", ORANGE)
        if not run.reel:
            text("A again, down the numbers, Y back", 6, 223, "sans12", DIM)
        return
    centre(said, 66, "bold14", good)
    text(size, 6, 92, "sans14", WHITE)
    text(tries, 6, 114, "sans12", ORANGE)
    extra = "checked in %s (%d hashes)" % (dur(run.ms["check"]), run.hashes["check"])
    if "key" in run.ms:
        extra = "key %s, check %s" % (dur(run.ms["key"]), dur(run.ms["check"]))
    text(extra, 6, 130, "sans12", GREY)
    history(ps.name, 154, 3)
    text("leanSPHINCS's shape, not its specification", 6, 206, "sans12", DIM)
    text("A again, up the picture, Y back", 6, 222, "sans12", DIM)


def draw_lot():
    lot = LOT
    got = lot["all"]
    mean = lot["mean"]
    header("The search", "sum %d" % lot["T"], True)
    y0, y1 = (22, 96) if SMALL else (36, 156)
    cap = 4 * mean                                      # the plot's top: four times the mean
    step = 5
    shown = got[-((W - 12) // step - 1):]
    for i, t in enumerate(shown):
        hgt = max(1, int((y1 - y0) * min(t, cap) / cap))
        d.fill_rect(6 + i * step, y1 - hgt, step - 1, hgt, col(RED if t > cap else ORANGE))
    now = lot["prog"].trying
    hgt = max(1, int((y1 - y0) * min(now, cap) / cap))
    d.fill_rect(6 + len(shown) * step, y1 - hgt, step - 1, hgt, col(WHITE))
    ym = y1 - int((y1 - y0) / 4)
    for x in range(6, W - 6, 6):
        d.hline(x, ym, 3, col(GREY))
    d.hline(6, y1, W - 12, col(DIM))
    y = y1 + 3
    text("try %s now. One in %s ends it." % (comma(now), comma(mean)), 6, y, "sans12", WHITE)
    if got:
        text("%d done: %s to %s, mean %s" % (len(got), comma(min(got)), comma(max(got)), comma(sum(got) // len(got))),
             6, y + 15, "sans12", GREY)
    if not SMALL:
        text("Each bar is one search of a signature:", 6, y + 34, "sans12", DIM)
        text("the same work each try, and no telling", 6, y + 48, "sans12", DIM)
        text("how many. Dashes: the mean. Y back", 6, y + 62, "sans12", DIM)


def paint():
    d.fill(col(BG))
    {"home": draw_home, "run": draw_run, "done": draw_done, "lot": draw_lot}[view]()
    d.show()


def say(s):
    d.fill(col(BG))
    if s:
        text(s, 6, 6, "sans14", GREY)
    d.show()


def draw():
    if view == "run":
        look()
    d.frames(paint)


# ---- a replay, for pictures -------------------------------------------------------------------
# reel(i, n) draws frame i of n of one signature of the picked set with no hashing at all: the
# steps in their order, each as long as its share of the hashes (three frames at the least), each
# search as long as a draw of chance made it. The counts are the cost model's, which the tests
# hold equal to the signer's. No time is shown, because none was measured. Frames in order from
# 0. For GIFs, in the emulator: pqbench.stop(), pqbench.pick("three trees"), then reel(0), reel(1), ...
REEL = None
REEL_CHECK = 8      # frames of the check


def reel(i, n=200, warm=False):
    global R, REEL, view, page, fx
    if i == 0:
        ps = runnable(S.SETS[sel])
        R = run = Run(S.SETS[sel])
        run.reel, run.stage, run.kept, run.ok = True, "sign", warm and ps.c < ps.p, True
        run.plan = S.cost(ps, run.kept)
        run.prog = prog = S.Progress()
        A._seed[0] = 4242 + sel
        prog.fors = [A.rnd(1 << ps.a) for _ in range(ps.k)]
        prog.path = S._path(ps, (A.rnd(65536) << 16 | A.rnd(65536)) & ((1 << ps.bits) - 1))
        counts = []
        for label, kind, c in run.plan:         # a search: as many tries as chance would have it
            counts.append(max(1, int(-c * math.log((A.rnd(1000) + 1) / 1001))) if kind == "grind" else c)
        total = sum(counts)
        room = n - REEL_CHECK - 12 - 3 * len(counts)
        at = [0]
        for c in counts:
            at.append(at[-1] + 3 + room * c // total)
        REEL = {"counts": counts, "at": at, "total": total}
        run.sig, run.ms, run.hashes = ps.size(), {"sign": 0, "check": 0}, {"sign": total, "check": S.verify_cost(ps)}
        SC.plan(ps)
        SC.begin("sign", prog, run.kept)
        page = 0
    run, q = R, REEL
    counts, at = q["counts"], q["at"]
    fx = 0
    if i < at[-1]:
        k = 0
        while at[k + 1] <= i:
            k += 1
        kind = run.plan[k][1]
        view, run.stage, run.step = "run", "sign", k
        run.done = counts[k] * (i - at[k] + 1) // (at[k + 1] - at[k])
        run.n = sum(counts[:k]) + run.done
        run.age = (i - at[k]) * 3
        run.prog.tries = [c for j, c in enumerate(counts[:k]) if run.plan[j][1] == "grind"]
        run.prog.trying = run.done if kind == "grind" else 0
        SC.update("sign", k, run.done, counts[k], kind)
    elif i < at[-1] + REEL_CHECK:
        if run.stage != "check":
            run.stage, run.step, run.plan = "check", 0, [("checking the signature", "msg", S.verify_cost(R.ps))]
            run.prog.tries = [c for j, c in enumerate(counts) if j % 3 == 2]
        run.done = S.verify_cost(R.ps) * (i - at[-1] + 1) // REEL_CHECK
        run.n, run.age = q["total"], (i - at[-1]) * 3
        SC.update("check", 0, run.done, S.verify_cost(R.ps), "msg")
    else:
        if view != "done":
            SC.update("done", 0, 0, 1, "msg", True)
        view, fx = "done", max(0, 7 - (i - at[-1] - REEL_CHECK))
    d.frames(paint)


def start():
    global d, keys, timer, view, dirty, SC, intro_i, drawn
    gc.collect()                        # the screen and the picture want whole blocks of the heap
    d, keys = HW.open()
    SC = A.Scene(W - 12, PIC_H)
    d.frames(A.render, d, 0, W, H)
    K.pick()
    calibrate()
    print("pqbench: Keccak engine", engine(), K.RATES, K.FAILED or "")
    view, dirty, intro_i, drawn = ("intro" if INTRO else "home"), True, 1, time.ticks_ms()
    timer = board.timer("tick", PERIOD, tick)


def stop():
    global timer, job
    job = None
    if timer:
        timer.deinit()
        timer = None
    if d:
        d.frames(say, "")


start()
