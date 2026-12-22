"""Read-only cross-reference of verified ECM and HV CAN slot tables."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

REFERENCES = {
    '89663-47051': ('a376c2751ce83e4030b2a57a62d5797859eb04bf8ac1257a08763215da826d37', 0x1560, 12, 0x1590, 8),
    '89663-47052': ('35277a824b5c314c1f2c50642ec77b4f0a8e63c00ccefca4e5f5950d7c36c871', 0x1560, 12, 0x1590, 8),
    '89983-47085': ('f8b334f55ce6c5949ce22eb50ff1dc86ba61746c83fc4780c0716de5388119f6', 0x8c8, 16, 0x10a0, 16),
    '89983-47086': ('3feeb3916703dd7254192a3668c16a7b4835081cba52a8afa5aaf504a78cae06', 0x8c8, 16, 0x10a0, 16),
    '89983-47123': ('fc402104fe0c7d8eaf17a7690fe35bea17ec753142f2ec73b62c43a16725ea20', 0x8c8, 16, 0x10c4, 16),
    '89983-47170': ('cf973c9caf1bbdb13a04fd9f6235e3d807af0c33e1d48f69f78c596e94512017', 0x8c8, 16, 0x10a0, 16),
}


def inspect(identifier, data):
    digest, tx, tx_count, rx, rx_count = REFERENCES[identifier]
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f'Unexpected image identity: {identifier}')
    result = {}
    for direction, base, count, start in [('tx', tx, tx_count, 0), ('rx', rx, rx_count, tx_count)]:
        slots = []
        for index in range(count):
            can_id = struct.unpack_from('<I', data, base + 4 * index)[0]
            if can_id > 0x7ff:
                raise ValueError(f'Unexpected standard identifier at slot {index}')
            slot = {'id': f'{can_id:03X}', 'index': index}
            if identifier.startswith('89663'):
                record = 0x18b8 + 8 * (start + index)
                slot.update(dlc=data[record + 3], checksum=bool(data[record + 2] & 1))
                if slot['dlc'] > 8:
                    raise ValueError('Invalid classical CAN DLC')
            slots.append(slot)
        result[direction] = slots
    return result


def paired_slots(ecm, hv):
    return {f'{source}_to_{destination}': sorted({x['id'] for x in src['tx']} & {x['id'] for x in dst['rx']})
            for source, destination, src, dst in [('ecm', 'hv', ecm, hv), ('hv', 'ecm', hv, ecm)]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    args = parser.parse_args()
    results = {identifier: inspect(identifier, (args.directory / f'{identifier}.bin').read_bytes())
               for identifier in REFERENCES}
    for prefix in ('89663', '89983'):
        members = [result for identifier, result in results.items() if identifier.startswith(prefix)]
        if any(member != members[0] for member in members[1:]):
            raise ValueError(f'Variant slot mismatch: {prefix}')
    print(json.dumps({'controllers': results, 'shared': paired_slots(results['89663-47051'], results['89983-47170'])}, indent=2))


if __name__ == '__main__':
    main()
