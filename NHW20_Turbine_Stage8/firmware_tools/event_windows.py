"""Offline observations in raw counter units only."""
from raw_control import smooth, signed16
from limit_paths import slew

MASK = (1 << 22) - 1


def event(now_word, amount, extra, ceiling, pending_word=None):
    now = now_word >> 10
    extra_ticks = extra if pending_word is None else (pending_word >> 10) - now
    ticks = max(50, min(ceiling, (amount + extra_ticks) & MASK))
    return ticks, (now + ticks) & MASK


def ordered_delta(first, second, high):
    diff = (first - second if high else second - first) & 0xffffffff
    return (diff - (1 << 32) if diff >= (1 << 31) else diff) >> 12


def capture(old, first, second, inhibited):
    value = ((second - first) >> 12) & 65535
    return value if not inhibited and 350 <= value <= 5250 else old


def motor_history(previous, bounded, restricted, fast_a=False, fast_b=False):
    delta = signed16(bounded - previous)
    if previous >= 0:
        if delta >= 0:
            value = min(bounded, smooth(previous, 12800, 750, hybrid=True))
        else:
            value = previous - 4266 if delta < -4266 else bounded
    elif delta < 0:
        value = max(bounded, smooth(previous, -12800, 750, hybrid=True))
    else:
        step = 4266 if fast_a or fast_b else 800
        value = previous + step if delta > step else bounded
    return slew(previous, value, 128) if restricted else value
