# Cross-variant CAN slot inventory and further message dataflow

The six SHA-verified images expose concurrent ECM and hybrid ECU configuration for the following eight classic CAN messages. The ECM record supplies the DLC and additive checksum enable. The HV identifier lists are identical for the four references despite relocation of the RX table in 47123. These entries are static configuration evidence, not proof of actual transmission cadence or availability in all operating modes.

| Identifier | Direction | HV relative slot | ECM relative slot | DLC | Additive check |
|---|---|---:|---:|---:|---|
| 038 | HV → ECM | TX 0 | RX 0 | 7 | Yes |
| 039 | ECM → HV | RX 1 | TX 1 | 4 | Yes |
| 120 | HV → ECM | TX 3 | RX 1 | 8 | Yes |
| 348 | HV → ECM | TX 5 | RX 2 | 6 | Yes |
| 3C8 | ECM → HV | RX 7 | TX 2 | 5 | Yes |
| 3CA | HV → ECM | TX 6 | RX 3 | 5 | Yes |
| 3CF | ECM → HV | RX 11 | TX 3 | 5 | Yes |
| 529 | HV → ECM | TX 10 | RX 4 | 6 | No |

ECM TX table is at 0x1560 (12 entries), RX at 0x1590 (8). HV TX is 0x8C8 (16 entries); RX is 0x10A0 in 47085, 47086 and 47170 and 0x10C4 in 47123 (16 entries). The ECM slot numbering used internally concatenates the TX and RX lists, so RX 0 maps to internal index 12. `can_slot_compare.py` verifies all six hashes, extracts slot IDs and ECM configuration and tests within-family equality.

## Additive checksum

ECM 47051/47052 TX routine 0x1DCAC (specifically 0x1DD14–0x1DD52) and RX routine 0x1DD78 (0x1DDE2–0x1DE2A) sum the four bytes of the frame identifier, DLC, and payload preceding the final byte, then compare or store the low byte. For standard 11-bit identifiers, only the lower two identifier bytes may be nonzero. The seven checksum-enabled shared identifiers listed above use this rule. The passive validator `native_can_checksum.py` checks exact configured lengths and the checksum and returns an unknown result for other identifiers. It makes no claim about sender authentication or live network behavior. Synthetic test vectors, all single-bit payload mutations for the seven frame lengths, wrong lengths and unknown identifiers passed in `test_native_can.py`.

## Additional ECM-side application dataflow (47051 and 47052)

The following fields extend the three-message investigation. The evidence supports byte layout and local transformations. Physical meaning and complete sender/receiver interpretation remain open until corroborated evidence is obtained.

| ID | Byte/field | ECM staging | 47051 anchor | 47052 anchor | Observed transformation |
|---|---|---|---|---|---|
| 039 | 0 | GP−7733 | 0x64F16 | 0x64E86 | byte loaded by TX routine; source GP−10868 capped at 203 and scaled by helper before storing at 0x37B9A/0x37B88 |
| 039 | 1–2 low 9 bits | GP−7729 | 0x64FAC | 0x64F1C | 9-bit serialization mask 0x1FF; source conversion clamps nonnegative input and caps output at 255 |
| 3CF | 1 | GP−7730 | 0x6521A | 0x6518A | source arithmetic bounded to signed byte at 0x37BD0–0x37BEA; signed representation candidate |
| 3CF | 2 | GP−7731 | 0x65230 | 0x651A0 | source GP−10742 capped at 203 then converted by helper 0xFBE8 in 47051 |
| 3CA | 0 | GP−7850 | 0x655F6 | 0x65566 | bit 4 tested at 0x37D32/0x37D20 |
| 3CA | 1 | GP−7735 | 0x65610 | 0x65580 | doubled then offset by −64, stored at GP−10150 (0x37B38/0x37B26) |
| 3CA | 2 | GP−8396 | 0x6562A | 0x6559A | byte reader at 0x1BEB4 |
| 120 | 5 low nibble | GP−7738 | 0x65660 | 0x655D0 | mask 0x0F, shift zero; value 0 and 2 tested separately in 0x379D0/0x379BE |
| 529 | 3 | GP−7152 | 0x6568E | 0x655FE | raw byte subsequently read by 0x4DDAE/0x4DD9C and 0x602CA/0x6023A |

For 039, byte 1 bits 1–4 are independently packed from GP−10830 bit 0, GP−7845 bits 2 and 3, and GP−10397 bit 2. Masked serialization preserves these bits while inserting the low nine-bit field. Confidence high for raw routing and medium for transformations; physical units unresolved. For 3CF, bytes 0 and 3 contain multiple bitfields and remain partially mapped. Verify on both branches before assigning any state semantics.

Reproduction from the firmware tools directory:

