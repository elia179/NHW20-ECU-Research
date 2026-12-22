# ECM CAN scheduler and request processing

## Scheduler evidence (ECM 47051/47052)

OS task index 1 at 0x10AA8 invokes 0x1090A, which invokes 0x1DB40, then 0x1DBD4. The direct call at 0x1DC7E reaches 0x66266 (47051) or 0x661D6 (47052) each invocation. The task advances GP−11370 by one; it also has phase-specific extra work. Scheduler processing returns immediately if GP−8372 is zero.

The TX group at GP−8720 counts down by one per enabled scheduler invocation. When it reaches zero, the TX deadlines at GP−10948 are reduced by the previous group interval. A slot reaching zero enters the due list (GP−8187) and its deadline is reloaded from the first configuration halfword of its eight-byte record. The next group interval is the minimum remaining nonzero deadline. RX group GP−8718 and per-slot deadlines GP−10924 use similar countdowns. The RX expiry branch sets bit 1 in the slot state byte and conditionally queues a callback. Accepted reception invokes 0x6608A to update the deadline. The receive path includes checksum checking and state-dependent handling. Configured values below are counts of enabled scheduler invocations, subject to initial arming, modes and receive refreshes.

| Identifier | Direction | Interval or deadline (invocations) |
|---|---|---:|
| 039 | TX | 8 |
| 3C8 | TX | 64 |
| 3CF | TX | 128 |
| 038 | RX | 664 |
| 120 | RX | 742 |
| 348 | RX | 986 |
| 3CA | RX | 1563 |
| 529 | RX | 10352 |

Both hashes and all eight counts were checked using `ecm_can_schedule.py`. Nine scheduler anchors also match including the relocated routine. These values establish relative scheduling; actual task period, mode gating, bus arbitration, transport latency and the physical meaning of every expiry bit require further validation. The offline periodic expiry model assumes simultaneous arming and continuously enabled scheduling. It does not emit frames.

## Incoming power, speed and torque conversion

ECM routine 0x379D0 consumes the HV fields, including shift/status nibble from 120 and the 348 high state bits. The following specific arithmetic anchors in 47051 are relocated by −0x12 in 47052. Five ROM quantities were checked independently in both images.

| Raw staging quantity | Dataflow evidence |
|---|---|
| GP−10350 | 038 unsigned 10-bit raw value multiplied by 16, values below 64 zeroed, capped at 3648. Flag bits GP−7813.7/.2/.3 force zero. Additional gate forces zero for output below 192 when GP−7791.0 is set, GP−7849.2 is clear and signed GP+1686 is below 46. Stores at 0x37AC4. |
| GP−10110 | 348 byte 2 × 32, capped at 6400, stored at 0x37AE0. |
| GP−10112 | 348 signed ten-bit value × 32, stored at 0x37AEA. |

The HV CAN serialization unit of 250 W/count implies 15.625 W per ECM internal power count. This gives a 57 kW cap, matching the previously observed HV 5700-count (10 W/count) power cap. The request speed unit of 25 RPM/CAN count implies 25/32 RPM per internal speed count and a 5000 RPM cap. The independently recovered 3C8 measured-speed conversion coefficient of 100/4096 times 32 RPM/CAN count gives the same 25/32 RPM per ECM raw count, corroborating the internal speed scale. The torque conversion supports Q5 Nm based on the separate HV torque dataflow. These are mutually consistent inferred physical scales; the sensor clock and observed calibration against physical shaft motion are still unknown.

At 0x36DB0 the ECM reads these three staged requests. It combines torque with an ECM local quantity GP−10676, divides by a calibration quantity, stores GP−10102 and optionally forms a positive-demand ratio GP−10100. At 0x36E38 it calculates target-minus-actual speed, using GP−10804, and retains the difference locally for downstream calculations. Additional tables and feedback state gates in this routine require tracing before assigning airflow, throttle or fuel ownership.

The new independent host model `ecm_request_reference.py` implements the three raw conversions with their observed gates, accepting the flags as inputs. It does not assume semantic meanings for those flags. The test covers all 1024 power counts, 256 speed counts, 1024 signed torque counts, all 256 flag bytes and auxiliary threshold boundaries. The verification command checks five constants and six dataflow anchors in both identified references.

```powershell
python ecm_can_schedule.py ../../private_firmware
python ecm_request_reference.py ../../private_firmware
python -m unittest -v test_ecm_can_schedule test_ecm_request_reference
```
