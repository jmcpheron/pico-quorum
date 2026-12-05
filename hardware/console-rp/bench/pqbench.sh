#!/bin/sh
# Load pqbench, the post-quantum bench (emu/sketches/pqbench.py), onto a console-rp or a Mono over
# SWD: MicroPython, then the bench as /main.py with every file it imports. BRINGUP.md has the
# probe, the wires and the UF2.
#
#   hardware/console-rp/bench/pqbench.sh RPI_PICO2-20250911-v1.26.1.uf2 [--no-micropython] [--dry-run]
#
# --no-micropython: the board has MicroPython already, write only the files (about 2 s).
# --dry-run: list the files and build the filesystem, write nothing (no probe needed).
#
# A bench board only. This replaces the board's /main.py and filesystem, so never run it on a
# console that is in use. It writes the RP2350's flash and nothing else: the bench uses no key.
cd "$(dirname "$0")/../../.." || exit 1
[ $# -gt 0 ] || { sed -n '2,11p' "$0" >&2; exit 2; }
set -- "$@" main.py=emu/sketches/pqbench_rp.py
for f in pqbench pq_hw pq_art pq_sig pq_keccak pq_kfv pq_dual; do
  set -- "$@" "$f.py=emu/sketches/$f.py"
done
# the "c" Keccak engine, if it is built (pq_kc/Makefile); without it the bench uses viper
if [ -f hardware/console-rp/bench/pq_kc/pq_kc.mpy ]; then
  set -- "$@" pq_kc.mpy=hardware/console-rp/bench/pq_kc/pq_kc.mpy
else
  echo "pqbench.sh: no pq_kc.mpy, so no c engine (hardware/console-rp/bench/pq_kc/Makefile)" >&2
fi
# what the bench imports from the firmware: the fonts and their files, and lcd.py and board.py for
# colours and the timer (their screen and pins are not used: pq_hw.py has this board's)
for f in fonts.py lcd.py board.py qf_sans12.bin qf_sans14.bin qf_bold14.bin qf_bold18.bin qf_bold26.bin \
         qf_mono13.bin qf_monob28.bin; do
  set -- "$@" "$f=firmware/$f"
done
exec uv run --no-project --with littlefs-python==0.19.0 python hardware/console-rp/bench/swdload.py "$@"
