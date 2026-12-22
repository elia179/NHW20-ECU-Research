"""Passive, checksum-aware interpretation of statically mapped shared fields."""
from native_can_checksum import CHECKSUM_LENGTHS, validate


def signed(raw, width):
    return raw - (1 << width) if raw & (1 << (width - 1)) else raw


def low_bits(payload, start, width):
    return int.from_bytes(payload[start:start + 2], 'big') & ((1 << width) - 1)


def decode(identifier, payload):
    """Return verified raw fields; reject invalid lengths/checksums.

    529 has a verified length but no configured additive validation.
    Physical interpretation of remaining fields requires separate evidence.
    """
    if identifier not in CHECKSUM_LENGTHS and identifier != 0x529:
        raise ValueError('unsupported frame identifier')
    if identifier == 0x529:
        if len(payload) != 6:
            raise ValueError('invalid length')
        return {'byte3': payload[3], 'byte3_upper2': payload[3] >> 6}
    if not validate(identifier, payload):
        raise ValueError('invalid length or checksum')
    if identifier == 0x038:
        return {'power_raw': low_bits(payload, 0, 10)}
    if identifier == 0x348:
        return {'state_raw': payload[1] >> 5, 'speed_raw': payload[2],
                'torque_raw': signed(low_bits(payload, 3, 10), 10)}
    if identifier == 0x3C8:
        return {'status': payload[0], 'request_raw': payload[1],
                'reported_raw': payload[2], 'auxiliary': payload[3]}
    if identifier == 0x039:
        return {'byte0_signed': signed(payload[0], 8), 'flags_1_to_4': (payload[1] >> 1) & 15,
                'signed9': signed(low_bits(payload, 1, 9), 9)}
    if identifier == 0x120:
        return {'byte5_low4': payload[5] & 15}
    if identifier == 0x3CA:
        return {'byte0': payload[0], 'byte1': payload[1], 'byte2': payload[2],
                'byte1_transformed': 2 * payload[1] - 64}
    return {'byte0': payload[0], 'byte1_signed': signed(payload[1], 8),
            'byte2_signed': signed(payload[2], 8), 'byte3': payload[3]}
