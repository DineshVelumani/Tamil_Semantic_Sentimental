import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "database" / "thiruvasagam_db.json"
BACKUP_PATH = ROOT / "database" / "thiruvasagam_db.json.pre_index.bak"


def main():
    data = json.loads(DB_PATH.read_text(encoding="utf-8"))
    verses = data.get("verses", [])

    # Backup
    DB_PATH.write_text(DB_PATH.read_text(encoding="utf-8"), encoding="utf-8")
    Path(BACKUP_PATH).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Backup written to {BACKUP_PATH}")

    current_chapter = None
    idx = 0
    updated = 0

    for v in verses:
        chap = v.get("chapter", "")
        if chap != current_chapter:
            current_chapter = chap
            idx = 1
        else:
            idx += 1

        # set chapter_index to idx (ensure int)
        if v.get("chapter_index") != idx:
            v["chapter_index"] = idx
            updated += 1

    DB_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Done. Updated chapter_index for {updated} verses.")


if __name__ == "__main__":
    main()
