"""Test search accuracy for Thiruvasagam"""
import requests
import json

# Test exact verse from database
test_cases = [
    "அத்தனெனக் கருளியவா றார்பெறுவார் அச்சோவே",
    "அறியும்வண்ணம் அருளியவா றார்பெறுவார் அச்சோவே",
    "ஐயன்எனக் கருளியவா றார்பெறுவார் அச்சோவே"
]

print("Testing Thiruvasagam Search Accuracy")
print("="*80)

for i, verse_query in enumerate(test_cases, 1):
    print(f"\n{i}. Testing: {verse_query[:50]}...")
    
    try:
        response = requests.post(
            'http://localhost:5000/analyze',
            json={'text': verse_query, 'book': 'thiruvasagam'},
            timeout=5
        )
        
        if response.status_code == 200:
            result = response.json()
            
            print(f"   ✅ Found Verse #{result.get('verse_number')}")
            print(f"   📖 Verse: {result.get('verse', '')[:60]}...")
            print(f"   💡 Meaning: {result.get('meaning', '')[:80]}...")
            
            if result.get('confidence'):
                print(f"   📊 Confidence: {result.get('confidence')}%")
            if result.get('match_quality'):
                print(f"   🎯 Quality: {result.get('match_quality')}")
            
            # Check if verse matches query
            found_verse = result.get('verse', '').strip()
            if verse_query.strip() in found_verse or found_verse in verse_query.strip():
                print(f"   ✅ CORRECT MATCH")
            else:
                print(f"   ⚠️ MISMATCH - Found different verse")
        else:
            print(f"   ❌ Error: {response.status_code}")
    
    except Exception as e:
        print(f"   ❌ Error: {e}")

print("\n" + "="*80)
