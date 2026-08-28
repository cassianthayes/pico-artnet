set shell := ["sh", "-eu", "-c"]

mpremote := "uv run mpremote connect auto"

setup:
    uv sync

check: setup
    uv run ruff check device
    uv run ty check device

# Remove every user file from the Pico. This cannot be undone.
clean:
    {{mpremote}} fs rm -rv :

upload:
    test -f device/wifi_secrets.py || { echo "Copy device/wifi_secrets.py.example to device/wifi_secrets.py first."; exit 1; }
    {{mpremote}} fs cp device/artnet.py device/config.py device/dmx.py device/main.py device/mp_time.py device/wifi_secrets.py :
    {{mpremote}} reset

reset:
    {{mpremote}} reset

monitor:
    {{mpremote}} resume repl

