import json
import shutil
from pathlib import Path
import re
from datetime import datetime

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / 'database' / 'thiruvasagam_db.json'
INPUT_PATH = ROOT / 'database' / 'sivapuranam_input.txt'
TS = datetime.now().strftime('%Y%m%d%H%M%S')
BACKUP_PATH = ROOT / 'database' / f'thiruvasagam_db.json.replace164.input.{TS}.bak'

if not INPUT_PATH.exists():
    raise SystemExit(f'Input file not found: {INPUT_PATH}')

print('Loading DB:', DB_PATH)
with DB_PATH.open('r', encoding='utf-8') as f:
    data = json.load(f)

verses = data.get('verses') if isinstance(data, dict) else data
if verses is None:
    raise SystemExit('Unexpected DB format: missing "verses"')

# find index of verse_number == 164
idx = next((i for i, v in enumerate(verses) if v.get('verse_number') == 164), None)
if idx is None:
    raise SystemExit('Verse 164 not found')

orig_chapter = verses[idx].get('chapter')
orig_section = verses[idx].get('section')
orig_chapter_index = verses[idx].get('chapter_index')
print(f'Found verse 164 at index {idx}, chapter={orig_chapter}, section={orig_section}, chapter_index={orig_chapter_index}')

# parse input file: capture first occurrence as verse text, second as meaning
pattern = re.compile(r'^\s*(\d+)\s*[:\)]\s*(.+)$')
entries = {}
with INPUT_PATH.open('r', encoding='utf-8') as f:
    for line in f:
        m = pattern.match(line)
        if not m:
            continue
        num = int(m.group(1))
        text = m.group(2).strip()
        if num not in entries:
            entries[num] = {'verse': text, 'meaning': ''}
        else:
            # second occurrence -> meaning (if empty)
            if not entries[num].get('meaning'):
                entries[num]['meaning'] = text

# collect numbers sorted
nums = sorted(entries.keys())
print('Parsed verse numbers from input:', nums[:5], '... total', len(nums))

# We expect 95 verses numbered 1..95
expected = list(range(1, 96))
missing = [n for n in expected if n not in entries]
if missing:
    print('Warning: missing verse numbers in input:', missing[:10], '...')

# build verses_from_input in order 1..95, using available entries
verses_from_input = []
for n in expected:
    e = entries.get(n)
    text = e['verse'] if e else ''
    meaning = e['meaning'] if e else ''
    verses_from_input.append({'verse': text, 'meaning': meaning})

n_new = len(verses_from_input)
start_num = 164

# backup
shutil.copy2(DB_PATH, BACKUP_PATH)
print('Backup created:', BACKUP_PATH)

# find end of block to replace: expand while chapter == orig_chapter starting at idx
j = idx
while j < len(verses) and verses[j].get('chapter') == orig_chapter:
    j += 1
block_len = j - idx
print('Replacing existing block length', block_len, 'entries starting at index', idx)

# build new entries with updated verse_number and chapter_index
new_entries = []
for i, item in enumerate(verses_from_input):
    num = start_num + i
    entry = {
        'verse_number': num,
        'verse': item['verse'],
        'meaning': item['meaning'],
        'chapter': orig_chapter,
        'section': orig_section,
        'chapter_index': (orig_chapter_index + i) if isinstance(orig_chapter_index, int) else None
    }
    new_entries.append(entry)

# shift after entries' verse_number
before = verses[:idx]
after = verses[j:]
shift = n_new - block_len
for k, v in enumerate(after):
    if isinstance(v.get('verse_number'), int):
        v['verse_number'] = v['verse_number'] + shift

new_verses = before + new_entries + after

# write back
if isinstance(data, dict):
    data['verses'] = new_verses
else:
    data = new_verses

with DB_PATH.open('w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print('Wrote updated DB. New total verses:', len(new_verses))
print('Sample new verses 164-168:')
for e in new_entries[:5]:
    print(e['verse_number'], e['verse'][:120])
print('Done')
