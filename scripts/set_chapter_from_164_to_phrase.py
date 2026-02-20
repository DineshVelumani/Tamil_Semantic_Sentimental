import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "database" / "thiruvasagam_db.json"

START = 164
CHAPTER_NAME = "SIVAPURANAM"
END_PHRASE = "பல்லோரும் ஏத்தப் பணிந்து"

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
    bak = path.with_name(path.name + ".164_sivapuranam.bak")
    bak.write_text(path.read_text(encoding='utf-8'), encoding='utf-8')
    return bak

def find_end_verse(verses):
    # Look for exact or substring match of END_PHRASE in verse text
    for v in verses:
        try:
            num = int(v.get('verse_number') or v.get('verse_num') or v.get('number'))
        except Exception:
            continue
        verse_text = (v.get('verse') or v.get('verse_text') or "")
        if END_PHRASE in verse_text:
            return num
    return None

def main():
    if not DB_PATH.exists():
        print(f"DB not found: {DB_PATH}")
        return

    data, verses, container = load_db(DB_PATH)

    end_num = find_end_verse(verses)
    if end_num is None:
        print(f"Could not find a verse containing the phrase: '{END_PHRASE}'")
        # Provide a small sample of verses around START for manual inspection
        sample = []
        for v in verses:
            try:
                num = int(v.get('verse_number') or v.get('verse_num') or v.get('number'))
            except Exception:
                continue
            if START <= num < START + 10:
                sample.append({'verse_number': num, 'verse': v.get('verse', '')[:120]})
        print('\nSample verses starting at 164:')
        print(json.dumps(sample, ensure_ascii=False, indent=2))
        return

    if end_num < START:
        print(f"Found end verse {end_num} is before start {START}; aborting.")
        return

    print(f"Found end verse: {end_num}. Will set chapters for verses {START}..{end_num}.")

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
        if START <= num <= end_num:
            v['chapter'] = CHAPTER_NAME
            v['chapter_index'] = num - START + 1
            updated += 1

    # write back preserving container
    if container == 'dict_with_verses':
        data['verses'] = verses
        out = data
    else:
        out = verses

    DB_PATH.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f"Done. Updated {updated} verses ({START}..{end_num}) -> {CHAPTER_NAME}.")

    # Print verification samples: start and end
    sample_out = []
    for v in verses:
        try:
            num = int(v.get('verse_number') or v.get('verse_num') or v.get('number'))
        except Exception:
            continue
        if num in (START, end_num):
            sample_out.append({'verse_number': num, 'chapter': v.get('chapter'), 'chapter_index': v.get('chapter_index'), 'verse': v.get('verse')})

    import json as _j
    print('\nVerification samples:')
    print(_j.dumps(sample_out, ensure_ascii=False, indent=2))

if __name__ == '__main__':
    main()
