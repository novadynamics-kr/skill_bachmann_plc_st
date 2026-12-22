# Bachmann IEC operators — verified notes

Source: M-Base V5.00 TD222-27-EN §14.2.2, pp.2880–2912. This chapter documents operators, not all IEC/ST grammar. The rules below are paraphrased; examples are newly written and not compiled.

## Arithmetic (§14.2.2.2, pp.2880–2884)

- Operator availability: no library import needed. Floating-point computation may differ by target hardware.
- ADD/SUB/MUL/DIV: `+ - * /`; documented operands BYTE, WORD, DWORD, SINT, USINT, INT, UINT, DINT, UDINT, REAL, LREAL. ADD and SUB also document TIME operands. The example expression for TIME subtraction in the source is internally inconsistent: do not propagate it.
- MOD: integer remainder; BYTE, WORD, DWORD, SINT, USINT, INT, UINT, DINT, UDINT. Not REAL.
- MOVE: same-type assignment; plain `dest := source;` or `dest := MOVE(source);`.
- The manual limits arithmetic operators to DINT in their described safety use; this does not certify a program for functional safety.
- DIV by zero causes an exception (§14.2.2.2.4 pp.2882–2883). Explicitly validate denominator and preserve fault/status; do not silently substitute 1. The manual documents special identifiers CheckDivByte, CheckDivWord, CheckDivDWord, CheckDivReal for divisor-check hooks; verify project/compiler feature and domain semantics before adopting.
- Avoid unintended integer division, overflow, narrowing conversions and unchecked sign changes.

## Bit strings (§14.2.2.3, pp.2884–2887)
- AND, OR, XOR, NOT accept BOOL, BYTE, WORD, DWORD, not general integer arithmetic types. Equal bit widths; use typed masks/operands. Safety-use limitation noted in manual: BOOL.
- For UDINT bit manipulation, convert to DWORD before OR/AND and convert the result back if needed. Never assume an integer shift result is a bit-string type.
- Example: declare Flags and Mask as BYTE and BitSet as BOOL, assign `Mask := 16#08;`, then `BitSet := (Flags AND Mask) <> 0;`. Verify comparison type resolution on target.

## Comparisons (§14.2.2.4, pp.2887–2891)
- EQ, NE, GT, LT, GE, LE correspond to `= <> > < >= <=` in ST. Do not use C-style == or !=.
- Documented comparisons include booleans, bit strings, integer and real numeric types and date/time families. Confirm each mixed-type comparison and avoid float equality for measured quantities.

## Numeric (§14.2.2.5, pp.2891–2897)
- ABS has a specific input/output combination table at p.2891; consult the table rather than assuming the return type equals input type.
- SQRT, EXP, EXPT, LN, LOG, SIN, COS, TAN, ASIN, ACOS, ATAN document BYTE, WORD, DWORD, INT, DINT, REAL, SINT, USINT, UINT, UDINT inputs and REAL output. EXPT takes two operands; angles in radians for trigonometric operators; guard domain errors and nonfinite/overflow results.

## Selection (§14.2.2.6, pp.2897–2900)
- SEL(G, IN0, IN1): BOOL G; FALSE selects IN0, TRUE selects IN1. MIN, MAX select bounds. LIMIT(Min, IN, Max) is the clamp operator; verify Min <= Max. The manual's textual middle comparison appears inconsistent, so use the binding example and test boundaries.
- MUX(K, IN0, IN1, ...): zero-based selection; manual states when K exceeds final input index the final input is output. REAL/LREAL inputs maximum eight. Do not rely on unspecified negative-index behavior.
- The manual distinguishes simulation evaluation from runtime optimization for selection expressions. Avoid side effects in selection arguments.

## Shifts (§14.2.2.7, pp.2900–2905)
- SHL(IN,n), SHR(IN,n), ROL(IN,n), ROR(IN,n) accept BYTE, WORD, DWORD, SINT, USINT, INT, UINT, DINT, UDINT.
- Width comes from **IN**, not destination. An untyped constant can be evaluated in the smallest possible type. Use explicit-width input variable.
- SHL zero-fills; SHR zero-fills unsigned types and sign-extends signed inputs. ROL/ROR wrap bits within the input width.
- Example: declare In8:BYTE and In16:WORD, both 16#45. SHL(In8,2) => 16#14; SHL(In16,2) => 16#0114. Guard shift count against intended range. Verify any more unusual behavior on target.

## Conversion (§14.2.2.8, pp.2905–2912)
- Use explicit `SOURCE_TO_DESTINATION(value)` conversions. Narrowing may discard high bytes; check range first. Generic TO_* shortcuts or LINT/ULINT/LWORD/LDT support must not be inferred from other vendors.
- BOOL_TO_* maps FALSE/TRUE to 0/1 for numbers; numeric *_TO_BOOL converts nonzero to TRUE. STRING_TO_BOOL in the chapter uses 'TRUE'; verify case-sensitive behavior before relying on it.
- REAL_TO_* / LREAL_TO_* to integer round to nearest whole; examples show +/-1.5 => +/-2; TRUNC removes the fractional portion toward zero. Conversion to STRING can truncate if destination length is insufficient.
- TIME and TOD internal DWORD count milliseconds; DATE and DT (DATE_AND_TIME) internal DWORD count seconds from 1970-01-01. Do not confuse these representations with Unix milliseconds, OPC UA DateTime or Siemens DTL. Verify actual conversion and communication mapping on target before use.
- INT_TO_TIME and TIME_TO_INT examples use milliseconds. Guard integer overflow.
- STRING_TO_* invalid numeric/target input may produce 0; distinguish conversion failure from valid zero using explicit format/range validation.
- The manual documents CAL in IL (§14.2.2.9, p.2912), not an ST statement; use normal function-block instance invocation for ST.
