# Hybrid ECU runtime: exception restore and bounded switch recovery

The four verified HV images (47085, 47086, 47123, 47170) use a shared exception-return helper which restores saved general registers and EIPSW, EIPC, CTPSW and CTPC. The helper loads a halfword at the link-register address, advances the stack by that halfword, restores LP from the interrupted stack and executes RETI. The halfword is inline stack-frame metadata. In all four reference images the observed value is 92 bytes. A linear traversal treating this halfword as an instruction falsely reports `switch r28`. The helper begins at 0x54FE8, 0x55140, 0x583E6 and 0x556D0 respectively. The tool verifies the identity and the helper-specific metadata load and return instructions before recognizing the non-returning call.

After excluding the inline metadata, all four reference images have 12 genuine observed SWITCH instructions. Their nearest unsigned index checks establish 7, 8, 10, 11 or 12 entries according to the particular site. The updated HV CFG tool uses the V850 signed halfword displacement interpretation and identity-specific reviewed bounds.

| Reference | Candidate entries | Decoded instructions | Decoded bytes | Direct call sites | Inline metadata excluded | Switch entries recovered |
|---|---:|---:|---:|---:|---:|---:|
| 47085 | 1715 | 96829 | 283764 | 5439 | 5 | 104 |
| 47086 | 1715 | 96847 | 283822 | 5439 | 5 | 104 |
| 47123 | 1793 | 98979 | 290022 | 5535 | 99 | 104 |
| 47170 | 1745 | 97459 | 285648 | 5428 | 99 | 104 |

Every switch target was verified present in the expanded decoded graph. All inline metadata and table halfwords were verified absent from instruction starts. The 47170 direct-only baseline still reproduces 96,018 instructions and 111 apparent switch instructions when the optional flags are omitted. Counts describe static traversal rather than execution coverage or complete function boundaries.

Reproduce from `NHW20_Turbine_Stage8/firmware_tools` with `python cfg.py ../../private_firmware/89983-47170.bin ../../private_firmware/89983-47170.switch.cfg.json --resolve-bounded-switches`, repeating with the other reference identifiers. The JSON fields `exception_return_metadata` and `bounded_switch_targets` retain evidence for local analysis.

The V850 instruction behavior is documented in [Renesas V850E1 Architecture](https://www.renesas.com/en/document/mat/v850e1-architecture#page=143). This identifies an exception ABI pattern in the observed code; the exact automotive MCU part number and peripheral configuration still require independent confirmation.
