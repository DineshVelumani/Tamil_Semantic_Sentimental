"""Quick Kamba verse test"""
import requests
import time

time.sleep(2)

test_verse = "இராமன் அவதரித்தான் இகல் அரக்கர் தீமை அழிக்க தேவர் மகிழ்ந்தனர்"

try:
    r = requests.post('http://localhost:5000/analyze', json={'text': test_verse}, timeout=10)
    data = r.json()['data']
    
    print(f"Input: {test_verse}")
    print(f"Source: {data['source']}")
    print(f"Book: {data.get('book', 'N/A')}")
    print(f"Found verse: {'Yes' if 'verse' in data else 'No'}")
    
    if data['source'] == 'kamba_ramayanam':
        print("✅ SUCCESS: Kamba verse detected!")
    else:
        print("❌ FAIL: Not detected as Kamba verse")
        
except Exception as e:
    print(f"Error: {e}")
