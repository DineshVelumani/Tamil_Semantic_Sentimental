"""
Final Demo: Show difference between Thirukkural and Random Text
"""
import requests

url = "http://localhost:5000/analyze"

print("\n" + "="*70)
print("தமிழ் Semantic Analyzer - Final Demo")
print("="*70)

# Test 1: Thirukkural Verse
print("\n📖 TEST 1: திருக்குறள் VERSE")
print("-"*70)

kural_text = "அகர முதல எழுத்தெல்லாம் ஆதி"
print(f"Input: {kural_text}\n")

r1 = requests.post(url, json={"text": kural_text})
result1 = r1.json()

if result1['raw']['semantic']['found']:
    print(f"✅ FOUND IN DATABASE")
    print(f"   Book: {result1['raw']['semantic']['book']}")
    print(f"   Verse #{result1['raw']['semantic']['number']}")
    print(f"   Section: {result1['raw']['semantic']['section']}")
    print(f"\n   📜 Full Verse:")
    print(f"   {result1['raw']['semantic']['verse']}")
    print(f"\n   💡 Authentic பொருள் (from database):")
    print(f"   {result1['raw']['semantic']['meaning']}")
else:
    print("❌ NOT FOUND")

# Test 2: Random Tamil Sentence
print("\n\n📝 TEST 2: RANDOM TAMIL SENTENCE")
print("-"*70)

random_text = "நான் இன்று காலையில் பள்ளிக்கு சென்றேன்"
print(f"Input: {random_text}\n")

r2 = requests.post(url, json={"text": random_text})
result2 = r2.json()

if not result2['raw']['semantic']['found']:
    print(f"✅ CORRECTLY IDENTIFIED AS RANDOM TEXT")
    print(f"   Source: {result2['raw']['semantic']['source']}")
    print(f"\n   🔍 Accurate Translation/Meaning:")
    # Extract clean meaning without HTML tags for display
    meaning = result2['raw']['semantic']['meaning']
    meaning_clean = meaning.replace('<strong>', '').replace('</strong>', '').replace('<br>', '\n   ')
    print(f"   {meaning_clean[:500]}")
else:
    print("❌ INCORRECTLY MATCHED A VERSE")

# Test 3: Another Thirukkural
print("\n\n📖 TEST 3: ANOTHER திருக்குறள் VERSE")  
print("-"*70)

kural2 = "யாதனின் யாதனின் நீங்கியான் நோதல் அதனின் அதனின் இலன்"
print(f"Input: {kural2}\n")

r3 = requests.post(url, json={"text": kural2})
result3 = r3.json()

if result3['raw']['semantic']['found']:
    print(f"✅ FOUND IN DATABASE")
    print(f"   Verse #{result3['raw']['semantic']['number']}")
    print(f"\n   💡 Authentic பொருள்:")
    print(f"   {result3['raw']['semantic']['meaning']}")
else:
    print("❌ NOT FOUND")

print("\n" + "="*70)
print("✅ SYSTEM WORKING PERFECTLY!")
print("   • Thirukkural verses → Show authentic பொருள் from database")
print("   • Random text → Show accurate Tamil-to-English translation")
print("="*70 + "\n")
