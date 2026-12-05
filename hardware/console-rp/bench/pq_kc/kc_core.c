// kc_core.h says what each function is.
//
// The state, here and in kc_perm.S: 25 lanes as 50 32-bit words, lane i's even bits in word 2i and
// its odd bits in word 2i + 1 (bit interleaving: a 64-bit rotation is then two 32-bit ones). A
// 16-byte value is two lanes, four words, and stays so from one hash to the next: a chain's step,
// a tree's node and a sponge's input are copied as words. Bytes are turned into this form, and
// back, only where they come in from Python or go out to it.
//
// On the board the permutation is kc_perm.S (gen_asm.py); elsewhere kc_bi.h (gen_bi.py), the same
// in C. No library calls: a native module has no memcpy.
#include "kc_core.h"

enum { WPRF, WCHAIN, WPK, WMSG, TREE, FPRF, FLEAF, FTREE };  // pq_sig.py's address types

#if defined(__thumb2__)
void kc_perm_asm(uint32_t *s);
void kc_perm5_asm(uint32_t *s);         // only lanes 0-4 come out right: all a block hash reads
#define PERM kc_perm_asm
#define PERM5 kc_perm5_asm
#else
#include "kc_bi.h"
#define PERM kc_perm_c
#define PERM5 kc_perm_c
#endif

// ---- the form ---------------------------------------------------------------------------------

// a word's even bits to its low half and odd bits to its high half, and back
static inline uint32_t unzip(uint32_t x) {
    uint32_t t;
    t = (x ^ (x >> 1)) & 0x22222222; x ^= t ^ (t << 1);
    t = (x ^ (x >> 2)) & 0x0C0C0C0C; x ^= t ^ (t << 2);
    t = (x ^ (x >> 4)) & 0x00F000F0; x ^= t ^ (t << 4);
    t = (x ^ (x >> 8)) & 0x0000FF00; x ^= t ^ (t << 8);
    return x;
}

static inline uint32_t zip(uint32_t x) {
    uint32_t t;
    t = (x ^ (x >> 8)) & 0x0000FF00; x ^= t ^ (t << 8);
    t = (x ^ (x >> 4)) & 0x00F000F0; x ^= t ^ (t << 4);
    t = (x ^ (x >> 2)) & 0x0C0C0C0C; x ^= t ^ (t << 2);
    t = (x ^ (x >> 1)) & 0x22222222; x ^= t ^ (t << 1);
    return x;
}

// a lane's two words, from its low and high 32 bits
static inline void lane(uint32_t *w, uint32_t lo, uint32_t hi) {
    lo = unzip(lo);
    hi = unzip(hi);
    w[0] = (lo & 0xFFFF) | (hi << 16);
    w[1] = (lo >> 16) | (hi & 0xFFFF0000);
}

static inline uint32_t le32(const uint8_t *b) {
    return b[0] | (uint32_t)b[1] << 8 | (uint32_t)b[2] << 16 | (uint32_t)b[3] << 24;
}

static inline uint32_t bswap(uint32_t x) {
    return (x >> 24) | ((x >> 8) & 0xFF00) | ((x << 8) & 0xFF0000) | (x << 24);
}

static void lanes_in(uint32_t *w, const uint8_t *b, unsigned n) {
    for (unsigned i = 0; i < n; i++) {
        lane(w + 2 * i, le32(b + 8 * i), le32(b + 8 * i + 4));
    }
}

static void lanes_out(uint8_t *b, const uint32_t *w, unsigned n) {
    for (unsigned i = 0; i < n; i++) {
        uint32_t e = w[2 * i], o = w[2 * i + 1];
        uint32_t lo = zip((e & 0xFFFF) | (o << 16)), hi = zip((e >> 16) | (o & 0xFFFF0000));
        for (int j = 0; j < 4; j++) {
            b[8 * i + j] = lo >> (8 * j);
            b[8 * i + 4 + j] = hi >> (8 * j);
        }
    }
}

static inline void copy(uint32_t *to, const uint32_t *from, unsigned n) {
    for (unsigned i = 0; i < n; i++) {
        to[i] = from[i];
    }
}

