"""Check poll, classification and status gates against identified images."""
from pathlib import Path
import sys
from verify_windows import checks
from can_slot_compare import REFERENCES, inspect
from v850_decoder import Image


def landmarks(name):
    if name.startswith('89663'):
        result = {pc: 'jarl 0x00019ffc, lp' for pc in (0x14e62, 0x14fc0, 0x14fda)}
        for pc in (0x14f48, 0x14f52, 0x14f5a, 0x14f62):
            result[pc] = 'ld.bu -3044[r0], r10'
        result.update({0x14f4c: 'andi 1, r10, r10', 0x14f56: 'shl 30, r10',
                       0x14f5e: 'shl 29, r10', 0x14f66: 'shl 28, r10',
                       0x14f68: 'shr 31, r10', 0x1a002: 'ld.bu -32160[r6], r10',
                       0x1a016: 'st.b r15, -8448[gp]', 0x1a02a: 'st.b r16, -8448[gp]'})
        for channel in range(4):
            pc = 0x12f54 + 14 * channel
            result[pc] = f'mov {channel}, r6'
            result[pc+2] = 'jarl 0x00014fd2, lp'
        result.update({0xd696: 'mov 0x8cd0, r5', 0x19eb8: 'ld.bu -32160[r6], r29',
                       0x1a070: 'ld.b -32164[r12], r6', 0x1a076: 'jarl 0x00014e02, lp',
                       0x1a08c: 'st.w r7, -11496[gp]', 0x1a092: 'ld.w -6096[gp], r7'})
        return result
    b = next(k for k, v in checks(name).items() if v.startswith('ld.w -1224'))
    age = 1809 if name.endswith(('47085', '47086')) else 1813
    return {b+0x6c: f'ld.b {age}[gp], r16', b+0x70: 'addi -122, r16, r0',
            b+0x8e: 'set1 7, -12370[gp]', b+0x96: 'st.h r0, -12368[gp]',
            b+0x9e: 'cmp 8, r10', b+0xc8: 'set1 0, -12370[gp]',
            b+0xd6: 'addi -369, r20, r0', b+0xe0: 'addi -737, r20, r0',
            b+0x122: 'addi -24, r11, r0'}


if __name__ == '__main__':
    for name in REFERENCES:
        image = Image(Path(sys.argv[1]) / (name + '.bin'))
        inspect(name, image.data)
        if name.startswith('89663'):
            forward = image.data[0xf2c:0xf30]
            reverse = image.data[0xf30:0xf34]
            if sorted(forward) != list(range(4)) or any(reverse[forward[i]] != i for i in range(4)):
                raise ValueError(name + " channel mapping mismatch")
        targets = landmarks(name)
        for pc, expected in targets.items():
            actual = ' '.join(image.at(pc)[1].split())
            if expected != actual:
                raise ValueError((name, hex(pc), expected, actual))
        print(name, len(targets), "passed")
