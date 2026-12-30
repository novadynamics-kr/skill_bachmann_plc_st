#!/usr/bin/env python3
"""Read-only advisory checks, NOT a Bachmann ST compiler or complete parser."""
import argparse
from pathlib import Path
import re
import sys

SUFFIXES={".st",".gvl",".dt"}
EXCLUDE={".compile",".src","bin",".olc",".git"}
PAIRS={"IF":"END_IF","CASE":"END_CASE","FOR":"END_FOR","WHILE":"END_WHILE",
       "REPEAT":"END_REPEAT","STRUCT":"END_STRUCT","TYPE":"END_TYPE",
       "VAR":"END_VAR","VAR_INPUT":"END_VAR","VAR_OUTPUT":"END_VAR",
       "VAR_IN_OUT":"END_VAR","VAR_GLOBAL":"END_VAR","VAR_TEMP":"END_VAR",
       "VAR_EXTERNAL":"END_VAR","VAR_ACCESS":"END_VAR","VAR_CONFIG":"END_VAR"}
PAIRS.update({k:"END_"+k for k in ("PROGRAM","FUNCTION","FUNCTION_BLOCK")})
CLOSERS=set(PAIRS.values())
# Verified common pin evidence. Local project library definitions may differ;
# unknown members are hints not hard compiler errors.
PINS={
    "R_TRIG":({"S1"},{"Q0"}),"F_TRIG":({"S1"},{"Q0"}),
    "TON":({"IN","PT"},{"Q","ET"}),"TOF":({"IN","PT"},{"Q","ET"}),
    "TP":({"IN","PT"},{"Q","ET"}),
    "CTU":({"CU","RESET","PV"},{"Q","CV"}),
    "CTD":({"CD","LOAD","PV"},{"Q","CV"}),
    "CTUD":({"CU","CD","RESET","LOAD","PV"},{"QU","QD","CV"}),
    "RTC":({"EN","PDT"},{"Q","CDT"}),
}

def read_source(path, encoding):
    b=path.read_bytes()
    if encoding!="auto": return b.decode(encoding)
    if b.startswith((b"\xff\xfe",b"\xfe\xff")): return b.decode("utf-16")
    return b.decode("utf-8-sig")

def mask(s):
    """Remove string/comment content but preserve newline and character offsets."""
    out=list(s)
    problems=[]
    i=0
    def erase(a,b):
        for j in range(a,b):
            if s[j] not in "\r\n":out[j]=" "
    while i<len(s):
        if s.startswith("(*",i):
            start=i;depth=1;i+=2
            while i<len(s) and depth:
                if s.startswith("(*",i):depth+=1;i+=2
                elif s.startswith("*)",i):depth-=1;i+=2
                else:i+=1
            erase(start,i)
            if depth:problems.append((start,"Unclosed block comment"))
        elif s.startswith("//",i):
            end=s.find("\n",i)
            if end<0:end=len(s)
            erase(i,end);i=end
        elif s[i] in ("'",'"'):
            start=i;quote=s[i];i+=1;closed=False
            while i<len(s):
                if s[i]=="$" and i+1<len(s):i+=2;continue
                if s[i]==quote:
                    if i+1<len(s) and s[i+1]==quote:i+=2;continue
                    i+=1;closed=True;break
                if s[i] in "\r\n":break
                i+=1
            erase(start,i)
            if not closed:problems.append((start,"Unclosed string literal"))
        else:i+=1
    return "".join(out),problems

def check_initializers(masked):
    """Check VAR initializers only. Ignore literal signs, exponents and date separators."""
    blocks = r"\bVAR(?:_\w+)?\b(.*?)\bEND_VAR\b"
    operators = r"[*/&<>]|(?<!:)=|\b(?:AND|OR|XOR|NOT|MOD)\b|\b[A-Za-z_]\w*\s*\(|[\w)\]]\s*[+-]"
    for block in re.finditer(blocks, masked, re.I | re.S):
        for init in re.finditer(r":=([^;]*);", block[1]):
            value = re.sub(r"\b(?:D|DATE|DT|DATE_AND_TIME)#\d{4}-\d\d?-\d\d?(?:-\d+:\d+:\d+(?:\.\d+)?)?", "0", init[1], flags=re.I)
            value = re.sub(r"(?<=\d)[eE][+-](?=\d)", "E", value)
            if re.search(operators, value, re.I):
                yield (block.start(1) + init.start(), "Expression in declaration initializer; precompute a literal or assign in executable code")

