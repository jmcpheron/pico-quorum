# pqbench on a console-rp or a Mono, as their /main.py.
#
# firmware/board.py has no profile for these boards yet, so pq_hw.py drives their screen and
# buttons itself; this file only says so before pqbench starts. Their USB-C can't load a board
# (it reaches only the link), so the files go in over SWD, as BRINGUP.md loads stage0.py:
#
#   hardware/console-rp/bench/pqbench.sh RPI_PICO2-20250911-v1.26.1.uf2
#
# A bench board only: it replaces the board's /main.py and filesystem. pqbench uses no key and
# touches no key's bus. The link's UART carries MicroPython's REPL instead, so the USB-C shows the
# bench's errors and answers at 115200: the only way to read a fault on these boards.
#
# D0 next set, D1 sign, D1 held the lottery, D2 back or stop (at the list: the Keccak engine).
# Run on Mono board 2, 2026-12-04 (docs/PQ-BENCH.md, First board).
import os, machine
from machine import UART, Pin
# The clock, set first so the UART, the screen and the bench's timings all start at it. MicroPython
# starts the RP2350 at 150 MHz; 200 MHz made the C Keccak 1.33 times faster on Mono 2 (2026-12-05).
# A bench setting: put 150_000_000 back to compare.
CLOCK = 200_000_000
machine.freq(CLOCK)
os.dupterm(UART(1, 115200, tx=Pin(20), rx=Pin(21)))   # the REPL on the link's UART (GPIO 20, 21)
import pq_hw
pq_hw.BOARD = "console-rp"
import pqbench
