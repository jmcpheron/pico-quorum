# Writes kc_perm.S: Keccak-f[1600] in Thumb-2 assembly for the RP2350's Cortex-M33, on the state
# kc_core.c keeps: 25 lanes as 50 words, lane i's even bits in word 2i and its odd bits in 2i + 1
# (bit interleaving), so every 64-bit rotation is a 32-bit one.
#
#   python3 gen_asm.py [group]      (then make; asm_test.py runs it in an emulator, the board's
#                                    pq_keccak.pick() checks it against known answers)
#
# How it saves instructions:
# - Lazy rotation. No rotation is ever done on its own: each is folded into the shifted operand
#   of the eor or bic that uses the word, which costs nothing on this core. A stored word may so
#   carry a pending left rotation, which this generator tracks for every word (`off`), and later
#   instructions allow for. Only where the code must loop are the words put back square.
# - One pass a round. Each output plane is loaded, has theta, rho, pi, chi and iota done in
#   registers, and is stored, while the column parities that the next round's theta needs are
#   built up in registers on the way, so no word is read twice.
# - Rounds 0 to 19 loop, `group` rounds to a turn (4: five turns), the rest straight. The last
#   round has a second, short form for the one-block hashes: of the last plane only lanes 0 to 4,
#   the ones a hash reads (kc_perm5_asm).
#
# On the RP2350 it takes about 1.19 cycles an instruction (11,110 cycles for 9,356 instructions in a
# WOTS key, cycle counter, 2026-12-05). Loading theta's words in runs, not pairs, changed nothing
# (11,137). Likely, not shown: the code runs from SRAM, so fetching it shares the bus with the
# loads and stores, and the bus, not a wait for a load, sets the pace.
#
# Registers in a plane: r0-r4 its five words, r5 a theta word, r6 chi's and-not, r7 an output,
# r8-r12 the five column parities, lr the caller's state (S1). sp: the second state (S2), theta's
# ten words, the even parities while the odd half runs, the round-constant pointer and the count.
import sys

ROT = (0, 1, 62, 28, 27, 36, 44, 6, 55, 20, 3, 10, 43, 25, 39, 41, 45, 15, 21, 8, 18, 2, 61, 56, 14)
RC = [0x0000000000000001, 0x0000000000008082, 0x800000000000808A, 0x8000000080008000,
      0x000000000000808B, 0x0000000080000001, 0x8000000080008081, 0x8000000000008009,
      0x000000000000008A, 0x0000000000000088, 0x0000000080008009, 0x000000008000000A,
      0x000000008000808B, 0x800000000000008B, 0x8000000000008089, 0x8000000000008003,
      0x8000000000008002, 0x8000000000000080, 0x000000000000800A, 0x800000008000000A,
      0x8000000080008081, 0x8000000000008080, 0x0000000080000001, 0x8000000080008008]
GROUP = int(sys.argv[1]) if len(sys.argv) > 1 else 4
assert GROUP % 2 == 0 and GROUP <= 20
LOOPED = 20 // GROUP * GROUP                    # rounds 0 .. LOOPED-1 loop
TURNS = LOOPED // GROUP

S2, DOFF, PEOFF, RCP, CNT, FLAG, FRAME = 0, 200, 240, 260, 264, 268, 272
T = ["r0", "r1", "r2", "r3", "r4"]
RD, TMP, OUT = "r5", "r6", "r7"
P = ["r8", "r9", "r10", "r11", "r12"]

out = []


def op(s):
    out.append("    " + s)


def sh(reg, left):
    """The operand that is rotl(reg, left): an ARM ror by the other way round."""
    n = (-left) % 32
    return reg if n == 0 else "%s, ror #%d" % (reg, n)


def mem(base, w):
    return "[%s, #%d]" % (base, 4 * w if base == "lr" else S2 + 4 * w)


def dslot(x, h):
    return "[sp, #%d]" % (DOFF + 4 * (2 * x + h))


def split(v):
    e = o = 0
    for i in range(32):
        e |= ((v >> (2 * i)) & 1) << i
        o |= ((v >> (2 * i + 1)) & 1) << i
    return e, o


