"""Test to verify proper display of Thirukkural vs Random Text"""
import requests
import json

print("🧪 Testing Display Logic")
print("=" * 70)

def test_text(text, test_name):
    print(f"\n{test_name}")
    print(f"Input: {text}")
    
    try:
        r = requests.post('http://localhost:5000/analyze', json={'text': text}, timeout=5)
        if r.status_code == 200:
            result = r.json()
            data = result.get('data', {})
            
            print(f"Source: {data.get('source')}")
            print(f"Header: {data.get('header')}")
            print(f"Has Verse: {'Yes' if data.get('verse') else 'No'}")
            print(f"Has Meaning: {'Yes' if data.get('meaning') else 'No'}")
            
            # Check display logic
            if data.get('source') == 'thirukkural':
                print("✅ Should show: பாடல் + பொருள்")
            elif data.get('source') == 'random_text':
                print("✅ Should show: Only சுருக்கமாக (no பாடல் header)")
            
        else:
            print(f"❌ Error: {r.status_code}")
    except Exception as e:
        print(f"❌ Cannot connect to server: {e}")

# Test 1: Thirukkural verse
test_text(
    "அகர முதல எழுத்தெல்லாம் ஆதி பகவன் முதற்றே உலகு",
    "TEST 1: Thirukkural Verse"
)

# Test 2: Random text (single word)
test_text(
    "மனபாரங்களால்",
    "TEST 2: Random Word"
)

# Test 3: Random sentence
test_text(
    "நான் இன்று பள்ளிக்கு சென்றேன்",
    "TEST 3: Random Sentence"
)

print("\n" + "=" * 70)
print("\n✅ Tests completed!")
print("\n💡 Refresh your browser to see the updated display!")
