"""Offline integer models for the NHW20 reference images."""


def signed16(value):
    return (value + 32768) % 65536 - 32768


def saturate(value):
    return max(-32768, min(32767, value))


def smooth(old, target, coefficient, *, hybrid):
    """Signed halfword inputs. HV truncates the difference before scaling."""
    if any(signed16(x) != x for x in (old, target, coefficient)):
        raise ValueError("signed halfword required")
    delta = target - old
    if hybrid:
        delta = signed16(delta)
    if delta == 0:
        return old
    magnitude = max(1, abs(delta) * 128 // max(128, coefficient))
    step = saturate(magnitude if delta > 0 else -magnitude)
    return signed16(old + step)


def sensor_outputs(value):
    """Post-selection raw pair at 23A6E and 23AE4, when stores are enabled."""
    if signed16(value) != value:
        raise ValueError("signed halfword required")
    return value >> 6, min((value + 4096) * 4, 65535) & 65535


def wheel_power(mode, demand, speed, forward_max, reverse_min, correction,
                suppress_negative, ceiling):
    """HV 475A8 with the selected lookup result supplied externally."""
    if any(signed16(x) != x for x in
           (demand, speed, forward_max, reverse_min, correction, ceiling)):
        raise ValueError("signed halfword required")
    power = 0
    if mode in (2, 6, 8):
        bounded = max(demand, reverse_min) if mode == 2 else min(demand, forward_max)
        product = bounded * speed
        quotient = abs(product) // 3057
        mechanical = saturate(-quotient if product < 0 else quotient)
        power = saturate(mechanical + correction)
        if suppress_negative:
            power = max(power, 0)
    return min(power, ceiling)


def unpack_samples(words, previous):
    """Model the 32-word branch at ECM 1443E. Keep stale channels on tag errors."""
    if len(words) != 32 or len(previous) != 32:
        raise ValueError("two 32-element sequences required")
    samples = list(previous)
    errors = []
    for channel, word in enumerate(reversed(words)):
        if not 0 <= word <= 65535:
            raise ValueError("unsigned word required")
        if word & 63 == 32 + channel:
            samples[channel] = word & 0xffc0
        else:
            errors.append(channel)
    return samples, tuple(errors)
