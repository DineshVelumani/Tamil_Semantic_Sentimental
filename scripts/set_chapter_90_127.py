import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "database" / "thiruvasagam_db.json"

START = 90
END = 127
CHAPTER_NAME = "NEETHAL VINNAPPAM"
START_INDEX = 11

SAMPLE = [90, 127, 128]

def load_db(path: Path):
    text = path.read_text(encoding='utf-8')
    data = json.loads(text)
    if isinstance(data, dict) and 'verses' in data and isinstance(data['verses'], list):
        return data, data['verses'], 'dict_with_verses'
    if isinstance(data, list):
        return data, data, 'list'
    for v in (data.values() if isinstance(data, dict) else []):
        if isinstance(v, list):
            return data, v, 'dict_values'
    raise RuntimeError('Unrecognized DB structure')

def backup(path: Path):
    bak = path.with_name(path.name + ".90_127.bak")
    bak.write_text(path.read_text(encoding='utf-8'), encoding='utf-8')
    return bak

def main():
    if not DB_PATH.exists():
        print(f"DB not found: {DB_PATH}")
        return

    data, verses, container = load_db(DB_PATH)
    bak = backup(DB_PATH)
    print(f"Backup created: {bak}")

    updated = 0
    for v in verses:
        try:
            num = int(v.get('verse_number') or v.get('verse_num') or v.get('number'))
        except Exception:
            num = None
        if num is None:
            continue
        if START <= num <= END:
            v['chapter'] = CHAPTER_NAME
            v['chapter_index'] = START_INDEX + (num - START)
            updated += 1

    # write back preserving container
    if container == 'dict_with_verses':
        data['verses'] = verses
        out = data
    else:
        out = verses

    DB_PATH.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding='utf-8')

    print(f"Done. Updated {updated} verses ({START}-{END}) -> {CHAPTER_NAME} starting index {START_INDEX}.")

    # Print samples for verification
    sample_out = []
    for v in verses:
        try:
            num = int(v.get('verse_number') or v.get('verse_num') or v.get('number'))
        except Exception:
            continue
        if num in SAMPLE:
            sample_out.append({
                'verse_number': num,
                'chapter': v.get('chapter'),
                'chapter_index': v.get('chapter_index'),
                'verse': v.get('verse')
            })

    print('\nSample verses:')
    print(json.dumps(sample_out, ensure_ascii=False, indent=2))

if __name__ == '__main__':
    main()
