# ECM speed-chain arithmetic and offline verification

Evidence: STATIC, both ECM reference IDs 89663-47051 and 89663-47052 (SHA-256 in research status/reference inventory). Addresses are file offsets. There is no identified physical donor.

| Claim | Evidence (both variants unless noted) | Interpretation |
|---|---|---|
| SPEED-01 | 0x148AA, 0x18040–0x18058 | Interrupt path obtains a 22-bit timestamp, stores modular elapsed time in a six-entry ring after synchronization checks. |
| SPEED-02 | 0x18152–0x18198, divide helper 0xD8B0 | Complete-window path accumulates six periods, calculates a divisor as `min(2 × sum, 524287) / 16` with integer truncation, then computes an unsigned 16-bit saturating quotient of 4,800,000/divisor. Zero divisor with nonzero numerator saturates to 65535. |
| SPEED-03 | 0x23654–0x2369A | Negative phase and state zero enter state one. Nonnegative phase sets state two. Timeout byte equal to one resets state zero. States zero, one and two select raw outputs 0, 146 and the reciprocal-period halfword respectively. |
| SPEED-04 | 0x37B4C–0x37B68 (47051); shifted −0x12 for 47052; 0xFC0C | For nonnegative signed-halfword inputs, 3C8 byte 2 is `floor(min(raw,10444) × 100 / 4096)`. The coefficient at r5−17742 (ROM 0x4782) is 100 in both references. |

The full-window arithmetic and state selector are implemented independently in `ecm_speed_reference.py`. The partial-window branch at 0x18102–0x18150 requires further instruction-level examination before modeling, especially the register reuse around the remainder operation. Negative signed input to the final conversion is also outside the implemented domain. The fallback raw value is an observed state-dependent number and should not be substituted for measured speed in a turbine governor. HV 3C8 decoding multiplies byte 2 by 32, so the two controllers agree on the reported-byte path, while exact timer clock and pulse geometry remain unqualified.

## Reproduction

Run from the firmware tools directory with the local, rebuilt V850 decoder:

```powershell
python verify_ecm_speed.py ../../private_firmware
python -m unittest -v test_ecm_speed_reference test_native_can_fields test_native_can
```

The verifier independently checks both image hashes, eleven dataflow anchors and the ROM coefficient. The tests cover timestamp wrap, reciprocal bounds, all 768 prior-state/phase combinations with both timeout outcomes and all 32,768 nonnegative feedback inputs. They are host arithmetic tests, not target instruction execution or physical samples. `native_can_fields.py` passively decodes mapped raw fields for eight shared IDs and checks the seven configured additive checksums. Unknown bit semantics and message cadence remain unassigned.