static inline unsigned popcount(uint32_t x) {
    x = x - ((x >> 1) & 0x55555555);
    x = (x & 0x33333333) + ((x >> 2) & 0x33333333);
    x = (x + (x >> 4)) & 0x0F0F0F0F;
    return (x * 0x01010101) >> 24;
}

// ---- the address -----------------------------------------------------------------------------
// pq_sig.py packs it after the public seed as ">BBHIIHH" (layer, type, 0, tree, key pair, a, b):
// lanes 2 and 3. Lane 2 and lane 3's low half (the key pair) are fixed for a run of hashes, so
// they are turned once (addr) and only a and b for each hash (ab).

typedef struct {
    uint32_t w2[2];             // lane 2: layer, type, tree
    uint32_t kp;                // lane 3's low half, the key pair, unzipped
} addr_t;

static void addr(addr_t *ad, unsigned layer, unsigned typ, uint32_t tree, uint32_t kp) {
    lane(ad->w2, (layer & 0xFF) | (typ & 0xFF) << 8, bswap(tree));
    ad->kp = unzip(bswap(kp));
}

static inline void ab(uint32_t *w, const addr_t *ad, unsigned a, unsigned b) {
    uint32_t hi = unzip(((a >> 8) & 0xFF) | (a & 0xFF) << 8 | ((b >> 8) & 0xFF) << 16 | (b & 0xFF) << 24);
    w[0] = (ad->kp & 0xFFFF) | (hi << 16);
    w[1] = (ad->kp >> 16) | (hi & 0xFFFF0000);
}

// One block: the public seed (four words), the address, nd words of data (4nd bytes), then the
// padding, through the short permutation. The hash is st's first 4 words (16 bytes) or 8 (32).
static void blk(uint32_t *st, const uint32_t *pk, const addr_t *ad, unsigned a, unsigned b,
                const uint32_t *d, unsigned nd) {
    copy(st, pk, 4);
    st[4] = ad->w2[0];
    st[5] = ad->w2[1];
    ab(st + 6, ad, a, b);
    copy(st + 8, d, nd);
    unsigned i = 8 + nd;
    st[i++] = 1;                // 0x01, the byte after the data: the next lane's first bit
    while (i < 50) {
        st[i++] = 0;
    }
    st[33] = 0x80000000;        // 0x80, byte 135: lane 16's last bit, an odd one
    PERM5(st);
}

// ---- sponges ----------------------------------------------------------------------------------

typedef struct {
    uint32_t s[50];
    unsigned at;                // words taken into this block, 0 to 33
} sponge_t;

static void sp_init(sponge_t *sp) {
    for (int i = 0; i < 50; i++) {
        sp->s[i] = 0;
    }
    sp->at = 0;
}

// whole lanes (n even), already in the form
static void sp_words(sponge_t *sp, const uint32_t *w, unsigned n) {
    for (unsigned i = 0; i < n; i++) {
        sp->s[sp->at++] ^= w[i];
        if (sp->at == 2 * KC_RATE / 8) {
            PERM(sp->s);
            sp->at = 0;
        }
    }
}

static void sp_out(sponge_t *sp, uint8_t *out) {
    sp->s[sp->at] ^= 1;
    sp->s[33] ^= 0x80000000;
    PERM5(sp->s);
    lanes_out(out, sp->s, 2);
}

// bytes, for what comes from Python: the address and d, any length
static void sp_bytes(sponge_t *sp, uint8_t *b, unsigned *nb, const uint8_t *d, unsigned n) {
    for (unsigned i = 0; i < n; i++) {
        b[(*nb)++] = d[i];
        if (*nb == 8) {
            uint32_t w[2];
            lane(w, le32(b), le32(b + 4));
            sp_words(sp, w, 2);
            *nb = 0;
        }
    }
}

