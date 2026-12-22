"""Read-only checks of receiver and transfer paths in hash-identified images."""
from pathlib import Path
import sys

from can_slot_compare import REFERENCES, hv_buffer_slots, inspect
from v850_decoder import Image


def verify(directory):
    for name in REFERENCES:
        image = Image(directory / (name + ".bin"))
        inspect(name, image.data)
        if name.startswith("89663"):
            shift = 0 if name.endswith("47051") else -0x90
            checks = {
                0x19a92: f"jarl 0x{0x64e0c+shift:08x}, lp",
                0x64e20 + shift: "shr 6, r7",
                0x64e34 + shift: "st.h r10, -8726[gp]",
                0x64e3c + shift: "cmp 10, r10",
                0x64e44 + shift: "movea -8112, gp, r7",
                0x64e54 + shift: "st.h r0, -8726[gp]",
                0x1a8e6: "st.h r29, -11250[gp]",
                0x1639c: "jarl 0x000164be, lp",
                0x163d6: "movea -6632, gp, r8",
                0x163e6: "jarl 0x00016652, lp",
                0x164c2: "movea -6474, gp, r29",
                0x164fc: "movea 79, r0, r10",
                0x1655e: "movea 66, r0, r10",
                0x16680: "st.h r7, -3302[r0]",
                0x1668c: "st.h r8, -3310[r0]",
                0x12ed4: "jarl 0x0001515a, lp",
                0x152bc: "ld.h -11250[gp], r29",
                0x15314: "jarl 0x00013642, lp",
            }
        else:
            rx = {slot["id"]: slot for slot in hv_buffer_slots(name, image.data)["rx"]}
            for key, span in {"03B": 5, "0B1": 6, "0B3": 6, "3CB": 7}.items():
                if rx[key]["span"] != span:
                    raise ValueError((name, key))
            base = rx["3CB"]["buffer"] - 0x03ff4000
            start = {"47085": 0x10568, "47086": 0x10568,
                     "47123": 0x115d6, "47170": 0x10598}[name[-5:]]
            first, second, result, other = (11, 15, 16, 13) if name.endswith("47123") else (12, 16, 10, 14)
            output = -12988 if start == 0x10568 else -12980
            checks = {
                start: f"ld.bu {base}[gp], r{first}",
                start + 4: f"mulhi 20, r{first}, r{result}",
                start + 8: f"ld.bu {base+1}[gp], r{second}",
                start + 12: f"mulhi 20, r{second}, r{other}",
                start + 16: f"st.h r{result}, {output}[gp]",
                start + 20: f"st.h r{other}, {output+2}[gp]",
                start + 24: f"movea {base+2}, gp, r7",
                start + 62: "shl 7, r6",
                start + 64: "movea 100, r0, r7",
                start + 72: f"st.h r10, {output+6}[gp]",
            }
            if name.endswith("47170"):
                checks.update({
                    0x31e6c: "movea 500, r0, lp",
                    0x31fa4: "addi -15380, r13, r0",
                    0x31a88: "sar 1, r15",
                    0x31ac0: "sar 1, r15",
                    0x31adc: "sub r26, r27",
                    0x486ca: "addi 60, r11, r11",
                    0x4870a: "st.h r27, -6806[gp]",
                })
        for pc, expected in checks.items():
            actual = " ".join(image.at(pc)[1].split())
            if actual != expected:
                raise ValueError((name, hex(pc), expected, actual))
        print(name, len(checks), "anchors passed")


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
