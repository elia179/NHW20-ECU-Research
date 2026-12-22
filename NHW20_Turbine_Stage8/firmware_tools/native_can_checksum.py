"""Passive validation of the additive checksum on the shared ECM CAN frames."""

CHECKSUM_LENGTHS = {0x038: 7, 0x039: 4, 0x120: 8, 0x348: 6, 0x3C8: 5,
                    0x3CA: 5, 0x3CF: 5}


def validate(can_id, payload):
    """Return True if a supported frame has its expected length and checksum.

    Return None for identifiers outside this verified checksum configuration.
    The payload includes its final checksum byte.
    """
    length = CHECKSUM_LENGTHS.get(can_id)
    if length is None:
        return None
    if len(payload) != length:
        return False
    return ((can_id >> 8) + (can_id & 255) + length + sum(payload[:-1])) & 255 == payload[-1]
