"""Offline observation of the event accumulator feeding ECM 520 bytes 1–2."""


def update(count, total, selector, quantity):
    """Return next count, next total and optional value offered to the serializer."""
    if not 0 <= count < 10 or not 0 <= total <= 65535:
        raise ValueError("invalid accumulator state")
    if not 0 <= quantity <= 0xffffffff:
        raise ValueError("expected an unsigned 32-bit register")
    if selector & 255:
        return count, total, None
    total = min(65535, total + (quantity >> 6))
    if count == 9:
        return 0, 0, total
    return count + 1, total, None
