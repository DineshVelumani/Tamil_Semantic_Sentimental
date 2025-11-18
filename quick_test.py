"""
Quick Test - Verify System is Working
Run this anytime to verify the system is functioning correctly
"""
import requests

url = "http://localhost:5000/analyze"

print("\n" + "="*70)
print("QUICK SYSTEM VERIFICATION")
print("="*70)

# Test 1: Thirukkural Verse
print("\n✓ Test 1: Thirukkural Verse Recognition")
r1 = requests.post(url, json={"text": "அகர முதல எழுத்தெல்லாம் ஆதி"})
result1 = r1.json()
if result1['raw']['semantic']['found']:
    print(f"  ✅ PASS - Found verse #{result1['raw']['semantic']['number']}")
    print(f"  பொருள்: {result1['raw']['semantic']['meaning'][:60]}...")
else:
    print(f"  ❌ FAIL - Verse not found")

# Test 2: Random Text (should show meaning)
print("\n✓ Test 2: Random Text Meaning")
r2 = requests.post(url, json={"text": "நான் இன்று சாப்பிட்டேன்"})
result2 = r2.json()
if not result2['raw']['semantic']['found']:
    meaning = result2['raw']['semantic']['meaning']
    if 'நான் = I' in meaning and 'இன்று = today' in meaning:
        print(f"  ✅ PASS - Shows accurate word-by-word translation")
    else:
        print(f"  ⚠️ PARTIAL - Found as random but meaning incomplete")
else:
    print(f"  ❌ FAIL - Incorrectly matched as verse")

# Test 3: Another Thirukkural
print("\n✓ Test 3: Another Thirukkural Verse")
r3 = requests.post(url, json={"text": "கற்க கசடறக் கற்பவை கற்றபின்"})
result3 = r3.json()
if result3['raw']['semantic']['found']:
    print(f"  ✅ PASS - Found verse #{result3['raw']['semantic']['number']}")
else:
    print(f"  ❌ FAIL - Verse not found")

# Test 4: Random sentence rejection
print("\n✓ Test 4: Random Sentence Rejection")
r4 = requests.post(url, json={"text": "நாங்கள் நேற்று விளையாடினோம்"})
result4 = r4.json()
if not result4['raw']['semantic']['found']:
    print(f"  ✅ PASS - Correctly rejected random sentence")
else:
    print(f"  ❌ FAIL - Incorrectly matched as verse #{result4['raw']['semantic']['number']}")

print("\n" + "="*70)
print("🎯 Quick verification complete!")
print("   Open http://localhost:5000 in browser to use the system")
print("="*70 + "\n")
