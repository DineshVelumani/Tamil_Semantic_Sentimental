import requests
import json

# Test 1: Full first line of Thirukkural verse 1
response1 = requests.post(
    "http://localhost:5000/analyze",
    json={"text": "அகர முதல எழுத்தெல்லாம் ஆதி"},
    headers={"Content-Type": "application/json"}
)
print("="*60)
print("TEST 1: Thirukkural verse 1 (first line)")
print("="*60)
print(f"Found: {response1.json()['raw']['semantic']['found']}")
print(f"Source: {response1.json()['raw']['semantic']['source']}")
print(f"Book: {response1.json()['raw']['semantic']['book']}")

# Test 2: Kamba verse
response2 = requests.post(
    "http://localhost:5000/analyze",
    json={"text": "இராமன் அவதரித்தான் இகல் அரக்கர்"},
    headers={"Content-Type": "application/json"}
)
print("\n" + "="*60)
print("TEST 2: Kamba Ramayanam verse 3 (first line)")
print("="*60)
print(f"Found: {response2.json()['raw']['semantic']['found']}")
print(f"Source: {response2.json()['raw']['semantic']['source']}")
print(f"Book: {response2.json()['raw']['semantic']['book']}")

# Test 3: Random text
response3 = requests.post(
    "http://localhost:5000/analyze",
    json={"text": "நான் பள்ளிக்கு போகிறேன்"},
    headers={"Content-Type": "application/json"}
)
print("\n" + "="*60)
print("TEST 3: Random text (modern sentence)")
print("="*60)
print(f"Found: {response3.json()['raw']['semantic']['found']}")
print(f"Source: {response3.json()['raw']['semantic']['source']}")
print(f"Meaning: {response3.json()['raw']['semantic']['meaning'][:100]}...")