```powershell
python can_slot_compare.py ../../private_firmware
python -m unittest -v test_native_can
```

Use the expanded ECM CFG and `gp_xrefs.py` to follow the staging offsets. No CAN traffic is transmitted by the tools.

## HV buffer relocation (all four references)

| HV reference | TX pointer table | RX pointer table | First TX buffer | First RX buffer |
|---|---|---|---|---|
| 47085 | 0xFD4 | 0x1018 | 0x03FF39D8 | 0x03FF3A34 |
| 47086 | 0xFD4 | 0x1018 | 0x03FF39DA | 0x03FF3A36 |
| 47123 | 0xFF4 | 0x1038 | 0x03FF3928 | 0x03FF3984 |
| 47170 | 0xFD4 | 0x1018 | 0x03FF38CE | 0x03FF392A |

Read 16 little-endian words at each table address. Adjacent pointer differences are identical across all four variants: TX 7,7,3,8,8,6,5,8,3,4,6,4,4,3,7 and RX 8,4,5,6,6,7,4,5,8,7,5,5,4,7,3. These are buffer allocation spans, consistent with all eight shared ECM frame lengths (each lies before the last slot). V29 serializer 0xF728 references the 120 buffer at 0xFA6A, the 3CA buffer at 0xF93E and the 529 buffer at 0xFCE8 onward. Decoder 0x10420 references 039 at 0x10438 and 3CF at 0x104CA. Thus both controllers' relevant application entry points are identified. The last slot length is not inferred from unrelated following words.

## HV V29 receive and transmit field cross-check

| ID | Raw field | HV V29 application evidence | ECM correspondence |
|---|---|---|---|
| 039 | byte 0 | 0x10438–0x10444 copies to GP−13002 | GP−7733 |
| 039 | byte 1 bits 1–4 | 0x10448–0x10484 copies selected bits into GP−13233, same bit positions | Four ECM flags mapped above |
| 039 | low nine bits of bytes 1–2 | 0x10488–0x104AE uses 0x1FF mask and width 9, then doubles decoded raw value into GP−13000 | ECM GP−7729 with nine-bit packing |
| 3CF | bytes 0,1,2,3 | 0x104CA–0x104EE copies first three to GP−13232, GP−12998, GP−12997; byte 3 to GP−13231 at 0x1050A/0x10524 | ECM flag byte, GP−7730, GP−7731, flag byte |
| 120 | bytes 0–4 | 0xFA60–0xFA82 stages GP−12876 through GP−12873 and GP−13184 | ECM receiver semantics unresolved |
| 120 | byte 5 low nibble | 0xFAD2–0xFAE6 serializes GP−12878 with mask 0x0F | ECM GP−7738 |
| 3CA | bytes 0–3 | 0xF93A–0xF966 copies GP−13187, GP−12884, GP−11660, GP−13186; byte 0 bit 5 overwritten from GP−12457 bit 0 | ECM accepts bytes 0–2 |
| 529 | byte 3 upper two bits | 0xFEAC–0xFEC2 inserts GP−11384 using mask 0xC0 and right-aligned shift 6 | ECM receives complete byte into GP−7152 |

The raw routes support further semantic analysis. In particular 120 byte 5 contains independent high and low nibble fields, and 529 byte 3 may contain multiple independent flags; assigning the whole byte a physical quantity would be premature. 039's nine-bit field has a signed extraction candidate in the HV; follow helper 0xEC1C and consumers before assigning signedness and units.

## HV semantic consumer evidence

The 039 byte 0 is consumed as signed by HV 0x376A4 and copied at 0x376AC to GP−8416. This is the same temperature-like quantity used in the starting-completion lookup at 0x4D8C2–0x4D8DE and 30 other direct application references, including torque and power calculations. The ECM sender loads GP−10868, limits it above 203, multiplies by a signed calibration coefficient and arithmetic-shifts by four via 0xFBE8 before sending. The specific physical sensor and scaling remain to be verified; the link to start-threshold selection is high-confidence.

The 039 nine-bit field is explicitly signed in HV helper 0xEC1C: ROM mask table at 0x1114 contains masks for widths zero through nine. The helper uses the width-derived sign bit and extends the masked value at 0xECA4–0xECAE. HV doubles the result at 0x104AC and stages it at GP−9358 (0x32C86), then serializes that signed word in a separate diagnostic snapshot at 0x22688–0x22698. The physical units remain unresolved. The 3CF bytes 1 and 2 are read as signed at 0x32CBA and 0x32CBE into GP−9348 and GP−9360 respectively. The former feeds 0x33ABA and 0x3D314; the latter is used by the running torque calculation at 0x4ADA2. The transport code therefore preserves relevant signed semantics even in the absence of an assigned sensor unit.