static void head(uint8_t *h, const uint8_t *pk, unsigned layer, unsigned typ, uint32_t tree,
                 uint32_t kp, unsigned a, unsigned b) {
    for (int i = 0; i < KC_N; i++) {
        h[i] = pk[i];
    }
    h[16] = layer;
    h[17] = typ;
    h[18] = 0;
    h[19] = 0;
    h[20] = tree >> 24;
    h[21] = tree >> 16;
    h[22] = tree >> 8;
    h[23] = tree;
    h[24] = kp >> 24;
    h[25] = kp >> 16;
    h[26] = kp >> 8;
    h[27] = kp;
    h[28] = a >> 8;
    h[29] = a;
    h[30] = b >> 8;
    h[31] = b;
}

// Keccak-256 of h (32 bytes) then d, as bytes: the first `lanes` lanes of the result to out
static void hash_bytes(uint8_t *out, const uint8_t *h, const uint8_t *d, unsigned n, unsigned lanes) {
    sponge_t sp;
    uint8_t b[8];
    unsigned nb = 0;
    sp_init(&sp);
    sp_bytes(&sp, b, &nb, h, 32);
    sp_bytes(&sp, b, &nb, d, n);
    for (unsigned i = nb; i < 8; i++) {
        b[i] = 0;
    }
    b[nb] = 0x01;
    uint32_t w[2];
    lane(w, le32(b), le32(b + 4));
    sp.s[sp.at] ^= w[0];
    sp.s[sp.at + 1] ^= w[1];
    sp.s[33] ^= 0x80000000;
    PERM5(sp.s);
    lanes_out(out, sp.s, lanes);
}

// ---- what pq_kc.c offers ----------------------------------------------------------------------

void kc_f1600(uint8_t *s) {
    uint32_t st[50];
    lanes_in(st, s, 25);
    PERM(st);
    lanes_out(s, st, 25);
}

void kc_h1(uint8_t *out, const uint8_t *pk, unsigned layer, unsigned typ, uint32_t tree,
           uint32_t kp, unsigned a, unsigned b, const uint8_t *d, unsigned n) {
    uint8_t h[32];
    head(h, pk, layer, typ, tree, kp, a, b);
    hash_bytes(out, h, d, n, 4);
}

void kc_hm(uint8_t *out, const uint8_t *pk, unsigned layer, unsigned typ, uint32_t tree,
           uint32_t kp, const uint8_t *d, unsigned n) {
    uint8_t h[32];
    head(h, pk, layer, typ, tree, kp, 0, 0);
    hash_bytes(out, h, d, n, 2);
}

void kc_wots_leaf(uint8_t *out, const uint8_t *pk, const uint8_t *sk_seed, unsigned layer,
                  uint32_t tree, uint32_t kp) {
    uint32_t pkw[4], skw[4], st[50], sec[8], x[4], h[4];
    addr_t prf, chain, pub;
    sponge_t sp;                // the 64 chain ends go straight into the public key's hash
    lanes_in(pkw, pk, 2);
    lanes_in(skw, sk_seed, 2);
    addr(&prf, layer, WPRF, tree, kp);
    addr(&chain, layer, WCHAIN, tree, kp);
    addr(&pub, layer, WPK, tree, kp);
    sp_init(&sp);
    sp_words(&sp, pkw, 4);
    h[0] = pub.w2[0];
    h[1] = pub.w2[1];
    ab(h + 2, &pub, 0, 0);
    sp_words(&sp, h, 4);
    for (unsigned pair = 0; pair < 32; pair++) {
        blk(st, pkw, &prf, pair, 0, skw, 4);    // two secrets
        copy(sec, st, 8);
        for (unsigned c = 2 * pair; c < 2 * pair + 2; c++) {
            copy(x, sec + 4 * (c & 1), 4);
            for (unsigned step = 0; step < 3; step++) {
                blk(st, pkw, &chain, c, step, x, 4);
                copy(x, st, 4);
            }
            sp_words(&sp, x, 4);
        }
    }
    sp_out(&sp, out);
}

