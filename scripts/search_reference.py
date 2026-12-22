#!/usr/bin/env python3
"""Search chapter metadata, optionally extract source pages from the exact local PDF."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "references"

def load():
    return json.loads((REF / "catalog.json").read_text(encoding="utf-8"))

def rank(row, query):
    q = query.casefold().strip()
    name = row.get("name", "").casefold()
    title = row["title"].casefold()
    sec = row["section"]
    lib = row.get("library", "").casefold()
    if q in (name, title, sec):
        return 100
    if any(n.casefold() == q for n, _ in row.get("constant_candidates", [])):
        return 98
    if name.startswith(q) or sec.startswith(q + "."):
        return 90
    if q in name or q in title:
        return 80
    if "_to_" in q and "*" in title:
        if any(re.fullmatch(re.escape(part.strip()).replace(r"\*", r"[a-z_0-9]+"), q)
               for part in title.split("/")):
            return 85
    hint = " ".join(row.get("prototype_candidates", [])).casefold()
    if q in hint:
        return 65
    if q in lib:
        return 50
    words = re.findall(r"[\w]+", q)
    if words and all(w in f"{title} {name} {lib} {hint}" for w in words):
        return 40
    return 0

def extract(pdf, first, last):
    if exe := shutil.which("pdftotext"):
        p = subprocess.run([exe, "-f", str(first), "-l", str(last), "-layout",
                            str(pdf), "-"], capture_output=True, check=True)
        return p.stdout.decode("utf-8", errors="replace")
    try:
        from pypdf import PdfReader
    except ImportError:
        raise RuntimeError("Install Poppler pdftotext or pypdf, or inspect the source PDF manually.")
    reader = PdfReader(pdf)
    return "\n".join(f"\n--- PDF page {i} ---\n" +
                     (reader.pages[i-1].extract_text() or "") for i in range(first,last+1))

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("query", help="Symbol, section number or library keyword")
    p.add_argument("--limit", type=int, default=12)
    p.add_argument("--library", help="Filter by library title")
    p.add_argument("--kind", choices=["FUN", "FB"])
    p.add_argument("--pdf", type=Path, help="Exact local M-Base V5.00 PDF")
    p.add_argument("--pages", action="store_true", help="Extract top hit's direct page range")
    p.add_argument("--max-pages", type=int, default=8)
    p.add_argument("--json", action="store_true")
    a=p.parse_args()
    if not a.query.strip() or not 1 <= a.limit <= 100 or not 1 <= a.max_pages <= 20:
        p.error("Nonempty query, limit 1–100, max-pages 1–20 required.")
    if a.pages and (not a.pdf or a.json):
        p.error("--pages requires --pdf and cannot be combined with --json.")
    rows=[(rank(r,a.query),r) for r in load()
          if (not a.library or a.library.casefold() in r.get("library","").casefold())
          and (not a.kind or r.get("kind")==a.kind)]
    hits=[r for score,r in sorted(rows,key=lambda x:-x[0]) if score>0][:a.limit]
    if a.json:
        print(json.dumps(hits,ensure_ascii=False,indent=2))
    else:
        if not hits:
            print("No indexed match. This does not establish lack of support. Search original manual or installed declarations.")
        for r in hits:
            print(f"{r['section']} | {r['title']} | pp. {r['start_page']}–{r['end_page']}"
                  + (f" | {r['library']}" if r.get("library") else ""))
            if r["subtree_end_page"]>r["end_page"]:
                print(f"  Subtree through approx. p. {r['subtree_end_page']}")
            for key in ("prototype_candidates","example_inputs","example_outputs","constant_candidates"):
                if r.get(key):
                    print("  "+key+": "+ json.dumps(r[key],ensure_ascii=False))
        if hits:
            print("Index hints only: verify complete signature, types, direction, version, and behavior in PDF / installed declaration.")
    if a.pages and hits:
        if not a.pdf.is_file():
            p.error("PDF not found.")
        manifest=json.loads((REF/"source-manifest.json").read_text(encoding="utf-8"))
        with a.pdf.open("rb") as f:
            digest=hashlib.file_digest(f,"sha256").hexdigest() if hasattr(hashlib,"file_digest") else hashlib.sha256(f.read()).hexdigest()
        if digest!=manifest["sha256"]:
            p.error("PDF checksum differs from the indexed version; verify edition/page mapping manually.")
        first=hits[0]["start_page"]
        last=min(hits[0]["end_page"],first+a.max_pages-1)
        print(f"\nOriginal source excerpt: pages {first}–{last}. Inspect tables/figures in PDF.")
        try:
            print(extract(a.pdf,first,last))
        except (RuntimeError, subprocess.CalledProcessError) as exc:
            print(str(exc),file=sys.stderr)
            return 2
    return 0

if __name__=="__main__":
    if hasattr(sys.stdout,"reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
