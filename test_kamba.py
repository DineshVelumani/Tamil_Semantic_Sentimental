import requests

# Test full Kamba verse
text = "இராமன் அவதரித்தான் இகல் அரக்கர் தீமை அழிக்க தேவர் மகிழ்ந்தனர்"
r = requests.post('http://localhost:5000/analyze', json={'text': text})
data = r.json()

print(f"Input: {text}")
print(f"Found: {data['raw']['semantic']['found']}")
print(f"Source: {data['raw']['semantic']['source']}")
print(f"Book: {data['raw']['semantic']['book']}")
if data['raw']['semantic']['found']:
    print(f"Verse: {data['raw']['semantic']['verse'][:80]}...")
    print(f"Confidence: {data['raw']['semantic']['confidence']}")
