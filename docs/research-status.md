# Research status — 2026-12-22

## Current milestone

Initial repository setup, all six verified image identities, CFG reproduction and first native CAN cross-ECU trace completed. The next bounded milestone is tracing start/stop recognition and actual speed signal origins through the ECM and HV application layers. This is static offline research.

## Reference inventory

Source commit `c6f8554c2906068137825b01ba45a2cccb7af791` of the community archive `genesis95/toyota-lexus-calibration-archive`; paths `BIN/Unsorted/<identifier>/<identifier>.bin`. Each size and SHA-256 exactly matches the table in [reference-images.md](reference-images.md). The upstream repository metadata lacks a declared license, so distribution rights and authenticity remain unverified. Keep firmware inputs private.

| Image | Entries | Instructions | Decoded bytes | Direct call sites | Switch sites |
|---|---:|---:|---:|---:|---:|
| 89983-47085 | 1695 | 95294 | 279282 | 5348 | 17 |
| 89983-47086 | 1695 | 95312 | 279340 | 5348 | 17 |
| 89983-47123 | 1773 | 97538 | 285728 | 5444 | 111 |
| 89983-47170 | 1725 | 96018 | 281354 | 5337 | 111 |
| 89663-47051 | 1523 | 50664 | 147588 | 3603 | 8 |
| 89663-47052 | 1523 | 50672 | 147612 | 3603 | 8 |

All counts agree with the historical reports. Coverage is a lower bound from direct-branch traversal; function ownership may be approximate. Exact MCU, ABI, indirect dispatch and donor identity remain open.

## Reproduction on Windows

Python 3.12 and Zig 0.16.0 are installed; GNU make and WSL2 are unavailable. From Stage 8 `firmware_tools`:

```powershell
zig cc -O2 -shared -I. wrapper.c v850-dis.c v850-opc.c -o libv850.so
python -m unittest -v test_can_inventory
python cfg.py ../../private_firmware/89983-47170.bin ../../private_firmware/89983-47170.cfg.json
python ecm_cfg.py ../../private_firmware/89663-47051.bin ../../private_firmware/89663-47051.cfg.json
python verify_native_can.py ../../private_firmware
```

Repeat the CFG commands for the other four images with the matching controller script. The Python inventory tests both passed; native CAN verification passed for both ECM variants. Generated CFG and binary artifacts remain local.

The C model was compiled from source with `zig cc -UNDEBUG -std=c11 -O2 -Wall -Wextra -Werror -pedantic` and all eight model implementation sources. Zig defines NDEBUG by default at this optimization level, so explicitly undefine it for assertions to execute. The observer test required `-ffp-contract=off` to avoid a contracted arithmetic result at exact zero energy margin. With that option the original observer test passed (3969 cases), and both demos ran; the dynamic demo again completed 203 cases and aborted 121 at the modeled speed envelope.

| Baseline test | Result |
|---|---|
| model | Passed 54,684 envelope cases |
| power | Passed 70,272 cases |
| decode | Passed 65,536 bit-field cases |
| supervisor | Passed 1,344 transitions, 33,480 dynamic cases |
| bench_protocol | Passed 192 corruption and 2,076 sequence cases |
| allocator | Compiled; execution blocked by Windows Application Control policy |
| bench_core | Passed integrated scenarios |
| transient | Passed slow-response regression |
| observer | Passed with floating-point contraction disabled |
| bench_demo, dynamic_demo | Executed successfully |

No archived prebuilt executables were used. The allocator baseline remains unverified on this PC. All tests concern synthetic offline data.

## New evidence

See [native CAN evidence](native-can-evidence.md) for the application serialization and reception offsets, sign extension and state flag sources for 0x038, 0x348 and 0x3C8. The evidence supports a consistent raw field interpretation of both ECM references and earlier HV V29 analysis. Physical meanings of individual status flags and start/stop acknowledgement are still unresolved. Timing is not established.

## Next

