# Native CAN evidence checkpoint

Static analysis of community reference firmware, independent of the turbine conversion. Byte indices are zero-based, bit positions use LSB=0. All ROM offsets are image-relative. ECM addresses are given as 47051 / 47052 where both were located. HV addresses refer to 89983-47170. All six SHA-256 values were reproduced from [reference-images.md](reference-images.md).

## Transport evidence (both ECM references)

| ID | Direction | DLC | ECM slot | ECM buffer |
|---|---|---:|---:|---|
| 038 | HV → ECM | 7 | 12 | 0x03FF2069 |
| 348 | HV → ECM | 6 | 14 | 0x03FF2078 |
| 3C8 | ECM → HV | 5 | 2 | 0x03FF203D |

Both ECM images contain byte-identical slot IDs at 0x1560–0x15AF, records at 0x18B8–0x1957 and pointer table at 0x1958–0x19A7. All three slots have checksum-enable bit 0 set. The shared ECM additive checksum path at 0x1DCAC sums ID bytes, DLC and payload excluding the final byte; receiver at 0x1DD78 checks the final byte. 47051 generic transmission at 0x65D04 reads the slot pointer and passes it to copy helper 0x66540; 0x65D56 calls the checksum/transmit helper. Receive at 0x65F10 obtains the slot pointer and 0x65F1C copies from staging buffer to it. Copy helper's switch targets and input length still need complete CFG recovery.

## Application evidence

| Claim | Signal | ECM evidence, 47051 / 47052 where reproduced | HV evidence (47170) | Confidence |
|---|---|---|---|---|
| CAN-01 | 038 bytes 0–1 low 10 bits, unsigned | 0x654CA loads base; helper 0x668D0 extracts mask 0x03FF; 0x654EC stores GP−10054 (47052 0x6545C). 0x37A68 reads and multiplies by 16, clamps and conditionally gates at 0x37AC4. | 0x32AF4 → 0x1A4FC → 0xF728 power path; 250 W/count from prior HV analysis | High raw layout; medium units pending independent ECM unit derivation |
| CAN-02 | 348 byte 1 bits 7:5, state candidate | 0x655A4 supplies mask 0xE0 and shift 5 to 0x6674C; stores GP−7737 at 0x655C6 / 0x65536. 0x37A3A / 0x37A28 tests value 2 and sets/clears GP−7845 bit 6. | 0x43D18, 0x1A4FC, 0xF728; high 3 bits of byte 1 | High raw layout; state meanings unresolved |
| CAN-03 | 348 byte 2, unsigned speed request candidate | 0x6555E supplies byte pointer to 0x66654; 0x65574 stores GP−7736; 0x37AC8 / 0x37AB6 reads, multiplies by 32 and caps, stores GP−10110. | 0x32AF4 → 0x1A4FC → 0xF728 divides by 25, byte 2 | High layout; 25 RPM/count supported by prior HV analysis, ECM internal unit unresolved |
| CAN-04 | 348 bytes 3–4 low 10 bits, signed | 0x65578 calls 0x667D0 with mask 1023, width 10 and shift 0; helper sign extends; 0x655A0 / 0x65510 stores GP−10052. 0x37ADC shifts left 5 and stores GP−10112. | 0x40492 torque estimate, 0xF728 serializer; prior analysis suggests 1 Nm/count | High signed layout; medium physical units |
| CAN-05 | 3C8 byte 1, ECM speed request candidate | 0x37B6C loads GP−10050, caps at 8160, shifts right 5 and stores GP−7732 at 0x37B7C / 0x37B6A; 0x650BC–0x650CE passes it to byte serializer using buffer base+1 (47052 pointer site 0x65034). | 0x10420, feedback staging 0x32C38 and 0x4419C target selection; prior HV decoder uses 25 RPM/count | High byte path; medium exact semantic/unit mapping |
| CAN-06 | 3C8 byte 2, ECM reported speed candidate | 0x37B4C reads GP−10804, caps at 10444 and calls conversion 0xFC0C; stores GP−7734 at 0x37B68 / 0x37B56; 0x650D2–0x650E4 passes to byte serializer using buffer base+2 (47052 pointer site 0x6504A). | 0x10536 multiplies byte 2 by 32 and stores GP−12994; prior HV analysis interprets RPM | High byte path; medium ECM producer and scale |
| CAN-07 | 3C8 byte 0 status bits | 0x64FD2–0x650B8 packs seven individual flags through 0x66D52; masks 1,2,4,8,16,32,64. Sources GP−7849 bit 0, GP−7791 bit 0, GP−7744 bit 0, GP−7813 bit 5, GP−7845 bit 4, GP−7813 bit 6, GP−6996 bit 2 respectively. | 0x10420 consumes ECM feedback; exact bit consumers still need tracing | High producer masks; unknown meanings |

Raw fields agree with previous HV research. ECM application control branches give stronger evidence for state processing, but positive start authorization, cranking, self-sustaining, shutdown and failure semantics remain unassigned. No verified physical timing, invalid values or live captures. Existing passive C decoder `model/decode.c` and `model/test_decode.c` exercise the known raw fields; they do not validate checksum, frame freshness or sender identity.

## Reproduction

Run `python verify_native_can.py ../../private_firmware` from the Stage 8 `firmware_tools` directory after building the decoder. The tool verifies image identities, ECM configuration and direct code anchors. It reports the exact evidence and never writes to the firmware. For a manually inspectable view use `python v850_decoder.py ../../private_firmware/89663-47051.bin 654ca 655ce`, and repeat for 47052 around 6543a–6553e. Review the function bodies and helper call dependencies; anchor verification alone does not establish physical semantics.

