"""Offline raw-domain slices. Lookup outputs are supplied by the caller."""
from raw_control import signed16, saturate


def refresh(count, old, lookup):
    if not 0 <= count < 10:
        raise ValueError("counter outside normal cycle")
    return (0, min(lookup, signed16(old + 2))) if count == 9 else (count + 1, old)


def slew(old, target, step):
    return min(old + step, max(old - step, target))


def battery(old_pair, incoming, factor, cap):
    """Return retained state and separately capped outputs, in that order."""
    p = slew(old_pair[0], min(2100, max(0, incoming[0])), 20)
    n = slew(old_pair[1], max(-2500, min(0, incoming[1])), 20)
    return (p, n), (min(p, saturate(p * factor >> 8), cap),
                    max(n, saturate(n * factor >> 8)))


def level(previous, held, sample, filtered):
    target = sample * 64
    state = slew(previous, target, 8) if filtered else target
    reading = state >> 6
    return state, min(reading, max(reading - 7, held))


def latch(old, reading, negative):
    if reading >= 235 or negative == 0:
        return True
    if reading <= 230 and negative <= -100:
        return False
    return old


def motor(candidate, first, second, external, override):
    """Pairs in upper, lower order. Return limited value, bounds and bits 2/3."""
    a = min(first[0], second[0])
    b = max(first[1], second[1])
    hi = max(min(external[0], a), override[0])
    lo = min(max(external[1], b), override[1])
    flags = 4 * (a <= override[0]) + 8 * (b >= override[1])
    return min(hi, max(lo, candidate)), (hi, lo), flags


def fuel(base, halve, factor, selector, offset):
    """Nonnegative Q9 factor and in-range product result, before timer gating."""
    recorded = max(0, base >> int(halve))
    scaled = recorded * factor >> 9
    return recorded, scaled + (0 if selector & 255 else offset * 4)
