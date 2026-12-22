# Battery candidates, wheel feedback and ECM transfer ownership

STATIC evidence uses image offsets and decimal GP displacements. The six image digests are in can_slot_compare.py. HV application paths below refer to 89983-47170. ECM offsets use 89663-47051 except where specified. The models take already accepted payloads or internal state. They do not model bus integrity, eligibility or timing.

## Battery path

| HV image | 3CB first load | GP buffer | First two destination halfwords |
|---|---|---|---|
| 47085 | 0x10568 | −1431 | −12988, −12986 |
| 47086 | 0x10568 | −1429 | −12988, −12986 |
| 47123 | 0x115D6 | −1607 | −12980, −12978 |
| 47170 | 0x10598 | −1697 | −12980, −12978 |

The first two unsigned bytes each scale by 20. The third is read via a helper and sign extended before scaling by 20. Byte 3 independently contributes floor(byte × 128 / 100). A community table suggests a two-byte state of charge at this position. The observed receiver uses separate quantities. A half-percent byte would yield a 256-count full scale, consistent with the clamp in 0x31E16. Physical units and peer identity need stock correlation. [Prius CAN message identification table, 3CB](https://attachments.priuschat.com/attachment-files/2017/04/122811_PriusCodes.pdf#page=1)

- 0x31C4E calls 0x31E3A and 0x31E5E. GP−7602 bit 5 substitutes 500 for the positive candidate, zeros the negative candidate and retains the previous fraction subject to the 256 cap. GP−7601 bit 0 also zeros the negative candidate. Otherwise the second scaled quantity is negated. Results reach GP−9468, −9466 and −9460.
- 0x34A5A/0x34A5E invoke 0x43742 and 0x437C6. Each adds a correction and bounds the result (0…2100 and −2500…0 respectively) before two more helpers produce GP−7308 and −7306. These enter the signed arbitration at 0x46750. The 3CB inputs also reach motor packet processing at 0x15250/0x15254. This supports a pair of opposed energy limits. The conversion from raw counts to current or power remains open.
- 03B begins at GP−1738. 0x1050E–0x10552 supply width 12 and mask 4095 to the signed reader, producing GP−12984. In 0x31F84, truncating that value divided by ten feeds residual GP−9450. Crossing +15380 reduces count GP−9448 by one and crossing −15380 increases it by one, retaining the remainder. Count resets at either ±200. The sign and integration support a current-related interpretation. This small counter alone does not establish a complete SOC estimator.

## Wheel feedback and braking dependencies

0B1 and 0B3 are six-byte slots at GP−1733 and −1727. At 0x10822–0x10876 the receiver uses 0xE6BE to assemble the first four bytes of each into big-endian pairs. 0x31852 and 0x318C2 stage the pairs at GP−9498/−9496 and −9494/−9492. The signed path at 0x31A6C uses byte 4 bits 1 and 5 to exclude the first and second words respectively. With neither excluded, it takes the arithmetic mean rounded down. Excluding both on either axle forces the difference to zero. The signed halfword absolute difference selects bins at 1000, 1330, 1670, 2000, 2500, 3000 and 3500, stored at GP−9484. The most negative halfword has an exceptional absolute value and the model stops before bin selection. The same four inputs are read at 0x3EEBE–0x3EECA. Axle labels remain candidates.

The wheel demand cap GP−6806 comes from 0x48582. At 0x486A8 a factor GP−6812 below 256 plus either GP−6758 ≥ 35 or GP−6760 > 5 limits the rise to 60 counts per invocation. After saturation at ±10000, a signed GP−6813 between −1 and 1 inclusive and both other terms nonpositive select 10000. 0x47678 applies the ceiling. This establishes one limit path. Regenerative torque allocation and the friction handoff still need independent linkage.

## ECM acquisition and timed output candidates

Task index 4 at 0x16334 selects 0x164BE or 0x16504 based on GP−6294 bit 6 and branch eligibility. The builders return 79 and 66 respectively and use GP−6474. The corresponding receive areas are GP−6632 and −6764. At 0x16652 the transfer helper appends a halfword, loads low address halves into peripheral locations 0xFFFFF31A and 0xFFFFF312 and sets distinct counts (length plus one and length). This links the 79-word path to the [tagged sample decoder](raw-control.md) at receive offset 94. Exact device and pin assignments remain unknown.

The 0x1A82E path stores a magnitude at GP−11250 and its complement at GP−11102. Values below 20 map to zero and those at least 1802 map to 2048 after signed magnitude handling. 0x1515A uses this value for bounded timer arithmetic, including 0x152BC–0x152D0. Its bidirectional sign handling makes an injector assignment premature.

## Fuel consumption candidate

The community table lists 520 as a possible injection quantity. Both ECM images configure TX slot 5 with length three and buffer GP−8113. At 0x19F74 and 0x1A098, two event paths invoke 0x19A86. The second takes its quantity from GP−6096, written at 0x1A100. Both callers also reach the timer calculation at 0x14E02, which accounts for an existing channel time or an extra offset and applies a 22-bit mask. [Community 520 interpretation](https://attachments.priuschat.com/attachment-files/2017/04/122811_PriusCodes.pdf#page=1)

0x19A92 calls 0x64E0C / 0x64D7C. Only selector low byte zero advances GP−6952. Each eligible quantity is shifted right six before addition to GP−8726 with saturation at 65535. On the tenth event the routine offers that halfword to the serializer at GP−8112 and clears the sum. The helper at 0x66BBA stores high byte first on its update path. Ten eligible events need not yield an observed transmission. Actual fuel volume, channel wiring, cutoff logic and pulse duration remain unverified.

## Reproduction and limits

Run from the firmware tools directory with private reference images and the rebuilt decoder.

    python verify_receive_paths.py ../../private_firmware
    python -m unittest discover

The verifier checks 83 selected instruction anchors, four HV slot spans per image and all six identities. The 27 host tests include synthetic accumulator, exclusion, limit and saturation cases. These checks cover selected static sites and algorithm boundaries. Recorded traces, full instruction equivalence and physical channel assignments remain outstanding. Next inspect GP−6096 producers, the two signed battery correction chains and the wheel consumers near 0x3EEBA.
