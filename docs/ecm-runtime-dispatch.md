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
