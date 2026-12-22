# Pilote de l'écran e-ink DEPG0213BN (SSD1680), 128 x 250, 1 bit.
# Séquences de commandes reprises à l'identique du pilote du firmware Orphée
# d'origine (relevées sur l'appareil) : le rafraîchissement partiel a besoin
# de la forme d'onde WF_PARTIAL, sinon l'écran ne change pas.
# Dans le framebuffer : 1 = blanc, 0 = noir.
import framebuf
import ubinascii
from machine import Pin, SPI
import time

WIDTH = 128
HEIGHT = 250

WF_PARTIAL = ubinascii.unhexlify(
    "004000000000000000000000808000000000000000000000404000000000000000000000"
    "0080000000000000000000000000000000000000000000000f0000000000000100000000"
    "000001000000000000010000000000000000000000000000000000000000000000000000"
    "000000000000000000000000000000000000000000000000000000000000000000000000"
    "222222222222000000071741b03236"
)
DISPLAY_OPTION = b"\x00\x00\x00\x00\x00\x40\x00\x00\x00\x00"


class EPD(framebuf.FrameBuffer):
    def __init__(self, spi, cs, dc, rst, busy):
        self.spi = spi
        self.cs = Pin(cs, Pin.OUT, value=1)
        self.dc = Pin(dc, Pin.OUT, value=0)
        self.rst = Pin(rst, Pin.OUT, value=1)
        self.busy = Pin(busy, Pin.IN)
        self.buf = bytearray(WIDTH * HEIGHT // 8)
        super().__init__(self.buf, WIDTH, HEIGHT, framebuf.MONO_HLSB)
        self.rst(0)
        time.sleep_ms(20)
        self.rst(1)
        time.sleep_ms(20)
        self._wait()

    # --- bas niveau ---
    def _cmd(self, c, data=None):
        self.dc(0)
        self.cs(0)
        self.spi.write(bytes([c]))
        self.cs(1)
        if data is not None:
            self.dc(1)
            self.cs(0)
            self.spi.write(data)
            self.cs(1)

    def _wait(self, timeout_ms=10000):
        t0 = time.ticks_ms()
        while self.busy.value() == 1:
            if time.ticks_diff(time.ticks_ms(), t0) > timeout_ms:
                print("epd: busy timeout")
                return
            time.sleep_ms(10)

    def _setup(self):
        self._cmd(0x12)  # SW reset
        self._wait()
        self._cmd(0x11, b"\x03")  # X+, Y+
        self._cmd(0x44, b"\x01\x10")  # RAM X : octets 1..16
        self._cmd(0x45, b"\x00\x00\xf9\x00")  # RAM Y : 0..249
        self._cursor()

    def _cursor(self):
        self._cmd(0x4E, b"\x01")
        self._cmd(0x4F, b"\x00\x00")

    # --- API ---
    def show(self, full=False):
        """full=True : rafraîchissement complet (clignote, efface la rémanence) ;
        sinon rafraîchissement partiel (pas de clignotement)."""
        self._setup()
        if full:
            self._cmd(0x24, self.buf)
            self._cmd(0x20)
            self._wait()
            return
        self._cmd(0x32, WF_PARTIAL)
        self._cmd(0x37, DISPLAY_OPTION)
        self._cmd(0x3C, b"\x80")
        self._cmd(0x22, b"\xc0")
        self._cmd(0x20)
        self._wait()
        self._cmd(0x24, self.buf)
        self._cmd(0x22, b"\xcf")
        self._cmd(0x20)
        self._wait()
        self._cursor()
        self._cmd(0x24, self.buf)

    def sleep(self):
        self._cmd(0x10, b"\x01")


def create():
    import config as C
    spi = SPI(C.EPD_SPI_ID, baudrate=4000000, polarity=0, phase=0,
              sck=Pin(C.EPD_SCK), mosi=Pin(C.EPD_MOSI), miso=Pin(C.EPD_MISO))
    return EPD(spi, C.EPD_CS, C.EPD_DC, C.EPD_RST, C.EPD_BUSY)
