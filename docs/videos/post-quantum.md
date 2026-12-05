# 10. A post-quantum signature, on a small screen

*Draft script, 2026-12-05. Not recorded. **Most of this is other people's drafts, and a plan of
ours.** Ethereum's post-quantum signature for accounts is not chosen, and its numbers are not
final. The bench shown is a sketch. It has run on one board, Mono board 2, for one set. Its facts and their sources
are in [PQ-BENCH.md](../PQ-BENCH.md). The script says "draft" and "plan" where it is one.*

| | |
|---|---|
| for | people following Ethereum's post-quantum work, and hardware people who ask what it will cost a signer |
| length | about 4:55 (740 words) |
| the one idea | Ethereum's draft post-quantum signature is made only of hashes: big, slow to make, quick to check, and not final. A console can show what it costs, and would use it next to its chip's key, not in place of it. |

Five parts: where the discussion is, what the signature is made of, the numbers in play, a small
signer, and how the pieces come together. The first three can be cut out as one video and the
last two as another. Every animation is the bench's own screen
([the pictures](../PQ-BENCH.md#the-pictures), made by `tools/pqgifs`). "DRAFT" stays in a corner
for the first three parts, and "PLAN" for the fourth.

## Script

*Shows: the bench's boot screen: a tree grows out of noise. Title: "A post-quantum signature, on a
small screen".*

Every Ethereum account today is guarded by an elliptic-curve signature. A large enough quantum
computer would break those. Nobody has one. Ethereum is planning for it anyway, and its own
roadmap puts the main work at about 2029, as a target that may move.

**Where the discussion is**

*Shows: a timeline. "Hegotá, 2027: frame transactions. Scheduled." lights up. Next to it, "the
signature: draft", dashed.*

One part is scheduled. The fork called Hegotá, aimed at 2027, brings frame transactions. With
frames, an account's own code decides what counts as a valid signature.

Which signature is not settled. The drafts are built around one called leanSPHINCS. It uses no
elliptic curves. It is made only of hashes. A draft, EIP-8504, would let a frame carry one, and
it marks its own parameters, sizes and gas costs as provisional.

*Shows: two cards side by side: "leanSPHINCS: hashes only, not a standard" and "ML-DSA: a NIST
standard".*

And not everyone agrees. Another scheme, ML-DSA, is a published standard, and leanSPHINCS is not.
A proposal to add ML-DSA was turned down for this fork, and the argument goes on.

**What it is made of**

*Shows: the replay of the three-tree set, from its first frame. Parts are named as they are
said.*

Here is one being built. On the left, a forest of small trees. The message picks one leaf in each.

Then three bigger trees, stacked. Every leaf is a key that signs once. The first tree signs the
forest. Each tree after it signs the one before. The top of the last tree is the public key:
thirty-two bytes.

*Shows: close on the orange sparks between two trees. "one try in 14,670".*

The sparks are a search. To sign, a one-time key needs a hash whose digits add up just right, and
the signer tries counters until one does. About one try in fifteen thousand works. So part of the
time is luck.

**The numbers in play**

*Shows: the bench's list of sets, the counts beside each. Then the finished replay: "7,740 bytes,
515 hashes to check".*

The shape in today's drafts gives a signature of 7,740 bytes. Today's is 65. Making one from
nothing takes about 460,000 hashes. Checking one takes about 500.

*Shows: the replay with the top tree kept: the last tree is there from the start, pale.*

Keep sixteen kilobytes, one level of the top tree, and signing takes half as many.

*Shows: the one-tree replay.*

Other shapes use one tall tree. Smaller signatures, far fewer hashes to sign, and nearly two
million, once, to make the key. A contest is being set up to search for better ones. Its draft
rules give a signer a second and a half, and 64 kilobytes of memory.

**A small signer**

*Shows: the toy set, signed for real: the clock runs, the bar fills, "signed and checked".*

So what does this cost a hardware signer? This bench is how we mean to find out. It runs on the
console's own microcontroller, times the hash there, and draws the signature as it is made. It is
a bench, not leanSPHINCS: the same shape and sizes, its own details, a test key.

*Shows: Mono board 2 on the bench, filmed, signing the kept set on its own screen. Its clock stops
near eight seconds: "verified".*

On our first board, a signature made from nothing took seventeen and a half minutes. Then the hash
moved to C, then to hand-written assembly, and the work to both of the chip's cores. Now it takes
seventeen seconds, and about eight once the key is made. The contest's draft budget is a second and
a half. By arithmetic, one of the one-tree shapes would fit it. We haven't run that one yet.

*Shows: Mono from above. Green over the secure element, white over the microcontroller.*

This is Mono, the console the bench ran on. A screen, three buttons, no radio, and a key inside a
secure element. That chip signs with one elliptic curve. It can't make a signature out of hashes.
So a hash-based key would have to live in the microcontroller, which is easier to get into.

*Shows: two signatures, one from each zone, joining into one approval. "PLAN".*

So the plan is both. One owner, two signatures: the chip's, and a hash-based one. Break the curve,
and you still need the seed. Pull the seed out of the microcontroller, and you still need the
chip.

*Shows: the console's approval screen: the fields, then the hash.*

One thing does not change. A new signature doesn't tell you what you are signing. A screen does.
The console still works out the hash from the fields it shows you, and signs only that. And since
checking takes about 500 hashes, a console could check the other owners' signatures long before
it makes its own.

**Coming together**

*Shows: three rows. "Accounts: leanSPHINCS (draft)". "Validators: leanXMSS (planned)". Both run
into a box, "leanVM: many signatures, one proof".*

The plans are meeting at hashes. For accounts, leanSPHINCS. For validators, another hash-based
signature, leanXMSS. And one proving machine, leanVM, to fold many of either into a single proof.
Its authors report 500 signatures in a proof under 300 kilobytes, made in under a second.

*Shows: the proof on a chain. Below it, one console, still drawing its trees.*

So the big signature may never sit on the chain. Somebody's device still has to make it. That
part lands on hardware like this.

*Shows: the console among other owners of a Safe. Then picoquorum.app.*

All of it is drafts and a plan, and Picoquorum is experimental. The console is one owner of a
Safe, and the threshold is the real control. The bench is open, like the rest, at picoquorum.app.

## Check before recording

This script goes out of date faster than any other here. Read
[PQ-BENCH.md](../PQ-BENCH.md#where-the-discussion-stands) and its sources again on the day.

- **"About 2029, as a target that may move."** ethereum.org's security roadmap, as updated
  2026-10-23: "approximately 2029", "planning targets and may shift".
- **"Hegotá, aimed at 2027", "frame transactions", "scheduled".** EIP-8141 is "Scheduled for
  Inclusion" (eip8141.io); "targeted for 2027" (ethereum.org). A fork's date moves: check both.
- **"The drafts are built around leanSPHINCS."** EIP-8504 was a Draft pull request on 2026-12-05,
  with its values provisional. If it has merged, moved, or been replaced by another of the four
  ways eip8141.io lists, rewrite "Where the discussion is".
- **"Turned down for this fork, and the argument goes on."** EIP-8355 (ML-DSA precompiles) was
  declined for Hegotá on 2026-10-08, and ML-DSA was argued for again on 2026-11-19, both by
  eip8141.io's account. If ML-DSA is back in, or leanSPHINCS is out, this part and the title card
  change.
- **The picture is the bench's, not the specification's.** The trees, their order and "each tree
  signs the one before" are true of leanSPHINCS's shape. The bench's details are its own
  (`emu/sketches/pq_sig.py`). Say "the same shape" and never "this is leanSPHINCS running".
- **"One try in fifteen thousand."** The bench works out 14,670 for a digit sum of 128 over 64
  digits. If the drafts' target sum changes, so does this.
- **"7,740 bytes", "about 460,000", "about 500", "half as many".** 7,740 is leanVM's pull
  request 655 and what the ethresear.ch experiments used. 460,000 is the bench's count for its own
  shape (459,016 typical); the SPHINCS- page says "~0.5 M". 500 is between the pull request's 492
  and a crate's 515. Half is the bench's 221,448. If the parameter set has changed, all four have.
- **"Today's is 65."** An Ethereum account's signature. The console's chip makes a P-256 signature
  of 64 bytes, wrapped as a WebAuthn assertion: don't put 65 next to the console.
- **"Nearly two million, once."** 1.91 M permutations for a "light" key, from the SPHINCS- page, a
  third party's research prototype. Say whose number it is on screen.
- **"A second and a half, and 64 kilobytes."** sig.golf's draft rule R9, which the page says is not
  binding yet. "Submissions are not open" as of 2026-12-05.
- **"Seventeen and a half minutes", "seventeen seconds", "about eight".** Mono board 2, "7740 top
  tree kept": 1,047 s from cold with `viper` (2026-12-04); 16.7 s from cold and 8.4 s warm with C,
  assembly and both cores (2026-12-05), every signature checked
  ([PQ-BENCH.md](../PQ-BENCH.md#mono-2-step-by-step)). A warm signature varies with the search:
  6.8 to 8.4 s in four runs. Film board 2's own clock. The toy set's clock is the emulator's, and
  its caption says so.
- **"By arithmetic, one of the one-tree shapes would fit it."** "4660 one tree, fast": 29,737
  typical hashes at the 33,660 a second measured for the kept set is 0.9 s. Not run on a board, and
  the one-tree sets do more in Python. If one has run by the day, say its time instead, and if it
  missed, say that.
- **"The console the bench ran on."** Mono's README describes the design. Board 2 is a bench board:
  its key chip holds no key. Say "render" on screen over a render, and nothing over footage.
- **"It can't make a signature out of hashes."** True of the ATECC608C. If a secure element that
  can is on sale by the time this is recorded, the plan may change: check before saying "would
  have to live in the microcontroller".
- **"Easier to get into."** Secure boot is not on, on any board ([SECURITY.md](../SECURITY.md),
  [STATUS.md](../STATUS.md)). Don't say how hard either chip is to open.
- **"The plan is both."** It is a goal in [HEGOTA-WATCH.md](../HEGOTA-WATCH.md), and nothing of it
  is built. Someone who puts their own firmware on the board gets both signatures. The script
  doesn't claim otherwise, and neither should a caption.
- **"A console could check the other owners' signatures."** An idea. Not built.
- **leanVM's numbers**: 500 signatures, 285.6 KiB, 0.722 s on an M4 Max, from its README, which
  also says "This is not the definitive parameter set" and "not (yet) production ready". Put the
  machine on screen.
- **"leanXMSS" for validators**: pq.ethereum.org and ethereum.org. Planned.
- No real key is on screen: the bench's seed is printed in its source and is worth nothing.
- Picoquorum is not affiliated with the Ethereum Foundation, leanEthereum, LambdaClass, Safe or
  Raspberry Pi. Say so in the description.

## For X

> Ethereum's draft post-quantum signature for accounts, drawn as it's made.
>
> A forest, three trees, and a search that's partly luck.
> About 460,000 hashes to sign. About 500 to check. 7,740 bytes.
>
> None of it is final. We're building a bench to time it on a small signer: picoquorum.app

Post it with the three-tree replay (`docs/pq-bench/pqbench-three-trees-240.gif`).

The cut: "What it is made of" and "The numbers in play", about 90 seconds, all of it the bench's
screen. Before posting a time for any board, run it on that board.
