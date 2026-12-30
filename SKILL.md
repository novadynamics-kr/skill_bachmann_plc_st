---
name: bachmann-plc-st
description: Bachmann M200/M1 PLC Structured Text (ST) engineering using M-Base V5.00 Chapter 14.2 (IEC 61131-3), M-PLC and SolutionCenter PLC Developer. Use for SolutionCenter task monitoring, PLC FAQs, Bachmann-specific syntax, operators, casts, data types, .st/.gvl/.dt, POU, FUNCTION, FUNCTION_BLOCK, library and error-code lookup, code generation, source analysis, debugging, refactoring, and static validation. Apply when asked about Standard.lib, MIO_PLC, SMI_PLC, UTIL_PLC, CUL_PLC, CIA405, FILE_PLC, CONT_PLC, or other documented Bachmann PLC libraries. Do not treat other PLC dialects as interchangeable.
---

# Bachmann PLC ST Engineer

## Frequently asked questions

For SolutionCenter monitoring questions and other recurring Bachmann PLC questions, check [the FAQ](references/faq.md) before the manual or catalog. Match the question by meaning, including Korean and English UI labels. When an entry covers the question and target version, answer directly using its stored explanation and citations. Consult the manual for uncovered details, version differences, or an explicit request to verify the source.

## Evidence and scope

- For ST generation and review, read [Bachmann ST rules](references/project-syntax.md) before using templates or interpreting validator warnings. Verify pin names against the linked library declarations.

- Use TD222-27-EN, M-Base V5.00, Chapter 14.2, printed/PDF pp. 2880–3927 as the baseline. Read [manual-index.md](references/manual-index.md) and [source-manifest.json](references/source-manifest.json) for navigation/version.
- For PLC task priority settings (including IEC task priority), consult and cite the M-Base V5.00 user manual, M200 > 17 Extended system description > 17.2 Operating systems MCore and M1OS > 17.2.2 Priorities. Use the M-PLC User Manual for additional details about the task configuration dialog.
- Consult existing project declarations, installed library interfaces (.pli), library versions, target firmware, and actual compiler diagnostics. Prefer the actual target declarations for interface compatibility and explain differences from this manual.
- Use [operator-rules.md](references/operator-rules.md) for manufacturer-specific arithmetic, bit operations, shifts and conversions, and [standard-library.md](references/standard-library.md) for reviewed common FBs.
- Use [engineering.md](references/engineering.md) for project/POU/compiler guidance and [validation-rules.md](references/validation-rules.md) for review and reporting.
- Query [catalog.json](references/catalog.json) via `python scripts/search_reference.py "Mio_GetValue"` (paths relative to this skill folder; use python3/py as appropriate). It contains machine-extracted headings across 15 library groups and all subsections, page ranges, prototype candidates, example-derived FB parameter/type hints, and selected constant candidates. It is not a complete API database or a verified type signature. Search exact symbol first, then partial names/section/keywords; never conclude a symbol is unsupported solely from a miss. Parent-section subtree ranges may include children; avoid dumping a whole library. For aliases and unindexed symbols, use the original PDF.
- Access the source as a user-provided local PDF or request the selected Library file `EN_M200_M-Base_User-Manual_V5-00.pdf` (Library ID `libfile_ce0d850b873c819186ff054a474f42d0`) using available authorized tools. The PDF is not embedded. If available locally, `python scripts/search_reference.py "TON" --pdf "/path/to/manual.pdf" --pages` extracts matching pages, after checking its SHA-256 against the manifest. Inspect actual PDF tables/diagrams when text loses columns. If unavailable, use reviewed references and state which other details remain unknown. Never manufacture a signature, data type, constant, or guarantee. Chapter 14.2.1 refers to the separate M-PLC User Manual for detailed language grammar; use it or compile-tested project evidence for unconfirmed grammar.
- Use no network dependency for normal offline lookup or static checking. Do not send project source, manual contents, or proprietary code to external services.

## Workflow

- Never use expressions in variable or constant declaration initializers in Bachmann ST, including input defaults and global constants. Precompute fixed values and write literals. Keep the formula in a comment. For runtime calculations, assign in the executable body at the required time, preserving initialization semantics.

- Never use `s` or `S` as a variable name in Bachmann ST, including input/output parameters and temporary variables. The compiler reports "'s' is a keyword and cannot be used as a name". Use a descriptive identifier such as `sumVal` or `pivotVal`. This applies to the whole identifier only.

1. Determine requested task and target environment/version; if missing, state the M-Base V5.00 assumption. Inspect relevant files and actual encoding before proposed modifications.
2. Identify required POU kind, declarations, types, library dependencies and cycle semantics. For every external function/FB, identify library and locate exact signature in declarations or source pages. Distinguish function return value from FB instance output. Do not assume all APIs documented in V5.00 are available on older systems.
3. Generate minimal ST, retaining existing file format, names, scope, coding style, and indentation. Add Korean comments describing variable meaning/units and logic where useful. Do not rewrite unrelated files, autogenerated outputs, or library artifacts. Do not modify source unless asked to; for analysis requests keep source read-only.
4. Apply reviewed Bachmann rules and run `python scripts/validate_st.py <file-or-directory>` where possible. Its structural, declaration initializer and common-FB checks are advisory and cannot replace Bachmann compilation.
5. For a recursive project analysis, enumerate .st/.gvl/.dt case-insensitively, trace POU calls, GVL references, data types, source/library dependencies and task/cycle behavior. Exclude generated trees (.compile, .src, bin, .olc) by default unless requested; verify project-specific conventions. Provide one Markdown analysis per file and separate process overview if requested; never fabricate a call edge.
6. Explain in Korean by default, keep original identifiers, state required libraries and manual section/page references. Label findings **확인됨** (directly verified), **추정** (inferred), **확인 필요** (not established). Provide compile/test status separately. Never claim code compiled or ran without an actual result.
7. For real equipment, preserve interlocks and fail-safe behavior; propose offline compile and controlled test first. Never deploy, force, or modify live PLC without the user's explicit request and appropriate authorization/verification.

## Examples and templates

Use the generic templates under `assets/` only as starting shapes; adapt POU file boundaries to existing SolutionCenter files. They are not compiler-certified. Use the installed library declaration for actual pin names. Treat standard-library.md as versioned examples and consult validation-rules.md for --edge-pins. 
