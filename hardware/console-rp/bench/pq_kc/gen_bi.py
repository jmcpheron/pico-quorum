# Writes kc_bi.h: Keccak-f[1600] in C on kc_core.c's state, 25 lanes as 50 32-bit words, lane i's
# even bits in word 2i and its odd bits in 2i + 1 ("bit interleaving"), so every 64-bit rotation is
# two 32-bit ones. Unrolled, with the rotations as constants. It is the permutation where there is
# no assembly (a computer, for host_test.py); kc_perm.S (gen_asm.py) is the board's.
#   python3 gen_bi.py      (then make; host_test.py checks the result)
RC = [0x0000000000000001, 0x0000000000008082, 0x800000000000808A, 0x8000000080008000,
      0x000000000000808B, 0x0000000080000001, 0x8000000080008081, 0x8000000000008009,
      0x000000000000008A, 0x0000000000000088, 0x0000000080008009, 0x000000008000000A,
      0x000000008000808B, 0x800000000000008B, 0x8000000000008089, 0x8000000000008003,
      0x8000000000008002, 0x8000000000000080, 0x000000000000800A, 0x800000008000000A,
      0x8000000080008081, 0x8000000000008080, 0x0000000080000001, 0x8000000080008008]
ROT = (0, 1, 62, 28, 27, 36, 44, 6, 55, 20, 3, 10, 43, 25, 39, 41, 45, 15, 21, 8, 18, 2, 61, 56, 14)
PI = [(i // 5) + 5 * ((2 * (i % 5) + 3 * (i // 5)) % 5) for i in range(25)]


def split(v):
    e = o = 0
    for i in range(32):
        e |= ((v >> (2 * i)) & 1) << i
        o |= ((v >> (2 * i + 1)) & 1) << i
    return e, o


L = ["// Written by gen_bi.py: do not edit. Keccak-f[1600]'s rounds, bit-interleaved (gen_bi.py says how).",
     "static const uint32_t RC_BI[48] = {"]
for i in range(0, 24, 2):
    L.append("    0x%08x, 0x%08x, 0x%08x, 0x%08x," % (split(RC[i]) + split(RC[i + 1])))
L += ["};", "",
      "#define R32(x, n) (((x) << (n)) | ((x) >> (32 - (n))))",
      "#define ROT32(x, n) ((n) ? R32(x, (n) & 31) : (x))", "",
      "#define E(i) s[2 * (i)]", "#define O(i) s[2 * (i) + 1]",
      "static void kc_perm_c(uint32_t *s) {",
      "    uint32_t BE[25], BO[25], Ce[5], Co[5], De[5], Do[5];",
      "    for (int r = 0; r < 48; r += 2) {"]
for x in range(5):
    L.append("        Ce[%d] = E(%d) ^ E(%d) ^ E(%d) ^ E(%d) ^ E(%d);" % (x, x, x + 5, x + 10, x + 15, x + 20))
    L.append("        Co[%d] = O(%d) ^ O(%d) ^ O(%d) ^ O(%d) ^ O(%d);" % (x, x, x + 5, x + 10, x + 15, x + 20))
for x in range(5):          # D[x] = C[x-1] ^ ROL64(C[x+1], 1): an odd rotation swaps the halves
    p, n = (x + 4) % 5, (x + 1) % 5
    L.append("        De[%d] = Ce[%d] ^ R32(Co[%d], 1);" % (x, p, n))
    L.append("        Do[%d] = Co[%d] ^ Ce[%d];" % (x, p, n))
for i in range(25):         # theta, rho and pi
    r, j, x = ROT[i], PI[i], i % 5
    e, o = "(E(%d) ^ De[%d])" % (i, x), "(O(%d) ^ Do[%d])" % (i, x)
    if r % 2 == 0:
        L.append("        BE[%d] = ROT32(%s, %d);" % (j, e, r // 2))
        L.append("        BO[%d] = ROT32(%s, %d);" % (j, o, r // 2))
    else:
        L.append("        BE[%d] = ROT32(%s, %d);" % (j, o, (r + 1) // 2))
        L.append("        BO[%d] = ROT32(%s, %d);" % (j, e, (r - 1) // 2))
for w in "EO":              # chi
    for y in range(0, 25, 5):
        for x in range(5):
            L.append("        %s(%d) = B%s[%d] ^ (~B%s[%d] & B%s[%d]);" % (w, y + x, w, y + x, w, y + (x + 1) % 5, w, y + (x + 2) % 5))
L += ["        E(0) ^= RC_BI[r];", "        O(0) ^= RC_BI[r + 1];", "    }", "}", "#undef E", "#undef O"]
open(__file__.replace("gen_bi.py", "kc_bi.h"), "w").write("\n".join(L) + "\n")
