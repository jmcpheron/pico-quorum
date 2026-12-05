# Keccak-256 for the post-quantum bench (pqbench.py): one 200-byte state, and a choice of engines
# for the permutation, Keccak-f[1600]. A hash-based signature is this permutation run some hundred
# thousand times, so its speed is the whole cost of signing.
#
#   "py"     plain Python, 64-bit lanes. Runs anywhere: the emulator, CPython, any board.
#   "viper"  pq_kfv.py, 32-bit words in MicroPython's viper. Machine code on a board; in the
#            emulator it runs as bytecode, far slower than "py".
#   "c"      pq_kc.mpy, a native module in C (hardware/console-rp/bench/pq_kc/), on a board that
#            has it. With it pq_sig.py runs whole hashes, WOTS keys and searches in C too.
#
# pick() checks each engine against known answers, times it, and keeps the fastest that passed.
# firmware/keccak.py is the console's own, kept for the Safe hash; nothing here touches it.
import time

RATE = 136                      # bytes a Keccak-256 block absorbs
st = bytearray(200)             # the state every hash here runs in
ZERO = bytes(200)
count = [0]                     # permutations run since the last reset
ENGINE = "py"
RATES = {}                      # engine -> permutations a second, as pick() measured it
FAILED = {}                     # engine -> why it was not used
on_pick = []                    # called with the engine's name each time pick() picks one

_RC = (
    0x0000000000000001, 0x0000000000008082, 0x800000000000808A, 0x8000000080008000,
    0x000000000000808B, 0x0000000080000001, 0x8000000080008081, 0x8000000000008009,
    0x000000000000008A, 0x0000000000000088, 0x0000000080008009, 0x000000008000000A,
    0x000000008000808B, 0x800000000000008B, 0x8000000000008089, 0x8000000000008003,
    0x8000000000008002, 0x8000000000000080, 0x000000000000800A, 0x800000008000000A,
    0x8000000080008081, 0x8000000000008080, 0x0000000080000001, 0x8000000080008008,
)
# rho's rotation of lane x + 5y, and pi's new place for it
_ROT = (0, 1, 62, 28, 27, 36, 44, 6, 55, 20, 3, 10, 43, 25, 39, 41, 45, 15, 21, 8, 18, 2, 61, 56, 14)
_PI = tuple((i // 5) + 5 * ((2 * (i % 5) + 3 * (i // 5)) % 5) for i in range(25))
_M = 0xFFFFFFFFFFFFFFFF


def f_py(s):
    """Keccak-f[1600] on a 200-byte buffer, in place."""
    A = [int.from_bytes(s[i:i + 8], "little") for i in range(0, 200, 8)]
    B = [0] * 25
    for rc in _RC:
        c0 = A[0] ^ A[5] ^ A[10] ^ A[15] ^ A[20]
        c1 = A[1] ^ A[6] ^ A[11] ^ A[16] ^ A[21]
        c2 = A[2] ^ A[7] ^ A[12] ^ A[17] ^ A[22]
        c3 = A[3] ^ A[8] ^ A[13] ^ A[18] ^ A[23]
        c4 = A[4] ^ A[9] ^ A[14] ^ A[19] ^ A[24]
        D = (c4 ^ ((c1 << 1 | c1 >> 63) & _M), c0 ^ ((c2 << 1 | c2 >> 63) & _M),
             c1 ^ ((c3 << 1 | c3 >> 63) & _M), c2 ^ ((c4 << 1 | c4 >> 63) & _M),
             c3 ^ ((c0 << 1 | c0 >> 63) & _M))
        B[0] = A[0] ^ D[0]
        for i in range(1, 25):
            v = A[i] ^ D[i % 5]
            r = _ROT[i]
            B[_PI[i]] = (v << r | v >> (64 - r)) & _M
        for y in range(0, 25, 5):
            b0 = B[y]; b1 = B[y + 1]; b2 = B[y + 2]; b3 = B[y + 3]; b4 = B[y + 4]
            A[y] = b0 ^ (~b1 & b2)
            A[y + 1] = b1 ^ (~b2 & b3)
            A[y + 2] = b2 ^ (~b3 & b4)
            A[y + 3] = b3 ^ (~b4 & b0)
            A[y + 4] = b4 ^ (~b0 & b1)
        A[0] ^= rc
    for i in range(25):
        s[8 * i:8 * i + 8] = A[i].to_bytes(8, "little")


f = f_py                        # the permutation in use; the signer reads it through here


def keccak256(data):
    """Keccak-256 of any length, 32 bytes. The signer's own one-block hashes skip this (pq_sig.py)."""
    n = len(data)
    st[0:200] = ZERO
    off = 0
    while n - off >= RATE:
        _xor(data, off, RATE)
        f(st)
        count[0] += 1
        off += RATE
    _xor(data, off, n - off)
    st[n - off] ^= 0x01
    st[RATE - 1] ^= 0x80
    f(st)
    count[0] += 1
    return bytes(st[0:32])


def _xor(data, off, n):
    """state[0:n] ^= data[off:off+n], as two long integers so no byte is looped over in Python."""
    if n:
        a = int.from_bytes(st[0:n], "little") ^ int.from_bytes(data[off:off + n], "little")
        st[0:n] = a.to_bytes(n, "little")


# Known answers: the empty string, "abc", and 200 bytes (two blocks) of 0xa3.
KAT = ((b"", "c5d2460186f7233c927e7db2dcc703c0e500b653ca82273b7bfad8045d85a470"),
       (b"abc", "4e03657aea45a94fc7d47ba826c8d667c0d1e6e33a64a036ec44f58fa12d6c45"),
       (b"\xa3" * 200, "3a57666b048777f2c953dc4456f45a2588e1cb6f2da760122d530ac2ce607d4a"))


def _hex(b):
    return "".join("%02x" % x for x in b)


def check(fn):
    """True if this permutation gives the known answers."""
    global f
    keep, f = f, fn
    n = count[0]
    try:
        return all(_hex(keccak256(m)) == want for m, want in KAT)
    finally:
        f = keep
        count[0] = n


def rate(fn, ms=120):
    """Permutations a second, timed over about ms milliseconds."""
    s = bytearray(200)
    t0 = time.ticks_ms()
    n = 0
    while True:
        fn(s)
        n += 1
        dt = time.ticks_diff(time.ticks_ms(), t0)
        if dt >= ms:
            return n * 1000 / dt


def engines():
    out = {"py": f_py}
    try:
        import pq_kfv
        out["viper"] = pq_kfv.f1600
    except Exception as e:          # no viper on this build, or it would not compile
        FAILED["viper"] = repr(e)
    try:
        import pq_kc
        out["c"] = pq_kc.f1600
    except ImportError:             # no pq_kc.mpy on this board: not a failure
        pass
    except Exception as e:          # there, but built for another MicroPython or chip
        FAILED["c"] = repr(e)
    return out


def pick(only=None):
    """Check and time every engine, and use the fastest that gave the known answers (or `only`)."""
    global f, ENGINE
    best = None
    for name, fn in engines().items():
        try:
            ok = check(fn)
        except Exception as e:
            ok = False
            FAILED[name] = repr(e)
        if not ok:
            FAILED.setdefault(name, "wrong answer")
            continue
        RATES[name] = rate(fn)
        if name == only or (only is None and (best is None or RATES[name] > RATES[best])):
            best = name
    if best is None:
        raise RuntimeError("no Keccak engine gave the known answers: %r" % (FAILED,))
    ENGINE, f = best, engines()[best]
    for fn in on_pick:
        fn(best)
    return best
