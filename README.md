# Toyota Prius NHW20 ECU Research

Independent technical research of the second-generation Toyota Prius hybrid vehicle control ECU and engine ECM. The project aims to document hardware interfaces, native communication, runtime structure and observed control behavior for future independently authored implementations and DIY research.

## Current research

- [Reference firmware identifiers and hashes](docs/reference-images.md)
- [Native CAN communication evidence](docs/native-can-evidence.md)
- [Cross-variant CAN slot inventory](docs/can-slot-inventory.md)
- [ECM runtime dispatch and CFG recovery](docs/ecm-runtime-dispatch.md)
- [Hybrid ECU runtime dispatch](docs/hv-runtime-dispatch.md)
- [Direct peripheral-access inventory](docs/peripheral-inventory.md)
- [ECM speed-chain arithmetic](docs/ecm-speed-chain.md)
- [ECM CAN scheduling and request processing](docs/ecm-can-scheduler.md)
- [Hardware qualification and isolated validation](docs/hardware-qualification.md)
- [Research status and reproduction](docs/research-status.md)

The initial milestone confirms six community reference image identities and reproduces partial V850 control-flow analysis. Native ECM and HV communication evidence covers three engine interface messages and identifies application dataflow on both controllers. The code maps are incomplete and donor-specific ECU hardware remains unverified.

## Reproduction

`NHW20_Turbine_Stage8/firmware_tools/` contains the passive V850 decoder, CFG scripts, CAN inventory and direct-reference searches. Obtain the matching reference firmware separately, place it in `private_firmware/`, and follow the research status commands from the tools directory. `NHW20_Turbine_Stage8/model/` includes the passive decoder and synthetic field tests. Full turbine engineering models are maintained separately pending review.

The adapted GNU V850 opcode and disassembler sources retain their original copyright notices and GPL-3.0-or-later terms. The supporting compatibility headers and wrapper form part of that adapted decoder. See [COPYING](NHW20_Turbine_Stage8/firmware_tools/COPYING). This is an offline research implementation. Reference binaries, raw disassembly output and calibration dumps are excluded.



