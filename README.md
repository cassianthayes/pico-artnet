# Pico W Art-Net to DMX

A deliberately small MicroPython node:

- receives one ArtDmx universe;
- replies to ArtPoll;
- continuously transmits standard zero-start-code DMX512 through a MAX485.

It does nothing else.

## Wiring

Default pins are in `device/config.py`.

| Pico W | MAX485 module | Purpose |
|---|---|---|
| GP0 (pin 1) | DI | UART TX |
| GP2 (pin 4) | DE | Driver enable |
| GND (pin 3) | GND | Signal reference |
| VBUS (pin 40) | VCC | 5 V, only if the module requires it |

Tie MAX485 `/RE` high because this project never receives DMX. Connect bus `A` and `B`
to DMX data + and data - according to the transceiver board's documentation; cheap
boards do not label these consistently. Connect the cable shield to chassis at the
controller end, not to Pico logic ground.

> [!IMPORTANT]
> A 5 V MAX485 specifies a logic-high input above 3.5 V, so 3.3 V Pico outputs are not
> guaranteed to work. Use a 3.3 V transceiver such as MAX3485, or level-shift GP0 and
> GP2. Never connect a 5 V receiver output to a Pico GPIO.

For a MAX3485, use Pico `3V3(OUT)` rather than VBUS. VBUS is present only when the
Pico's USB input supplies it; check the power arrangement before relying on pin 40.
On a standard 5-pin DMX connector, pin 1 is common/shield, pin 2 is data -, and pin 3
is data +. Pins 4 and 5 are unused. Three-pin XLR wiring is common but is not compliant.

Use a real twisted-pair DMX cable. Terminate the far end with 120 Ω between data + and
data -. Add 100 nF at the transceiver supply. For stage wiring, an isolated RS-485
interface is strongly recommended; a bare MAX485 does not protect the Pico or laptop
from ground differences. Fit fail-safe bias at the DMX source only if the chosen
transceiver board does not already provide it; do not scatter bias or termination
resistors along the bus.

## Install

1. Install [uv](https://docs.astral.sh/uv/) and
   [just](https://just.systems/).
2. Flash the current **Pico W** MicroPython firmware. The tooling and stubs target
   MicroPython 1.28.
3. Run `just setup`.
4. Copy `device/wifi_secrets.py.example` to `device/wifi_secrets.py` and edit it.
5. Set `WIFI_COUNTRY` and `UNIVERSE` in `device/config.py`.
6. Run `just upload`, then `just monitor`.

Useful commands:

```text
just check    # Ruff and ty, using Pico W MicroPython stubs
just clean    # delete every user file on the device
just reset
just monitor  # serial output and REPL; Ctrl-C interrupts, Ctrl-] exits
just upload
```

## Constraints and failure modes

- **Wi-Fi is 2.4 GHz only.** Use WPA2 if a WPA3-only network will not associate.
- **Broadcasts are fragile on Wi-Fi.** AP client isolation, guest networks, VLANs,
  multicast/broadcast filtering, and some mesh systems block ArtPoll or ArtDmx. Put
  the controller and Pico on the same LAN, disable client isolation, and prefer
  unicast ArtDmx after discovery.
- **Power saving adds latency and loss.** The code selects the CYW43 performance power
  mode. This raises consumption. A weak USB supply or cable can then cause resets;
  use a stable supply and keep the Pico W antenna clear of metal and wiring.
- **Roaming interrupts UDP.** Set `WIFI_BSSID` to lock the Pico to one access point if
  a mesh moves it between radios. Otherwise leave it `None`.
- **IP addresses can change.** Give the Pico a DHCP reservation. The node rebinds its
  UDP socket and reports its new address after reconnecting.
- **Universe numbering differs by application.** Art-Net Port-Address 0 is often shown
  as “Universe 1”. This project uses the wire value, 0-32767.
- **DMX continues without Art-Net.** It holds and refreshes the last valid frame.
  Startup output is all zero. Restarting the Pico therefore briefly blacks out output.
- **Payloads are validated.** Wrong protocol versions, universes, odd lengths, lengths
  outside 2-512, and truncated datagrams are ignored.
- **UART timing depends on firmware behavior.** RP2 MicroPython 1.28 holds
  `UART.sendbreak()` for 13 bit-times. At the temporary 100 kbaud setting this is
  130 µs, above DMX's 88 µs minimum; the code then holds a 12 µs mark. Do not change
  `BREAK_BAUD` above 147727.
- **One full DMX universe takes about 22.7 ms.** The requested 40 Hz refresh leaves
  little CPU time, but UART output and Wi-Fi reception are buffered. Heavy logging or
  adding work to the loop can lose UDP packets.

Art-Net uses UDP port 6454. Permit inbound and outbound UDP 6454 in the controller
computer's firewall.

## Protocol notes

The implementation follows Art-Net 4 protocol version 14. ArtPollReply is unicast after
the required random delay and advertises one continuous DMX output. ArtDmx is copied to
DMX start code 0; shorter packets produce shorter DMX frames.

Art-Net is copyright Artistic Licence and is available royalty-free. A product sold as
an Art-Net implementation should obtain its own OEM code and ESTA manufacturer code;
this personal node leaves both unassigned.

