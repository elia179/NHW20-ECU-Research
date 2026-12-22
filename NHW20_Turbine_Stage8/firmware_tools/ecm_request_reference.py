"""Offline ECM application staging for the three observed HV request fields."""


def stage_requests(power, speed, torque, hold_flags, feedback_bit, startup_override, auxiliary):
    """Return raw GP-10350, GP-10110 and GP-10112 values.

    hold_flags corresponds to bits 7, 2 and 3 of GP-7813 after update.
    feedback_bit is GP-7791 bit 0; startup_override is GP-7849 bit 2.
    auxiliary is signed GP+1686. These are raw intermediate inputs.
    """
    if not (0 <= power <= 1023 and 0 <= speed <= 255 and -512 <= torque <= 511
            and 0 <= hold_flags <= 255 and -32768 <= auxiliary <= 32767):
        raise ValueError('request field outside verified representation')
    power_raw = min(power * 16, 3648) if power >= 4 else 0
    if hold_flags & 0x8c or (feedback_bit and not startup_override and power_raw < 192 and auxiliary < 46):
        power_raw = 0
    return power_raw, min(speed * 32, 6400), torque * 32


def verify(directory):
    """Verify constants and dataflow anchors against both reference identities."""
    from can_slot_compare import inspect
    from v850_decoder import Image

    for identifier in ('89663-47051', '89663-47052'):
        image = Image(directory / (identifier + '.bin'))
        inspect(identifier, image.data)
        offsets = {-17748: 64, -17746: 3648, -17744: 6400, -17734: 192, -17732: 46}
        for displacement, expected in offsets.items():
            address = 0x8cd0 + displacement
            actual = int.from_bytes(image.data[address:address + 2], 'little', signed=True)
            if actual != expected:
                raise ValueError(f'{identifier}: {address:#x}: {actual}')
        anchors = {
            0x37a6c: 'shl\t4, r10',
            0x37a7a: 'ld.h\t-17748[r5], r11',
            0x37a86: 'ld.h\t-17746[r5], r16',
            0x37ac4: 'st.h\tr9, -10350[gp]',
            0x37ae0: 'st.h\tr12, -10110[gp]',
            0x37aea: 'st.h\tr16, -10112[gp]',
        }
        relocation = 0 if identifier.endswith('47051') else -0x12
        for address, expected in anchors.items():
            _, actual = image.at(address + relocation)
            if actual != expected:
                raise ValueError(f'{identifier}: {address + relocation:#x}: {actual}')
        print(f'{identifier}: five request constants and six dataflow anchors verified')


if __name__ == '__main__':
    from pathlib import Path
    import sys
    verify(Path(sys.argv[1]))
