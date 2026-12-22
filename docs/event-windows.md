# Event windows and command history

Reproduce in firmware_tools with python verify_windows.py ../../private_firmware and python -m unittest discover. The 72 instruction checks cover selected landmarks on six hash-identified images. The five host cases exercise independently modeled arithmetic. No target execution or measured timebase.

## ECM 47051 and 47052

19F62 and 1A076 converge on 14E02 in 47051. Helper 1086A takes the upper 22 bits of FFFFFB28. The branch at 14E2C adds either an extra interval or the remaining time from channel readback. The sum wraps to 22 bits before the caller ceiling and then a floor of 50. The returned interval differs from the wrapped absolute deadline passed through 14EF8. A pending deadline just behind now can therefore drive the result to the ceiling.

| Channel | Writer | Readback PC | Word |
|---|---|---|---|
|0|12FA6|14F84|FFFFFB74|
|1|12FDC|14F8A|FFFFFB78|
|2|13014|14F90|FFFFFB7C|
|3|1304C|14F96|FFFFFB80|

These writers shift left ten, sharing FFFFFB02 and FFFFFB0A control accesses. 14F74 reverses the shift. Both images pass the corresponding word-access checks. Channel identity at the connector remains open.

## HV 47170

Direct CFG references to the same four word addresses instead include bulk writers 125FE and 57F74. Do not transfer ECM channel labels. 144C6 selects the subtraction order for FFFFFB2C and FFFFFB30 using FFFFF400 bit 0. Arithmetic shift by 12 yields GP-2192. In contrast 14786 subtracts FFFFFB34 from FFFFFB38, logically shifts by 12 and retains the low halfword. Only [350,5250] with GP-12370 bit 0 clear updates GP-12368. The bit clears afterward. The two paths have different wrap behavior.

## Motor history after the bounds

4BD04 saves GP-6468. 4BD38 uses the previous GP-6470 and this bounded command. In the 12800 branch of 3F1FA the signed halfword difference selects direction. Outward movement is bounded by the 13730 filter toward signed 12800 with coefficient 750. Movement from a nonnegative value toward smaller values is limited to 4266. From a negative value toward larger values the step is 800 unless GP-9509 bit 5 or GP-7941 bit 2 selects 4266. GP-9027 bit 1 applies a final +/-128 restriction before 4BD10 saves GP-6470. The sign of this intermediate alone cannot establish brake power. Physical speed, polarity and downstream arbitration still matter.
