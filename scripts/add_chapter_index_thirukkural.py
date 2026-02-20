import json
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "database" / "thirukkural_db.json"

def backup(path: Path):
    bak = path.with_name(path.name + ".chapteridx.bak")
    bak.write_text(path.read_text(encoding='utf-8'), encoding='utf-8')
    return bak

def main():
    if not DB_PATH.exists():
        print(f"DB not found: {DB_PATH}")
        return

    text = DB_PATH.read_text(encoding='utf-8')
    data = json.loads(text)

    # Expect structure: { "thirukkural": { "1": {...}, "2": {...}, ... } }
    if 'thirukkural' not in data or not isinstance(data['thirukkural'], dict):
        print('Unexpected DB format: expected top-level "thirukkural" mapping')
        return

    verses_map = data['thirukkural']

    # Sort keys numerically
    keys_sorted = sorted(verses_map.keys(), key=lambda k: int(k))

    updated = 0
    section_counters = defaultdict(int)
    prev_section = None
    current_counter = 0
    section_examples = defaultdict(list)

    for k in keys_sorted:
        v = verses_map[k]
        section = v.get('section') or ''

        # If section changed, reset counter
        if section != prev_section:
            current_counter = 1
            prev_section = section
        else:
            current_counter += 1

        # assign chapter_index
        old = v.get('chapter_index')
        if old != current_counter:
            v['chapter_index'] = current_counter
            updated += 1

        # collect a couple examples per section
        if len(section_examples[section]) < 3:
            try:
                num = int(k)
            except Exception:
                num = k
            section_examples[section].append({'verse_number': num, 'chapter_index': v['chapter_index'], 'verse': v.get('verse', '')[:60]})

        section_counters[section] = max(section_counters[section], current_counter)

    if updated == 0:
        print('No changes needed; all verses already have correct chapter_index.')
        return

    # backup then write
    bak = backup(DB_PATH)
    print(f'Backup created: {bak}')

    DB_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')

    print(f'Done. Updated {updated} verses with chapter_index.')
    print('\nPer-section counts (max chapter_index assigned):')
    for sec, cnt in section_counters.items():
        print(f'  "{sec}": {cnt}')

    print('\nSample examples per section:')
    for sec, examples in section_examples.items():
        print(f'--- {sec} ---')
        for ex in examples:
            print(f" {ex['verse_number']} -> chapter_index={ex['chapter_index']} verse-start={ex['verse']}")

if __name__ == '__main__':
    main()
