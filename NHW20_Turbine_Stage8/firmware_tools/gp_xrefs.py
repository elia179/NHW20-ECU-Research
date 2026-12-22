"""Find direct GP-relative access candidates in a V850 image (read-only).

A CFG-based search finds decoded reachable instructions. An aligned scan can
also identify candidates beyond the CFG, but data and instruction interiors
can decode as instructions; verify candidate boundaries and callers manually.
"""
import argparse
import json
from pathlib import Path
import re

from v850_decoder import Image


def references(image, offsets, cfg, include_unreached):
    nodes = cfg["nodes"]
    owners = cfg["owners"]
    pattern = re.compile(r"(?<!\d)(-?\d+)\[gp\]|\bmovea\s+(-?\d+), gp,")
    addresses = range(0, len(image.data) - 1, 2) if include_unreached else sorted(map(int, nodes))
    for address in addresses:
        key = str(address)
        if key in nodes:
            _, instruction = nodes[key]
        else:
            _, instruction = image.at(address)
        matches = pattern.findall(instruction)
        if not any(int(direct or base) in offsets for direct, base in matches):
            continue
        yield {
            "address": address,
            "reachable": key in nodes,
            "owner": owners.get(key),
            "instruction": instruction,
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    parser.add_argument("cfg", type=Path)
    parser.add_argument("offset", nargs="+", type=lambda value: int(value, 0))
    parser.add_argument("--all-aligned", action="store_true", help="Include untraversed candidate instructions")
    args = parser.parse_args()
    image = Image(args.image)
    cfg = json.loads(args.cfg.read_text())
    for ref in references(image, set(args.offset), cfg, args.all_aligned):
        owner = f'{ref["owner"]:06x}' if ref["owner"] is not None else "unknown"
        print(f'{ref["address"]:06x} owner={owner} {"reachable" if ref["reachable"] else "candidate"} {ref["instruction"]}')


if __name__ == "__main__":
    main()
