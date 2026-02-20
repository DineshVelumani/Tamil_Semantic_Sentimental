import json
import shutil
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "database" / "thiruvasagam_db.json"
BACKUP_PATH = ROOT / "database" / "thiruvasagam_db.json.bak"
CHAPTERS_OUT = ROOT / "database" / "thiruvasagam_chapters.json"


def main():
    if not DB_PATH.exists():
        print(f"Database not found: {DB_PATH}")
        return

    # Backup
    shutil.copy2(DB_PATH, BACKUP_PATH)
    print(f"Backup created: {BACKUP_PATH}")

    data = json.loads(DB_PATH.read_text(encoding="utf-8"))
    verses = data.get("verses", [])

    current = None
    filled = 0
    trimmed = 0
    seen_chapters = []

    for v in verses:
        chap = v.get("chapter", "")
        if isinstance(chap, str):
            chap_new = chap.strip()
        else:
            chap_new = chap

        if chap_new:
            # new explicit chapter marker
            if chap_new not in seen_chapters:
                seen_chapters.append(chap_new)
            current = chap_new
        else:
            # forward-fill from current if exists
            if current:
                chap_new = current
                filled += 1

        if v.get("chapter") != chap_new:
            v["chapter"] = chap_new
            trimmed += 1

    # Build chapters index (start/end verse numbers)
    chapters = []
    cur_name = None
    cur_start = None
    for v in verses:
        name = v.get("chapter", "")
        num = v.get("verse_number")
        if not name:
            continue
        if name != cur_name:
            if cur_name is not None:
                chapters.append({
                    "name": cur_name,
                    "start_verse": cur_start,
                    "end_verse": prev_num,
                    "count": prev_num - cur_start + 1,
                })
            cur_name = name
            cur_start = num
        prev_num = num

    if cur_name is not None:
        chapters.append({
            "name": cur_name,
            "start_verse": cur_start,
            "end_verse": prev_num,
            "count": prev_num - cur_start + 1,
        })

    # Save updated DB
    DB_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    CHAPTERS_OUT.write_text(json.dumps({"chapters": chapters}, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"Done. Trimmed/updated {trimmed} verse chapter fields; forward-filled {filled} empty entries.")
    print(f"Chapters detected: {len(chapters)}. Wrote {CHAPTERS_OUT}")


if __name__ == "__main__":
    main()
