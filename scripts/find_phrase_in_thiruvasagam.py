import json
from pathlib import Path

DB = Path(__file__).resolve().parents[1] / 'database' / 'thiruvasagam_db.json'
PHRASE = 'பல்லோரும் ஏத்தப் பணிந்து'

def main():
    data = json.loads(DB.read_text(encoding='utf-8'))
    if isinstance(data, dict) and 'verses' in data and isinstance(data['verses'], list):
        verses = data['verses']
    elif isinstance(data, list):
        verses = data
    else:
        # try values
        verses = []
        if isinstance(data, dict):
            for v in data.values():
                if isinstance(v, list):
                    verses = v
                    break

    found = []
    for v in verses:
        txt = (v.get('verse') or '')
        if PHRASE in txt:
            num = v.get('verse_number') or v.get('number') or v.get('verse_num')
            found.append((num, txt.strip()))

    if not found:
        print('No matches')
    else:
        for num, txt in found:
            print(f"FOUND: verse_number={num}")

if __name__ == '__main__':
    main()
