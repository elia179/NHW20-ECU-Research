# Event selection, accounting and capture validity

From firmware_tools run python verify_event_state.py ../../private_firmware with the private decoder setup, then python -m unittest discover. The image check covers 94 selected instruction landmarks and inverse channel mapping on both ECM images. Host tests use synthetic inputs, including all 24 permutations. See [event arithmetic](event-validation.md) for the separately traced arithmetic.

## ECM channel identity

On 47051 and 47052, the r5 base established at D696 resolves two indexing tables. The logical index selects the timer channel through F2C at 1A070. F30 maps back to logical order at 19EB8 and 1A002. The compositions are identity on all four channels. Only index zero stays fixed in the reverse mapping. The software bit number therefore cannot generally be used as the hardware bit number. Physical cylinder order remains unknown.

14F38 extracts the hardware channel bit from FFFFF41C. On the 14E02 path this chooses between adding the supplied extra interval and using remaining time from deadline readback. The separate GP-8448 byte is updated via 19FFC. 14E62 sets the remapped bit. 14FC0 and 14FDA clear it, the latter reached through four channel wrappers beginning at 12F50. These call sites do not prove the byte is a reliable measurement of output state.

On 47051, 19EB2 uses the reverse index for the selector-one calculation and passes the result to 1A030. A nonpositive result skips the timer and accounts zero. Positive quantities have a minimum of four times GP-11136. Four times GP-11134 supplies the extra interval. The timer ceiling doubles GP-11532 with positive saturation. Only logical index zero records the returned interval at GP-11496. The accounting call instead receives GP-6096, as discussed in [fuel scaling](limit-paths.md). The host model assumes a nonnegative period.

## HV capture lifecycle

47170 14804 checks signed GP+1813 > 122. The corresponding displacement is +1809 on 47085 and 47086. Below or at threshold it clears validity without consuming the sample. With the gate open, a changed modulo-256 count and nonzero GP-12368 set GP-12370 bit 7, clear the held sample and reset GP+1805. Otherwise an age above eight clears validity. The count snapshot advances even when gated. A full 256 events between polls is indistinguishable from none by this check.

FFFFF400 bit 1 clear resets GP+1804. Age above eight sets the inhibit bit consumed by 14786. At 19374 validity propagates to GP-13289 bit 7 and can contribute to GP-8360 bit 7 at 37B60.

A separate unsigned sample GP-12350 shifted right six selects one of three age counters. Below 369 and at or above 737 require ages above 122 for codes 1 and 2. The middle range needs above 24 for code 3. Other cases yield zero. GP-12369 is copied to GP-13073 at 19388 and dispatched at 1E860. The model accepts ages at polling time. Their cadence and physical input identity remain unresolved.
