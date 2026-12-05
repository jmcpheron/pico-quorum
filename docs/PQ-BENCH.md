# The post-quantum bench

> **Notes and a sketch, 2026-12-05.** Ethereum's drafts propose a signature made only of hashes for
> accounts, leanSPHINCS. This page says where that stands, what it would ask of a small signer, and
> shows `pqbench`, a sketch that signs something of the same shape on a console's own screen.
>
> - **The bench is not leanSPHINCS.** It has the drafts' shape and byte sizes and its own details
>   (`emu/sketches/pq_sig.py`). Its signatures verify nowhere else.
> - **It has run on one board, Mono board 2, on 2026-12-04** ([First board](#first-board-mono-2)).
>   `viper` compiles there and gives 666 hashes a second. "7740 top tree kept" signed twice, in
>   9:07 and 8:29, and both checked.
> - **With Keccak in C (the `c` engine, 2026-12-05), the same set signs in 52.6 s and 49.9 s**,
>   about ten times faster, and both checked ([The c engine](#the-c-engine-on-mono-2)). The black
>   screen was a `MemoryError` the bench hid; it is fixed.
> - **With FORS in C too and the clock at 200 MHz: 29.5 s from a made key's start, 27.7 s warm**,
>   and the key in 26.6 s. About 18 times viper's rate.
> - **On both cores: 16.4 s, 15.5 s warm, the key in 14.1 s** ([Two cores](#two-cores-on-mono-2)),
>   1.8 times one core. A signature from cold is now about 30 seconds, from 17.5 minutes.
> - **With the permutation in assembly: 10.7 s, 10.3 s warm, the key in 9.0 s**, and 7.4 s for a
>   signature with the screen and timer out of the way ([Assembly](#keccak-in-assembly-on-mono-2)).
> - **With a work queue for the second core: 9.0 s, 8.4 s warm, the key in 7.7 s**
>   ([Work queue](#a-work-queue-for-the-second-core-on-mono-2)): the second core keeps hashing
>   while the first draws. From viper, 63 times faster from cold. Every step is in one table:
>   [Mono 2, step by step](#mono-2-step-by-step).
> - **It is a sketch.** It is in no firmware image, uses no chip and no network, and signs nothing
>   for a Safe. Its key comes from a seed printed in the source, so it is worth nothing.
> - The drafts move every week. Read the dates, and the [sources](#sources) before repeating a number.

| | |
|---|---|
| <img src="pq-bench/pqbench-boot-240.gif" width="300"> | <img src="pq-bench/pqbench-three-trees-240.gif" width="300"> |
| **The boot screen.** A tree grows out of noise, then the name. The last line is the Keccak engine in use and how many hashes a second it gave when timed. | **One signature of the 7,740-byte set, replayed.** The steps in their order, each as long as its share of the hashes. A replay hashes nothing, so it shows counts and no times. |

## What the picture shows

A leanSPHINCS signature is built left to right, and so is the picture.

1. **The forest** (blue wedges, on the left). Many small trees. The message picks one leaf in each
   (the white mark), and the signature shows that leaf and the way up to its tree's top. This is
   FORS. In the 7,740-byte set it is 24 trees of 1,024 leaves.
2. **The trees** (green). One per layer, drawn on its side: leaves on the left, the top on the right.
   Every leaf is a one-time key, 232 hashes to make here. A level too crowded to draw as dots is drawn
   as bars. The leaves fill from one end to the other, and a node lights when both halves under it
   are done.
3. **The search** (orange sparks, on the link between two trees). A one-time key signs the top of
   what is below it. To do that, the signer tries one counter after another until a hash comes out
   whose digits add up to a set number. In the 7,740-byte set one try in 14,670 works. This is the
   C of WOTS+C, and it is the part that takes as long as luck has it.
4. **The path** (white). From the leaf that was used, up through each tree.
5. **The public key** (the dot on the right): the top of the last tree. 32 bytes with its seed.

Every step is the same hash, Keccak-256 cut to 16 bytes. The bar under the picture is the whole
signature's work, coloured by what it went on: blue the forest, green the trees, orange the
searches, pale the one-time keys. The torn strips, scan lines and scrambled words are the glitch
layer: a few frames when a step ends, and always at the edge where the work is.

A tree level the signer keeps in memory is drawn pale from the first frame. A key that fills only
part of its tree shows the missing levels as ticks before the dot.

## The pictures

Every frame is drawn by the sketch itself, running in the emulator, at twice the panel's size.
`tools/pqgifs` makes them all ([below](#making-the-pictures)).

| | |
|---|---|
| <img src="pq-bench/pqbench-top-tree-kept-240.gif" width="300"> | <img src="pq-bench/pqbench-four-trees-240.gif" width="300"> |
| **The same set, with the top tree's leaves kept** (16 KiB). The top tree is pale from the start and only its path is worked out: about half the hashes. | **Four smaller trees.** The bench's own "what if", in no draft: 8,768 bytes, under half the hashes of three trees, and one more search. |
| <img src="pq-bench/pqbench-one-tree-240.gif" width="300"> | <img src="pq-bench/pqbench-toy-live-240.gif" width="300"> |
| **One tall tree,** the 5,684-byte set, with its key already made and 16 KiB of it kept. One search, and one try in 829 ends it. | **Signed for real:** the toy set, small enough to finish while you watch. It makes its key, signs, and checks the signature. The clock is the emulator's, not a board's. |

On the 240 × 135 panel of the Feather, console-rp and Mono:

| | |
|---|---|
| <img src="pq-bench/pqbench-boot-135.gif" width="360"> | <img src="pq-bench/pqbench-three-trees-135.gif" width="360"> |

## Where the discussion stands

As read on 2026-12-05. Nothing here is final.

- **Frame transactions are scheduled.** EIP-8141 is "Scheduled for Inclusion" in Hegotá and is its
  headline change. With frames, an account's own code decides what a valid signature is. Hegotá is
  "targeted for 2027" (ethereum.org). The wider post-quantum work has a planning target of
  "approximately 2029", and the same page says those targets "may shift".
- **leanSPHINCS is the account signature the drafts are built around.** It is "a stateless
  hash-based signature scheme derived from SPHINCS+" "whose final parameters remain under
  discussion" (ethresear.ch, 2026-11-27).
- **EIP-8504 is the draft that would put it in a frame**: "Proof frames for leanSPHINCS
  signatures", opened 2026-11-17, status Draft. Its parameter set, signature size, gas costs and
  limits are marked provisional, to "be finalized before the EIP is scheduled for a network
  upgrade". Two clients from one team (ethrex and ethlambda) run it on a local network.
- **It is one of several ways.** eip8141.io lists four ways to carry leanSPHINCS in frames, and the
  ethresear.ch post compares four prototypes. Which one goes forward "needs to go through ACD"
  (the developers' calls).
- **Aggregation is the aim, and it comes later.** EIP-8288 would let a block's builder replace many
  signatures with one proof. It is merged as a draft and not scheduled. The ethresear.ch post calls
  signatures checked one by one "the minimum Hegotá target", and aggregation a goal "with open
  deployment timelines".
- **Not everyone wants leanSPHINCS.** ML-DSA is a NIST standard and leanSPHINCS is not. At the
  developers' call of 2026-11-19 one client developer argued for ML-DSA over "non-standard
  leanSPHINCS". A proposal for ML-DSA precompiles (EIP-8355) was declined for Hegotá on 2026-10-08
  (both from eip8141.io).
- **Validators get a different hash-based signature,** leanXMSS, in place of BLS. One proving
  machine, leanVM, is meant to aggregate both kinds (pq.ethereum.org, ethereum.org).

## The numbers in play

Four choices set a signature's size and its cost:

- **k and a:** how many trees are in the forest, and how tall. More and taller: more hashes for the
  signer, more bytes.
- **The trees above it:** one tall tree, or a stack of shorter ones. A stack costs a one-time
  signature of 64 values per layer, so it is bigger. One tall tree is smaller, and can't be built
  from nothing at each signature: the signer must make a key once and keep part of it.
- **The target sum,** T: the number the search looks for. A higher sum makes a signature that is
  quicker to check, and a longer search.
- **What the signer keeps.** 16 KiB of one tree level halves the work of the 7,740-byte set.

What others have published:

| set | where it is from | bytes | what its source says it costs to sign |
|---|---|---|---|
| three trees: forest of 24 × 2¹⁰, then trees of height 8, 8 and 10 | leanVM pull request 655 (merged 2026-11-03), "Aligning with ethereum/EthLib#152". The ethresear.ch experiments use this size. | 7,740 | "~0.5 M" permutations keeping nothing (the SPHINCS- page). To check: 492 (the pull request) or 515 (a Rust crate) |
| one tree of height 26 | the SPHINCS- page, a third party's research prototype | 5,684 | 73.5 K, with a "light" key: 1.91 M once to make, 16 KiB kept |
| the same, small | the same page | 4,164 | 159 K |
| the same, fast | the same page | 4,660 | 38.4 K |
| not chosen | sig.golf, a contest being set up by leanEthereum to find better ones. "Submissions are not open." | scored on "signature bytes times worst-case verification work" | its draft rules name a signer's targets, and say they are not binding yet: 1.5 s to sign, 60 s to make a key, "64 KiB working RAM" |

leanVM's README says of its own: "This is not the definitive parameter set."

What the bench counts for its own shape of each (`pq_sig.py`; a hash here is one run of Keccak's
permutation). The three signing columns are a lucky search (1 in 20), a typical one, and an
unlucky one (1 in 20):

| the bench's set | bytes | making the key | signing: lucky | typical | unlucky | checking | kept | hashes a second for 1.5 s |
|---|---|---|---|---|---|---|---|---|
| 7740 three trees | 7,740 | 238,591 | 431,788 | 459,016 | 512,152 | 515 | nothing | 306,000 |
| 7740 top tree kept (after the first) | 7,740 | 238,591 | 194,220 | 221,448 | 274,584 | 515 | 16 KiB | 148,000 |
| 8768 four trees (the bench's own) | 8,768 | 14,911 | 171,570 | 205,400 | 265,285 | 588 | nothing | 137,000 |
| 5684 one tree | 5,684 | 1,908,761 | 64,529 | 65,061 | 66,971 | 377 | 16 KiB | 43,000 |
| 4660 one tree, fast | 4,660 | 1,908,761 | 28,731 | 29,737 | 33,345 | 310 | 16 KiB | 20,000 |
| 4164 one tree, small | 4,164 | 1,908,761 | 136,932 | 146,350 | 180,136 | 272 | 16 KiB | 98,000 |

The last column is arithmetic: the typical count divided by 1.5, sig.golf's draft target.

Where the bench and its sources differ:
- The sizes agree exactly, and `test-vectors/pqbench_test.py` checks them.
- Checking the 7,740-byte set: 515 here and in the crate, 492 in the pull request. Not explained.
- Its top tree: 238,591 here, 238,593 on the SPHINCS- page.
- The one-tree sets: the bench counts 65 K, 30 K and 146 K where that page has 73.5 K, 38.4 K and
  159 K. The bench's "light" key and what it keeps are a reading of that page, not a copy of its
  code.

## What this asks of a small signer

Three things, and the bench shows each.

1. **Hashes, some hundred thousand of them.** Time is hashes divided by the board's rate, and the
   rate is the first thing to measure. The boot screen's last line is that rate. For scale: the
   SPHINCS- page puts a Ledger Nano S+ at 5.8 K permutations a second and the three-tree set at 86 s
   there. Those are its estimates, and it notes two sets it measured ran about seven times slower
   than that rate.
2. **Luck.** The searches make one signature of the three-tree set cost 432,000 hashes and another
   512,000. A screen has to show progress that can't promise an end time. The bench's lottery
   screen (B, or D1 held) runs only the search, again and again, to show the spread.
3. **Memory against time.** 16 KiB kept is half the work for the three-tree set, and is what makes
   the one-tree sets possible at all. Kept nodes are public, so they need no protecting. They do
   need to be right, so a signer checks its own signature before it gives it out. The bench does:
   "signed and checked".

Checking is cheap: 272 to 588 hashes. A signer that takes a minute to sign could still check
someone else's signature in well under a second at any rate that makes signing bearable.

**Rates measured so far.**

| where | engine | hashes a second | date |
|---|---|---|---|
| the emulator (MicroPython as WebAssembly, on a server) | `py` | 290 to 590 | 2026-12-05 |
| the emulator | `viper` (runs as bytecode there) | 33 to 58 | 2026-12-05 |
| MicroPython's unix port, x86-64 server | `viper` (machine code) | about 70,000 (68,600 and 70,800) | 2026-12-05 |
| the same | `py` | about 1,600 | 2026-12-05 |
| a dev console (Pico 2 W) | | not run | |
| a Feather ESP32-S3 | | not run | |
| console-rp | | not run | |
| Mono (board 2, RP2350 at MicroPython's default clock) | `viper` (machine code) | 666 at boot; 466 to 485 while signing, drawing included | 2026-12-04 |
| the same | `py` | 14.5 | 2026-12-04 |
| the same | `c` (`pq_kc.mpy`, C) | 6,842 at boot, one Python call each; 8,030 inside a WOTS key (124.5 µs) | 2026-12-05 |
| the same at 200 MHz (`machine.freq`, for one reading) | `c` | 10,720 inside a WOTS key (93.3 µs) | 2026-12-05 |
| the same, 150 MHz | `c`, bit-interleaved | 8,420 inside a WOTS key (118.8 µs); the 64-bit code 124.5 µs | 2026-12-05 |
| the same, 200 MHz (`pqbench_rp.py`'s `CLOCK`) | `c`, bit-interleaved | 9,483 at boot, one Python call each; 11,220 inside a WOTS key (89.1 µs) | 2026-12-05 |
| the same, 200 MHz | `c`, assembly (`kc_perm.S`) | 12,992 at boot, one Python call each; 18,000 inside a WOTS key (11,119 cycles) | 2026-12-05 |
| the same, both cores, the work queue (`pq_dual.py`) | `c`, assembly | 27,700 to 28,000 while signing, drawing included; 33,660 signing and 34,880 making a key with the bench stopped | 2026-12-05 |

`viper` is MicroPython's way of compiling a function to machine code (`pq_kfv.py`). On a board it
should be the fast engine. That is the claim to test first: nobody here has run it on an RP2350 or
an ESP32-S3.

## Running it

In the emulator: `tools/emu run pqbench`.

On a board:

- **A dev console or a Feather** (a bench board with MicroPython and a USB REPL):
  `tools/emu ship pqbench` copies the sketch and what it imports, and runs it once.
  `ship` refuses a board that carries a console image. Leave it refused.
- **A console-rp or a Mono.** Their USB-C reaches only the link, so the files go in over SWD, as
  [BRINGUP.md](../hardware/console-rp/bench/BRINGUP.md) loads its bench script:

  ```sh
  hardware/console-rp/bench/pqbench.sh RPI_PICO2-20250911-v1.26.1.uf2 --dry-run   # lists the 17 files, writes nothing
  hardware/console-rp/bench/pqbench.sh RPI_PICO2-20250911-v1.26.1.uf2
  ```

  **A bench board only.** It replaces the board's `/main.py` and filesystem. It writes the RP2350's
  flash and nothing else: the bench never touches the key chip. `pqbench_rp.py` puts MicroPython's
  REPL on the link's UART (GPIO 20 and 21), so the USB-C shows the bench's errors and answers at
  115200; the link's own firmware is gone with the rest of the filesystem. Loaded on Mono board 2,
  2026-12-04: 17 files over SWD with `--no-micropython`, a few seconds.

| | 240 × 240 (the dev console) | 240 × 135, three buttons |
|---|---|---|
| pick a set | up, down | D0 |
| sign | A | D1 |
| the lottery | B | D1 held |
| the Keccak engine | left, right | D2, at the list |
| back, or stop | Y | D2 |
| when done: the picture or the numbers | up, down | D0 |

**What to write down from a first board:** the boot screen's last line (engine and hashes a
second), then the clock for "7740 three trees", for "7740 top tree kept" signed twice (the second
is the kept one), and for "5684 one tree". The one-tree sets make a small key by default
(`SMALL_KEY` in `pqbench.py`) and say so on the screen: a full "light" key is 1.9 million hashes.
Put the numbers in the table above.

**Not known until then:** whether `viper` compiles on each board, whether the screens fit a
board's memory (in the emulator the bench has about 260 KB in use at the list and about 290 KB while
signing the kept set, and the emulator did not cap the heap), and whether `pq_hw.py`'s driver has
console-rp's panel right. That driver has drawn the same screens in the emulator, with other pin
numbers.

## Mono 2, step by step

"7740 top tree kept" on Mono board 2, a bench board, with the bench drawing as it signs. Each step
keeps the ones before it. The sections after this one say how each was done and checked.

| step | date | the key | the first signature | a warm signature | a second, warm |
|---|---|---|---|---|---|
| `viper`, 150 MHz | 2026-12-04 | 500.8 s | 546.6 s | 508.9 s | 456 |
| Keccak in C ([the c engine](#the-c-engine-on-mono-2)) | 2026-12-05 | 38.1 s | 52.6 s | 49.9 s | 4,650 |
| FORS in C too, 200 MHz ([FORS](#fors-in-c-and-200-mhz-on-mono-2)) | 2026-12-05 | 26.6 s | 29.5 s | 27.7 s | 8,380 |
| both cores, C calls in pairs ([two cores](#two-cores-on-mono-2)) | 2026-12-05 | 14.1 s | 16.4 s | 15.5 s | 15,010 |
| the permutation in assembly ([assembly](#keccak-in-assembly-on-mono-2)) | 2026-12-05 | 9.0 s | 10.7 s | 10.3 s | 22,530 |
| a work queue for the second core ([queue](#a-work-queue-for-the-second-core-on-mono-2)) | 2026-12-05 | 7.7 s | 9.0 s | 8.4 s | 27,700 |

Every signature checked, and every step gave the same counts: 238,592 hashes for the key, 249,279
for the first signature and 232,193 for the warm one. From cold, a signature went from 17.5
minutes to 16.7 seconds, 63 times. With the bench stopped (no screen, no timer), the signer alone
makes a warm signature in 7.3 to 7.4 s, 33,660 hashes a second.

**What that rate would give the other sets.** Arithmetic, not run: only "7740 top tree kept" has
run on a board, and the one-tree sets do more of their work in Python, so they may run slower.
The typical counts from [the numbers in play](#the-numbers-in-play), at 33,660 a second:

| the bench's set | typical hashes | at 33,660 a second | against sig.golf's draft 1.5 s |
|---|---|---|---|
| 7740 three trees | 459,016 | 13.6 s | 9.1 times over |
| 7740 top tree kept | 221,448 | 6.6 s | 4.4 times over |
| 8768 four trees | 205,400 | 6.1 s | 4.1 times over |
| 5684 one tree | 65,061 | 1.9 s | 1.3 times over |
| 4660 one tree, fast | 29,737 | 0.9 s | under |
| 4164 one tree, small | 146,350 | 4.3 s | 2.9 times over |

A one-tree set's "light" key is 1,908,761 hashes once: about 55 s at the key's 34,880 a second,
against sig.golf's draft 60 s. Those draft rules also give a signer 64 KiB of working memory. The
bench's use of memory on the board has not been measured against that: it keeps 16 KiB of the
top tree, and MicroPython's heap holds the rest of the bench as well. The next things to run are
the one-tree sets, and a count of the memory the signer itself needs.

## First board: Mono 2

2026-12-04, Mono board 2 (key chip `0123ecd1d88395adee`, prepared, no key made), MicroPython
v1.26.1. Its console files were dumped first (`swdload.py --dump`, read only) and the bench loaded
over SWD. The key chip was not touched.

What happened, in order:

1. **Boot.** The list came up on the 240 × 135 panel, nothing clipped: "Keccak: viper, 666 a
   second". So `viper` compiles on the RP2350, and `pq_hw.py`'s driver has the panel right. `py`
   gave 14.5 a second.
2. **Two runs went black.** "7740 three trees", then after a power cycle "7740 top tree kept",
   both started with D1. Each made its key at 466 to 485 hashes a second (the screen's count, and
   4,365 hashes in 9.0 s of the bench's clock in a video of the first). Each time, by the word of
   the person at the bench, the screen went black with the backlight on at about the end of the
   key (239K hashes, about 8 minutes), as the signature should begin. After the first, SWD read the
   core: no fault recorded, no reset since the load, running, and in none of 28 samples asleep. D2
   did not bring the list back. The bench then had no way to report an error: the REPL was not on
   any port.
3. **The third run got through.** With the REPL on the link's UART, the run was started from the
   REPL (`pqbench.pick('kept'); pqbench.act('go')`) and read every 20 s: the stage, the hash count,
   `gc.mem_free()` without a collection first, and `pqbench.error`. The key took 239K hashes in
   about 8.5 minutes, 477 a second. The bench went on to sign at 23:25:48 and the screen showed
   FORS. Free memory read 9 to 265 KB while the key was made (garbage counted as used) and 40 to
   54 KB while signing. No error was recorded. The bench's own record of the run, read over the REPL:

   | | hashes | time | a second |
   |---|---|---|---|
   | the key, the kept level filled | 238,592 | 500.8 s (8:21) | 476 |
   | the signature, 7,740 bytes | 249,279 | 546.6 s (9:07) | 456 |
   | the check | 515 | 1.45 s | |

   It checked ("verified", `R.ok` True). The searches took about 23,000 more hashes than the 226K
   the bench planned, which is luck.
4. **A second signature, started with D1.** The key was still in memory, so this one began with
   FORS: 232,193 hashes in 508.9 s (8:29, 456 a second), checked in 1.42 s. Its searches took
   23,820, 11,932 and 14,221 tries. Made and signed from cold, a signature here is about 17.5
   minutes; with the key and its kept level already made, about 8.5. Nothing read the port during
   this run, and the screen did not go black. The REPL was still on the UART.

**Why it went black** was found on 2026-12-05 with the `c` engine (next section): at the hand-off
from key to signature, `sign()` asked for the signature's 7,740 bytes in one piece and the heap had
no such piece. The bench catches any error, stops, and `stop()` clears the screen to its background,
so a `MemoryError` looked like a black screen with the backlight on, and the core went on running.
Not shown: that the first two runs failed the same way, since nothing recorded their error. It
fits where they stopped. The fixes: the buffer is made with the key, while the heap is whole
(`Key.sig`), and a stop on an error now shows it on the screen.

## The c engine on Mono 2

2026-12-05, Mono board 2, the same MicroPython v1.26.1. `pq_kc.mpy` is Keccak in C as a native
module (`hardware/console-rp/bench/pq_kc/`): it loads into the stock MicroPython, so the firmware is
unchanged. It has the permutation, and the work pq_sig.py does most: one hash, a whole WOTS key
(232 permutations in one call), the long hashes and the search. pq_sig.py uses those whenever the
`c` engine is picked. `pqbench.sh` loads the module if it is built.

How it was checked: `pq_keccak.pick()` on the board checks the known answers before using it, and
`pq_kc/host_test.py` builds the same C on a computer and runs pq_sig.py with `c` and with `py`.
They gave the same public key, the same two signatures and the same counts for the toy set, "7740
top tree kept" and "4164 one tree, small" (1.9 million permutations).

1. **The first run went black after the key, in about 30 seconds.** The REPL said why:
   `MemoryError: memory allocation failed, allocating 7740 bytes`, at the start of the signature,
   with `pqbench.error` set. That is the fix above.
2. **With the fix, "7740 top tree kept" from cold**, started from the REPL, read every 10 s:

   | | hashes | `c` | `viper` (2026-12-04) | faster |
   |---|---|---|---|---|
   | the key, the kept level filled | 238,592 | 38.1 s | 500.8 s | 13.1 × |
   | the signature, 7,740 bytes | 249,279 | 52.6 s | 546.6 s | 10.4 × |
   | the check | 515 | 0.24 s | 1.45 s | 6 × |

   It checked. The counts are the viper run's to the hash.
3. **A second signature, warm:** 232,193 hashes in 49.9 s (viper 508.9 s), checked. So a signature
   here is now about 1.5 minutes from cold and 50 seconds with the key made, against 17.5 and 8.5.

Where the 50 seconds go, worked out from the counts and the times above (not each one timed): the
two lower trees' WOTS keys, 118,784 permutations at 124.5 µs, about 15 s; FORS, 61,416 hashes
each through a Python call of about 250 µs, about 15 s; the searches, about 50,000 permutations
in C, about 6 s; the rest in drawing and Python. A permutation in C takes about 18,700 cycles at
150 MHz. At 200 MHz it took 93.3 µs, so the time goes with the clock.

## On Mono

A plan to think with. None of it is built. [Mono's README](../hardware/mono/README.md) describes
the design; Mono board 2 is the bench board the numbers on this page come from.

**What Mono has that this needs, as designed today:**
- **A screen that the signing code draws.** A post-quantum signature says nothing about what is
  being signed. The console's rule does: it works out the hash from the fields on its screen and
  signs only that. That rule doesn't change with the kind of signature.
- **No radio, and a cable that can't load firmware.** The USB-C reaches a serial bridge and
  nothing else.
- **An RP2350** to do the hashing. Its SHA-256 block is no help: the drafts' hash is Keccak.
- **Nothing to keep count of.** leanSPHINCS is stateless. A console that loses power halfway
  through loses nothing. A stateful scheme breaks if a one-time key is ever used twice, which is a
  lot to ask of a small board that can be restored from a backup.
- **KEY 2,** an empty site for a second key on its own bus and switched supply.

**What it lacks:**
- **A chip that makes a hash-based signature.** The ATECC608C signs with P-256 and nothing else.
  The Trust M that KEY 2 has a footprint for makes no hash-based signature either. So the seed of
  a hash-based key would have to be in the RP2350, or pass through it. That is against "keys stay
  in their chips" as the project means it today.
- **Secure boot.** Not on, on any board ([SECURITY.md](SECURITY.md), [STATUS.md](STATUS.md)). A
  seed in the microcontroller makes that matter more: whatever firmware runs can read it.
- **A link that has carried a signature this big.** Whether 7,740 bytes fit what the USB link
  passes today has not been looked at.

**So: both, not one in place of the other.** [HEGOTA-WATCH.md](HEGOTA-WATCH.md) already names the
goal: an owner that needs two signatures for each approval, the chip's P-256 and a post-quantum
one. With a hash-based second signature that would mean:

- Someone who breaks P-256 from the public key still needs the seed.
- Someone who reads the seed out of a microcontroller still needs the chip, and the chip gives no
  key up.
- Someone who puts their own firmware on the board gets both, as they get the chip's signature
  today. The hybrid adds nothing there. Secure boot is the lock for that, and the Safe's other
  owners are the control.

**Ideas, in the order they could be tried:**
1. **Measure.** Begun: one set on one board, [step by step](#mono-2-step-by-step). Everything
   below depends on the rate. Next: the one-tree sets, the memory, and the other boards.
2. **Check before signing.** At 272 to 588 hashes, a console could check the other owners'
   hash-based signatures and say so on its screen, long before it makes one. That uses no secret.
3. **A test owner that needs both,** on a testnet, once there is a verifier to call. Which one
   (a contract, a frame, EIP-8504's dependency) is what the drafts are deciding.
4. **Where the seed rests.** In the RP2350's one-time memory behind secure boot, or handed out at
   each signature by a chip at KEY 2 that keeps it at rest. Neither has been checked against a
   datasheet. This is the open question.

A key's rated lifetime is part of the choice. The three-tree key is rated for 2³⁰ signatures.
The SPHINCS- page gives the 5,684-byte set three ratings, 210 K, 22 M and 1.15 B. Read as its
three tiers, a "light" key is good for 210,000: 57 years at ten approvals a day. For the small and
fast sets its estimate starts at 20,000, which is five and a half years.

## How the pieces are coming together

- **Accounts:** frames (scheduled), with leanSPHINCS as the signature the drafts carry (not
  final).
- **Validators:** leanXMSS in place of BLS (planned).
- **Both through one prover:** leanVM. Its README reports 500 leanSPHINCS signatures folded into a
  285.6 KiB proof in 0.722 s on an M4 Max, and says leanVM "is not (yet) production ready". The
  ethresear.ch post measures 512 signatures as about 314 KB, against 3.96 MB raw.
- **One assumption under all of it:** that the hash holds.

For a signer, aggregation changes nothing: the proof is made from signatures, and somebody's
device still makes each one. The size is the chain's problem and the builders'. The time is the
signer's. That is the part a console like Mono can measure in the open, and the reason for this
bench: sig.golf's draft rules already name a signer's budget (1.5 s, 64 KiB), and the numbers that
budget is checked against should come from real boards.

And a multisig is a natural place for it. A Safe's owners need not be of one kind. One owner can
be a console that signs twice, next to owners that are not consoles at all.

## What was checked, and how

- `python3 test-vectors/pqbench_test.py`, on small sets: Keccak against Python's own and the
  firmware's, the four sizes, the 515, the top tree's count and the search's odds; that each
  signature costs what the cost model says, step by step; that it verifies; that a changed
  signature, message or length is refused; and that the public key is the same whatever the signer
  keeps. All pass.
- All seven sets, each signed twice and checked, under MicroPython's unix port with `viper` as
  machine code (the one-tree sets with the small key the bench makes by default). All pass.
- `node test-vectors/manifest.mjs`: the firmware images are as they were. The bench is a sketch,
  in none of them. All pass.
- The screens, by eye, in the emulator: 240 × 240, 240 × 135 (`--board feather-s3`), and
  `pq_hw.py`'s own driver on a 240 × 135 panel.
- The sources below were read on 2026-12-05 by a program that fetches a page and reports on it.
  Long pages came back partly as summaries. Check a quote against its page before repeating it.

**Not checked:** on a board, any set but "7740 top tree kept" ([First board](#first-board-mono-2)). Any test vector of the specification (the bench meets none,
by design). Whether the bench's counts for the one-tree sets match the upstream code.

## Making the pictures

```sh
tools/pqgifs                    # all eight, into docs/pq-bench/ (about two minutes)
tools/pqgifs boot-135 one-tree-240
```

A boot frame is `pqbench.boot(i)`, a replay frame `pqbench.reel(i, n)`. A replay comes out the
same each time: `one-tree-240` built twice gave the same bytes. The boot screens differ in their
last line, which is a rate measured at that moment. The toy set's GIF is signed for real, a frame
every 100 ms of the emulator's clock, so its times differ a little from run to run.

## Sources

Read 2026-12-05.

- [EIP-8141, frame transactions](https://eips.ethereum.org/EIPS/eip-8141), and
  [eip8141.io's post-quantum roadmap](https://eip8141.io/pq-roadmap): what is scheduled, the four
  ways to carry leanSPHINCS, the calls of 2026-10-08 and 2026-11-19.
- [Paths to post-quantum execution in Hegotá: an experimental comparison](https://ethresear.ch/t/paths-to-post-quantum-execution-in-hegota-an-experimental-comparison/26304)
  (ethresear.ch, 2026-11-27).
- [EIP-8504, "Proof frames for leanSPHINCS signatures"](https://github.com/ethereum/EIPs/pull/12672)
  (a pull request, Draft).
- EIP-8288, "In-mempool signature and proof aggregation": as the two pages above describe it. The
  EIP's own page was not read.
- [The last mile: scaling post-quantum Ethereum](https://blog.lambdaclass.com/the-last-mile-scaling-post-quantum-ethereum/)
  (LambdaClass, 2026-11-20).
- [pq.ethereum.org](https://pq.ethereum.org/llms.txt) and
  [ethereum.org's security roadmap](https://ethereum.org/roadmap/security/) (page updated
  2026-10-23): leanXMSS, leanVM, the 2027 and 2029 targets.
- [leanVM pull request 655, "new sphincs parameters"](https://github.com/leanEthereum/leanVM/pull/655)
  and [leanVM's README](https://github.com/leanEthereum/leanVM).
- [SPHINCS-](https://github.com/nconsigny/SPHINCs-) (nconsigny): the one-tree sets, the caching
  tiers, the Ledger estimates. Its own warning: "research prototype, not for production".
- [SPHINCS minus](https://ethresear.ch/t/sphincs-minus-efficient-stateless-post-quantum-signature-verification-on-the-evm/25165)
  (ethresear.ch, 2026-06-12). It used the name "leanSPHINCS" for a later variant with another hash.
  Today's repositories use it for the Keccak one.
- [leanEthereum/leanSphincs](https://github.com/leanEthereum/leanSphincs), served as sig.golf's
  draft rules.
- [sphincs.art](https://sphincs.art/), the parameter explorer the pull request follows. Its numbers
  did not come through the fetch.

Not read: a news item of 2026-12-04 on what Vitalik Buterin said of the account upgrade (the page
gave an error). And no source was found for an ESP32 figure that has gone round (15.2 s and
28.5 s): don't repeat it from here.

## FORS in C and 200 MHz, on Mono 2

2026-12-05, the same board and MicroPython, three changes on top of the `c` engine:

- **FORS in C.** `pq_kc.fors_sub` makes 32 leaves of a FORS tree and their subtree in one call
  (79 permutations), and pq_sig.py joins the subtrees, five levels, in Python (`FORS_SUB`).
- **A bit-interleaved permutation.** Each 64-bit lane is held as two 32-bit words, its even bits
  and its odd bits, so a rotation is two 32-bit rotations (`gen_bi.py` writes `kc_bi.h`). The plain
  64-bit code stays in the module as `f1600_64`, to compare.
- **200 MHz.** `pqbench_rp.py` sets `machine.freq(200_000_000)` before anything else (`CLOCK`).
  MicroPython starts the RP2350 at 150 MHz. The UART, the screen and the buttons worked at 200.

Checked as before: the known answers on the board for both permutations, and `host_test.py` with
the same public key, signatures and counts as `py` for the toy set and "7740 top tree kept".

**The permutation, timed on the board** (µs a permutation, inside a C call that runs many):

| | 150 MHz | 200 MHz |
|---|---|---|
| 64-bit | 124.5 | 93.3 |
| bit-interleaved | 118.8 | 89.1 |

So bit interleaving gave 5 %, not more. The compiled code has the rotations folded into its XORs
as it should, and it takes about 17,800 cycles a permutation with each hash's setup. Published
assembly for this class of core is said to take about 12,000 to 13,000 cycles (not checked here),
so what is left in the permutation itself is about a quarter, and it would take assembly.

**"7740 top tree kept", started from the REPL:**

| | hashes | 200 MHz, FORS in C | `c` at 150 MHz, before | `viper` |
|---|---|---|---|---|
| the key | 238,592 | 26.6 s | 38.1 s | 500.8 s |
| the first signature | 249,279 | 29.5 s | 52.6 s | 546.6 s |
| a warm signature | 232,193 | 27.7 s | 49.9 s | 508.9 s |
| the check | 515 | 0.11 s | 0.24 s | 1.45 s |

All checked. To tell the clock from the rest, one warm signature ran with FORS in C at 150 MHz:
214,909 hashes (another message, so other searches) in 35.6 s, 6,040 a second. Against 4,650 a
second before FORS went to C and 8,380 at 200 MHz: FORS in C and the interleaving gave 1.30 times,
the clock 1.39 times, and together with the `c` engine about 18 times viper's 456 a second while
signing. From cold, a signature is now about 56 seconds; with the key made, about 28.

## Two cores, on Mono 2

2026-12-05, the same board, 200 MHz. (Replaced later that day by a
[work queue](#a-work-queue-for-the-second-core-on-mono-2).) `pq_dual.py` runs a worker on the
RP2350's second core, one C call at a time (MicroPython has no global lock on the RP2350, so the cores run at once). With the
`c` engine, pq_sig.py gives it half the work:

- **WOTS keys** in pairs: key *i* on the first core, *i* + 1 on the second. All of the key and
  both lower trees of a signature.
- **FORS subtrees** in pairs, the same way.
- **The search** in two: counters *c* to *c* + 63 on the first core, *c* + 64 to *c* + 127 on the
  second. The lowest counter that works wins, so a signature is the one a single core makes, and
  the count is a single core's: tries past the find are not counted.

Every hand-off is taken back before the bench's slice ends, so a stop never leaves work on the
second core. The bench's timer runs on the first. The screen says "c x2"; `pq_sig.cores(1)` goes
back to one core. Without `_thread` (the emulator) it is one core.

Checked: `host_test.py` runs the C on two threads (ctypes lets go of Python's lock, so they run at
once), on one, and `py`. All three gave the same public key, signatures and counts for the toy
set, "7740 top tree kept" and "4164 one tree, small".

**"7740 top tree kept", 200 MHz:**

| | hashes | two cores | one core | a second, two cores |
|---|---|---|---|---|
| the key | 238,592 | 14.1 s | 26.6 s | 16,940 |
| the first signature | 249,279 | 16.4 s | 29.5 s | 15,170 |
| a warm signature | 232,193 | 15.5 s | 27.7 s | 15,010 |
| the check | 515 | 0.20 s | 0.11 s | |

All checked. In the same session, one core for one warm signature (`cores(1)`): 214,909 hashes in
25.7 s, 8,360 a second, so two cores gave 1.80 times on a signature and 1.89 on the key. The rest
is the first core's Python between calls, the screen, and the waits. The check runs on one core
and its time is mostly drawing.

From viper at 150 MHz to this: the key 500.8 s to 14.1 s, a warm signature 508.9 s to 15.5 s, about
33 times.

## Keccak in assembly, on Mono 2

2026-12-05, the same board, 200 MHz, both cores. The permutation is now Thumb-2 assembly
(`kc_perm.S`, written by `gen_asm.py`), and the C around it was rewritten to suit it:

- **Lazy rotation.** No rotation is done on its own. Each is folded into the shifted operand of
  the `eor` or `bic` that next uses the word, which costs nothing on this core, and the generator
  tracks the rotation each stored word still owes. Where the code loops, every fourth round puts
  the words back square.
- **One pass a round.** Each output plane is loaded, has theta, rho, pi, chi and iota done in
  registers, and is stored. The column parities the next round needs are built up in registers on
  the way, so no word is read twice.
- **No conversion inside.** Every value stays in the bit-interleaved form from hash to hash: a
  chain's steps, a tree's nodes, the sponge that hashes a WOTS key's 64 chain ends. Bytes are
  converted only when they come from Python or go back to it. The search checks a digest's digit
  sum by counting bits in the interleaved words (the even bits once, the odd bits twice), with no
  conversion at all.
- **A short last round.** A one-block hash reads two or four lanes, so its last round makes only
  the first plane (`kc_perm5_asm`).

How it was checked:

- In an ARM emulator (unicorn 2.1.4, Cortex-M33), against the Python permutation: 20 random
  states, both forms. Then the whole of `kc_core.c` built for the M33 with the assembly, against
  the same C built for the computer with the C permutation (`kc_bi.h`), on random inputs: the
  permutation, one-block hashes of 0 to 102 bytes, long hashes of 0 to 1,024 bytes, WOTS keys,
  searches (finds and their digests) and FORS subtrees. All the same.
- `host_test.py`: the C (two threads, one) and `py` gave the same public key, signatures and counts
  for the toy set, "7740 top tree kept" and "4164 one tree, small".
- On the board, `pq_keccak.pick()` checked the known answers, and every signature below checked.

**Instructions and cycles a permutation** (the emulator counts instructions; the board's DWT cycle
counter counts cycles):

| | instructions | cycles on the board |
|---|---|---|
| the C, with its conversion | 15,532 | |
| the C, inside a WOTS key, all included | 15,752 | 17,820 |
| the assembly, one-block form / whole | 9,120 / 9,400 | |
| the assembly, inside a WOTS key, all included | 9,356 | 11,119 |

So 1.60 times fewer cycles. The assembly runs at about 1.19 cycles an instruction. Loading theta's
words in runs instead of pairs changed nothing (11,137). Likely, not shown: the code runs from
SRAM, so fetching it shares the bus with the loads and stores, and the bus sets the pace.

**"7740 top tree kept", the bench, both cores, 200 MHz:**

| | hashes | assembly | C (before) |
|---|---|---|---|
| the key | 238,592 | 9.0 s | 14.1 s |
| the first signature | 249,279 | 10.7 s | 16.4 s |
| a warm signature | 232,193 | 10.3 s | 15.5 s |
| the check | 515 | 0.08 s | 0.20 s |

All checked, the counts as before. The same signer run from the REPL with the bench stopped (no
screen, no timer), to see what the bench itself costs:

| | one core | two cores |
|---|---|---|
| the key | 13.5 s, 17,679 a second | 6.9 s, 34,408 a second |
| a signature | 14.2 s | 7.4 s |

One core runs at 98 % of the assembly's own rate, and two cores give 1.9 to 1.95 times one. So in
the bench about 3 seconds of a 10.3-second signature are the bench: its timer gives hashing 26 ms
of every 30, it redraws the screen every 300 ms, and the second core waits while the first draws.
From viper at 150 MHz (8.5 minutes) to here: a signature in 7.4 s of hashing, about 69 times.

On the way, a lesson for loading: with the pogo pins on, the probe keeps the RP2350 powered, so
unplugging the USB-C resets only the link chip. After a soft reset from the raw REPL the board's
REPL was off the UART, and only `probe-rs reset` brought it back.

## A work queue for the second core, on Mono 2

2026-12-05, the same board, 200 MHz, the assembly. In place of calls in pairs, `pq_dual.py` now
gives the second core a job: numbered items that both cores take from, in order. The second core
works through it on its own, up to a set number of items ahead of what the first has used, so it
keeps hashing while the first draws the screen or waits for the bench's next tick. The first core
uses the results in order, and takes items itself while it waits. pq_sig.py makes three kinds of
job:

- **WOTS keys.** A cold top tree is one job (1,024 keys in the kept set), and so is each lower
  tree. Up to 8 ahead.
- **FORS subtrees.** Every subtree of every FORS tree is one job (768 in the kept set). Up to 16
  ahead. A subtree with the opened leaf hands back its secret and lower path with its root.
- **The search.** Runs of 64 counters, up to 32 ahead. The first core reads them in order, so the
  lowest counter that works wins, and the count is a single core's, as before.

A run stopped part way leaves its job open. The next job, or a change of engine, closes it: the
second core finishes the item it is on and leaves.

**A race, found on the way.** At first the first core's scratch buffer for the opened FORS leaf
was also the buffer that held it until its tree was done. Near a tree's end, the first core could
take the next tree's opened subtree and write it there first. On the board one warm signature
failed its check, its count right. `host_test.py` failed on "7740 top tree kept" too. Now each
core has a buffer of its own. A check of 12 signatures of the kept set, two threads against one,
found 4 different with the shared buffer and none with the fix.

How it was checked:

- `host_test.py all`: the C on two threads, on one, and `py` gave the same public key, signatures
  and counts for the toy set, "7740 top tree kept" and "4164 one tree, small". It now also fails
  if the second thread did no items; it did about half.
- On the computer: a key, and then a signature, stopped after 1 to 200 steps and run again in
  full. Each gave the same key and signature as one thread.
- The emulator, which has no threads, signs the toy set on one core.
- On the board: every signature below checked.

**"7740 top tree kept", the bench, both cores, 200 MHz:**

| | hashes | queue | pairs (before) |
|---|---|---|---|
| the key | 238,592 | 7.7 s | 9.0 s |
| the first signature | 249,279 | 9.0 s | 10.7 s |
| a warm signature | 232,193 | 8.4 s | 10.3 s |
| the check | 515 | 0.07 s | 0.08 s |

Two runs of each, cold and warm, within 0.06 s of each other. Two more warm signatures, of other
messages: 214,909 hashes in 7.75 s and 189,323 in 6.77 s. Every warm signature ran at 27,700 to
28,000 hashes a second, against 22,500 with pairs. The second core did 61 % of the items.

With the bench stopped (no screen, no timer):

| | one core | two cores |
|---|---|---|
| the key | 13.5 s | 6.84 s, 34,881 a second |
| a signature | 14.2 s, 14.0 s | 7.41 s, 7.30 s |

Two cores give 1.92 to 1.98 times one. A signature in the bench now runs at 83 % of that rate,
from 68 % with pairs. Likely, not measured: the rest is the first core, which loses the 4 ms of
every 30 the timer keeps from hashing, every redraw, and its Python between items, while the
second core keeps going.

**How the queue's numbers were taken.** The bench runs were started from the REPL on the link
(`pqbench.pick('kept'); pqbench.act('go')`, then `act('go')` again for the warm one) and read
every 10 s; each time is the bench's own record (`pqbench.R`). The runs with the bench stopped
make a key and two signatures from the REPL with `S.run()`, on two cores and then one
(`pq_sig.cores(n)`). `pq_dual.did` counts the items each core did.

**To run the checks:**

```sh
python3 test-vectors/pqbench_test.py                          # the scheme, on CPython: no C, one core
python3 hardware/console-rp/bench/pq_kc/host_test.py all      # C on two threads, on one, and py: about 8 minutes
```

On a Mac whose newest SDK the linker can't read ("tapi error: malformed file"), point `SDKROOT` at
an older one under `/Library/Developer/CommandLineTools/SDKs/`.

**Loading while working on it.** The bench's REPL is on the link's UART, so a changed file can go
in without SWD: `mpremote connect <port> resume fs cp pq_sig.py :pq_sig.py`, then
`machine.reset()` from the REPL to start the bench again with it. Use `resume`: without it
mpremote soft-resets the board, and the REPL comes back off the UART. Once, after a copy, the
REPL fell silent because the board was left in raw REPL: Ctrl-B brought it back.
