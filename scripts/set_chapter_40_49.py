import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "database" / "thiruvasagam_db.json"

def main():
    if not DB_PATH.exists():
        print(f"DB file not found: {DB_PATH}")
        return

    text = DB_PATH.read_text(encoding='utf-8')
    bak = DB_PATH.with_name(DB_PATH.name + ".40_49.bak")
    if not bak.exists():
        bak.write_text(text, encoding='utf-8')
        print(f"Backup created: {bak}")
    else:
        print(f"Backup already exists: {bak}")

    data = json.loads(text)

    # Support shape with top-level 'verses' list or a direct list
    if isinstance(data, dict) and 'verses' in data and isinstance(data['verses'], list):
        verses = data['verses']
        container = 'dict'
    elif isinstance(data, list):
        verses = data
        container = 'list'
    else:
        print("Unexpected DB shape — cannot find verses list.")
        return

    updated = 0
    for v in verses:
        try:
            num = int(v.get('verse_number') or v.get('number') or 0)
        except Exception:
            continue
        if 40 <= num <= 49:
            new_chapter = "ADAIKKALA PATHU"
            new_index = (num - 40) + 1
            if v.get('chapter') != new_chapter or v.get('chapter_index') != new_index:
                v['chapter'] = new_chapter
                v['chapter_index'] = new_index
                updated += 1

    if updated == 0:
        print("No verses required updating (already set).")
        return

    # write back preserving container
    if container == 'dict':
        data['verses'] = verses
        out = data
    else:
        out = verses

    DB_PATH.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f"Done. Updated {updated} verses (40-49) to '{new_chapter}' with chapter_index 1..10.")

if __name__ == '__main__':
    main()
