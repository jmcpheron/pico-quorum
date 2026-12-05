# pq_kc.mpy, the "c" Keccak engine of the post-quantum bench, for an RP2350 board's MicroPython:
#   make MPY_DIR=/path/to/micropython-v1.26.1
# kc_perm.S is written by gen_asm.py, kc_bi.h by gen_bi.py; both are kept, so make needs neither.
# It needs arm-none-eabi-gcc on the PATH and Python with pyelftools (MicroPython's tools/mpy_ld.py).
# The .mpy is for the MicroPython it is built against: v1.26.1, which the bench loads.
MPY_DIR ?= ../../../../../micropython
MOD = pq_kc
SRC = kc_core.c kc_perm.S pq_kc.c
ARCH = armv7emsp
include $(MPY_DIR)/py/dynruntime.mk
# -O2, not -Os: the permutation is the whole cost. No calls to memcpy or memset: there are none.
CFLAGS += -O2 -fno-tree-loop-distribute-patterns
