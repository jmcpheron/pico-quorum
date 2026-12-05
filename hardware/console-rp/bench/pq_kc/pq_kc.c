// pq_kc: kc_core.c as a MicroPython native module (.mpy), for pq_keccak.py's "c" engine. It loads
// into the stock MicroPython; `make` builds it (Makefile). Every function checks its buffers' sizes.
#include "py/dynruntime.h"
#include "kc_core.h"

static void *buf(mp_obj_t o, size_t want, mp_uint_t flags) {
    mp_buffer_info_t b;
    mp_get_buffer_raise(o, &b, flags);
    if (b.len < want) {
        mp_raise_ValueError(MP_ERROR_TEXT("buffer too short"));
    }
    return b.buf;
}

static size_t len(mp_obj_t o) {
    mp_buffer_info_t b;
    mp_get_buffer_raise(o, &b, MP_BUFFER_READ);
    return b.len;
}

// f1600(st): Keccak-f[1600] on a 200-byte buffer, in place
static mp_obj_t f1600(mp_obj_t st_o) {
    kc_f1600(buf(st_o, 200, MP_BUFFER_RW));
    return mp_const_none;
}
static MP_DEFINE_CONST_FUN_OBJ_1(f1600_obj, f1600);

// f1600_64(st): the same with the plain 64-bit code, to time against
static mp_obj_t f1600_64(mp_obj_t st_o) {
    kc_f1600_64(buf(st_o, 200, MP_BUFFER_RW));
    return mp_const_none;
}
static MP_DEFINE_CONST_FUN_OBJ_1(f1600_64_obj, f1600_64);

// h(st, tpl, layer, typ, tree, kp, a, b, d): pq_sig._h, the hash's first 32 bytes to st
static mp_obj_t h(size_t n_args, const mp_obj_t *args) {
    uint8_t *s = buf(args[0], 32, MP_BUFFER_RW);
    const uint8_t *pk = buf(args[1], KC_N, MP_BUFFER_READ);
    size_t n = len(args[8]);
    if (n > 102) {
        mp_raise_ValueError(MP_ERROR_TEXT("more than a block"));
    }
    kc_h1(s, pk, mp_obj_get_int(args[2]), mp_obj_get_int(args[3]), mp_obj_get_int(args[4]),
          mp_obj_get_int(args[5]), mp_obj_get_int(args[6]), mp_obj_get_int(args[7]),
          buf(args[8], n, MP_BUFFER_READ), n);
    return mp_const_none;
}
static MP_DEFINE_CONST_FUN_OBJ_VAR_BETWEEN(h_obj, 9, 9, h);

// hm(tpl, layer, typ, tree, kp, d): pq_sig._hm, 16 bytes
static mp_obj_t hm(size_t n_args, const mp_obj_t *args) {
    const uint8_t *pk = buf(args[0], KC_N, MP_BUFFER_READ);
    size_t n = len(args[5]);
    uint8_t out[KC_N];
    kc_hm(out, pk, mp_obj_get_int(args[1]), mp_obj_get_int(args[2]), mp_obj_get_int(args[3]),
          mp_obj_get_int(args[4]), buf(args[5], n, MP_BUFFER_READ), n);
    return mp_obj_new_bytes(out, KC_N);
}
static MP_DEFINE_CONST_FUN_OBJ_VAR_BETWEEN(hm_obj, 6, 6, hm);

// wots_leaf(tpl, sk_seed, layer, tree, kp): pq_sig._wots_leaf's leaf, 16 bytes
static mp_obj_t wots_leaf(size_t n_args, const mp_obj_t *args) {
    uint8_t out[KC_N];
    kc_wots_leaf(out, buf(args[0], KC_N, MP_BUFFER_READ), buf(args[1], KC_N, MP_BUFFER_READ),
                 mp_obj_get_int(args[2]), mp_obj_get_int(args[3]), mp_obj_get_int(args[4]));
    return mp_obj_new_bytes(out, KC_N);
}
static MP_DEFINE_CONST_FUN_OBJ_VAR_BETWEEN(wots_leaf_obj, 5, 5, wots_leaf);

// search(st, tpl, layer, tree, kp, m, T, ctr, tries): the counter found, or -1; on a find, its
// digest's 16 bytes to st
static mp_obj_t search(size_t n_args, const mp_obj_t *args) {
    int32_t r = kc_search(buf(args[0], KC_N, MP_BUFFER_RW), buf(args[1], KC_N, MP_BUFFER_READ), mp_obj_get_int(args[2]),
                          mp_obj_get_int(args[3]), mp_obj_get_int(args[4]),
                          buf(args[5], KC_N, MP_BUFFER_READ), mp_obj_get_int(args[6]),
                          mp_obj_get_int(args[7]), mp_obj_get_int(args[8]));
    return mp_obj_new_int(r);
}
static MP_DEFINE_CONST_FUN_OBJ_VAR_BETWEEN(search_obj, 9, 9, search);

// fors_sub(tpl, sk_seed, tree, kp, t, start, height, want, out): a FORS subtree's root, 16 bytes;
// out (16 * (height + 1) bytes) gets the secret of leaf `want` and its path, if it is inside
static mp_obj_t fors_sub(size_t n_args, const mp_obj_t *args) {
    unsigned height = mp_obj_get_int(args[6]);
    if (height > 16) {
        mp_raise_ValueError(MP_ERROR_TEXT("too high"));
    }
    uint8_t root[KC_N];
    kc_fors_sub(root, buf(args[8], KC_N * (height + 1), MP_BUFFER_RW),
                buf(args[0], KC_N, MP_BUFFER_READ), buf(args[1], KC_N, MP_BUFFER_READ),
                mp_obj_get_int(args[2]), mp_obj_get_int(args[3]), mp_obj_get_int(args[4]),
                mp_obj_get_int(args[5]), height, mp_obj_get_int(args[7]));
    return mp_obj_new_bytes(root, KC_N);
}
static MP_DEFINE_CONST_FUN_OBJ_VAR_BETWEEN(fors_sub_obj, 9, 9, fors_sub);

mp_obj_t mpy_init(mp_obj_fun_bc_t *self, size_t n_args, size_t n_kw, mp_obj_t *args) {
    MP_DYNRUNTIME_INIT_ENTRY
    mp_store_global(MP_QSTR_f1600, MP_OBJ_FROM_PTR(&f1600_obj));
    mp_store_global(MP_QSTR_h, MP_OBJ_FROM_PTR(&h_obj));
    mp_store_global(MP_QSTR_hm, MP_OBJ_FROM_PTR(&hm_obj));
    mp_store_global(MP_QSTR_wots_leaf, MP_OBJ_FROM_PTR(&wots_leaf_obj));
    mp_store_global(MP_QSTR_search, MP_OBJ_FROM_PTR(&search_obj));
    mp_store_global(MP_QSTR_f1600_64, MP_OBJ_FROM_PTR(&f1600_64_obj));
    mp_store_global(MP_QSTR_fors_sub, MP_OBJ_FROM_PTR(&fors_sub_obj));
    MP_DYNRUNTIME_INIT_EXIT
}
