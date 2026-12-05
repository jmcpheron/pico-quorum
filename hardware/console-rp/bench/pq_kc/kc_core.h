// Keccak for the post-quantum bench in C: the permutation, and the hashes pq_sig.py runs most, so a
// board does them as machine code. Plain C99, no MicroPython: pq_kc.c wraps it as a native module
// for a board, and host_test.py loads it on a computer to check it against the Python.
//
// Bytes in, bytes out: inside, every value stays in the permutation's own form (kc_core.c says
// which), and is turned back into bytes only on its way out.
#ifndef KC_CORE_H
#define KC_CORE_H
#include <stdint.h>

#define KC_N 16                 // bytes of every hash value in pq_sig.py
#define KC_RATE 136

void kc_f1600(uint8_t *s);      // Keccak-f[1600] on a 200-byte state, in place
void kc_f1600_64(uint8_t *s);   // the same, the plain 64-bit C: to compare with

// pq_sig._h: one block, Keccak-256(public seed, address, d) with d at most 102 bytes. The first
// 32 bytes of the result to out (pq_sig.py reads 16 or 32). pk: the 16-byte public seed.
void kc_h1(uint8_t *out, const uint8_t *pk, unsigned layer, unsigned typ, uint32_t tree,
           uint32_t kp, unsigned a, unsigned b, const uint8_t *d, unsigned n);

// pq_sig._hm: the same address with a = b = 0, over d of any length. 16 bytes to out.
void kc_hm(uint8_t *out, const uint8_t *pk, unsigned layer, unsigned typ, uint32_t tree,
           uint32_t kp, const uint8_t *d, unsigned n);

// pq_sig._wots_leaf: one WOTS key's public key, as a leaf. 232 permutations. 16 bytes to out.
void kc_wots_leaf(uint8_t *out, const uint8_t *pk, const uint8_t *sk_seed, unsigned layer,
                  uint32_t tree, uint32_t kp);

// pq_sig.search: up to `tries` counters from ctr; the first whose digest has digit sum T, or -1.
// On a find, the digest's 16 bytes to out.
int32_t kc_search(uint8_t *out, const uint8_t *pk, unsigned layer, uint32_t tree, uint32_t kp,
                  const uint8_t *m, unsigned T, uint32_t ctr, uint32_t tries);

// pq_sig.sign's FORS: a subtree of tree t (kc_core.c says what goes to out). 16 bytes to root.
void kc_fors_sub(uint8_t *root, uint8_t *out, const uint8_t *pk, const uint8_t *sk_seed,
                 uint32_t tree, uint32_t kp, unsigned t, uint32_t start, unsigned height,
                 uint32_t want);

#endif