def review(source,edge_pins="auto"):
    # Select a consistent input/output pair per instance. Never infer a library version.
    profiles={"s1":("S1","Q0"),"clk":("CLK","Q")}
    allowed=set(profiles) if edge_pins=="auto" else {edge_pins}
    selected={}
    def check_pin(match,kind,pin,side,offset):
        pin=pin.upper()
        if kind in ("R_TRIG","F_TRIG"):
            key=match[1].casefold()
            valid={k for k in allowed if (pin in profiles[k] if side is None else pin==profiles[k][side])}
            if valid:
                if not selected.get(key,allowed) & valid:
                    issues.append((offset,f"{kind} {match[1]} mixes edge pin profiles; verify .pli"))
                else:
                    selected[key]=valid
                return
            expected=edge_pins+" edge profile"
        else:
            if pin in (PINS[kind][0]|PINS[kind][1] if side is None else PINS[kind][side]):
                return
            expected="V5.00 examples"
        issues.append((offset,f"{kind}.{pin} unexpected name or direction for {expected}; verify .pli"))
    s,issues=mask(source); issues=list(issues)
    issues.extend(check_initializers(s))
    stack=[]; brackets=[]
    for m in re.finditer(r"[A-Za-z_]\w*|[()\[\]]",s):
        t=m[0].upper()
        if t in PAIRS:
            stack.append((t,m.start()))
        elif t in CLOSERS:
            if not stack or PAIRS[stack[-1][0]]!=t:
                issues.append((m.start(),f"Unmatched {t}; review block nesting"))
            else:stack.pop()
        elif t in ("(","["):
            brackets.append((t,m.start()))
        elif t in (")","]"):
            expected="(" if t==")" else "["
            if not brackets or brackets[-1][0]!=expected:
                issues.append((m.start(),f"Unmatched delimiter {t}"))
            else:brackets.pop()
    for t,offset in stack:
        issues.append((offset,f"{t} has no matching {PAIRS[t]}"))
    for t,offset in brackets:
        issues.append((offset,f"Unclosed delimiter {t}"))
    for m in re.finditer(r"==|!=|&&|\|\|",s):
        issues.append((m.start(),f"Foreign-style operator {m[0]}; verify IEC ST spelling"))
    for m in re.finditer(r"\b(?:LINT|ULINT|LWORD|LDT|LTIME|DTL|S5TIME)\b",s,re.I):
        issues.append((m.start(),f"{m[0]} support not established by Chapter 14.2; verify target"))
    # Simple declarations only, intentionally don't attempt global or qualified symbols.
    instances={}
    int_types={}
    for m in re.finditer(r"(?im)^\s*([A-Za-z_]\w*)\s*:\s*(?:ARRAY\s*\[[^\]]+\]\s*OF\s+)?([A-Za-z_]\w*)\s*(?:;|:=)",s):
        if m[2].upper() in PINS:instances[m[1].casefold()]=m[2].upper()
        if m[2].upper() in {"SINT","USINT","INT","UINT","DINT","UDINT"}:
            int_types[m[1].casefold()]=m[2].upper()
    # Only direct operands in the current file; no claim about complex expressions.
    for m in re.finditer(r"\b([A-Za-z_]\w*)\s+(AND|OR|XOR)\s+([A-Za-z_]\w*)\b",s,re.I):
        kinds=[int_types.get(m[n].casefold()) for n in (1,3)]
        if any(kinds):
            issues.append((m.start(),f"{m[2].upper()} direct integer operand ({', '.join(k for k in kinds if k)}); manual §14.2.2.3 permits BOOL/BYTE/WORD/DWORD; verify conversion"))
    for m in re.finditer(r"\bNOT\s+([A-Za-z_]\w*)\b",s,re.I):
        if (kind:=int_types.get(m[1].casefold())):
            issues.append((m.start(),f"NOT direct {kind} operand; manual §14.2.2.3 permits BOOL/BYTE/WORD/DWORD"))
    for m in re.finditer(r"(?:/|\bMOD\b)\s*0\b(?![.#eE])",s,re.I):
        issues.append((m.start(),"Literal zero divisor; review exception and fault handling"))
    for m in re.finditer(r"\b([A-Za-z_]\w*)(?:\s*\[[^\]]+\])?\s*\.\s*([A-Za-z_]\w*)",s):
        kind=instances.get(m[1].casefold())
        if kind:check_pin(m,kind,m[2],None,m.start())
    for m in re.finditer(r"\b([A-Za-z_]\w*)(?:\s*\[[^\]]+\])?\s*\(",s):
        kind=instances.get(m[1].casefold())
        if not kind:continue
        depth=1;st=m.end();pos=st;parts=[]
        while pos<len(s) and depth:
            c=s[pos]
            if c=="(":depth+=1
            elif c==")":depth-=1
            elif c=="," and depth==1:parts.append((st,s[st:pos]));st=pos+1
            if depth==0:parts.append((st,s[st:pos]))
            pos+=1
        for offset,part in parts:
            n=re.match(r"\s*([A-Za-z_]\w*)\s*(:=|=>)",part)
            if not n:continue
            check_pin(m,kind,n[1],0 if n[2]==":=" else 1,offset+n.start(1))
    return sorted((source.count("\n",0,offset)+1,msg) for offset,msg in issues)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("path",type=Path)
    p.add_argument("--encoding",default="auto",help="auto=Unicode BOM/UTF-8; e.g. cp949 for legacy files")
    p.add_argument("--include-generated",action="store_true")
    p.add_argument("--edge-pins",choices=("auto","s1","clk"),default="auto",
                   help="R_TRIG/F_TRIG: auto checks pair consistency per instance; s1=S1/Q0, clk=CLK/Q")
    a=p.parse_args()
    if a.path.is_file():
        files=[a.path] if a.path.suffix.lower() in SUFFIXES else []
    elif a.path.is_dir():
        files=sorted(x for x in a.path.rglob("*") if x.is_file() and x.suffix.lower() in SUFFIXES
                     and (a.include_generated or not EXCLUDE.intersection(y.lower() for y in x.relative_to(a.path).parts[:-1])))
    else:files=[]
    if not files:
        print("No .st/.gvl/.dt files found.",file=sys.stderr);return 2
    total=0;failed=0
    for f in files:
        try: findings=review(read_source(f,a.encoding),a.edge_pins)
        except (OSError,UnicodeError,LookupError) as exc:
            print(f"{f}: not reviewed ({exc})");failed+=1;continue
        for line,msg in findings:print(f"{f}:{line}: REVIEW: {msg}")
        total+=len(findings)
    print(f"Advisory scan: {len(files)-failed}/{len(files)} files read; {total} findings; {failed} unreadable.")
    print("No actual compile, type resolution, library binding, or runtime verification performed.")
    return 2 if failed else (1 if total else 0)

if __name__=="__main__":
    if hasattr(sys.stdout,"reconfigure"):sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