int32_t kc_search(uint8_t *out, const uint8_t *pk, unsigned layer, uint32_t tree, uint32_t kp,
                  const uint8_t *m, unsigned T, uint32_t ctr, uint32_t tries) {
    uint32_t st[50], pkw[4], mw[4], h[4];
    addr_t ad;
    lanes_in(pkw, pk, 2);
    lanes_in(mw, m, 2);
    addr(&ad, layer, WMSG, tree, kp);
    h[0] = ad.w2[0];
    h[1] = ad.w2[1];
    ab(h + 2, &ad, 0, 0);
    for (uint32_t end = ctr + tries; ctr != end; ctr++) {
        // m, then the counter's 4 bytes and the 0x01 after them: lane 6
        copy(st, pkw, 4);
        copy(st + 4, h, 4);
        copy(st + 8, mw, 4);
        uint32_t u = unzip(bswap(ctr));
        st[12] = (u & 0xFFFF) | 1 << 16;
        st[13] = u >> 16;
        for (int i = 14; i < 50; i++) {
            st[i] = 0;
        }
        st[33] = 0x80000000;
        PERM5(st);
        // a digit is two bits, even then odd: the sum is the even bits counted, and twice the odd
        if (popcount(st[0]) + popcount(st[2]) + 2 * (popcount(st[1]) + popcount(st[3])) == T) {
            lanes_out(out, st, 2);
            return (int32_t)ctr;
        }
    }
    return -1;
}

// pq_sig.sign's FORS tree t, one subtree at a time: the root of the 2^height leaves from `start`.
// A leaf is the hash of its secret, and secrets come two to a hash. If leaf `want` is among them,
// out gets its secret, then its path up to the subtree's root (height values, 16 bytes each).
void kc_fors_sub(uint8_t *root, uint8_t *out, const uint8_t *pk, const uint8_t *sk_seed,
                 uint32_t tree, uint32_t kp, unsigned t, uint32_t start, unsigned height,
                 uint32_t want) {
    uint32_t pkw[4], skw[4], st[50], sec[8], stack[17][4], pair[8];
    unsigned lvl[17], top = 0;
    addr_t prf, leaf, node;
    int inside = want - start < (1u << height);
    lanes_in(pkw, pk, 2);
    lanes_in(skw, sk_seed, 2);
    addr(&prf, 0, FPRF, tree, kp);
    addr(&leaf, 0, FLEAF, tree, kp);
    addr(&node, 0, FTREE, tree, kp);
    for (uint32_t j = start; j < start + (1u << height); j++) {
        if ((j & 1) == 0 || j == start) {
            blk(st, pkw, &prf, t, j >> 1, skw, 4);
            copy(sec, st, 8);
        }
        const uint32_t *secret = sec + 4 * (j & 1);
        if (j == want) {
            lanes_out(out, secret, 2);
        }
        blk(st, pkw, &leaf, t, j, secret, 4);
        uint32_t *x = stack[top];
        copy(x, st, 4);
        unsigned h = 0;
        uint32_t idx = j;
        if (inside && idx == (want ^ 1)) {
            lanes_out(out + KC_N, x, 2);
        }
        while (top > 0 && lvl[top - 1] == h) {      // join with the left node of the same level
            copy(pair, stack[top - 1], 4);
            copy(pair + 4, x, 4);
            top--;
            h++;
            idx >>= 1;
            blk(st, pkw, &node, (t << 8) | h, idx, pair, 8);
            x = stack[top];
            copy(x, st, 4);
            if (inside && h < height && idx == ((want >> h) ^ 1)) {
                lanes_out(out + KC_N * (h + 1), x, 2);
            }
        }
        lvl[top++] = h;
    }
    lanes_out(root, stack[0], 2);
}

// ---- the plain 64-bit permutation, kept to compare with ---------------------------------------
static const uint64_t RC64[24] = {
    0x0000000000000001ULL, 0x0000000000008082ULL, 0x800000000000808AULL, 0x8000000080008000ULL,
    0x000000000000808BULL, 0x0000000080000001ULL, 0x8000000080008081ULL, 0x8000000000008009ULL,
    0x000000000000008AULL, 0x0000000000000088ULL, 0x0000000080008009ULL, 0x000000008000000AULL,
    0x000000008000808BULL, 0x800000000000008BULL, 0x8000000000008089ULL, 0x8000000000008003ULL,
    0x8000000000008002ULL, 0x8000000000000080ULL, 0x000000000000800AULL, 0x800000008000000AULL,
    0x8000000080008081ULL, 0x8000000000008080ULL, 0x0000000080000001ULL, 0x8000000080008008ULL,
};

