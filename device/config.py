"""Public device configuration."""

# Art-Net Port-Address: 0-32767. Universe 1 in most lighting software is 0 here.
UNIVERSE = 0

# Pico GPIO numbers. GP0 is UART0 TX.
UART_ID = 0
TX_PIN = 0
DRIVER_ENABLE_PIN = 2

# ISO 3166-1 country code. Set this to the Pico's physical location.
WIFI_COUNTRY = "RU"

DMX_REFRESH_HZ = 40
WIFI_CONNECT_TIMEOUT_MS = 20_000
