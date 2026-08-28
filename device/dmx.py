"""Continuous DMX512 output using an RP2 hardware UART."""

from config import DMX_REFRESH_HZ, DRIVER_ENABLE_PIN, TX_PIN, UART_ID
from machine import UART, Pin
from mp_time import sleep_us, ticks_add, ticks_diff, ticks_ms

DMX_BAUD = 250_000
BREAK_BAUD = 100_000  # RP2 sendbreak is 13 bits: 130 us at this rate.


class DmxOutput:
    def __init__(self):
        self._enable = Pin(DRIVER_ENABLE_PIN, Pin.OUT, value=0)
        self._tx = Pin(TX_PIN)
        self._uart = UART(
            UART_ID,
            DMX_BAUD,
            bits=8,
            parity=None,
            stop=2,
            tx=self._tx,
            txbuf=513,
        )
        self._frame = bytearray(513)
        self._frame_view = memoryview(self._frame)
        self._length = 512
        self._period_ms = 1000 // DMX_REFRESH_HZ
        self._last_ms = ticks_add(ticks_ms(), -self._period_ms)
        self._enable.value(1)

    def update(self, data, length):
        """Replace the slots in the next frame. Slot zero remains DMX start code 0."""
        self._frame[1 : length + 1] = data[:length]
        self._length = length

    def service(self):
        """Send one frame when its refresh interval has elapsed."""
        now = ticks_ms()
        if ticks_diff(now, self._last_ms) < self._period_ms:
            return

        # Measure the period between frame starts, not after the blocking flush.
        self._last_ms = now
        self._uart.init(
            BREAK_BAUD, bits=8, parity=None, stop=2, tx=self._tx, txbuf=513
        )
        self._uart.sendbreak()
        sleep_us(12)  # DMX mark-after-break minimum is 8 us.
        self._uart.init(
            DMX_BAUD, bits=8, parity=None, stop=2, tx=self._tx, txbuf=513
        )
        self._uart.write(self._frame_view[: self._length + 1])
        self._uart.flush()

