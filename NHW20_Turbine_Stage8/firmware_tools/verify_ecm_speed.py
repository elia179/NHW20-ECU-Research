"""Check reference identity and the anchors for the documented ECM speed arithmetic."""
from pathlib import Path
import hashlib
import sys

from verify_native_can import EXPECTED
from v850_decoder import Image


def verify(directory):
    for identifier, digest in EXPECTED.items():
        image = Image(directory / (identifier + '.bin'))
        if hashlib.sha256(image.data).hexdigest() != digest:
            raise ValueError(f'Unexpected image identity: {identifier}')
        relocation = 0 if identifier.endswith('47051') else -0x12
        anchors = {
            0x18046: 'sub\tr13, r9',
            0x18052: 'and\tr12, r9',
            0x18170: 'st.w\tr9, -11536[gp]',
            0x18176: 'shl\t1, r10',
            0x18188: 'sar\t4, r10',
            0x1818e: 'mov\t0x493e00, r6',
            0x18198: 'st.h\tr10, -11202[gp]',
            0x23682: 'movea\t146, r0, r10',
            0x2368c: 'st.h\tr10, -10804[gp]',
            0x37b5e + relocation: 'ld.hu\t-17742[r5], r7',
            0x37b62 + relocation: 'mov\t12, r8',
        }
        for address, expected in anchors.items():
            _, actual = image.at(address)
            if actual != expected:
                raise ValueError(f'{identifier}: {address:#x}: {actual}')
        offset = 0x8cd0 - 17742
        if int.from_bytes(image.data[offset:offset + 2], 'little') != 100:
            raise ValueError(f'{identifier}: unexpected feedback conversion coefficient')
        print(f'{identifier}: {len(anchors)} arithmetic anchors and coefficient verified')


if __name__ == '__main__':
    verify(Path(sys.argv[1]))
