#!/usr/bin/env python3
"""Read-only inventory of an exported CAN trace. No socket or bus access.

CSV columns: time_s,id,dlc,data_hex. IDs are hexadecimal without or with 0x.
The capture must describe standard Classical CAN data frames; error, remote,
extended and FD frames are outside this parser's scope. Export timestamps
relative to capture start. An identifier does not authenticate a transmitter.
"""
import argparse
import csv
import json
import math
import statistics
from collections import defaultdict
from pathlib import Path

PRIVATE = {0x6A0, 0x6A1, 0x6A2}


def inventory(lines):
    reader = csv.DictReader(lines)
    required = {"time_s", "id", "dlc", "data_hex"}
    if not reader.fieldnames or not required.issubset(reader.fieldnames):
        raise ValueError("CSV requires time_s,id,dlc,data_hex")
    samples = defaultdict(list)
    sizes = defaultdict(set)
    last = -1.0
    first = None
    for row in reader:
        try:
            t = float(row["time_s"])
            ident = int(row["id"], 16)
            dlc = int(row["dlc"])
            data = bytes.fromhex(row["data_hex"])
            if (not math.isfinite(t) or t < 0 or t < last
                    or not 0 <= ident <= 0x7FF or not 0 <= dlc <= 8
                    or len(data) != dlc):
                raise ValueError("invalid or nonmonotonic standard data frame")
        except (ValueError, TypeError) as exc:
            raise ValueError(f"line {reader.line_num}: {exc}") from exc
        first = t if first is None else first
        last = t
        samples[ident].append(t)
        sizes[ident].add(dlc)
    if first is None:
        raise ValueError("empty capture")
    messages = {}
    for ident, times in sorted(samples.items()):
        dt = [b-a for a, b in zip(times, times[1:])]
        messages[f"{ident:03X}"] = {
            "count": len(times), "dlc_values": sorted(sizes[ident]),
            "first_s": times[0], "last_s": times[-1],
            "median_gap_s": statistics.median(dt) if dt else None,
            "max_gap_s": max(dt) if dt else None,
        }
    return {
        "capture_duration_s": last-first,
        "message_count": sum(map(len, samples.values())),
        "observed_private_id_collisions": [f"{i:03X}" for i in sorted(PRIVATE & samples.keys())],
        "messages": messages,
        "note": "Observed frames only. Absence does not prove availability; "
                "bus sender identity, state-dependent frames, bus load and safe timing "
                "require further evidence."
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trace", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    with args.trace.open(encoding="utf-8", newline="") as src:
        result = inventory(src)
    raw = json.dumps(result, indent=2, allow_nan=False) + "\n"
    if args.out:
        args.out.write_text(raw, encoding="utf-8")
    else:
        print(raw, end="")


if __name__ == "__main__":
    main()
