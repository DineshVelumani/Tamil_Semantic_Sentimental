import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "database" / "thiruvasagam_db.json"
BACKUP = ROOT / "database" / "thiruvasagam_db.json.after_patch.bak"

def main():
    if not DB.exists():
        print(f"DB not found: {DB}")
        return

    # backup
    shutil.copy2(DB, BACKUP)
    print(f"Backup: {BACKUP}")

    data = json.loads(DB.read_text(encoding='utf-8'))
    verses = data.get('verses', [])

    updated = 0
    for v in verses:
        num = v.get('verse_number')
        if isinstance(num, int) and 20 <= num <= 29:
            new_idx = num - 19  # 20 -> 1, 29 -> 10
            if v.get('chapter') != 'ARPUTHA PATHIG' and v.get('chapter') != 'ARPUTHA PATHU' and v.get('chapter') != 'ARPUTHA PATHU':
                pass
            # set chapter and chapter_index unconditionally
            v['chapter'] = 'ARPUTHA PATHU'
            v['chapter_index'] = new_idx
            updated += 1

    DB.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f"Updated {updated} verses (20-29 -> ARPUTHA PATHU, chapter_index 1..10)")

if __name__ == '__main__':
    main()