1. Trace ECM speed producer and request consumers, compare all state-dependent status bit paths with HV V29 reception and state transitions.
2. Recover scheduler-driven indirect dispatch and cross-check equivalent functions in all variants before expanding function and RAM maps.
3. Resolve allocator execution in an approved test environment and rerun full baseline with assertions enabled.
4. Expand reviewed public research with subsequent milestones.

Model: session-provided Codex model, default reasoning configuration. No model or architecture change requested. No ECU flash or live CAN operation performed.

## Follow-up checkpoint

Aligned GP-reference search in both ECM variants identified a coherent previously untraversed routine at 0x23654 with a direct store to the ECM 3C8 reported-speed source. It reads a reciprocal-period calculation from the reachable task 11 path at 0x1807E. The exact interrupt path, sensor identity, and dispatch reference to 0x23654 are still open. The 3C8 status-bit routing is now mapped from seven ECM producers to the HV receive/staging paths, and received state value 2 from 0x348 is connected to two ECM application consumers and affected 3C8 flags. See the follow-up in [native CAN evidence](native-can-evidence.md). `gp_xrefs.py` reproduced the writer candidates for both ECM references; full aligned scanning can yield false positives, so surrounding instructions and references were examined individually.


## Runtime expansion checkpoint

Added opt-in support for explicitly encoded indirect-call return continuations to `ecm_cfg.py`. On both reference images this increases candidate function entries from 1523 to 1625 and direct call sites from 3603 to 3839, with 16 continuation edges each. The old 47051 baseline reproduced under default mode. The previously untraversed GP−10804 writer now has a traced application caller chain from ECM OS task index 16. Eight unresolved SWITCH instructions remain. See [ECM runtime dispatch](ecm-runtime-dispatch.md) for reproducible evidence. Next: resolve the four bounded table dispatch arrays and recover event-period sample writes, then follow the status consumers using the expanded CFG.

## Phase dispatch checkpoint

