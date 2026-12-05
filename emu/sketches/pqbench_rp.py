# pqbench on a console-rp or a Mono, as their /main.py.
#
# firmware/board.py has no profile for these boards yet, so pq_hw.py drives their screen and
# buttons itself; this file only says so before pqbench starts. Their USB-C can't load a board
# (it reaches only the link), so the files go in over SWD, as BRINGUP.md loads stage0.py:
#
#   hardware/console-rp/bench/pqbench.sh RPI_PICO2-20250911-v1.26.1.uf2
#
# A bench board only: it replaces the board's /main.py and filesystem. pqbench uses no key and
# touches neither the key's bus nor the link.
#
# D0 next set, D1 sign, D1 held the lottery, D2 back or stop (at the list: the Keccak engine).
# Not yet run on a console-rp or a Mono: in the emulator, pq_hw's driver has drawn the same
# screens on a 240x135 panel with other pin numbers.
import pq_hw
pq_hw.BOARD = "console-rp"
import pqbench
