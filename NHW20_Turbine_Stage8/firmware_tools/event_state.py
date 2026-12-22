"""Offline observations at the polling boundary. Ages are signed byte readings."""
from event_windows import event


def poll(enabled_age, count, previous, held, valid, age, line_high, line_age, inhibited):
    if enabled_age <= 122:
        valid = False
    elif (count - previous) & 255 and held:
        valid, age, held = True, 0, 0
    elif age > 8:
        valid = False
    if not line_high:
        line_age = 0
    return count, held, valid, age, line_age, inhibited or line_age > 8


def classify(word, low, high, middle):
    sample = word >> 6
    if sample >= 369:
        low = 0
    if sample < 737:
        high = 0
    if not 369 <= sample < 737:
        middle = 0
    code = 1 if low > 122 else 2 if high > 122 else 3 if middle > 24 else 0
    return code, (low, high, middle)


def observed_event(channel, status, deadlines, now, amount, extra, ceiling):
    if not 0 <= channel < 4:
        raise ValueError("only the four observed channels are modeled")
    pending = deadlines[channel] if status & (1 << channel) else None
    return event(now, amount, extra, ceiling, pending)


def shadow(old, mapped_bit, state):
    mask = 1 << (mapped_bit & 31)
    return ((old | mask) if state == 1 else (old & ~mask)) & 255


def fuel_event(index, order, quantity, recorded, minimum, extra, period,
               status, deadlines, now):
    """Return optional interval/deadline pair and accounting input."""
    if sorted(order) != list(range(4)) or not 0 <= index < 4 or period < 0:
        raise ValueError("four-channel permutation and nonnegative period required")
    if quantity <= 0:
        return None, 0
    pair = observed_event(order[index], status, deadlines, now,
                          max(quantity, 4 * minimum), 4 * extra,
                          min(period * 2, 0x7fffffff))
    return pair, recorded
