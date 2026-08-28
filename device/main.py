"""Wi-Fi Art-Net to one DMX512 output."""

import gc
import random

import network
import rp2
from artnet import (
    ARTNET_PORT,
    OP_DMX,
    OP_POLL,
    dmx_data,
    opcode,
    open_socket,
    poll_reply,
    poll_targets_universe,
)
from config import UNIVERSE, WIFI_CONNECT_TIMEOUT_MS, WIFI_COUNTRY
from dmx import DmxOutput
from mp_time import sleep_ms, ticks_add, ticks_diff, ticks_ms
from wifi_secrets import WIFI_BSSID, WIFI_PASSWORD, WIFI_SSID

PERFORMANCE_POWER_MODE = 0xA11140


def connect(wlan, dmx):
    rp2.country(WIFI_COUNTRY)
    wlan.active(True)
    wlan.config(pm=PERFORMANCE_POWER_MODE)

    if WIFI_BSSID:
        wlan.connect(WIFI_SSID, WIFI_PASSWORD, bssid=WIFI_BSSID)
    else:
        wlan.connect(WIFI_SSID, WIFI_PASSWORD)

    deadline = ticks_add(ticks_ms(), WIFI_CONNECT_TIMEOUT_MS)
    while not wlan.isconnected():
        dmx.service()
        status = wlan.status()
        if status < 0 or ticks_diff(deadline, ticks_ms()) <= 0:
            wlan.disconnect()
            raise RuntimeError(f"Wi-Fi connection failed: {status}")
        sleep_ms(10)

    ip = wlan.ifconfig()[0]
    print(f"Art-Net {UNIVERSE} at {ip}:{ARTNET_PORT}")
    return ip


def run():
    dmx = DmxOutput()
    wlan = network.WLAN(network.STA_IF)
    reply_counter = 0

    while True:
        try:
            ip = connect(wlan, dmx)
            mac = wlan.config("mac")
            sock = open_socket()
            pending_poll = None

            while wlan.isconnected():
                dmx.service()

                if pending_poll and ticks_diff(ticks_ms(), pending_poll[0]) >= 0:
                    reply_counter += 1
                    reply = poll_reply(ip, mac, UNIVERSE, reply_counter)
                    sock.sendto(reply, (pending_poll[1], ARTNET_PORT))
                    pending_poll = None

                try:
                    packet, sender = sock.recvfrom(530)
                except OSError:
                    continue

                kind = opcode(packet)
                if kind == OP_DMX:
                    data = dmx_data(packet, UNIVERSE)
                    if data is not None:
                        dmx.update(data, len(data))
                elif kind == OP_POLL and poll_targets_universe(packet, UNIVERSE):
                    delay = random.getrandbits(10) % 1001
                    pending_poll = (ticks_add(ticks_ms(), delay), sender[0])

            sock.close()
        except Exception as error:  # noqa: BLE001 - reconnect after any device error.
            print(error)
            wlan.disconnect()
            gc.collect()
            for _ in range(100):
                dmx.service()
                sleep_ms(10)


run()

