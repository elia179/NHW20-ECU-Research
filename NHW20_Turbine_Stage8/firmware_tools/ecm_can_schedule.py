"""Read-only evidence for ECM communication scheduler invocation counts."""
from pathlib import Path
import sys

from can_slot_compare import inspect

SHARED_TX = {0x039: 8, 0x3C8: 64, 0x3CF: 128}
SHARED_RX = {0x038: 664, 0x120: 742, 0x348: 986, 0x3CA: 1563, 0x529: 10352}


def periodic_due(periods, tick):
    """Offline ideal recurring expiries, assuming simultaneous initial arming.

    This is in scheduler invocations. It has no transport or hardware interface.
    """
    if tick <= 0 or any(period <= 0 for period in periods.values()):
        raise ValueError('positive invocation and period required')
    return tuple(identifier for identifier, period in periods.items() if tick % period == 0)


def verify(directory):
    from v850_decoder import Image

    for identifier in ('89663-47051', '89663-47052'):
        image = Image(directory / (identifier + '.bin'))
        slots = inspect(identifier, image.data)
        for direction, expected, start in [('tx', SHARED_TX, 0), ('rx', SHARED_RX, 12)]:
            for slot in slots[direction]:
                can_id = int(slot['id'], 16)
                if can_id not in expected:
                    continue
                offset = 0x18b8 + 8 * (start + slot['index'])
                actual = int.from_bytes(image.data[offset:offset + 2], 'little')
                if actual != expected[can_id]:
                    raise ValueError(f'{identifier}: {can_id:#x}: {actual}')
        relocation = 0 if identifier.endswith('47051') else -0x90
        anchors = {
            0x10abc: 'jarl\t0x0001090a, lp',
            0x10920: 'jarl\t0x0001db40, lp',
            0x1db44: 'jarl\t0x0001dbd4, lp',
            0x1dc7e: f'jarl\t0x{0x66266 + relocation:08x}, lp',
            0x66296 + relocation: 'st.h\tr14, -8720[gp]',
            0x662ce + relocation: 'st.b\tr29, -8187[r15]',
            0x662d8 + relocation: 'st.h\tr13, 0[r28]',
            0x663c0 + relocation: 'st.h\tr10, -8718[gp]',
            0x6643c + relocation: 'st.b\tr16, 0[r12]',
        }
        for offset, expected in anchors.items():
            _, actual = image.at(offset)
            if actual != expected:
                raise ValueError(f'{identifier}: {offset:#x}: {actual}')
        print(f'{identifier}: eight shared slot intervals and nine scheduler anchors verified')


if __name__ == '__main__':
    verify(Path(sys.argv[1]))
