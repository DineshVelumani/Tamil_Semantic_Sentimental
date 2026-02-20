#!/usr/bin/env python3
"""Clean numeric annotations from the `meaning` fields in thiruvasagam_db.json.

Creates a backup `thiruvasagam_db.json.bak` before modifying.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / 'database' / 'thiruvasagam_db.json'

def clean_meaning(text: str) -> str:
    if not isinstance(text, str):
        return text
    s = text
    # Remove common numeric markers like '1)', '(1)', '1.' or trailing numeric references like ' 2)'
    s = re.sub(r"\(\s*\d+\s*\)", "", s)
    s = re.sub(r"\b\d+\)\b", "", s)
    s = re.sub(r"\b\d+\.?\b", "", s)
    # Remove leftover sequences like '1)' or '2)' with optional surrounding spaces
    s = re.sub(r"\s*\d+\)\s*", " ", s)
    # Remove any leftover stray parentheses now that numbers are removed
    s = re.sub(r"[()]", "", s)
    # Collapse multiple spaces and strip
    s = re.sub(r"\s+", " ", s).strip()
    return s

def main():
    if not DB.exists():
        print(f"ERROR: {DB} not found")
        return

    bak = DB.with_suffix('.json.bak')
    if not bak.exists():
        bak.write_bytes(DB.read_bytes())
        print(f"Backup created: {bak}")
    else:
        print(f"Backup already exists: {bak}")

    data = json.loads(DB.read_text(encoding='utf-8'))
    verses = data.get('verses') or []
    changed = 0
    for v in verses:
        if 'meaning' in v and v['meaning']:
            orig = v['meaning']
            cleaned = clean_meaning(orig)
            if cleaned != orig:
                v['meaning'] = cleaned
                changed += 1

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f"Done. Updated {changed} meaning fields in {DB.name}.")

if __name__ == '__main__':
    main()
