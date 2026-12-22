# Differential event checks

From firmware_tools run python verify_windows.py ../../private_firmware followed by python verify_event_math.py ../../private_firmware and python -m unittest discover. Local reference files are identified by the digest checks in can_slot_compare. No firmware is distributed.

The comparison executes decoded arithmetic and branches with synthetic registers and a 32-instruction bound. Unsupported opcodes raise an error. This small interpreter implements only the flag behavior used within these ranges. It is unsuitable for arbitrary routines.

* ECM 47051/47052 each pass 576 cases. Start at 14E2E or 14E38 after substituting the pending readback. Stop before 14E56. Compare both duration and deadline across wrap, zero, minimum, ceiling below minimum and stale deadlines. This excludes pending selection, counter acquisition and register writes.
* HV 47085/47086/47123/47170 each pass 180 cases. Start after the two loads identified by verify_windows and stop before inhibit clearing. Compare the retained halfword across both inhibit states, low discarded bits, 32-bit rollover, inclusion of 350 and 5250 and aliasing after halfword truncation.

These 1872 comparisons test the arithmetic in [event windows](event-windows.md). They do not measure interrupt jitter, elapsed time or channel identity. No donor capture was available. For passive validation, align each timestamped observation to the same counter epoch, record any missing transitions, and compare consecutive observations across a wrap before inferring tick duration. Keep unobserved inhibit or pending states explicitly unknown. Use the [isolated qualification plan](hardware-qualification.md).