Next research step: trace writes to GP−10804 and GP−10050 and map consumers of GP−7845 bit 6 and the other state flags. Resolve the 3C8 status producers/consumers on the HV side and the complete 038 receive path, then plan stock captures for timing and state confirmation.

## Follow-up — ECM speed origin and status staging

### ECM speed calculation and feedback (CAN-06)

A scan of aligned instruction addresses outside the existing direct-branch CFG finds the only direct halfword write candidate to GP−10804 at 0x2368C in both ECM variants. Manual inspection shows a coherent function starting at 0x23654. Its input state GP−8630 is compared against zero; depending on a previous state byte GP−4724 and GP−8482, the output is either zero, 146, or the halfword GP−11202. The function additionally stores its state at GP−4724 and stores four times the selected value at GP−10720. The function has not yet been reached through the current CFG, and its invocation cadence and state meanings are open. Its byte-identical body is present in both images.

GP−11202 is written at 0x18198 in the reachable routine at 0x1807E (both references), and cleared by the reset routine at 0x18266. The 0x1807E path sums a window of up to six 32-bit samples from GP−6188, doubles and caps the sum, shifts it right by four, then divides the constant 4,800,000 (0x493E00) by the resulting unsigned quantity via 0xD8B0. This supports a reciprocal period/speed calculation. The clock, event geometry, units, zero period branch, and input measurement hardware still require tracing. Task-table entry index 11 (0-based) at 0x908 points to 0x1052A, which calls 0x1807E at 0x1052E. No task cadence inferred. The same source value has numerous consumers across application control routines. Confidence is high for the instruction/dataflow evidence, medium for speed semantics, unassigned for the hardware and units.

### ECM request/limit output (CAN-05)

0x03AA3C (47051) / 0x03AA2A (47052) has the only direct reachable store to GP−10050 at 0x03AB18 / 0x03AB06. It takes the maximum of GP−10120 and two conditional limiting values (one derived earlier in the function, one GP−3918), then stores the result. Both input variables are produced by 0x03A808 (47051), at 0x03A8A2 and 0x03A8BE. This supports an ECM-calculated speed request or floor interpretation and separates the byte 1 path from measured speed. Exact physical meanings of the conditional values remain open.

### ECM state selector (CAN-02)

The 0x348 byte 1 high three-bit value of 2 sets GP−7845 bit 6 in both ECM images (0x37A42 / 0x37A30); other values clear it. That bit is tested at 0x2FB50 / 0x2FB3E in routine 0x2FAE2 / 0x2FAD0, where it skips the normal branch and clears GP−7791 bit 0 (3C8 status bit 1). The same selector is tested at 0x37F2E / 0x37F1C in 0x37ED4 / 0x37EC2; with the speed-like value GP−10804 above a threshold, a cleared selector permits setting GP−4140 bit 3 and clearing a local state. The latter function also produces GP−7744 bit 0, which supplies 3C8 status bit 2. These are candidate start/running interactions. The raw state value cannot yet be labeled a specific engine phase.

### Cross-ECU status mapping (CAN-07)

The HV V29 receive path at 0x104F4–0x10536 copies the 3C8 status byte to GP−13230 and extracts speed-related bytes. Application staging routine 0x32C38 copies six status bits into distinct flags, with two equivalent branch paths:

| 3C8 byte 0 bit | ECM source (47051 GP offset and bit) | HV staged destination (47170 GP offset and bit) | Example HV transfer |
|---|---|---|---|
| 0 | −7849.0 | −9369.5 | 0x32CFA–0x32D06 |
| 1 | −7791.0 | −9371.5 | 0x32D0A–0x32D16 |
| 2 | −7744.0 | −9372.4 | 0x32D1A–0x32D26 |
| 3 | −7813.5 | −9371.0 | 0x32D2A–0x32D36 |
| 4 | −7845.4 | −9367.1 | 0x32D82–0x32D8E |
| 5 | −7813.6 | −9370.0 | 0x32D4A–0x32D56 |
| 6 | −6996.2 | Direct consumer at 0x303DC | 0x303DC branch |

Bit 3 also gates HV function 0x225A6, which returns true only in conjunction with other application flags and GP−6284 equal to 1, 2 or 4. No status bit has yet been confirmed as a positive start-complete acknowledgement. Bit 7 is unassigned. The received byte 1 and byte 2 values are staged at GP−9352 and GP−9362; the auxiliary byte 3 is staged at GP−9346. Confidence is high for the raw routing and low for physical meaning of flags.

Reproduce the direct reference search using `python gp_xrefs.py ../../private_firmware/89663-47051.bin ../../private_firmware/89663-47051.cfg.json --all-aligned -- -10804 -11202 -10050`. Inspect the candidate around 0x23654 manually before treating it as executable. The aligned scan finds possible opcodes even in data and overlapping instructions; it does not prove execution. The next step is recovering the dispatch reference to 0x23654 and tracing sample writes to GP−6188, then mapping the HV staged flags to their application consumers.

### Recovered caller chain (supersedes the initial traversal limitation)

The extended CFG now follows 16 explicitly encoded indirect-call continuations in each ECM reference. OS task index 16 (0x10B80) passes an eight-phase counter to 0x10952, whose third indirect call explicitly returns to 0x1099C. The continuation calls 0x206EC, which calls 0x4AA7E (47051) / 0x4AA6C (47052), and then 0x23654 at the previously missing application speed update. The 0x2368C writer is therefore recovered by the extended traversal. See [ECM runtime dispatch](ecm-runtime-dispatch.md) for proof, counts, pointer tables, caveats, and the command.

