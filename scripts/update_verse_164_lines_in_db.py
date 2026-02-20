import json
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / 'database' / 'thiruvasagam_db.json'
BACKUP = ROOT / 'database' / 'thiruvasagam_db.json.verse164_lines.bak'

print('Loading DB:', DB_PATH)
with DB_PATH.open('r', encoding='utf-8') as f:
    data = json.load(f)

verses = data.get('verses') if isinstance(data, dict) else data
if verses is None:
    raise SystemExit('Unexpected DB format: missing "verses"')

entry = next((v for v in verses if v.get('verse_number') == 164), None)
if not entry:
    raise SystemExit('Verse 164 not found')

original_verse = entry.get('verse', '')
lines = [ln.strip() for ln in original_verse.split('\n') if ln.strip()]

print(f'Found verse 164: {len(lines)} lines')
print('Backing up DB to', BACKUP)
shutil.copy2(DB_PATH, BACKUP)

# Update entry
entry['verse_lines'] = lines
entry['line_count'] = len(lines)

# Save DB
print('Writing updated DB...')
with DB_PATH.open('w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print('Done. First 10 lines:')
for i, ln in enumerate(lines[:10], 1):
    print(f'{i}: {ln}')
print('Total lines:', len(lines))
