# Tagged ECM samples and signed HV demand

STATIC evidence uses the six SHA-256 identities in can_slot_compare.py. Addresses are image offsets. GP displacements are decimal bytes. Code names describe observed arithmetic.

## ECM acquisition and conditioning

Both 89663-47051 and 47052 have task table entry index 13 at 0x16410. The call at 0x16418 reaches 0x16566. The wrapper checks a header using mode zero, combines results from multiple helpers, and at 0x16592 passes mode one and GP−6538 (GP−6632 plus 94) to 0x1443E. The loop at 0x14468–0x144AA checks 32 halfwords. Input position i must carry low six bits 63−i. A valid word contributes its high ten bits, still left aligned, to GP−11332 + 2×(31−i). A tag mismatch skips just that write and raises the aggregate error. A caller can therefore observe a mixture of retained and updated samples. The offline model additionally lists failed channels for inspection.

| Input position | Tag | Channel | RAM | Conditioning | Application | CAN candidate |
|---|---|---|---|---|---|---|
| 27 | 36 | 4 | GP−11324 | 0x1CBB2 → GP−11008 | 0x23AC2 → GP−10868 | 039 byte 0 |
| 26 | 37 | 5 | GP−11322 | 0x1C9C2 → GP−11026 | 0x23A5E → GP−10742 | 3CF byte 2 |

The conditioning paths compare the unsigned sample with bounds, shift right two and call 0xDDB4 with distinct lookup tables. Both can call 0xFE20 with coefficient 512. Channel 4 includes an additional history and counter path at 0x1CC12. Application selection can substitute alternate inputs before arithmetic right shift by six and a separate offset representation. Register tags and RAM destinations have strong static support. Sensor identities, physical scaling, the producer filling GP−6538, override meanings and error recovery need independent verification. See [field routing](can-slot-inventory.md).

## Filter difference

ECM 0xFE20 keeps a wide difference. HV 0x13730 (47170), 0x1476C (47123), 0x148B4 (47085 and 47086) sign-extend the low halfword of the difference first. Both use a minimum denominator of 128, multiply the difference by 128, truncate signed division toward zero and enforce a minimum one-count movement for nonzero differences. The quotient saturates to signed 16 bits. At old −20000, target 20000, coefficient 512 the ECM yields −10000 and the HV yields −26384. This synthetic boundary distinguishes the algorithms. Reachability of these extremes in service is unknown.

## HV wheel-power path

| 89983 variant | Function | Demand GP | Speed GP | Result GP |
|---|---|---|---|---|
| 47085 | 0x4719C | −6682 | −8662 | −6706 |
| 47086 | 0x471AE | −6682 | −8662 | −6706 |
| 47123 | 0x48692 | −6930 | −8918 | −6954 |
| 47170 | 0x475A8 | −6930 | −8918 | −6954 |

In 47170, 0x47870 selects demand maps using mode, GP−9566 and GP−8918, conditions and limits the result, and stores GP−6930. The wheel path bounds demand from above in modes 6/8 and below in mode 2. At 0x475F2–0x47632 it forms a signed product divided by 3057, then adds a mode-dependent correction and saturates. GP−7660 bit 6 suppresses negative intermediate results. Other modes start with zero. GP−6806 caps the result at 0x47678. A separate path at 0x4D42A combines GP−6930 with GP−6970 and further bounds before writing GP−6306. Negative wheel demand alone cannot identify regenerative versus friction braking. The model accepts the lookup correction and bounds externally. Mode semantics and battery limits remain open.

## Reproduction

From NHW20_Turbine_Stage8/firmware_tools run:

    python -m unittest discover
    python verify_raw_control.py ../../private_firmware

The verifier requires the rebuilt local decoder. It checks 50 instruction anchors across six hash-verified images. A bounded register interpreter follows the decoded filter and divider on 648 vectors per image, modeling the relevant arithmetic and branches and omitting frame management. All 3,888 comparisons matched. The remaining routines have static anchors and synthetic unit tests only. No target execution or measured signal data was available. Next trace the acquisition buffer writer and wheel-power ceiling producer.
