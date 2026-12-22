"""Check instruction landmarks on locally supplied, identified images."""
from pathlib import Path
import sys
from can_slot_compare import REFERENCES, inspect
from v850_decoder import Image

HV = {
    '47085': (0x4350c, 0x43862, 0x43906, 0x4c2d8, 248),
    '47086': (0x4350c, 0x43862, 0x43906, 0x4c312, 248),
    '47123': (0x44938, 0x44cb8, 0x44d5c, 0x4d91e, 0),
    '47170': (0x4384e, 0x43bce, 0x43c72, 0x4c834, 0),
}


def landmarks(version):
    if version in HV:
        p, n, f, m, d = HV[version]
        return {
            p+14: "addi -20, r10, lp",
            p+38: f"st.h r28, {d-7292}[gp]",
            n+12: "addi -20, r10, lp",
            n+36: f"st.h r29, {d-7290}[gp]",
            f+126: f"st.h r26, {d-7288}[gp]",
            m+190: f"st.h r28, {d-6376}[gp]",
            m+194: f"st.h r29, {d-6374}[gp]",
        }
    d = 0 if version == '47051' else -18
    return {
        0x1a0dc: f"jarl 0x{0x3a4a6+d:08x}, lp",
        0x1a0e6: f"jarl 0x{0x3a34e+d:08x}, lp",
        0x1a0f8: "sar 1, r6",
        0x1a100: "st.w r6, -6096[gp]",
        0x1a108: "jarl 0x0000fd30, lp",
        0x1a112: "ld.h -11132[gp], r16",
    }


def verify(directory):
    errors = []
    for name in REFERENCES:
        image = Image(directory / (name + ".bin"))
        inspect(name, image.data)
        checks = landmarks(name.split("-")[1])
        for pc, expected in checks.items():
            actual = " ".join(image.at(pc)[1].split())
            if actual != expected:
                errors.append((name, hex(pc), expected, actual))
        print(name, len(checks), "checked")
    if errors:
        raise ValueError(errors)


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
