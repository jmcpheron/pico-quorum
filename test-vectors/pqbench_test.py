#!/usr/bin/env python3
"""The post-quantum bench's signer (emu/sketches/pq_sig.py, pq_keccak.py) on CPython: its Keccak
against hashlib and the console's own, its sizes against the drafts' figures, every signature it
makes verified and every changed one refused, and each count of permutations against cost().
    python3 test-vectors/pqbench_test.py            small sets, under a minute
    python3 test-vectors/pqbench_test.py --full     also the 7,740-byte set whole, some minutes
This scheme is not leanSPHINCS (pq_sig.py says why), so there are no upstream vectors here."""
import hashlib, os, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "firmware"))
sys.path.insert(0, os.path.join(ROOT, "emu", "sketches"))
time.ticks_ms = lambda: int(time.time() * 1000)         # MicroPython's, for pq_keccak.rate()
time.ticks_diff = lambda a, b: a - b
import keccak, pq_keccak as K, pq_sig as S

failed = 0


def check(ok, what):
    global failed
    print(("pass  " if ok else "FAIL  ") + what)
    failed += not ok


# Keccak
check(K.check(K.f_py), "pq_keccak: the three known answers")
rnd = [os.urandom(n) for n in (0, 1, 31, 32, 135, 136, 137, 271, 272, 273, 1056)]
check(all(K.keccak256(d) == keccak.keccak256(d) for d in rnd), "pq_keccak: equals firmware/keccak.py on 11 lengths")


def sha3(d):        # the same permutation under SHA3-256's padding, which hashlib has
    blk = d + b"\x06" + b"\x00" * ((-len(d) - 2) % 136) + b"\x80" if (len(d) + 1) % 136 else d + b"\x86"
    s = bytearray(200)
    for o in range(0, len(blk), 136):
        for i in range(136):
            s[i] ^= blk[o + i]
        K.f_py(s)
    return bytes(s[:32])


check(all(sha3(d) == hashlib.sha3_256(d).digest() for d in rnd), "pq_keccak: the permutation equals hashlib's (SHA3-256) on 11 lengths")

# The figures of the drafts that this shape reproduces
check([S.LAYERED.size(), S.ONE.size(), S.ONE_F.size(), S.ONE_S.size()] == [7740, 5684, 4660, 4164],
      "sizes: 7,740, 5,684, 4,660 and 4,164 bytes")
check(S.verify_cost(S.LAYERED) == 515, "the 7,740-byte set verifies in 515 permutations")
top = [n for label, kind, n in S.cost(S.LAYERED) if kind == "tree"][-1]
check(top == 238591, "its top tree is 238,591 permutations (the SPHINCS- page: 238,593)")
check(abs(sum(S.hit(t) for t in range(193)) - 1) < 1e-9 and 14000 < 1 / S.hit(128) < 15000 and 780 < 1 / S.hit(120) < 860,
      "WOTS+C: a try in %d hits a sum of 128, one in %d a sum of 120" % (1 / S.hit(128), 1 / S.hit(120)))


def roundtrip(ps, seed, msgs):
    key = S.Key(ps, seed)
    K.count[0] = 0
    pk = S.run(S.keygen(key))
    check(K.count[0] == S.keygen_cost(ps), "%s: keygen is %d permutations, as keygen_cost() says" % (ps.name, K.count[0]))
    for n, msg in enumerate(msgs):
        warm = key.warm
        prog = S.Progress()
        K.count[0] = 0
        sig = bytes(S.run(S.sign(key, msg, prog)))     # a copy: sign() writes over key.sig
        used = K.count[0]
        steps = S.cost(ps, warm)
        want = sum(c for _, kind, c in steps if kind != "grind") + sum(prog.tries)
        check(len(sig) == ps.size() and used == want and len(prog.at) == len(steps) + 1,
              "%s: signature %d is %d bytes in %d permutations, as cost() says (tries %s%s)"
              % (ps.name, n + 1, len(sig), used, prog.tries, ", top tree kept" if warm else ""))
        per = [prog.at[i + 1] - prog.at[i] for i in range(len(steps))]
        check(all(per[i] == c for i, (_, kind, c) in enumerate(steps) if kind != "grind"), "%s: and step by step" % ps.name)
        K.count[0] = 0
        ok = S.run(S.verify(ps, pk, msg, sig))
        check(ok and K.count[0] == S.verify_cost(ps), "%s: it verifies, in %d permutations" % (ps.name, K.count[0]))
        if n == 0:
            bad = 0
            for at in list(range(0, len(sig), max(1, len(sig) // 23))) + [len(sig) - 1]:
                t = bytearray(sig)
                t[at] ^= 1
                bad += bool(S.run(S.verify(ps, pk, msg, t)))
            other = bytes([msg[0] ^ 1]) + msg[1:]
            check(bad == 0 and not S.run(S.verify(ps, pk, other, sig)) and not S.run(S.verify(ps, pk, msg, sig[:-1])),
                  "%s: a changed signature, message or length is refused" % ps.name)
            check(bytes(S.run(S.sign(key, msg))) == bytes(sig), "%s: the same message signs the same way" % ps.name)
    return pk


msgs = [hashlib.sha256(bytes([i])).digest() for i in range(3)]
seed = b"pqbench test seed, worth nothing"
pk_toy = roundtrip(S.TOY, seed, msgs)
roundtrip(S.TOY.but("toy, top tree kept", c=0), seed, msgs[:2])
roundtrip(S.TOY.but("toy, level 2 kept", c=2), seed, msgs[:2])
# the one-tree shape, small: 2^5 real leaves under a tree of height 9, level 2 kept
roundtrip(S.Set("one tree, small", 6, 5, (9,), 100, p=5, c=2), seed, msgs[:2])
roundtrip(S.Set("one tree, nothing kept", 6, 5, (9,), 100, p=5), seed, msgs[:2])
check(pk_toy == S.run(S.keygen(S.Key(S.TOY.but(c=0), seed))), "the public key is the same whatever the signer keeps")

if "--full" in sys.argv:
    t = time.time()
    roundtrip(S.LAYERED_KEPT, seed, msgs[:2])
    print("      (%d s)" % (time.time() - t))

print("%d FAILED" % failed if failed else "pqbench: all pass")
sys.exit(1 if failed else 0)
