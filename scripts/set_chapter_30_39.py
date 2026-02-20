import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "database" / "thiruvasagam_db.json"
BACKUP = ROOT / "database" / "thiruvasagam_db.json.30_39.bak"

def main():
    if not DB.exists():
        print(f"DB not found: {DB}")
        return

    shutil.copy2(DB, BACKUP)
    print(f"Backup created: {BACKUP}")

    data = json.loads(DB.read_text(encoding='utf-8'))
    verses = data.get('verses', [])

    updated = 0
    for v in verses:
        num = v.get('verse_number')
        if isinstance(num, int) and 30 <= num <= 39:
            new_idx = num - 29  # 30 -> 1, 39 -> 10
            v['chapter'] = 'AASAIP PATHU'
            v['chapter_index'] = new_idx
            updated += 1

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f"Updated {updated} verses (30-39 -> AASAIP PATHU, chapter_index 1..10)")

if __name__ == '__main__':
    main()
