# Standard.lib common functions and FBs

Source: TD222-27-EN §14.2.3.1, pp.2912–2929. Verify installed interface if it differs. These are manually checked examples; they have not been compiled.

| FB | Inputs (from manual examples) | Outputs (from manual examples) | Source |
|---|---|---|---|
| F_TRIG | S1:BOOL | Q0:BOOL | 14.2.3.1.5.1 p.2923 |
| R_TRIG | S1:BOOL | Q0:BOOL | 14.2.3.1.5.2 pp.2923–2924 |
| CTD | CD:BOOL, LOAD:BOOL, PV:WORD | Q:BOOL, CV:WORD | 14.2.3.1.6.1 p.2924 |
| CTU | CU:BOOL, RESET:BOOL, PV:WORD | Q:BOOL, CV:WORD | 14.2.3.1.6.2 p.2925 |
| CTUD | CU:BOOL, CD:BOOL, RESET:BOOL, LOAD:BOOL, PV:WORD | QU:BOOL, QD:BOOL, CV:WORD | 14.2.3.1.6.3 pp.2925–2926 |
| RTC | EN:BOOL, PDT:DATE_AND_TIME | Q:BOOL, CDT:DATE_AND_TIME | 14.2.3.1.7.1 pp.2926–2927 |
| TOF | IN:BOOL, PT:TIME | Q:BOOL, ET:TIME | 14.2.3.1.7.2 pp.2927–2928 |
| TON | IN:BOOL, PT:TIME | Q:BOOL, ET:TIME | 14.2.3.1.7.3 pp.2928–2929 |
| TP | IN:BOOL, PT:TIME | Q:BOOL, ET:TIME | 14.2.3.1.7.4 p.2929 |

## Edge detection
The V5.00 manual example uses S1/Q0. Use CLK/Q only when the installed declaration specifies it. Do not mix profiles or infer a version from a pin name. One instance per independently sampled signal; call each scan consistently.
```st
VAR
    StartEdge : R_TRIG;  (* 입력 상승엣지 검출용 인스턴스 *)
    StartRequest : BOOL; (* 검출할 신호 *)
    StartPulse : BOOL;   (* 1사이클 펄스 *)
END_VAR

StartEdge(S1 := StartRequest);
StartPulse := StartEdge.Q0;
```
## Timers
TON: IN FALSE resets Q/ET; after IN stays TRUE for PT, Q TRUE. TOF delays turning Q off; TP produces a timed pulse (see timing diagram for re-trigger behavior). PT/ET are TIME, resolution to milliseconds noted. Call timer instance every appropriate task scan.
```st
VAR
    Delay : TON;
    Request : BOOL;
    Ready : BOOL;
    Elapsed : TIME;
END_VAR

Delay(IN := Request, PT := T#2s);
Ready := Delay.Q;
Elapsed := Delay.ET;
```
## Counters and RTC
CTU raises Q when CV reaches/exceeds PV; RESET resets CV. CTD LOAD initializes CV to PV; Q true at CV <= 0. CTUD separate CU/CD, QU/QD; review simultaneous edge/reset behavior on compiler. Do not presume RESET is R.
RTC EN controls time output validity; PDT described as not evaluated in the manual. Treat the target clock/timezone as a separate configuration concern.

## String functions
Use the documented argument order (verify capacity, positions, result type and bounds):
- CONCAT(STR1, STR2), DELETE(STR, LEN, POS), FIND(STR1, STR2), INSERT(STR1, STR2, POS)
- LEFT(STR, SIZE), LEN(STR), MID(STR, LEN, POS), REPLACE(STR1, STR2, L, P), RIGHT(STR, SIZE)
- See §14.2.3.1.3 pp.2914–2920; SETLARGESTRINGS and GETLARGESTRINGS are documented there. Do not assume default maximum size or length without checking target configuration.
- Other Standard.lib blocks RS, SR, SEMA: §14.2.3.1.4 pp.2921–2923; verify actual pins and priorities before generation.

## Other libraries
Use catalog search for exact entries. E.g. `Cont_PID_Par` is a CONT_PLC.lib FB, §14.2.3.12.3 pp.3453–3455. Example declares Enable and Error as DINT; SetValue, ActValue, PValue, IValue, DValue, TS, MaxOutput and MinOutput, OutVar, ContDiff as REAL. Enable modes: 0 deactivate, 1 initialize, 2 enable, 3 initialize and enable. TS is seconds; error codes: 0 OK, -1 sampling shorter than cycle, -2 sampling not a multiple of cycle, -3 unstable sampling, -4 upper limit, -5 lower limit. The example call identifier differs from the declared instance; use an actual declared FB instance. Confirm exact .pli pins/types, task timing and scaling before generating PID. Do not transfer generic PID parameters or incorrectly infer gains.