#define ROL(x, n) (((x) << (n)) | ((x) >> (64 - (n))))

static void perm64(uint64_t *A) {
    uint64_t B[25], C0, C1, C2, C3, C4, D0, D1, D2, D3, D4;
    for (int r = 0; r < 24; r++) {
        C0 = A[0] ^ A[5] ^ A[10] ^ A[15] ^ A[20];
        C1 = A[1] ^ A[6] ^ A[11] ^ A[16] ^ A[21];
        C2 = A[2] ^ A[7] ^ A[12] ^ A[17] ^ A[22];
        C3 = A[3] ^ A[8] ^ A[13] ^ A[18] ^ A[23];
        C4 = A[4] ^ A[9] ^ A[14] ^ A[19] ^ A[24];
        D0 = C4 ^ ROL(C1, 1);
        D1 = C0 ^ ROL(C2, 1);
        D2 = C1 ^ ROL(C3, 1);
        D3 = C2 ^ ROL(C4, 1);
        D4 = C3 ^ ROL(C0, 1);
        // theta, rho and pi: lane i, turned by its rotation, goes to its new place
        B[0] = A[0] ^ D0;
        B[10] = ROL(A[1] ^ D1, 1);
        B[20] = ROL(A[2] ^ D2, 62);
        B[5] = ROL(A[3] ^ D3, 28);
        B[15] = ROL(A[4] ^ D4, 27);
        B[16] = ROL(A[5] ^ D0, 36);
        B[1] = ROL(A[6] ^ D1, 44);
        B[11] = ROL(A[7] ^ D2, 6);
        B[21] = ROL(A[8] ^ D3, 55);
        B[6] = ROL(A[9] ^ D4, 20);
        B[7] = ROL(A[10] ^ D0, 3);
        B[17] = ROL(A[11] ^ D1, 10);
        B[2] = ROL(A[12] ^ D2, 43);
        B[12] = ROL(A[13] ^ D3, 25);
        B[22] = ROL(A[14] ^ D4, 39);
        B[23] = ROL(A[15] ^ D0, 41);
        B[8] = ROL(A[16] ^ D1, 45);
        B[18] = ROL(A[17] ^ D2, 15);
        B[3] = ROL(A[18] ^ D3, 21);
        B[13] = ROL(A[19] ^ D4, 8);
        B[14] = ROL(A[20] ^ D0, 18);
        B[24] = ROL(A[21] ^ D1, 2);
        B[9] = ROL(A[22] ^ D2, 61);
        B[19] = ROL(A[23] ^ D3, 56);
        B[4] = ROL(A[24] ^ D4, 14);
        // chi
        for (int y = 0; y < 25; y += 5) {
            uint64_t b0 = B[y], b1 = B[y + 1], b2 = B[y + 2], b3 = B[y + 3], b4 = B[y + 4];
            A[y] = b0 ^ (~b1 & b2);
            A[y + 1] = b1 ^ (~b2 & b3);
            A[y + 2] = b2 ^ (~b3 & b4);
            A[y + 3] = b3 ^ (~b4 & b0);
            A[y + 4] = b4 ^ (~b0 & b1);
        }
        A[0] ^= RC64[r];  // iota
    }
}

void kc_f1600_64(uint8_t *s) {
    uint64_t A[25];
    for (int i = 0; i < 25; i++) {
        A[i] = le32(s + 8 * i) | (uint64_t)le32(s + 8 * i + 4) << 32;
    }
    perm64(A);
    for (int i = 0; i < 25; i++) {
        for (int j = 0; j < 8; j++) {
            s[8 * i + j] = A[i] >> (8 * j);
        }
    }
}
