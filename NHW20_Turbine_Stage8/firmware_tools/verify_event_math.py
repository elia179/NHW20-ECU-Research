"""Bounded instruction comparison. Inputs replace all peripheral reads."""
from itertools import product
from pathlib import Path
import sys
from event_windows import capture, event


def execute(code, start, end, inputs, blocked=False):
    regs = dict(inputs, r0=0)
    pc = start
    flag = 0
    for _ in range(32):
        if pc == end:
            return regs
        size, text = code[pc]
        op, operands = text.split(None, 1)
        args = operands.split(", ")
        pc += size
        if op in ("bp", "bl", "bh", "bne", "br"):
            if {"bp": flag >= 0, "bl": flag < 0, "bh": flag > 0,
                    "bne": flag != 0, "br": True}[op]:
                pc = int(operands, 0)
            continue
        if op == "tst1" and args[0] == "0":
            flag = int(blocked)
            continue
        if op == "st.h":
            regs["held"] = regs[args[0]] & 65535
            continue
        src, dst = args[0], args[-1]
        a = regs[src] if src.startswith("r") else int(src, 0)
        b = regs.get(dst, 0)
        if op == "cmp":
            flag = b - a
            continue
        if op == "mov":
            result = a
        elif op in ("addi", "movea"):
            result = regs[args[1]] + a
        elif op == "sub":
            result = b - a
        elif op == "add":
            result = b + a
        elif op == "and":
            result = b & a
        elif op == "shr":
            result = b >> a
        elif op == "zxh":
            result = a & 65535
        else:
            raise ValueError((hex(pc-size), text))
        regs[dst] = result & 0xffffffff
        if op in ("sub", "addi"):
            flag = regs[dst] - (1 << 32) if regs[dst] >= 1 << 31 else regs[dst]
    raise ValueError("outside bounded slice")


def compare(image, name):
    ecm = name.startswith("89663")
    if ecm:
        start, end = 0x14e2e, 0x14e56
        vectors = product((0, 100, 4194299), (0, 1, 49, 50, 51, 4194303),
                          (0, 7), (10, 50, 1024, 4194303), (None, 0, 90, 4194303))
    else:
        from verify_windows import checks
        base = next(k for k, v in checks(name).items() if v.startswith("ld.w -1224["))
        start, end = base+8, base+42
        vectors = product((0, 17, 0xfffffffe), (0, 349, 350, 351, 5249, 5250,
                          5251, 65535, 65886, 1048575), (0, 1, 4095), (False, True))
    code = {pc: image.at(pc) for pc in range(start, end, 2)}
    for count, vec in enumerate(vectors, 1):
        if ecm:
            now, amount, extra, ceiling, pending = vec
            regs = dict(r29=amount, r23=extra, r25=now, r27=ceiling, r26=4194303,
                        r10=pending)
            # Skip the readback call when supplying its result directly.
            out = execute(code, start if pending is None else 0x14e38, end, regs)
            actual = out["r29"], out["r27"]
            expected = event(now << 10, amount, extra, ceiling,
                             None if pending is None else pending << 10)
        else:
            first, ticks, low, blocked = vec
            second = (first + (ticks << 12) + low) & 0xffffffff
            actual = execute(code, start, end, dict(r8=first, r10=second, held=91),
                             blocked)["held"]
            expected = capture(91, first, second, blocked)
        if actual != expected:
            raise ValueError((name, vec, actual, expected))
    return count


if __name__ == "__main__":
    from v850_decoder import Image
    from can_slot_compare import REFERENCES, inspect
    for name in REFERENCES:
        image = Image(Path(sys.argv[1]) / (name + ".bin"))
        inspect(name, image.data)
        print(name, compare(image, name), "comparisons passed")
