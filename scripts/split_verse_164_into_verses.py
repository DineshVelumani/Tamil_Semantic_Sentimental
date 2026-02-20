import json
import shutil
from pathlib import Path
from datetime import datetime

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / 'database' / 'thiruvasagam_db.json'
TS = datetime.now().strftime('%Y%m%d%H%M%S')
BACKUP_PATH = ROOT / 'database' / f'thiruvasagam_db.json.split164.{TS}.bak'

print('DB:', DB_PATH)
print('Backup:', BACKUP_PATH)

with DB_PATH.open('r', encoding='utf-8') as f:
    data = json.load(f)

verses = data.get('verses') if isinstance(data, dict) else data
if verses is None:
    raise SystemExit('Unexpected DB format: missing "verses"')

# locate index of verse_number == 164
idx = next((i for i, v in enumerate(verses) if v.get('verse_number') == 164), None)
if idx is None:
    raise SystemExit('Verse 164 not found in DB')

orig_entry = verses[idx]
orig_text = orig_entry.get('verse', '')
orig_meaning = orig_entry.get('meaning', '')
orig_chapter = orig_entry.get('chapter')
orig_section = orig_entry.get('section')
orig_chapter_index = orig_entry.get('chapter_index')

lines = [ln.strip() for ln in orig_text.split('\n') if ln.strip()]
if not lines:
    raise SystemExit('Verse 164 has no lines after splitting')

n_new = len(lines)
print(f'Verse 164 will be split into {n_new} separate verses')

# backup file
shutil.copy2(DB_PATH, BACKUP_PATH)
print('Backup created')

start_num = 164
# build new entries
new_entries = []
for i, line in enumerate(lines):
    entry = {
        'verse_number': start_num + i,
        'verse': line,
        'meaning': orig_meaning if i == 0 else '',
        'chapter': orig_chapter,
        'section': orig_section,
        'chapter_index': orig_chapter_index
    }
    new_entries.append(entry)

# build new verses list: before idx, new_entries, shift after
before = verses[:idx]
after = verses[idx+1:]

# shift verse_number for after entries
shift = n_new - 1
for v in after:
    if isinstance(v.get('verse_number'), int):
        v['verse_number'] = v['verse_number'] + shift

new_verses = before + new_entries + after

# assign back
if isinstance(data, dict):
    data['verses'] = new_verses
else:
    data = new_verses

# write updated DB
with DB_PATH.open('w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print('Wrote updated DB')
print('Sample new entries (first 10):')
for e in new_entries[:10]:
    print(e['verse_number'], e['verse'][:80])
print('Total verses now:', len(new_verses))
print('Done')
