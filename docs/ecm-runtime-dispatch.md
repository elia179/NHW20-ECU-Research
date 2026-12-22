# ECM runtime dispatch and control-flow recovery

## Scope

References 89663-47051 and 89663-47052. The direct-only traversal describes 1,523 function-entry candidates in each image but stops at register-indirect jumps. A compiler-generated call sequence explicitly loads the next instruction address into LP (link register) immediately before jumping through another register. This supplies a verifiable continuation even where the target is dynamically selected.

## Evidence RUNTIME-01: application dispatch

The ECM OS task table at 0x8DC contains 18 entries in both images. Entry index 16 at 0x91C points to 0x10B80. The function reads GP−11366, masks it with the halfword at ROM 0xD04 (value 7 in both images), passes the resulting index to 0x10952 at 0x10B92, and increments GP−11366 when the call returns. This establishes an eight-phase dispatch counter per task invocation, not the physical duration of an invocation.

0x10952 makes four register-indirect calls using the same index and four ROM pointer arrays. For each call, the immediately preceding LP load identifies the return PC.

| Pointer table ROM | Load site | Indirect call | Continuation |
|---|---|---|---|
| 0x0DA4 | 0x10964 | 0x1096E | 0x10970 |
| 0x0E78 | 0x1097A | 0x10984 | 0x10986 |
| 0x14DC | 0x10990 | 0x1099A | 0x1099C |
| 0x1A50 | 0x109A6 | 0x109B0 | 0x109B2 |

All four table bases are calculated from the observed r5 value 0x8CD0 plus the signed displacement. Eight little-endian word entries at each base were checked in both reference images and match. Their target addresses lie in ROM. Table-entry target semantics and phase ordering beyond this wrapper still need individual analysis. Runtime cadence, execution conditions and preemption remain open.

## Evidence RUNTIME-02: speed feedback update recovered

Continuing at 0x1099C reveals a direct call to 0x206EC at every wrapper invocation reaching that continuation. That calls the application dispatcher at 0x4AA7E (47051) or 0x4AA6C (47052), which directly calls 0x23654. Its previously untraversed store at 0x2368C supplies GP−10804, consumed by the 3C8 serializer (see native CAN evidence CAN-06). The 47051 call site is 0x4AA8E, and the 47052 site is 0x4AA7C. This confirms the direct caller chain from the task table when the indirect calls return normally, with the remaining uncertainty limited to actual scheduling and branch/data behavior.

## Extended CFG verification

A new opt-in strategy in `ecm_cfg.py` recognizes only an immediately preceding constant load of the next PC into LP, followed by a register-indirect jump through a different register. It records the possible return continuation and resumes traversal. It does not resolve an arbitrary jump target, assume an unknown callee returns, or attempt to infer execution frequency. Direct-only mode remains the baseline.

| Reference | Direct-only entries | Expanded entries | Expanded decoded instructions | Expanded decoded bytes | Expanded direct calls | Explicit continuations |
|---|---:|---:|---:|---:|---:|---:|
| 47051 | 1523 | 1625 | 53813 | 156678 | 3839 | 16 |
| 47052 | 1523 | 1625 | 53821 | 156702 | 3839 | 16 |

Eight unresolved SWITCH instructions remain in each graph. The original direct-only count for 47051 was also rerun and reproduced (50,664 instructions, 3,603 direct calls). The new coverage is evidence of reachable continuation candidates, not exhaustive code coverage.

Reproduce from `NHW20_Turbine_Stage8/firmware_tools`:

```powershell
python ecm_cfg.py ../../private_firmware/89663-47051.bin ../../private_firmware/89663-47051.expanded.cfg.json --resolve-indirect-returns
python ecm_cfg.py ../../private_firmware/89663-47052.bin ../../private_firmware/89663-47052.expanded.cfg.json --resolve-indirect-returns
```

Inspect the paths with `v850_decoder.py` around 0x10952–0x109BA, 0x206EC–0x20700, 0x4AA7E and 0x23654. Inspect the extended graph for the call to 0x23654 and the owner of the GP−10804 store. Generated graphs remain local.

Confidence: high for the explicit return-PC pattern, table bases, mask and direct call chain seen in both variants; medium for execution of the continuation under normal task operation; unresolved hardware period, interrupt timing and all indirect target meanings.

## Evidence RUNTIME-03: bounded phase dispatch targets

The eight-phase tables above were incorporated into an opt-in CFG pass with exact SHA-256 identity checks for the two reference images. Their phase limit is established by the mask at ROM 0xD04. Each table contains eight entries and four unique candidate addresses. All sixteen unique targets are now decoded and recorded as indirect-call target candidates, with phase order retained in the private JSON. The default direct-only pass was rerun and retained its original counts.

| Reference | Function-entry candidates | Instructions | Decoded bytes | Direct call sites | Indirect continuations | Phase dispatch sites |
|---|---:|---:|---:|---:|---:|---:|
| 47051 | 2480 | 93999 | 273990 | 6416 | 24 | 4 |
| 47052 | 2480 | 94007 | 274014 | 6416 | 24 | 4 |

Both results retain eight unresolved SWITCH instructions. This expands direct traversal by 855 candidate entries relative to the continuation-only pass, largely through application callees newly reached from the four dispatch arrays. Counts indicate decoded candidates; they do not prove complete function boundaries or execution coverage.

Reproduce from the firmware tools directory:

```powershell
python ecm_cfg.py ../../private_firmware/89663-47051.bin ../../private_firmware/89663-47051.phase.cfg.json --resolve-phase-dispatch
python ecm_cfg.py ../../private_firmware/89663-47052.bin ../../private_firmware/89663-47052.phase.cfg.json --resolve-phase-dispatch
```

