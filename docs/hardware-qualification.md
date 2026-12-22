# Controller hardware qualification and isolated validation

The following system ownership is documented for the 2004 Prius in Toyota RM1075U and EWD555U. These public copies are US-market references. They establish system topology and cannot uniquely identify hardware for a prospective European donor.

- The battery ECU monitors battery conditions and communicates with the HV ECU over CAN. The HV ECU coordinates power distribution, engine and motor demand, and regenerative braking. [Toyota RM1075U, hybrid battery system](https://manuals.plus/m/476bef7b7e67fae81c88f2cd0462888cbf988a750283766233fcf264bff18298)
- The inverter interfaces with MG1 and MG2 and the HV ECU receives inverter information. Engine air, fuel, ignition and valve timing are managed by the ECM in response to HV requests. [Toyota RM1075U, hybrid control system](https://manuals.plus/m/1ccb147fe125380be83eb3fc540246b3619b87361954608055378ae60329964a_optim.pdf)
- Direct inverter connections appear in the HV ECU wiring system, separate from the shared ECM CAN exchange. [Toyota EWD555U, hybrid system](https://attachments.priuschat.com/attachment-files/2020/11/197595_Prius_2nd_Gen_2004_Norm_Wiring_Diagram.pdf#page=105)

## Additional static anchors

On HV reference 89983-47170, 0x465F0 passes the pair GP−7064 and GP−6996 to the signed minimum helper 0x4781C and a separate candidate GP−7062 to 0x477EA. 0x4662A and 0x4662E record the candidates before conditional zero flooring. 0x46986 can constrain the first candidate by GP−6994 when the selected state permits. 0x469CA enforces a positive minimum of 30 raw counts while preserving negative inputs. The final pair is forced to zero in the flag-controlled branch at 0x4666C and stored to GP−7048 and GP−7046. This is strong evidence of signed power-limit arbitration, not yet sufficient to assign individual battery, brake or thermal limit ownership. See also 0x45F20 for mode-dependent threshold hysteresis. Prior engine and MG1 paths are listed in the native CAN evidence. Actual actuator ownership, individual battery fields and brake arbitration remain to be linked through the firmware.

ECM 47051 receives through 0x65E1C. At 0x65F3C–0x65F5E the scheduler subtracts elapsed group ticks from a slot-indexed deadline and tests the configured first halfword before calling 0x6608A. That function maintains separate TX and RX scheduling groups at GP−8724/−8720 and GP−8722/−8718, respectively, and writes the next RX deadline at 0x6612A or TX deadline at 0x660E8. This establishes that the first configuration halfword contributes to per-slot tick scheduling. Clock, timeout interpretation and mode-dependent effective cadence remain open. No millisecond conversion has been assigned.

## Isolated non-actuating qualification plan

Prerequisites for a donor-specific hardware map are a positively identified vehicle market/year and both ECU assembly and Denso labels, PCB revisions, readable processor markings, exact wiring and service documents, and stock software IDs/read-only image provenance as permitted. Obtain the MCU manual or independently establish the peripheral map, flash layout and interrupt ABI from matching hardware. Record image coverage versus physical memory and actual clock sources. The current community calibration images cannot resolve those prerequisites.

| Stage | Required evidence | Objective acceptance |
|---|---|---|
| Offline identity | Reference hash verifier, full source/build/test records | Both ECM and four HV input identities match. No substitution. |
| Offline replay | Timestamped previously recorded stock CAN and associated RPM/status/diagnostic data, if obtained | Per-ID observed length, checksum, state and cadence distributions; independently correlate ECM feedback and HV speed paths, explicitly accounting for quantization. No recordings currently available in the repository. |
| Board identification | Donor labels, inspected PCB and exact applicable service/manual references | Confirm MCU marking, transceiver, supply, ground, memory and peripheral identities before approving any target toolchain. |
| Isolated observation | Independently reviewed fixture with no high-voltage system, drivetrain, fuel, ignition, or inverter power connected; qualified low-voltage supplies and passive instrumentation | Stock boot, reset, watchdog and idle measurements at documented interfaces; correlate timebases with static scheduling anchors. |
| Recorded-data comparison | Repeated isolated observations and permission for any future simulation of inputs | Collect raw observations and compare offline against the verified reference model, recording each residual and known uncovered branch. |

This plan is a qualification gate. Current activities are read-only static analysis and host execution. Hardware observation has not been performed. Actual programming and any input generation, network transmission, or actuation would require separate scope and qualified equipment.
