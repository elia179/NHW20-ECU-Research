"""Compare independent smoothing models with bounded offline V850 register traces."""
from pathlib import Path
from itertools import product
import sys

from can_slot_compare import REFERENCES, inspect
from raw_control import smooth
from v850_decoder import Image


HV = {
    # Filter, wheel calculation, signed division, GP input/output displacements
    "89983-47085": (0x148b4, 0x4719c, 0x14b50, -6682, -8662, -6706),
    "89983-47086": (0x148b4, 0x471ae, 0x14b50, -6682, -8662, -6706),
    "89983-47123": (0x1476c, 0x48692, 0x14a08, -6930, -8918, -6954),
    "89983-47170": (0x13730, 0x475a8, 0x139cc, -6930, -8918, -6954),
}


def trace(code, pc, divider, old, target, coefficient):
    # Only the reachable instructions of the two identified leaf calculations.
    registers = dict(r0=0, r6=old, r7=target, r8=coefficient)
    condition = 0
    resume = None
    for _ in range(80):
        size, instruction = code[pc]
        op, operands = instruction.split(None, 1)
        args = operands.split(", ")
        pc += size
        if op == "prepare":
            continue
        if op == "dispose":
            return registers["r10"]
        if op == "jarl":
            if int(args[0], 16) != divider:
                raise ValueError("unexpected divider")
            resume, pc = pc, divider
            continue
        if op == "jmp" and operands == "[lp]":
            pc = resume
            continue
        if op in ("be", "bne", "bge", "bn", "bv"):
            # Filter numerators and positive divisors guarantee no DIVH overflow.
            if {"be": condition == 0, "bne": condition != 0,
                "bge": condition >= 0, "bn": condition < 0, "bv": False}[op]:
                pc = int(operands, 16)
            continue
        first = args[0]
        source = registers[first] if first.startswith("r") else int(first, 0)
        dest = args[-1]
        if op == "mov":
            result = source
        elif op == "movea":
            result = registers[args[1]] + source
        elif op == "sxh":
            result = source & 0xffff
            if result >= 0x8000:
                result -= 0x10000
        elif op == "cmp":
            condition = registers[dest] - source
            continue
        elif op == "addi":
            condition = registers[args[1]] + source
            if dest != "r0":
                raise ValueError(instruction)
            continue
        elif op in ("add", "sub", "satadd", "satsub"):
            result = registers[dest] + (-source if op.endswith("sub") else source)
            if op.startswith("sat"):
                result = max(-2147483648, min(2147483647, result))
            condition = result
        elif op == "shl":
            result = registers[dest] << source
        elif op == "divh":
            if source < 128:
                raise ValueError("unexpected denominator")
            result = int(registers[dest] / source)
            condition = result
        else:
            raise ValueError(instruction)
        registers[dest] = result
    raise ValueError("trace exceeded bound")


def verify(directory):
    for name in REFERENCES:
        image = Image(directory / (name + ".bin"))
        inspect(name, image.data)
        if name in HV:
            start, wheel, divider, demand, speed, output = HV[name]
            anchors = {
                wheel + 12: f"ld.h\t{demand}[gp], r29",
                wheel + 0x44: f"ld.h\t{speed}[gp], r12",
                wheel + 0x4a: "mulh\tr12, r6",
                wheel + 0x4c: "movea\t3057, r0, r7",
                wheel + 0x50: f"jarl\t0x{divider:08x}, lp",
                wheel + 0xd4: f"st.h\tr10, {output}[gp]",
            }
        else:
            start, divider = 0xfe20, 0xd874
            anchors = {
                0x16418: "jarl	0x00016566, lp",
                0x1658c: "addi	94, r28, r7",
                0x16592: "jarl	0x0001443e, lp",
                0x1447a: "andi	63, r14, r16",
                0x1448c: "movea	-11332, gp, r16",
                0x14496: "andi	65472, r14, r14",
                0x1449a: "st.h	r14, 0[r10]",
                0x1c9ca: "ld.hu\t-11322[gp], r16",
                0x1ca38: "st.h\tr27, -11026[gp]",
                0x1cbb8: "ld.hu\t-11324[gp], r16",
                0x1cc90: "st.h\tr29, -11008[gp]",
                0x23a98: "st.h\tr11, -10742[gp]",
                0x23b0e: "st.h\tr11, -10868[gp]",
            }
        for address, expected in anchors.items():
            if image.at(address)[1] != expected:
                raise ValueError(f"{name} anchor mismatch at {address:#x}")
        code = {pc: image.at(pc) for base in (start, divider)
                for pc in range(base, base + 0x48, 2)}
        levels = (-32768, -20000, -128, -1, 0, 1, 128, 20000, 32767)
        coefficients = (-1, 0, 127, 128, 129, 512, 15625, 32767)
        for vector in product(levels, levels, coefficients):
            actual = trace(code, start, divider, *vector)
            expected = smooth(*vector, hybrid=name in HV)
            if actual != expected:
                raise ValueError((name, vector, actual, expected))
        print(name, len(anchors), "anchors and", len(levels)**2 * len(coefficients), "filter cases passed")


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
