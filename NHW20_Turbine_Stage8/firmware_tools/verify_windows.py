"""Read-only checks for event timing and motor history."""
from pathlib import Path
import sys
from can_slot_compare import REFERENCES, inspect
from v850_decoder import Image


def checks(version):
    if version.startswith('89663'):
        result = {0x1086a: 'ld.w -1240[r0], r10', 0x1086e: 'shr 10, r10',
                  0x14e3c: 'and r26, r29', 0x14e46: 'addi -50, r29, r14',
                  0x14e54: 'and r26, r27', 0x14f9a: 'shr 10, r10'}
        for i, pc in enumerate((0x12fac, 0x12fe2, 0x1301a, 0x13052)):
            result[pc] = f'st.w r6, {-1164+4*i}[r0]'
            result[0x14f84+6*i] = f'ld.w {-1164+4*i}[r0], r10'
        return result
    a, m = {'47085': (0x15674, 0x4b80e), '47086': (0x15674, 0x4b848),
            '47123': (0x15538, 0x4ce2e), '47170': (0x144fc, 0x4bd44)}[version[-5:]]
    b = a + 0x2aa
    return {a: 'ld.w -1236[r0], r9', a+4: 'ld.w -1232[r0], r7',
            a+20: 'sar 12, r9', b: 'ld.w -1224[r0], r10',
            b+4: 'ld.w -1228[r0], r8', b+10: 'shr 12, r10',
            b+22: 'movea 350, r0, r8', b+30: 'movea 5250, r0, r8',
            m: 'movea 12800, r0, r8', m+28: 'addi 128, r12, r12',
            m+50: 'addi -128, r16, r10'}


def verify(directory):
    errors = []
    for name in REFERENCES:
        image = Image(directory / (name + ".bin"))
        inspect(name, image.data)
        landmarks = checks(name)
        for pc, expected in landmarks.items():
            actual = " ".join(image.at(pc)[1].split())
            if actual != expected:
                errors.append((name, hex(pc), expected, actual))
        print(name, len(landmarks), "checked")
    if errors:
        raise ValueError(errors)


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
