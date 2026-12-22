# PLC Developer engineering reference

M-Base V5.00 TD222-27-EN §14.2.4–14.2.6. These notes summarize selected verified facts; query the catalog for detailed page locations.

- §14.2.1 p.2880 refers to separate M-PLC User Manual for product details. Do not represent Chapter 14.2 as a complete ST language grammar.
- §14.2.4.1.2 p.3810: POU declaration + body; PRG, FUN, FB; recursion prohibited. Function produces a single return value (may be structured). FB uses instances with multiple exposed values, not a function return. Program state persists between executions. Default project entry PLC_PRG called from default task.
- §14.2.4.2 pp.3810–3813: PLC Developer compilation based on M-PLC; manual describes language restrictions (FBD, IL, SFC), no simulation compared to M-PLC, migration constraints. CFC and ST editors are covered. Verify current installed version; do not conflate M-PLC simulation with PLC Developer.
- §14.2.4.5.1 pp.3826–3827: .st = ST POUs, .cfc = CFC POUs, .gvl = GVL, .dt = data types, .tco = task configuration, .conf = module configuration, .vconf = variable configuration, .vlx = variable list. .m compiled module, .pli library interface, .plclib library not editable by PLC Developer. Do not assume library copies of .gvl/.dt are editable.
- §14.2.4.6 pp.3830–3836: POU creation, interface, templates, actions. Preserve how editor serializes declarations/body. Do not insist on END_PROGRAM/END_FUNCTION/END_FUNCTION_BLOCK if existing working format omits them; matching optional terminal marker is a static hint, not universal grammar.
- §14.2.4.7 pp.3836–3840: ST editor comments, formatting, content assist, declarations, references, code templates.
- §14.2.4.9–.10 pp.3854–3862: variables, libraries. Verify installed library version and dependency references.
- §14.2.4.11–.12 pp.3862–3882: build/launch and debugging including Online Change. Treat forcing as a live action; p.3881 distinguishes periodic force from single set. Do not perform either from this skill.
- §14.2.4.13–.19 pp.3882–3900: process image, diagnostic code, variable configuration, SVI export, task configuration, parameters and software module.
- §14.2.4.21 p.3907: revision control.
- §14.2.5 pp.3907–3924: external library creation, integration and interface description (PIDL).
- §14.2.6 pp.3925–3927: external-library debugging and limitations.

Engineering practice (not a claim of manual grammar): preserve original project encoding, file boundaries, cycles, symbol maps and generated artifacts; inspect source-control state, compare before/after, compile in actual Bachmann environment and carry out controlled verification. 
