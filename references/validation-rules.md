# Validation and output

## Check before delivery

- Check all variable and constant declaration initializers for expressions. Use precomputed literals for fixed values. The advisory scanner flags common operators and function calls in VAR blocks. Review nested initializers and type declarations manually.

- Never use `s` or `S` as a variable name in Bachmann ST, including input/output parameters and temporary variables. The compiler reports "'s' is a keyword and cannot be used as a name". Use a descriptive identifier such as `sumVal` or `pivotVal`. This applies to the whole identifier only.
- Identify relevant source and installed library versions; use exact function/FB declaration. A catalog candidate alone is not enough to prove a complete signature. If no declaration is available, mark unresolved parameters clearly.
- Check variable visibility, scope, declaration/data type, initialized state, array bounds, string capacity, typed literals and conversion/cast compatibility. Reject relying on unverified 64-bit or vendor-specific constructs.
- Check assignment and comparison syntax, matched IF/CASE/FOR/WHILE/REPEAT and declaration blocks, function return assignments, FB instance persistence, parameters, outputs. General IEC control flow syntax is a baseline, not fully evidenced by this chapter; verify on target.
- Check bitwise BOOL/BYTE/WORD/DWORD vs integer, shift input width, narrowing and numeric range, division by zero, time units and overflow.
- Check scan timing, edge detection, timers, async request lifecycle, output validity, error/status handling, communication disconnect/recovery, and initialization. For _NB or other asynchronous blocks check exact manual handshake and version; no generic Done/Busy assumptions. 
- Do not silently change control logic, interlocks, fail-safe state, sequence ordering or hardware mappings. Report real-equipment validation as pending.
- Run read-only advisory validator where files exist. It detects paired blocks and delimiters, select foreign operators/types, direct integer bitwise operands, literal zero divisors, and reviewed common FB member/name errors when local instance declarations are recognized. No full parsing, symbol resolution, library binding, or type checking. Treat reports as review prompts; no compiler or safety certification.
- Encoding: preserve original bytes/line endings on edit; validator supports UTF-8/BOM, UTF-16 BOM, explicit CP949 or other requested encoding. Do not guess and overwrite undecodable files.

## Markdown report format
1. 분석 대상 및 버전/가정
2. 확인됨: source/section/page, declared behavior
3. 추정: rationale and limitations
4. 확인 필요: missing declarations, version, compiler result
5. 개선 제안 or ST code (only requested changes)
6. 검증 결과: static findings, actual compile status, test cases and pending hardware checks

Use file-specific reports for .st/.gvl/.dt when requested and a separate process/dependency document. Use original technical names and Korean descriptions, with variable units and assumptions.

## Edge detector checks

Use --edge-pins s1 for S1/Q0 or --edge-pins clk for CLK/Q after checking the installed R_TRIG and F_TRIG declarations. Default auto checks consistency per instance without identifying the library version. If the two block types differ, use auto and verify each declaration. The advisory scan handles simple local names and simple array indexing. Verify qualified names, nested indexing and shared declarations separately.
