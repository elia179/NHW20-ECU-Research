"""Independent offline arithmetic for the ECM six-sample speed path.

Inputs are raw timer counts, as physical clock and event geometry are not qualified.
"""

TIMER_MASK = (1 << 22) - 1


def elapsed_ticks(previous, current):
    if not 0 <= previous <= TIMER_MASK or not 0 <= current <= TIMER_MASK:
        raise ValueError('timestamp must fit 22 bits')
    return (current - previous) & TIMER_MASK


def reciprocal_speed(samples):
    """Complete-window result, as an unsigned 16-bit stored value."""
    if len(samples) != 6 or any(not 0 <= sample <= TIMER_MASK for sample in samples):
        raise ValueError('six 22-bit periods required')
    divisor = min(2 * sum(samples), 0x7FFFF) // 16
    return min(4_800_000 // divisor, 65535) if divisor else 65535


def speed_state(previous_state, phase, timed_out, reciprocal):
    """Return next state and raw halfword reported by the application selector."""
    if previous_state not in (0, 1, 2) or not -128 <= phase <= 127 or not 0 <= reciprocal <= 65535:
        raise ValueError('invalid selector input')
    state = 2 if phase >= 0 else max(previous_state, 1)
    if timed_out:
        state = 0
    return state, (0, 146, reciprocal)[state]


def feedback_byte(raw):
    """Compute 3C8 byte 2 for the nonnegative signed-halfword domain."""
    if not 0 <= raw <= 32767:
        raise ValueError('nonnegative signed-halfword input required')
    return min(raw, 10444) * 100 // 4096