The identity-checked, opt-in eight-phase table resolver recovered 2,480 function-entry candidates in each ECM reference (94,000 decoded instructions approximately). All four dispatch sites and their sixteen unique target addresses are represented, with 24 indirect-call continuations. The direct-only baseline is unchanged. See [RUNTIME-03](ecm-runtime-dispatch.md#evidence-runtime-03-bounded-phase-dispatch-targets). Next: recover bounded switch targets, identify sensor-sample update paths and expand the peripheral map.

## Switch recovery checkpoint

All eight bounded ECM SWITCH sites were resolved in both references (66 table entries per image). Expanded traversal reaches 2,488 candidate entry points and 6,426 direct calls per image. The direct-only baseline remains unchanged. The sensor-period sample writer is now identified as an untraversed candidate, with a candidate memory-mapped timer and input state read. See [ECM runtime dispatch](ecm-runtime-dispatch.md). Next: establish interrupt ownership and recover the caller chain around 0x1358C, then verify the sensor period units and complete the ECM runtime and peripheral map.

## Exception dispatch checkpoint

Recovered the ECM ECR-indexed callback table and linked the sensor-period writer to external exception vector 0x150 in both references. The expanded analysis now identifies 2611 candidate function entries per variant, 6738 direct calls, 110 exception table slots and 12 bounded switch sites (120 entries). See RUNTIME-06 in [ECM runtime dispatch](ecm-runtime-dispatch.md). Next: determine the exact MCU and peripheral register definitions from hardware evidence and public manuals, then document sensor timing and the other controller runtime paths.

## HV runtime recovery checkpoint

Corrected a systematic error in HV disassembly: 99 apparent switches in each later reference (5 in each earlier reference) are inline exception stack-frame metadata, consumed by a non-returning RETI helper. After correcting that false decoding, all 12 actual observed switches, 104 entries per reference, were resolved. The 47170 graph reaches 1745 candidate function entries and 5428 direct calls; all four variants verified. See [HV runtime dispatch](hv-runtime-dispatch.md). Hardware documentation remains incomplete: initial online catalog searches establish unit-family fitment but do not identify the exact MCU. Next work is inventorying memory-mapped peripheral access and cross-ECU hardware differences, and tracing relevant application dataflow through corrected graphs.

## Peripheral inventory checkpoint

Added and tested a direct-address peripheral-reference inventory for all six expanded graphs. ECM variants have 287 observed absolute addresses each; HV variants have 398 each. ECM 47051 and HV 47170 share 281 addresses. The analysis identifies sensor sample and timer-read anchor sites and distinguishes direct evidence from unresolved device register meanings. See [Peripheral inventory](peripheral-inventory.md). The detailed data stays in local private analysis output. Exact MCU, physical pin and clock validation remain open.

## Comprehensive static CAN slot checkpoint

Cross-variant identifier tables now agree across all six references. Eight shared message IDs are confirmed with ECM DLC and checksum configuration; seven use the additive checksum, which is independently validated on synthetic payloads. The additional five messages have initial ECM staging dataflow for raw byte and bit fields. See [CAN slot inventory](can-slot-inventory.md). Further cross-checking the HV application side and physical semantics is needed.


## Shared-field and ECM speed checkpoint

Additional HV buffer and application dataflow has been compared with the ECM records. All eight shared CAN IDs now have a passive raw-field decoder, with checksum validation for the seven configured additive checks. Both ECM images match eleven speed-chain arithmetic anchors and the ROM conversion coefficient. Fourteen host Python tests passed, including complete-window speed estimation and checksum-aware field coverage. See [ECM speed chain](ecm-speed-chain.md) and [Hardware qualification](hardware-qualification.md) for reproduction, additional static signed-power arbitration and timer evidence, and remaining donor-specific qualification requirements. Exact hardware, full firmware subsystem maps, clock rates and stock recorded-data validation remain outstanding.

## CAN scheduling and command conversion checkpoint

Both ECM references match eight shared-frame scheduler counts, nine scheduler anchors, five request constants and six dataflow anchors. Three new host tests extend the earlier fourteen. Additional HV engine-power limit arbitration and motor transport evidence is recorded in [Hardware qualification](hardware-qualification.md). See [ECM CAN scheduling and request processing](ecm-can-scheduler.md) for reproduction. Physical clock and cadence measurements, complete control and peer maps, and hardware identity remain open.

## Tagged samples and signed demand

[Raw control evidence](raw-control.md) links ECM sample channels 4 and 5 to two CAN paths, identifies a filter width difference across controller families and traces HV wheel-power arithmetic. All 21 host tests and 3,888 bounded filter comparisons passed. Physical sensor identity and brake and battery ownership remain open.

## Battery, wheel and ECM event paths

[Receive and transfer evidence](receive-and-transfer.md) connects 3CB to signed limit candidates, 03B to a residual accumulator and 0B1/0B3 to paired wheel processing. The ECM 520 path accumulates ten eligible events. Both ECM transfer buffer paths are mapped. All 27 host tests and 83 selected instruction checks passed. Physical identities, final brake allocation and fuel delivery semantics remain open.

## Signed limits and fuel scaling

[Limit paths](limit-paths.md) traces retained versus applied limits, motor bounds and pre-scaling ECM accounting. Six new host tests and 40 image landmarks passed.

## Event timing and motor history

[Event windows](event-windows.md) identifies four ECM timer channels, two distinct HV capture calculations and asymmetric motor command history. 38 host tests and 72 additional instruction checks passed.

## Differential event validation

[Event comparisons](event-validation.md) passed 1872 bounded arithmetic cases across six images. Host suite now contains 40 tests.

## Capture validity and ECM channel mapping

[Event selection](event-state.md) connects ECM timer channels to logical accounting and traces HV sample consumption and classification. Both ECM mappings passed inverse checks. All 46 host tests and 94 new instruction checks passed.
