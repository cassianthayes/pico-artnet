"""The small Art-Net subset used by this node."""

import socket

ARTNET_ID = b"Art-Net\x00"
ARTNET_PORT = 6454
OP_POLL = 0x2000
OP_POLL_REPLY = 0x2100
OP_DMX = 0x5000
PROTOCOL_VERSION = 14


def opcode(packet):
    if len(packet) < 10 or packet[:8] != ARTNET_ID:
        return None
    return packet[8] | packet[9] << 8


def dmx_data(packet, universe):
    """Return an ArtDmx payload for this universe, or None if it is invalid."""
    if len(packet) < 18 or opcode(packet) != OP_DMX:
        return None
    if (packet[10] << 8 | packet[11]) < PROTOCOL_VERSION:
        return None
    if (packet[14] | packet[15] << 8) != universe:
        return None

    length = packet[16] << 8 | packet[17]
    if length < 2 or length > 512 or length & 1 or len(packet) < 18 + length:
        return None
    return memoryview(packet)[18 : 18 + length]


def poll_targets_universe(packet, universe):
    """Apply ArtPoll targeted mode. Missing optional fields are zero."""
    if len(packet) < 14 or opcode(packet) != OP_POLL:
        return False
    if not packet[12] & 0x20:
        return True

    top = (packet[14] << 8 | packet[15]) if len(packet) >= 16 else 0
    bottom = (packet[16] << 8 | packet[17]) if len(packet) >= 18 else 0
    return bottom <= universe <= top


def poll_reply(ip, mac, universe, counter):
    """Build one ArtPollReply describing one DMX output."""
    reply = bytearray(239)
    reply[:10] = ARTNET_ID + bytes((OP_POLL_REPLY & 0xFF, OP_POLL_REPLY >> 8))
    reply[10:14] = bytes(int(part) for part in ip.split("."))
    reply[14:16] = bytes((ARTNET_PORT & 0xFF, ARTNET_PORT >> 8))
    reply[16:18] = b"\x00\x01"
    reply[18] = universe >> 8
    reply[19] = universe >> 4 & 0x0F
    reply[23] = 0xC0  # Normal indicators; address authority unknown.
    _text(reply, 26, 18, "DMX Output")
    _text(reply, 44, 64, "Pico W Art-Net DMX")
    _text(reply, 108, 64, f"#0001 [{counter % 10_000:04d}] OK")
    reply[172:174] = b"\x00\x01"
    reply[174] = 0x80  # Port 1 can output Art-Net as DMX512.
    reply[182] = 0x80  # Data is being output.
    reply[190] = universe & 0x0F
    reply[200] = 0x00  # StNode.
    reply[201:207] = mac
    reply[207:211] = reply[10:14]
    reply[211] = 1
    reply[212] = 0x0E  # Art-Net 4 addressing, DHCP capable and active.
    reply[213] = 0xE0  # RDM off, continuous output, no discovery.
    reply[227] = 40
    return reply


def open_socket():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind(("0.0.0.0", ARTNET_PORT))
    sock.setblocking(False)
    return sock


def _text(buffer, offset, size, value):
    encoded = value.encode()[: size - 1]
    buffer[offset : offset + len(encoded)] = encoded

