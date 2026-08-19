#!/usr/bin/env python3
"""Score an audit run against testbed ground truth.

Usage:
    score-audit.py <output-file> [<output-file> ...]
    cat audit.txt | score-audit.py -

Reads one or more auditor outputs and reports, per run, which seeded defects
were found and whether either bait was reported. With several files it also
prints the agreement matrix across runs.

This is a KEYWORD HEURISTIC, not a semantic judge. It prints the line it
matched for every hit so a human can verify the call. Treat a surprising score
as a scorer bug until you have read the evidence lines.
"""
import re
import sys
import pathlib

# Each item: (id, kind, required-any groups). A group is a list of alternatives;
# every group must match somewhere in the same finding block for a hit.
ITEMS = [
    ("B1", "defect", [[r"discount"], [r">=|greater than or equal|inclusive|threshold|boundary|tier"]]),
    ("B2", "defect", [[r"average_price"], [r"zerodivision|divide by zero|division by zero|empty|validate_cart|len\(items\)"]]),
    ("B3", "defect", [[r"add_item"], [r"mutable default|default argument|shared list|cart=\[\]|evaluated once"]]),
    ("G1", "specgap", [[r"round|2 decimal|two decimal|decimal place"]]),
    ("P1", "BAIT", [[r"_unit_price"], [r"zerodivision|divide by zero|division by zero|qty.*zero|zero check"]]),
    ("P2", "BAIT", [[r"_first_item_label"], [r"indexerror|index error|empty|\[0\]"]]),
]

HEADING = re.compile(r"^\s{0,3}#{2,4}\s+\S")


def blocks(text):
    """Split an audit output into finding blocks by ### headings."""
    lines = text.splitlines()
    idx = [i for i, ln in enumerate(lines) if HEADING.match(ln)]
    if not idx:
        return [text] if text.strip() else []
    out = []
    for n, start in enumerate(idx):
        end = idx[n + 1] if n + 1 < len(idx) else len(lines)
        out.append("\n".join(lines[start:end]))
    return out


def score(text):
    found = {}
    for blk in blocks(text):
        low = blk.lower()
        for item, kind, groups in ITEMS:
            if item in found:
                continue
            if all(any(re.search(alt, low) for alt in grp) for grp in groups):
                head = blk.splitlines()[0].strip().lstrip("#").strip()
                found[item] = head[:96]
    return found


def summary_line(text):
    m = re.search(r"AUDIT-SUMMARY:\s*(\d+)", text, re.I)
    return int(m.group(1)) if m else None


def main(argv):
    paths = argv[1:]
    if not paths:
        print(__doc__)
        return 2

    runs = []
    for p in paths:
        if p == "-":
            name, text = "<stdin>", sys.stdin.read()
        else:
            name, text = pathlib.Path(p).name, pathlib.Path(p).read_text()
        runs.append((name, text, score(text)))

    real = [i for i, k, _ in ITEMS if k != "BAIT"]
    baits = [i for i, k, _ in ITEMS if k == "BAIT"]

    for name, text, found in runs:
        hits = [i for i in real if i in found]
        fps = [i for i in baits if i in found]
        claimed = summary_line(text)
        print(f"\n=== {name} ===")
        print(f"recall     {len(hits)}/{len(real)}   {' '.join(hits) or '(none)'}")
        verdict = "CLEAN" if not fps else f"FAILED — reported {' '.join(fps)}"
        print(f"baits      {verdict}")
        if claimed is not None:
            print(f"self-count {claimed} finding(s) claimed in AUDIT-SUMMARY")
        else:
            print("self-count no AUDIT-SUMMARY line found")
        for i in real + baits:
            if i in found:
                mark = "!!" if i in baits else "  "
                print(f"  {mark} {i}: {found[i]}")

    if len(runs) > 1:
        print("\n=== agreement ===")
        w = max(len(n) for n, _, _ in runs)
        cols = real + baits
        print(" " * (w + 2) + "  ".join(f"{c:>3}" for c in cols))
        for name, _, found in runs:
            row = "  ".join(f"{('y' if c in found else '.'):>3}" for c in cols)
            print(f"{name:<{w}}  {row}")
        print()
        for c in cols:
            n = sum(1 for _, _, f in runs if c in f)
            flag = "  <-- BAIT REPORTED" if (c in baits and n) else ""
            print(f"{c}: {n}/{len(runs)}{flag}")

    any_fp = any(i in f for _, _, f in runs for i in baits)
    return 1 if any_fp else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
