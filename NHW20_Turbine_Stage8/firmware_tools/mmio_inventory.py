"""Inventory absolute high-address memory operands in a local V850 CFG.

This identifies direct load/store/bit references, not all indirect peripheral
accesses. Addresses are unsigned 32-bit and names are deliberately omitted.
"""
import argparse
import collections
import json
from pathlib import Path
import re

DIRECT = re.compile(r"(?<!\d)(-?\d+)\[r0\]")
OPERATIONS = {"ld.b": ("read", 1), "ld.bu": ("read", 1),
              "ld.h": ("read", 2), "ld.hu": ("read", 2),
              "ld.w": ("read", 4), "st.b": ("write", 1),
              "st.h": ("write", 2), "st.w": ("write", 4),
              "tst1": ("read", 1), "set1": ("modify", 1),
              "clr1": ("modify", 1), "not1": ("modify", 1)}


def inventory(cfg):
    result = collections.defaultdict(list)
    for key, (_, instruction) in cfg['nodes'].items():
        opcode = instruction.split()[0]
        if opcode not in OPERATIONS:
            continue
        match = DIRECT.search(instruction)
        if match is None:
            continue
        address = int(match[1]) & 0xFFFFFFFF
        if address < 0xFFFF8000:
            continue
        kind, width = OPERATIONS[opcode]
        result[address].append({'pc': int(key), 'owner': cfg['owners'].get(key),
                                'access': kind, 'width': width})
    return {f'{address:08X}': sorted(refs, key=lambda ref: ref['pc'])
            for address, refs in sorted(result.items())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cfg', type=Path)
    parser.add_argument('--out', type=Path)
    args = parser.parse_args()
    result = inventory(json.loads(args.cfg.read_text()))
    if args.out:
        args.out.write_text(json.dumps(result, indent=2))
    print(f'{len(result)} addresses; {sum(map(len, result.values()))} accesses')
    for address, refs in sorted(result.items(), key=lambda item: -len(item[1]))[:15]:
        print(f'{address} {len(refs):4} accesses')


if __name__ == '__main__':
    main()
