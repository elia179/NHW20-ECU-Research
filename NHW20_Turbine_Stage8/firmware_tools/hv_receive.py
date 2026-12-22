"""Offline stages for already accepted HV receive payloads. Raw units only."""
from raw_control import signed16


def battery_fields(payload):
    """3CB intermediate halfwords in order from GP-12980 through GP-12974."""
    if len(payload) != 7:
        raise ValueError("expected seven bytes")
    return (20 * payload[0], 20 * payload[1],
            20 * int.from_bytes(payload[2:3], "big", signed=True),
            payload[3] * 128 // 100)


def battery_selection(payload, previous, hold, inhibit_negative):
    """V29 GP-9468, GP-9466 and GP-9460 before downstream corrections."""
    positive, negative, _, fraction = battery_fields(payload)
    if hold:
        return 500, 0, min(previous, 256)
    return positive, 0 if inhibit_negative else -negative, min(fraction, 256)


def current_accumulator(current, residual, count):
    """V29 31F84, raw signed 12-bit current and two signed state words."""
    if not -2048 <= current <= 2047:
        raise ValueError("current outside signed 12-bit domain")
    if not -15380 < residual < 15380 or not -200 < count < 200:
        raise ValueError("state outside normal recurrence")
    residual += int(current / 10)
    if residual >= 15380:
        count -= 1
        residual -= 15380
    elif residual <= -15380:
        count += 1
        residual += 15380
    return residual, count if abs(count) < 200 else 0


def axle_value(payload):
    """0B1 or 0B3 intermediate. Both excluded returns None."""
    if len(payload) != 6:
        raise ValueError("expected six bytes")
    values = [int.from_bytes(payload[i:i+2], "big", signed=True)
              for i, mask in ((0, 2), (2, 32)) if not payload[4] & mask]
    return sum(values) // len(values) if values else None


def axle_difference(front, rear):
    """V29 register just before the 1000-count comparison at 31B0C."""
    first, second = axle_value(front), axle_value(rear)
    if first is None or second is None:
        return 0
    return signed16(abs(signed16(first - second)))


def wheel_ceiling(candidate, previous, factor, first, second, state):
    """V29 486A8 through 4870A, after the table candidate is computed."""
    if factor < 256 and (first >= 35 or second > 5):
        candidate = min(candidate, previous + 60)
    if -2 < state < 2 and first <= 0 and second <= 0:
        return 10000
    return max(-10000, min(10000, candidate))
