#!/usr/bin/env python3
"""Check the manuscript against the canonical claim catalog.

* every `[claim: <name>]` tag names a row of docs/research_synthesis/CLAIM_CATALOG.md;
* no catalog "forbidden wording" sentence appears in the manuscript (case-insensitive);
* the scoped presentation firewall of scripts/verify_academic_presentation.py holds.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MANUSCRIPT = ROOT / "docs/paper/ReBaseGuard_manuscript.md"
CATALOG = ROOT / "docs/research_synthesis/CLAIM_CATALOG.md"
FIREWALL = (
    r"\b(first-ever|unprecedented|globally novel)\b",
    r"\b(is|are|was|were)\s+(universally safe|universally optimal)\b",
    r"\b(production proven|production-proven|production ready|production-ready)\b",
    r"\b(is|are)\s+(detector independent|detector-independent)\b",
    r"\b(is|are)\s+(distribution free|distribution-free)\b",
    r"\boperational phase transition (is )?proved\b",
    r"\b(is|was|has been)\s+(peer-reviewed|an accepted manuscript|a published paper)\b",
)


def catalog_rows() -> dict[str, list[str]]:
    rows = {}
    for line in CATALOG.read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 5 and cells[0] not in ("Claim", "---") and not set(cells[0]) <= {"-"}:
            rows[cells[0]] = [s.strip() for s in re.split(r";\s*", cells[-1]) if s.strip()]
    return rows


def main() -> int:
    text = MANUSCRIPT.read_text(encoding="utf-8")
    flat = re.sub(r"\s+", " ", text).lower()
    rows = catalog_rows()
    tags = re.findall(r"\[claim: ([^\]]+)\]", text)
    errors = [f"unknown claim tag: {t}" for t in tags if t not in rows]
    for name, forbidden in rows.items():
        for phrase in forbidden:
            p = re.sub(r"\s+", " ", phrase.rstrip(".")).lower()
            if len(p) > 12 and p in flat:
                errors.append(f"forbidden wording of '{name}' appears: {phrase}")
    for expr in FIREWALL:
        m = re.search(expr, text, flags=re.I)
        if m:
            errors.append(f"firewall phrase: {m.group(0)}")
    if not tags:
        errors.append("manuscript carries no claim tags")
    print(f"claim_tags={len(tags)} catalog_rows={len(rows)} errors={len(errors)}")
    for e in errors:
        print("  " + e)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
