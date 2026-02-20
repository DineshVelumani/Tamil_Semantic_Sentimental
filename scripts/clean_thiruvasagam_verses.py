import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "database" / "thiruvasagam_db.json"

def backup(path: Path):
    bak = path.with_suffix(path.suffix + ".versebak")
    path.write_text(path.read_text(encoding="utf-8"), encoding="utf-8")
    # also write an explicit copy file
    bak.write_text(path.read_text(encoding="utf-8"), encoding="utf-8")
    return bak

def clean_verse_text(s: str) -> str:
    if not s:
        return s
    original = s
    # Remove common leading enumeration markers at start of any line like: '1) ', '(2) ', '2. '
    s = re.sub(r"(?m)^\s*(?:\d+\)|\(\d+\)|\d+\.)\s*", "", s)
    # Remove trailing reference numbers at end of any line possibly preceded by invisible/space chars
    # Matches sequences like ' 418', '\u2060418', or many whitespace variants before digits at end
    s = re.sub(r"(?m)[\s\u2000-\u206F]*\d+\s*$", "", s)
    # Remove stray zero-width / formatting chars that sometimes appear before digits
    s = re.sub(r"[\u200B-\u200F\u2060]", "", s)
    # Trim again
    s = s.strip()
    return s

def main():
    if not DB_PATH.exists():
        print(f"DB file not found: {DB_PATH}")
        return
    print(f"Loading DB: {DB_PATH}")
    text = DB_PATH.read_text(encoding="utf-8")
    # create a readable backup with a timestamp-like suffix
    bak = DB_PATH.with_name(DB_PATH.name + ".bak")
    if not bak.exists():
        bak.write_text(text, encoding="utf-8")
        print(f"Backup created: {bak}")
    else:
        # also create .versebak to reflect this operation
        vb = DB_PATH.with_name(DB_PATH.name + ".versebak")
        vb.write_text(text, encoding="utf-8")
        print(f"Backup (alternate) created: {vb}")

    data = json.loads(text)
    # normalize to a list of verse dicts while preserving original container
    data_list = None
    container_type = None
    if isinstance(data, list):
        data_list = data
        container_type = 'list'
    elif isinstance(data, dict):
        if 'verses' in data and isinstance(data['verses'], list):
            data_list = data['verses']
            container_type = 'dict_with_verses'
        else:
            vals = list(data.values())
            if vals and isinstance(vals[0], dict) and 'verse' in vals[0]:
                data_list = vals
                container_type = 'dict_values'
    if data_list is None:
        print("Unexpected DB format: could not find list of verse objects.")
        return

    updated = 0
    for entry in data_list:
        if not isinstance(entry, dict):
            continue
        verse = entry.get("verse")
        if not verse or not isinstance(verse, str):
            continue
        cleaned = clean_verse_text(verse)
        if cleaned != verse:
            entry["verse"] = cleaned
            updated += 1

    if updated == 0:
        print("No verse fields needed cleaning.")
        return
    # write updated DB (preserve container shape when possible)
    if container_type == 'list':
        out = data_list
    elif container_type == 'dict_with_verses':
        data['verses'] = data_list
        out = data
    elif container_type == 'dict_values':
        # best-effort: write back a list (original mapping keys lost)
        out = data_list
    else:
        out = data_list

    DB_PATH.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Done. Updated {updated} verse fields in {DB_PATH.name}.")

if __name__ == '__main__':
    main()