The generated `phase_dispatch_targets` map preserves each call site's eight candidate addresses. It is local analysis output. The GP-relative search in the expanded 47051 graph still identifies the speed calculation and reset writers at 0x18198 and 0x18266 and the application feedback writer at 0x2368C. Next, inspect the new phase-dependent application call chains and the remaining switch tables.

## Evidence RUNTIME-04: bounded SWITCH instructions

The eight SWITCH instructions found in the phase-expanded ECM graphs all have locally established unsigned index bounds. The table base is the address immediately after the instruction. The V850 architecture specifies that an entry is a signed 16-bit displacement in units of two bytes relative to that base. See [Renesas V850E1 architecture manual, SWITCH](https://www.renesas.com/en/document/mat/v850e1-architecture#page=143).

| Switch site (47051) | Site (47052) | Entry count | Evidence for bound |
|---|---|---:|---|
| 0x168C2 | 0x168C2 | 7 | unsigned compare against 6, branch if higher |
| 0x1D386 | 0x1D386 | 8 | compare against 7, branch if higher |
| 0x20562 | 0x20562 | 8 | compare against 7, branch if higher |
| 0x36958 | 0x36946 | 8 | compare against 7, branch if higher |
| 0x36ADA | 0x36AC8 | 8 | compare against 7, branch to switch if not higher |
| 0x36CFE | 0x36CEC | 8 | compare against 7, branch if higher |
| 0x1D9D4 | 0x1D9D4 | 8 | compare against 7, branch if higher |
| 0x66548 | 0x664B8 | 11 | compare against 10, branch if higher |

The opt-in resolver uses the verified reference hash, explicit site bounds and architectural displacement rule. Both images have 66 table entries in eight sites, and every decoded destination appears in the expanded graph. No table halfword was decoded as an instruction. This closes the eight observed SWITCH sites; unknown indirect jumps remain.

| Reference | Entry candidates | Instructions | Decoded bytes | Direct call sites | Resolved SWITCH sites |
|---|---:|---:|---:|---:|---:|
| 47051 | 2488 | 94385 | 275178 | 6426 | 8 |
| 47052 | 2488 | 94393 | 275202 | 6426 | 8 |

Reproduce with `python ecm_cfg.py ../../private_firmware/89663-47051.bin ../../private_firmware/89663-47051.switch.cfg.json --resolve-bounded-switches` (repeat with 47052). Check that all addresses in `bounded_switch_targets` have corresponding `branches` entries and decoded destination nodes. The original 47051 direct-only baseline was rerun and matches the previous count.

## Evidence RUNTIME-05: speed sample producer candidate

The aligned instruction search identifies a coherent untraversed routine at 0x17FAE, with a producer for the six-element sample ring consumed by the speed calculation. At 0x18040–0x18058 it subtracts a preceding timestamp from the current input timestamp and masks the difference to 22 bits, then stores it into one of the sample slots indexed through an r5-relative lookup. The sample count increments with a cap at 127. At 0x18072 it saves the current timestamp. This routine is called by 0x148AA, which reads a memory-mapped word at 0xFFFFFB58 and two bits from the byte at 0xFFFFF400 before calling the sample producer. Wrapper 0x10504 calls 0x148AA, and 0x1358C calls that wrapper; the chain is outside the present graph and interrupt ownership has not yet been established. Exact register names, clock, and edge semantics remain open. No hardware-dependent timings are inferred from the numeric constants alone.

## Evidence RUNTIME-06: exception dispatch and sensor interrupt ownership

Both verified references dispatch external exception vectors through a ROM pointer table at 0x9A8, indexed by the exception code shifted right four bits. The common vector handler reads the ECR system register, masks its low halfword, derives the index, then loads a priority byte from ROM base 0xB80 and callback word from 0x9A8. For 47051 the handler starts at 0x6BA3C, and the callback load is at 0x6BAC0. The 47052 handler is relocated by −0x90. An intermediate runtime trampoline and special handlers still require behavioral analysis.

The 110 external vector slots from 0x80 through 0x750 yield 23 unique callback destinations per reference. In both images the entry for vector 0x150, at ROM 0x9FC, is 0x13586. Its direct call chain is 0x13586 → 0x10504 → 0x148AA → 0x17FAE, including the sample write at 0x18058. This establishes the exception-table association of the sensor-period producer. Physical interrupt assignment and timer clock require exact MCU identification. The sampling read of the word at 0xFFFFFB58 is shifted right by ten before being passed to the producer; this is consistent with the 22-bit wrap mask in the sample routine. Two input-state bits are extracted from 0xFFFFF400.

The expanded pass adds four observed SWITCH sites to the previous eight. Their bounds are 11 entries at 0x151AA in both, 25 at 0x68C3C/0x68BAC, 10 at 0x691F2/0x69162, and 8 at 0x69C20/0x69B90. Every bound is preceded by unsigned comparison with the maximum index and a conditional branch excluding larger values.

| Reference | Entry candidates | Instructions | Decoded bytes | Direct calls | Resolved SWITCH sites | Exception callbacks |
|---|---:|---:|---:|---:|---:|---:|
| 47051 | 2611 | 98019 | 285770 | 6738 | 12 | 110 |
| 47052 | 2611 | 98027 | 285794 | 6738 | 12 | 110 |

Reproduce `python ecm_cfg.py ../../private_firmware/89663-47051.bin ../../private_firmware/89663-47051.irq.cfg.json --resolve-interrupts` and repeat for 47052. All callback and switch targets were confirmed present in the generated nodes, and all 12 observed SWITCH instructions have a resolved table of 120 total entries. The resolver is restricted to the two verified reference identities. Remaining indirect calls and untouched ROM still require investigation; the expanded traversal is an analysis candidate set.
