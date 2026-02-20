import json
import shutil
from pathlib import Path
import zipfile
import re
from datetime import datetime

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / 'database' / 'thiruvasagam_db.json'
DOCX_PATH = ROOT / 'database' / 'Sivapuranam_Complete_Titled.docx'
TS = datetime.now().strftime('%Y%m%d%H%M%S')
BACKUP_PATH = ROOT / 'database' / f'thiruvasagam_db.json.replace164.{TS}.bak'

if not DOCX_PATH.exists():
    raise SystemExit(f'DOCX not found: {DOCX_PATH}')

def read_docx_paragraphs(path: Path):
    # Lightweight docx text extraction without external deps
    with zipfile.ZipFile(path, 'r') as z:
        xml = z.read('word/document.xml').decode('utf-8')
    # Split into paragraphs
    ps = re.findall(r'<w:p[\s\S]*?>[\s\S]*?<\/w:p>', xml)
    paragraphs = []
    for p in ps:
        # Remove tags, keep text
        text = re.sub(r'<[^>]+>', '', p)
        text = text.replace('\u0000', '').strip()
        # collapse multiple spaces
        text = re.sub(r'\s+', ' ', text)
        if text:
            paragraphs.append(text)
    return paragraphs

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

print('Reading DOCX paragraphs...')
doc_paras = read_docx_paragraphs(DOCX_PATH)
# Heuristic: treat each non-empty paragraph as one verse
verses_from_doc = [p.strip() for p in doc_paras if p.strip()]
print('Extracted', len(verses_from_doc), 'paragraphs from DOCX')

# Prefer exactly 95
if len(verses_from_doc) != 95:
    print('Warning: DOCX contains', len(verses_from_doc), 'paragraphs; expected 95. Will use all paragraphs.')

n_new = len(verses_from_doc)
start_num = 164

# backup
shutil.copy2(DB_PATH, BACKUP_PATH)
print('Backup created:', BACKUP_PATH)

# determine block to replace: contiguous entries with same chapter starting at idx
j = idx
while j < len(verses) and verses[j].get('chapter') == orig_chapter:
    j += 1
block_len = j - idx
print('Replacing existing block length', block_len, 'entries starting at index', idx)

# build new entries
new_entries = []
for i, text in enumerate(verses_from_doc):
    e = {
        'verse_number': start_num + i,
        'verse': text,
        'meaning': verses[idx].get('meaning') if i == 0 else '',
        'chapter': orig_chapter,
        'section': orig_section,
        'chapter_index': (orig_chapter_index + i) if isinstance(orig_chapter_index, int) else None
    }
    new_entries.append(e)

# build new verses list
before = verses[:idx]
after = verses[j:]

# shift after entries' verse_number
shift = n_new - block_len
for k, v in enumerate(after):
    if isinstance(v.get('verse_number'), int):
        v['verse_number'] = v['verse_number'] + shift

new_verses = before + new_entries + after

# assign and write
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
