import json
from pathlib import Path
p=Path(__file__).resolve().parents[1]/'database'/'thiruvasagam_db.json'
phrase='பூவேறு கோனும் புரந்தரனும் பொற்பமைந்த'
with p.open('r',encoding='utf-8') as f:
    j=json.load(f)
verses=j.get('verses',j)
for v in verses:
    if phrase in (v.get('verse') or ''):
        print(v.get('verse_number'), v.get('chapter'))
        print((v.get('verse') or '')[:300])
        break
else:
    print('NOT FOUND')
