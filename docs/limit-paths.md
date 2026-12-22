# Battery limits, motor bounds and ECM event accounting

Addresses are hex, GP displacements decimal. These are static slices of 47170 and 47051. Run python verify_limits.py ../../private_firmware from firmware_tools for 40 instruction checks across six hash-identified images. Run python -m unittest discover for synthetic boundaries. Landmarks establish shared structure only.

## HV

Follow 34A56. After the 3CB selection described in [receive evidence](receive-and-transfer.md), 43C72 advances two byte counters (-7284/-7283). Each tenth invocation samples its own lookup via 1334C (-8602/-8486), allowing immediate decreases and at most +2 increases in -7280/-7304. Their minimum becomes -7288. No wall-clock period assumed.

43742/437C6 constrain -9468 and -9466 to [0,2100] and [-2500,0]. The additive helpers 4384A/43BCA return zero here. 4384E/43BCE retain the +/-20 step results at -7292/-7290 before Q8 attenuation. 43880 and 43BFE constrain each side toward zero, with an extra mode-dependent positive lookup cap indexed by -7710. Results at -7308/-7306 precede additional processing at 43784/43808.

3E5A2 tracks -9460 in -7706 at scale 64 with an eight-count step when -7887 bit 7 is set. The integer reading -7712 constrains -7710 to the interval from reading minus seven through reading. At 4D1C2, -6338 bit 1 sets at 235 or above or zero negative allowance. Release needs 230 or below and allowance <= -100. See 4D334/4D378 for branches affected by this latch. SOC interpretation remains provisional.

4C834 intersects upper/lower pairs (-6334,-6332) and (-6330,-6328) to -6326/-6324. Flags -7654 bits 2/3 compare this intermediate pair against -6322/-6320 including equality. Bounds also incorporate -6440/-6438 before the override pair. At 4BCF6, 4784E applies -6374 then -6376 to -6472 yielding -6468. This describes a motor command constraint. Actual regenerative contribution and friction allocation remain unknown.

## ECM

3A7CA initializes -11138 to Q9 unity. 3A7D4 can substitute 384 plus a shifted lookup using -10010 under -8496 bit 0. At 1A0A0, -8450 bit 0 enables a further multiplier based on 384 plus unsigned byte -8449. The host model accepts the resulting factor.

A zero selector byte uses 3A4A6 (including a ceiling derived from -10600, written near 2D194). Other values use 3A34E. Indexed bit 1 at -8456 can halve the result. The nonnegative word recorded at -6096 precedes FD30 scaling and the zero-selector addition of four times -11132. On the 19DA2 path, 1A030 gates timer processing and passes the recorded quantity or zero to 19A86. Do not equate 520 accounting to elapsed injection time. See also 19F74.

limit_paths.py models these stages separately with supplied lookup values and normal-range arithmetic. No physical units, full arbitration, pin identity or donor match inferred.
