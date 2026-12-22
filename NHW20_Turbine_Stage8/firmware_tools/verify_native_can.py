from pathlib import Path
import hashlib
import sys

from v850_decoder import Image

EXPECTED = {
    "89663-47051": "a376c2751ce83e4030b2a57a62d5797859eb04bf8ac1257a08763215da826d37",
    "89663-47052": "35277a824b5c314c1f2c50642ec77b4f0a8e63c00ccefca4e5f5950d7c36c871",
}
ANCHORS = {
    "89663-47051": (0x654EC, 0x655A0, 0x655C6, 0x37A3A, 0x37B68, 0x37B7C, 0x650C4, 0x650DA),
    "89663-47052": (0x6545C, 0x65510, 0x65536, 0x37A28, 0x37B56, 0x37B6A, 0x65034, 0x6504A),
}
EXPECTED_INSTRUCTIONS = (
    "st.h\tr12, -10054[gp]", "st.h\tr12, -10052[gp]",
    "st.b\tr11, -7737[gp]", "ld.bu\t-7737[gp], r10",
    "st.b\tr10, -7734[gp]", "st.b\tr10, -7732[gp]",
    "movea\t-8130, gp, r7", "movea\t-8129, gp, r7",
)


def verify(directory):
    for identifier, digest in EXPECTED.items():
        image = Image(directory / f"{identifier}.bin")
        data = image.data
        if len(data) != 507904 or hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f"Reference identity mismatch: {identifier}")
        print(identifier)
        for slot, can_id, dlc, pointer in (
            (12, 0x038, 7, 0x03FF2069),
            (14, 0x348, 6, 0x03FF2078),
            (2, 0x3C8, 5, 0x03FF203D),
        ):
            id_offset = 0x1560 + 4 * slot
            record = 0x18B8 + 8 * slot
            ptr_offset = 0x1958 + 4 * slot
            actual = (int.from_bytes(data[id_offset:id_offset + 4], "little"),
                      data[record + 3], data[record + 2] & 1,
                      int.from_bytes(data[ptr_offset:ptr_offset + 4], "little"))
            if actual != (can_id, dlc, 1, pointer):
                raise ValueError(f"Unexpected CAN configuration: {actual}")
            print(f"  {can_id:03X} slot={slot} DLC={dlc} checksum=1 buffer={pointer:08X}")
        for address, expected in zip(ANCHORS[identifier], EXPECTED_INSTRUCTIONS):
            _, instruction = image.at(address)
            if instruction != expected:
                raise ValueError(f"Unexpected instruction at {address:06X}: {instruction}")
            print(f"  {address:06X}: {instruction}")


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
