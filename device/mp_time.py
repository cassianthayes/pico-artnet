"""Typed access to MicroPython's additions to the time module."""

from time import (
    sleep_ms,  # ty: ignore[unresolved-import]
    sleep_us,  # ty: ignore[unresolved-import]
    ticks_add,  # ty: ignore[unresolved-import]
    ticks_diff,  # ty: ignore[unresolved-import]
    ticks_ms,  # ty: ignore[unresolved-import]
)

__all__ = ("sleep_ms", "sleep_us", "ticks_add", "ticks_diff", "ticks_ms")