def source(Y, X, H):
    """Where output lane (X, Y)'s half H comes from: the word, its column, and its rotation."""
    x = (3 * Y + X) % 5                          # pi: lane (x, X) goes to (X, 2x + 3X)
    lane = x + 5 * X
    r = ROT[lane]
    if r % 2 == 0:
        h, k = H, r // 2
    else:
        h, k = (1, (r + 1) // 2) if H == 0 else (0, (r - 1) // 2)
    return 2 * lane + h, x, h, k


def half(Y, H, src, dst, sin, sd, sout, mode, poff, rc):
    """Output plane Y, half H: theta, rho, pi on its five words, then chi (and iota), stored."""
    srcs = [source(Y, X, H) for X in range(5)]
    q = [0] * 5
    final = mode in ("final", "final5")
    op("ldr %s, %s" % (T[0], mem(src, srcs[0][0])))
    for X in range(5):
        w, x, h, k = srcs[X]
        op("ldr %s, %s" % (RD, dslot(x, h)))
        if X < 4:
            op("ldr %s, %s" % (T[X + 1], mem(src, srcs[X + 1][0])))
        else:                                   # chi's first and-not, while r5 comes
            op("bic %s, %s, %s" % (TMP, T[2], sh(T[1], q[1] - q[2])))
        sa = sin[w]
        op("eor %s, %s, %s" % (T[X], T[X], sh(RD, sd[x][h] - sa)))
        q[X] = (sa + k) % 32
    if rc is not None:                          # iota's word for this half, into r5
        op("ldr %s, [sp, #%d]" % (RD, RCP))
        op("ldr %s, [%s, #%d]" % (RD, RD, rc + 4 * H))
    for X in range(5):
        a, b, c = T[X], T[(X + 1) % 5], T[(X + 2) % 5]
        qa, qb, qc = q[X], q[(X + 1) % 5], q[(X + 2) % 5]
        if X:
            op("bic %s, %s, %s" % (TMP, c, sh(b, qb - qc)))      # tmp = b2 & ~b1, at qc
        dest = P[X] if (Y == 0 and not final) else OUT
        square = mode in ("norm", "final", "final5")
        if square and qc == 0 and qa != 0:      # out = tmp ^ b0, at qc
            op("eor %s, %s, %s" % (dest, TMP, sh(a, qa - qc)))
            o = qc
        else:                                   # out = b0 ^ tmp, at qa
            op("eor %s, %s, %s" % (dest, a, sh(TMP, qc - qa)))
            o = qa
        if rc is not None and X == 0:
            op("eor %s, %s, %s" % (dest, dest, sh(RD, -o)))
        if square and o:
            op("ror %s, %s, #%d" % (dest, dest, (-o) % 32))
            o = 0
        wo = 2 * (X + 5 * Y) + H
        op("str %s, %s" % (dest, mem(dst, wo)))
        sout[wo] = o
        if not final:
            if Y == 0:
                poff[X] = o
            else:
                op("eor %s, %s, %s" % (P[X], P[X], sh(dest, o - poff[X])))


def theta_words(pe, po, sd):
    """The next round's theta from the column parities: the even ones spilt to the stack (at pe),
    the odd ones in r8-r12 (at po). Ten words to their slots; sd gets where each is turned to."""
    for x in (4, 1, 0, 2, 3):
        op("ldr %s, [sp, #%d]" % (T[x], PEOFF + 4 * x))
    for x in range(5):
        m, p = (x - 1) % 5, (x + 1) % 5
        # even: C_even[x-1] ^ rotl(C_odd[x+1], 1)
        op("eor %s, %s, %s" % (RD, T[m], sh(P[p], po[p] + 1 - pe[m])))
        op("str %s, %s" % (RD, dslot(x, 0)))
        sd[x][0] = pe[m]
        # odd: C_odd[x-1] ^ C_even[x+1]
        op("eor %s, %s, %s" % (TMP, P[m], sh(T[p], pe[p] - po[m])))
        op("str %s, %s" % (TMP, dslot(x, 1)))
        sd[x][1] = po[m]


def round_(src, dst, sin, sd, mode, rc):
    """One round; returns the offsets it leaves in dst and in theta's slots."""
    sout = [None] * 50
    pe, po = [0] * 5, [0] * 5
    planes = [0] if mode == "final5" else range(5)
    for H in (0, 1):
        for Y in planes:
            half(Y, H, src, dst, sin, sd, sout, mode, pe if H == 0 else po, rc if Y == 0 else None)
        if H == 0 and mode in ("normal", "norm"):
            for x in range(5):
                op("str %s, [sp, #%d]" % (P[x], PEOFF + 4 * x))
    nsd = [[0, 0] for _ in range(5)]
    if mode in ("normal", "norm"):
        theta_words(pe, po, nsd)
    return sout, nsd


def build():
    out.append("// Written by gen_asm.py (group %d): do not edit. Keccak-f[1600] for the Cortex-M33," % GROUP)
    out.append("// bit-interleaved, with lazy rotation; gen_asm.py says how. Called from kc_core.c.")
    out.extend(["    .syntax unified", "    .thumb", "    .text", "    .align 2", "kc_rc:"])
    for r in RC:
        out.append("    .word 0x%08x, 0x%08x" % split(r))
    out.extend(["", "    .global kc_perm5_asm", "    .type kc_perm5_asm, %function", "    .thumb_func",
            "kc_perm5_asm:                   // only lanes 0-4 of the result are right", "    movs r1, #1", "    b 1f",
            "", "    .global kc_perm_asm", "    .type kc_perm_asm, %function", "    .thumb_func",
            "kc_perm_asm:", "    movs r1, #0", "1:"])
    op("push {r4-r11, lr}")
    op("sub sp, #%d" % FRAME)
    op("mov lr, r0")
    op("str r1, [sp, #%d]" % FLAG)
    op("adr r0, kc_rc")
    op("str r0, [sp, #%d]" % RCP)
    if TURNS:
        op("movs r0, #%d" % TURNS)
        op("str r0, [sp, #%d]" % CNT)
    # theta's first words, from the column parities of the state as given (no rotation pending)
    out.append("    // the column parities of the state as given")
    for x in range(5):
        for h in (0, 1):
            for y in range(5):
                op("ldr %s, %s" % (T[y], mem("lr", 2 * (x + 5 * y) + h)))
            dst = P[x] if h else T[0]
            op("eor %s, %s, %s" % (T[1], T[1], T[2]))
            op("eor %s, %s, %s" % (T[3], T[3], T[4]))
            op("eor %s, %s, %s" % (dst, T[0], T[1]))
            op("eor %s, %s, %s" % (dst, dst, T[3]))
            if not h:
                op("str %s, [sp, #%d]" % (T[0], PEOFF + 4 * x))
    sd = [[0, 0] for _ in range(5)]
    theta_words([0] * 5, [0] * 5, sd)
    sin = [0] * 50
    bufs = ("lr", "sp")
    total = 0
    if TURNS:
        out.append("loop:")
        sd0 = [list(v) for v in sd]
        s = sin
        for j in range(GROUP):
            out.append("    // round %d of %d in the loop" % (j, GROUP))
            mode = "norm" if j == GROUP - 1 else "normal"
            s, sd = round_(bufs[j % 2], bufs[(j + 1) % 2], s, sd, mode, 8 * j)
        assert s == [0] * 50, "the loop must end square"
        assert sd == sd0, "theta's words must end as the loop began"
        op("ldr r0, [sp, #%d]" % RCP)
        op("adds r0, #%d" % (8 * GROUP))
        op("str r0, [sp, #%d]" % RCP)
        op("ldr r0, [sp, #%d]" % CNT)
        op("subs r0, #1")
        op("str r0, [sp, #%d]" % CNT)
        op("bne.w loop")
        sin = s
    for r in range(LOOPED, 23):
        out.append("    // round %d" % r)
        sin, sd = round_(bufs[r % 2], bufs[(r + 1) % 2], sin, sd, "normal", 8 * (r - LOOPED))
    assert bufs[23 % 2] == "sp"
    out.append("    // round 23: whole, or lanes 0-4 only")
    op("ldr r0, [sp, #%d]" % FLAG)
    op("cmp r0, #0")
    op("bne.w short")
    sd23 = [list(v) for v in sd]
    round_("sp", "lr", sin, sd, "final", 8 * (23 - LOOPED))
    op("b.w done")
    out.append("short:")
    round_("sp", "lr", sin, sd23, "final5", 8 * (23 - LOOPED))
    out.append("done:")
    op("add sp, #%d" % FRAME)
    op("pop {r4-r11, pc}")
    out.extend(["    .size kc_perm_asm, . - kc_perm_asm", ""])


build()
open(__file__.replace("gen_asm.py", "kc_perm.S"), "w").write("\n".join(out) + "\n")
n = sum(1 for l in out if l.startswith("    ") and not l.startswith("    .") and not l.startswith("    //"))
print("kc_perm.S: group %d, %d instructions written" % (GROUP, n))
