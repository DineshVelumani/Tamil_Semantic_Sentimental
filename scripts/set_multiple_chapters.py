import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "database" / "thiruvasagam_db.json"

RANGES = [
    (40, 49, "ADAIKKALA PATHU"),
    (50, 59, "ADHISAYA PATHU"),
    (60, 69, "CHENNIP PATHU"),
]

SAMPLE = [40, 50, 60]

def load_db(path: Path):
    text = path.read_text(encoding='utf-8')
    data = json.loads(text)
    if isinstance(data, dict) and 'verses' in data and isinstance(data['verses'], list):
        return data, data['verses'], 'dict_with_verses'
    if isinstance(data, list):
        return data, data, 'list'
    # fallback: try to find list under any key
    for v in (data.values() if isinstance(data, dict) else []):
        if isinstance(v, list):
            return data, v, 'dict_values'
    raise RuntimeError('Unrecognized DB structure')

def backup(path: Path):
    bak = path.with_name(path.name + ".chapters_update.bak")
    bak.write_text(path.read_text(encoding='utf-8'), encoding='utf-8')
    return bak

def main():
    if not DB_PATH.exists():
        print(f"DB not found: {DB_PATH}")
        return

    print(f"Loading DB: {DB_PATH}")
    data, verses, container = load_db(DB_PATH)

    bak = backup(DB_PATH)
    print(f"Backup created: {bak}")

    counts = {}
    for start, end, chapter_name in RANGES:
        counts[chapter_name] = 0
        for v in verses:
            try:
                num = int(v.get('verse_number') or v.get('verse_num') or v.get('number'))
            except Exception:
                num = None
            if num is None:
                continue
            if start <= num <= end:
                v['chapter'] = chapter_name
                v['chapter_index'] = num - start + 1
                counts[chapter_name] += 1

    # write back preserving container shape when possible
    if container == 'dict_with_verses':
        data['verses'] = verses
        out = data
    else:
        out = verses

    DB_PATH.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding='utf-8')

    print("Update summary:")
    for chap, cnt in counts.items():
        print(f"  {chap}: updated {cnt} verses")

    # Print sample verses for quick verification
    print('\nSample verses:')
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

    print(json.dumps(sample_out, ensure_ascii=False, indent=2))

if __name__ == '__main__':
    main()
