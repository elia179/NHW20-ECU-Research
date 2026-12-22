# Direct peripheral-access inventory

The MCU families use 32-bit addresses. The V850 architecture describes the top-of-address-space peripheral I/O region, subject to device-specific memory mapping. [NEC V850 architecture manual](https://bitsavers.org/components/nec/V850/U10243EJ3V0UM00_V850_Family_UM_Architecture_3ed.pdf#page=30). Exact silicon part numbers and the register map are not established by that generic manual.

The local inventory extracts direct absolute load, store and bit-operation references through r0 in the 0xFFFF8000–0xFFFFFFFF range from the expanded CFG, retaining the instruction PC, owner, direction and width. Indirect accesses, accesses through computed bases, aliases, and untraversed code are outside this count. Generated detailed reports remain local.

| Reference | Addresses | Direct access sites |
|---|---:|---:|
| ECM 47051 | 287 | 1252 |
| ECM 47052 | 287 | 1252 |
| HV 47085 | 398 | 1831 |
| HV 47086 | 398 | 1831 |
| HV 47123 | 398 | 1834 |
| HV 47170 | 398 | 1834 |

ECM 47051 and HV 47170 share 281 addresses, with 6 observed only in the ECM and 117 only in the HV. This provides evidence of substantial overlap in the address map, while use and actual register meanings can differ. The high address range alone is insufficient to identify exact hardware.

| Address | Evidence in ECM 47051 | Evidence in HV 47170 | Interpretation |
|---|---|---|---|
| 0xFFFFFB58 | Word read at 0x148CC, shift by ten; sample path linked to exception 0x150 | No direct reference in current graph | Candidate sensor timer capture |
| 0xFFFFF400 | Four byte operations, including two bit extractions at 0x148B2 and 0x148BA | Twenty byte reads/writes | Candidate input/output register; individual pin assignments unknown |
| 0xFFFFFB28 | Three word reads, e.g. 0x1086A | 68 word reads, including 0x13FA0 and 0x14194 | Candidate shared free-running timing source |
| 0xFFFFF41E | Four byte accesses | 117 byte accesses including 86 bit modifications | Frequently manipulated I/O-like byte; function unresolved |
| 0xFFFFFA00 | One byte write | 21 accesses incl. bit modifications | Peripheral configuration candidate |

In the HV 47170 vector 0x90 handler at 0x13F94, the word at 0xFFFFFB28 is read, the previous sample GP−2304 subtracted, shifted right by eight and stored at GP−2292; the current sample is retained. Vector 0x700 handler 0x14188 reads the same address and computes elapsed values at GP−2200 and GP−2284 through subtraction and right shift by eight. This supports a shared timing-counter interpretation. Tick frequency, counter wrap, physical time conversion and interrupt enable configuration need validation against exact MCU documentation.

Reproduce the inventory from the tools directory using `python mmio_inventory.py ../../private_firmware/89983-47170.switch.cfg.json --out ../../private_firmware/89983-47170.mmio.json`; substitute an ECM `.irq.cfg.json` file or another verified reference. The synthetic direct/indirect classification test `python -m unittest -v test_mmio_inventory` passed locally. This is a static candidate inventory for deeper register mapping.
