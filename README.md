# Bachmann PLC ST Engineer

A general-purpose Codex skill for Structured Text (ST) development, technical reviews, and static validation of Bachmann M200/M1 PLC applications.

## 1. Scope

- Development environments: M-PLC, SolutionCenter PLC Developer
- Reference documentation: M-Base V5.00, IEC 61131-3, and Bachmann-specific operators and libraries
- Supported file types: `.st` (POU), `.gvl` (global variables), `.dt` (data types)
- Supported tasks: ST code development and modification, syntax review, data type design, library search, FAQs, and static validation
- Examples of supported libraries: Standard.lib, MIO_PLC, SMI_PLC, UTIL_PLC, CUL_PLC, CIA405, FILE_PLC, CONT_PLC

The skill is independent of specific equipment or projects and does not contain source code from reference projects.

## 2. Directory Structure

| Path | Description |
|---|---|
| [SKILL.md](SKILL.md) | Skill definition, scope, and workflow |
| [agents/openai.yaml](agents/openai.yaml) | Skill display and invocation settings |
| [references/project-syntax.md](references/project-syntax.md) | General ST syntax and coding rules |
| [references/operator-rules.md](references/operator-rules.md) | Operator and type conversion rules |
| [references/standard-library.md](references/standard-library.md) | Standard libraries, function blocks, and interface guidelines |
| [references/engineering.md](references/engineering.md) | Development environment and POU design guidelines |
| [references/validation-rules.md](references/validation-rules.md) | Validation and reporting criteria |
| [references/faq.md](references/faq.md) | Frequently asked questions and manual references |
| [references/manual-index.md](references/manual-index.md) | Manual table of contents and page references |
| [references/catalog.json](references/catalog.json) | Library API search index |
| [references/source-manifest.json](references/source-manifest.json) | Reference manual identification and SHA-256 hashes |
| [scripts/search_reference.py](scripts/search_reference.py) | Library and manual search |
| [scripts/validate_st.py](scripts/validate_st.py) | ST static validation |
| [assets/](assets/) | Generic PROGRAM, FUNCTION, FUNCTION_BLOCK, GVL, and data type templates |

## 3. Usage

### Using the Skill in Codex

With the skill installed in the global skills directory, use the skill selector in a Codex conversation or invoke it with `$bachmann-plc-st`. If the new skill does not appear, restart the session and verify the installation.

Example requests:

- Create a function block in Bachmann ST to detect the rising edge of an input signal.
- Review syntax errors and library calls in a selected PLC project.
- Verify the input and output definitions of TON and R_TRIG.
- Explain LREAL-to-integer conversion rules and exceptional conditions.

### Using the Search Tool in PowerShell

Python 3 is required. Run the following commands from the global skill directory. Depending on the environment, replace `python` with `py -3`.

```powershell
Set-Location "$HOME\.codex\skills\bachmann_plc_st"
python scripts/search_reference.py --help
python scripts/search_reference.py "Mio_GetValue"
python scripts/search_reference.py "TON" --kind FB
python scripts/search_reference.py "R_TRIG" --limit 5
```

Extracting pages from the original PDF requires the matching manual and either Poppler's pdftotext or Python pypdf.

```powershell
python scripts/search_reference.py "TON" --pdf "C:\bachmann\docs\EN_M200_M-Base_User-Manual_V5-00.pdf" --pages
```

A PDF is not required for catalog-only searches. Cross-check candidate signatures returned by the search against actual library declarations or the original manual.

### Using the Static Validation Tool

```powershell
python scripts/validate_st.py --help
python scripts/validate_st.py "C:\path\to\project"
python scripts/validate_st.py "C:\path\to\project" --encoding cp949
python scripts/validate_st.py "C:\path\to\project" --edge-pins auto
```

| Option | Purpose |
|---|---|
| `--encoding` | Defaults to Unicode BOM/UTF-8; specify cp949 or another encoding if necessary |
| `--edge-pins auto` | Checks per-instance consistency of S1/Q0 and CLK/Q pin combinations |
| `--edge-pins s1` | Validates against the S1/Q0 pin combination |
| `--edge-pins clk` | Validates against the CLK/Q pin combination |
| `--include-generated` | Includes automatically generated directories in validation |

Verify the installed R_TRIG/F_TRIG declarations before specifying a pin combination. Automatic validation does not identify the library version and cannot fully resolve complex arrays, scopes, or external declarations.

| Exit Code | Meaning |
|---|---|
| 0 | All target files read successfully; no review items found |
| 1 | Review items found |
| 2 | No target files found or file read failure |

Static validation is read-only and does not replace SolutionCenter compilation, type resolution, library linking, or runtime testing.

## 4. References and Order of Precedence

- Reference manual: EN_M200_M-Base_User-Manual_V5-00.pdf (TD222-27-EN)
- Chapter 14.2, PDF pp. 2880–3927
- Detailed language syntax: separate M-PLC User Manual and actual compiler diagnostics
- The manual PDF is not included in the skill. Refer to source-manifest.json for original document identification.
- The catalog supports searches across 15 library groups, 1,129 section headings, 364 function title records, and 180 function block title records. These figures do not represent the number of unique APIs or verified complete signatures.

Order of application:

1. Verify the target controller, firmware, compiler, and installed library versions.
2. Check actual declarations (such as .pli files) and linked interfaces.
3. Cross-check the applicable manual version and general rules.
4. Preserve the existing project's encoding, naming conventions, and scan cycle.
5. Perform static validation and a SolutionCenter build, followed by controlled runtime testing if required.

## 5. Maintenance Principles

- Do not copy project-specific source code, proprietary identifiers, or hardware addresses into the skill.
- Document new rules in a form applicable to other projects, including their supporting references and applicable versions.
- Record the question, search terms, applicable product and version, answer, and manual reference for new FAQs; update existing entries rather than duplicating them.
- Maintain templates as independent, generic examples and explicitly state whether they have been compiled.
- Resolve differences in pin names and library versions by checking actual declarations.
- Preserve safety interlocks and fault-handling logic on real equipment. Do not deploy software, force outputs, or control physical equipment without approval.
- Do not transfer project source code, manuals, or internal technical documentation externally.
- Report static validation, compilation, and runtime test results separately.

## 6. Major Changes

| Date | Change |
|---|---|
| 2026-12-30 | Prohibited and flagged expressions and function calls in declaration initializers. |
