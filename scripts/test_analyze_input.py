import requests
import json

url = 'http://localhost:5000/analyze'
payload = {
    'text': 'போராடி தோற்பதும் வாழ்வின் ஒரு அங்கம் என்பதை மறந்துவிடாதீர்கள்...!',
    'book': 'thiruvasagam'
}

try:
    r = requests.post(url, json=payload, timeout=10)
    print('STATUS:', r.status_code)
    try:
        print(json.dumps(r.json(), ensure_ascii=False, indent=2))
    except Exception:
        print('RAW:', r.text)
except Exception as e:
    print('ERROR:', e)
