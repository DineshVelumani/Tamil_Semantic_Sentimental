import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / 'database' / 'thiruvasagam_db.json'
OUT_DIR = ROOT / 'database' / 'verse_lines'
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT_PATH = OUT_DIR / 'verse_164_lines.json'

with DB_PATH.open('r', encoding='utf-8') as f:
    data = json.load(f)

# data appears to be a list of verse dicts or a dict containing 'verses'.
verses = None
if isinstance(data, dict) and 'verses' in data:
    verses = data['verses']
elif isinstance(data, list):
    verses = data
else:
    raise SystemExit('Unexpected DB format')

entry = next((v for v in verses if v.get('verse_number') == 164), None)
if not entry:
    raise SystemExit('Verse 164 not found')

verse_text = entry.get('verse', '')
# Ensure we have actual newline characters (json loads handles escaped \n)
lines = [ln.strip() for ln in verse_text.split('\n') if ln.strip()]

out = {
    'verse_number': 164,
    'source': str(DB_PATH.name),
    'lines': lines,
    'line_count': len(lines)
}

with OUT_PATH.open('w', encoding='utf-8') as f:
    json.dump(out, f, ensure_ascii=False, indent=2)

print(f'Wrote {OUT_PATH} with {len(lines)} lines')
print('First 10 lines:')
for i, ln in enumerate(lines[:10], 1):
    print(f'{i}: {ln}')
