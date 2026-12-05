# The screen and the buttons for pqbench, on whatever board it finds itself.
#
# On a board firmware/board.py knows (the dev console, the Feather, PicoquorumKey, the emulator)
# these are lcd.py's own. console-rp and Mono have no profile there yet, so for them this file
# drives the panel itself, with the settings hardware/console-rp/bench/stage0.py proved on the
# first board (2026-11-04) and the pins of hardware/console-rp/PINS.md, which are Mono's too:
# an ST7789 of 240x135 on SPI1, its window at column 40, row 53, MADCTL 0x60, inversion on, and
# D0 D1 D2 on GPIO 2, 3 and 6, to ground. It touches nothing else: not the key's bus, not the link.
#
# Which board: pq_hw.BOARD = "console-rp" before open(), as pqbench_rp.py does. None: lcd.py's.
# This driver ran in the emulator on other pin numbers. It has not run on a console-rp.
import time
import framebuf
from machine import Pin, SPI

BOARD = None
RP = {"dc": 8, "cs": 9, "sck": 10, "mosi": 11, "rst": 12, "bl": 13, "spi": 1, "baud": 31_250_000,
      "keys": (2, 3, 6), "w": 240, "h": 135, "x": 40, "y": 53, "madctl": 0x60}
LONG_MS, REPEAT_MS = 1000, 500      # D1 held: "D1L", as lcd.Keys has it


def own():
    return BOARD in ("console-rp", "mono")


def size():
    if own():
        return RP["w"], RP["h"]
    import lcd
    return lcd.W, lcd.H


class Panel(framebuf.FrameBuffer):
    """console-rp's screen, the whole frame in one buffer (64.8 KB). The few things pqbench asks
    of lcd.LCD: the framebuf calls, show(), frames(), and y0 and band_h for fonts.text."""

    def __init__(self):
        p = RP
        self.width, self.height = p["w"], p["h"]
        self.y0, self.band_h = 0, p["h"]
        self.bl = Pin(p["bl"], Pin.OUT, value=0)
        self.cs = Pin(p["cs"], Pin.OUT, value=1)
        self.dc = Pin(p["dc"], Pin.OUT, value=1)
        self.rst = Pin(p["rst"], Pin.OUT, value=1)
        self.spi = SPI(p["spi"], baudrate=p["baud"], polarity=0, phase=0, sck=Pin(p["sck"]), mosi=Pin(p["mosi"]), miso=None)
        self.dc.init(Pin.OUT, value=1)      # SPI1's default MISO is GPIO8, the DC line: take it back
        self.buffer = bytearray(p["w"] * p["h"] * 2)
        super().__init__(self.buffer, p["w"], p["h"], framebuf.RGB565)
        self.rst(0); time.sleep_ms(20); self.rst(1); time.sleep_ms(150)
        self._cmd(0x01); time.sleep_ms(150)             # software reset
        self._cmd(0x11); time.sleep_ms(120)             # out of sleep
        self._cmd(0x3A, b"\x55")                        # 16 bits a pixel
        self._cmd(0x36, bytes([p["madctl"]]))
        self._cmd(0x21)                                 # inversion on: an IPS panel
        self._cmd(0x13)
        self._cmd(0x29)
        time.sleep_ms(20)
        self.show()                                     # black, before the light comes on
        self.bl(1)

    def _cmd(self, c, data=None):
        self.cs(0); self.dc(0); self.spi.write(bytes([c]))
        if data:
            self.dc(1); self.spi.write(data)
        self.cs(1)

    def show(self):
        x, y, w, h = RP["x"], RP["y"], self.width, self.height
        self._cmd(0x2A, bytes([x >> 8, x & 0xFF, (x + w - 1) >> 8, (x + w - 1) & 0xFF]))
        self._cmd(0x2B, bytes([y >> 8, y & 0xFF, (y + h - 1) >> 8, (y + h - 1) & 0xFF]))
        self._cmd(0x2C, self.buffer)

    def frames(self, draw, *args, rows=None):
        return draw(*args)


class Keys3:
    """D0 D1 D2, pressed low. D1 is two keys, as on the Feather: "D1" let go within LONG_MS,
    "D1L" once held that long and again every REPEAT_MS."""

    def __init__(self):
        self.pins = [Pin(n, Pin.IN, Pin.PULL_UP) for n in RP["keys"]]   # no pull-downs: RP2350-E9
        self.last = [False] * 3
        self.since = self.next = 0

    def pressed(self):
        out = []
        now = time.ticks_ms()
        for i, p in enumerate(self.pins):
            v = p.value() == 0
            if i == 1:
                if v and not self.last[i]:
                    self.since, self.next = now, LONG_MS
                elif v and time.ticks_diff(now, self.since) >= self.next:
                    out.append("D1L")
                    self.next += REPEAT_MS
                elif not v and self.last[i] and self.next == LONG_MS:
                    out.append("D1")
            elif v and not self.last[i]:
                out.append("D%d" % i)
            self.last[i] = v
        return out


def open():
    """-> (screen, keys)"""
    if own():
        return Panel(), Keys3()
    import lcd
    return lcd.LCD(), lcd.Keys()
