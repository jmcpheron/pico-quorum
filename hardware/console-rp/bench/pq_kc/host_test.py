# Check kc_core.c against the Python on a computer: the C built as a shared library and put where
# pq_kc.mpy would be, then pq_sig.py run with the "c" engine and with "py", which must agree byte
# for byte, the "c" engine on two threads (pq_dual.py, as the RP2350's two cores) and on one. ctypes
# lets go of Python's lock in a C call, so the two threads here run at once as on the board.
# The board's own check is pq_keccak.pick(), with the known answers.
#   python3 hardware/console-rp/bench/pq_kc/host_test.py [toy|all]
import ctypes, os, subprocess, sys, tempfile, time, types

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, "..", "..", "..", "..", "emu", "sketches"))
lib_path = os.path.join(tempfile.mkdtemp(), "kc_core.so")
subprocess.check_call(["cc", "-O2", "-shared", "-fPIC", "-o", lib_path, os.path.join(here, "kc_core.c")])
lib = ctypes.CDLL(lib_path)
B = ctypes.c_char_p
U = ctypes.c_uint32
st_t = ctypes.c_uint8 * 200


def _st(b):
    return st_t.from_buffer(b)


# the native module's functions, the same names and arguments
mod = types.ModuleType("pq_kc")


def f1600(st):
    lib.kc_f1600(_st(st))


def h(st, tpl, layer, typ, tree, kp, a, b, d):
    assert len(d) <= 102
    lib.kc_h1(_st(st), B(bytes(tpl[0:16])), U(layer), U(typ), U(tree), U(kp), U(a), U(b), B(bytes(d)), U(len(d)))


def hm(tpl, layer, typ, tree, kp, d):
    out = ctypes.create_string_buffer(16)
    lib.kc_hm(out, B(bytes(tpl[0:16])), U(layer), U(typ), U(tree), U(kp), B(bytes(d)), U(len(d)))
    return out.raw


def wots_leaf(tpl, sk_seed, layer, tree, kp):
    out = ctypes.create_string_buffer(16)
    lib.kc_wots_leaf(out, B(bytes(tpl[0:16])), B(bytes(sk_seed)), U(layer), U(tree), U(kp))
    return out.raw


def f1600_64(st):
    lib.kc_f1600_64(_st(st))


def fors_sub(tpl, sk_seed, tree, kp, t, start, height, want, out):
    root = ctypes.create_string_buffer(16)
    o = (ctypes.c_uint8 * len(out)).from_buffer(out)
    lib.kc_fors_sub(root, o, B(bytes(tpl[0:16])), B(bytes(sk_seed)), U(tree), U(kp), U(t), U(start), U(height), U(want))
    return root.raw


lib.kc_search.restype = ctypes.c_int32


def search(st, tpl, layer, tree, kp, m, T, ctr, tries):
    tmp = ctypes.create_string_buffer(16)
    r = lib.kc_search(tmp, B(bytes(tpl[0:16])), U(layer), U(tree), U(kp), B(bytes(m)), U(T), U(ctr), U(tries))
    if r >= 0:
        st[0:16] = tmp.raw
    return r


for fn in (f1600, f1600_64, h, hm, wots_leaf, search, fors_sub):
    setattr(mod, fn.__name__, fn)
sys.modules["pq_kc"] = mod

import pq_keccak as K
import pq_sig as S


def use(name):
    K.ENGINE, K.f = name, K.engines()[name]
    for fn in K.on_pick:
        fn(name)


assert K.check(f1600), "the C permutation misses the known answers"
assert K.check(f1600_64), "the plain 64-bit C permutation misses the known answers"
print("known answers: ok")
sets = [S.TOY] if sys.argv[1:] != ["all"] else [S.TOY, S.LAYERED_KEPT, S.ONE_S]
seed = bytes(range(32))
for ps in sets:
    out = {}
    for name, n in (("c", 2), ("c", 1), ("py", 1)):
        use(name)
        assert S.cores(n) == n
        S._D.did[0] = S._D.did[1] = 0
        name = "%s%s" % (name, "x2" if n == 2 else "")
        key = S.Key(ps, seed)
        t0 = time.time()
        K.count[0] = 0
        pk = S.run(S.keygen(key))
        kg = K.count[0]
        sigs = [bytes(S.run(S.sign(key, bytes([i]) * 32))) for i in range(2)]
        n = K.count[0]
        ok = all(S.run(S.verify(ps, pk, bytes([i]) * 32, s)) for i, s in enumerate(sigs))
        out[name] = (pk, sigs, kg, n)
        if name == "cx2":                       # the other thread took its share of the jobs
            assert S._D.did[1] > 0, "the second thread did nothing"
            name += " (%d%% on the other thread)" % (100 * S._D.did[1] // sum(S._D.did))
        print("%-22s %-4s keygen %7d  all %7d permutations  %6.1f s  verifies: %s" % (ps.name, name, kg, n, time.time() - t0, ok))
        assert ok
    assert out["cx2"] == out["c"] == out["py"], "c x2, c and py disagree on " + ps.name
    print("%-22s c x2, c and py agree: the public key, both signatures and the counts" % ps.name)
