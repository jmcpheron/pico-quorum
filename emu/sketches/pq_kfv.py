# Keccak-f[1600] in MicroPython's viper, for a 32-bit board: the 25 lanes as 50 words, low word
# first. pq_keccak.pick() checks it against known answers before it is used.
#
# Written so the same lines are right on any word size, signed or not: every left shift is masked
# before it and every right shift after it, a NOT is an XOR with -1, and no constant is wider than
# 30 bits (viper takes a wider literal as an object). No division or modulo.
# Run natively on x86-64 (MicroPython 1.22, unix) and as bytecode in the emulator. Not yet run on
# a board.
import micropython

# pi's new place for lane i (as a word index) and rho's rotation, two bytes a lane
_T = bytearray(50)
_ROT = (0, 1, 62, 28, 27, 36, 44, 6, 55, 20, 3, 10, 43, 25, 39, 41, 45, 15, 21, 8, 18, 2, 61, 56, 14)
for _i in range(25):
    _T[2 * _i] = 2 * ((_i // 5) + 5 * ((2 * (_i % 5) + 3 * (_i // 5)) % 5))
    _T[2 * _i + 1] = _ROT[_i]
# theta: for column x, the word index of column x-1 and of column x+1
_PN = bytearray((8, 2, 0, 4, 2, 6, 4, 8, 6, 0))
_RC = bytearray(192)
for _i, _v in enumerate((
        0x0000000000000001, 0x0000000000008082, 0x800000000000808A, 0x8000000080008000,
        0x000000000000808B, 0x0000000080000001, 0x8000000080008081, 0x8000000000008009,
        0x000000000000008A, 0x0000000000000088, 0x0000000080008009, 0x000000008000000A,
        0x000000008000808B, 0x800000000000008B, 0x8000000000008089, 0x8000000000008003,
        0x8000000000008002, 0x8000000000000080, 0x000000000000800A, 0x800000008000000A,
        0x8000000080008081, 0x8000000000008080, 0x0000000080000001, 0x8000000080008008)):
    _RC[8 * _i:8 * _i + 8] = _v.to_bytes(8, "little")
_B = bytearray(200)
_C = bytearray(40)


@micropython.viper
def f1600(st):
    s = ptr32(st)
    b = ptr32(_B)
    c = ptr32(_C)
    t = ptr8(_T)
    pn = ptr8(_PN)
    rc = ptr32(_RC)
    one = 1
    m31 = (one << 31) - 1
    for rnd in range(0, 48, 2):
        # theta
        for x in range(0, 10, 2):
            c[x] = s[x] ^ s[x + 10] ^ s[x + 20] ^ s[x + 30] ^ s[x + 40]
            c[x + 1] = s[x + 1] ^ s[x + 11] ^ s[x + 21] ^ s[x + 31] ^ s[x + 41]
        for x in range(0, 10, 2):
            p = int(pn[x])
            n = int(pn[x + 1])
            nl = c[n]
            nh = c[n + 1]
            dl = c[p] ^ (((nl & m31) << 1) | ((nh >> 31) & 1))
            dh = c[p + 1] ^ (((nh & m31) << 1) | ((nl >> 31) & 1))
            for y in range(x, 50, 10):
                s[y] = s[y] ^ dl
                s[y + 1] = s[y + 1] ^ dh
        # rho and pi
        for i in range(0, 50, 2):
            j = int(t[i])
            r = int(t[i + 1])
            lo = s[i]
            hi = s[i + 1]
            if r >= 32:
                r -= 32
                x = lo
                lo = hi
                hi = x
            if r:
                q = 32 - r
                ml = (one << q) - 1
                mr = (one << r) - 1
                x = ((lo & ml) << r) | ((hi >> q) & mr)
                hi = ((hi & ml) << r) | ((lo >> q) & mr)
                lo = x
            b[j] = lo
            b[j + 1] = hi
        # chi
        for y in range(0, 50, 10):
            b0 = b[y]
            b1 = b[y + 2]
            b2 = b[y + 4]
            b3 = b[y + 6]
            b4 = b[y + 8]
            s[y] = b0 ^ ((b1 ^ -1) & b2)
            s[y + 2] = b1 ^ ((b2 ^ -1) & b3)
            s[y + 4] = b2 ^ ((b3 ^ -1) & b4)
            s[y + 6] = b3 ^ ((b4 ^ -1) & b0)
            s[y + 8] = b4 ^ ((b0 ^ -1) & b1)
            b0 = b[y + 1]
            b1 = b[y + 3]
            b2 = b[y + 5]
            b3 = b[y + 7]
            b4 = b[y + 9]
            s[y + 1] = b0 ^ ((b1 ^ -1) & b2)
            s[y + 3] = b1 ^ ((b2 ^ -1) & b3)
            s[y + 5] = b2 ^ ((b3 ^ -1) & b4)
            s[y + 7] = b3 ^ ((b4 ^ -1) & b0)
            s[y + 9] = b4 ^ ((b0 ^ -1) & b1)
        # iota
        s[0] = s[0] ^ rc[rnd]
        s[1] = s[1] ^ rc[rnd + 1]
