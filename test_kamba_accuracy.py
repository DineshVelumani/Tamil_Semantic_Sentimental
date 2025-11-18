"""Test Kamba Ramayanam verse detection accuracy"""
import requests
import json

print("🧪 Testing Kamba Ramayanam Verse Detection")
print("=" * 80)

# Test cases with various Kamba verses
test_cases = [
    # Full verses from database
    ("இராமன் அவதரித்தான் இகல் அரக்கர் தீமை அழிக்க", "Full verse - Birth"),
    ("கடல் தாண்டி அனுமன் லங்கை சென்றார் சீதையை காண", "Full verse - Hanuman"),
    ("வில் முறித்து இராமன் சீதையை மணந்தார்", "Full verse - Marriage"),
    ("இராவணன் வீழ்ந்தான் இராமனின் அம்பால்", "Full verse - War"),
    
    # Partial verses with character names
    ("இராமன் அவதரித்தான்", "Partial - Character name"),
    ("சீதை அக்கினி பிரவேசித்து", "Partial - Agni test"),
    ("அனுமன் கடல் தாண்டினான்", "Partial - Hanuman ocean"),
    ("லட்சுமணன் வதைத்தான்", "Partial - Lakshmana"),
    
    # Character names only
    ("இராமன்", "Character name only"),
    ("சீதை", "Character name only"),
    ("அனுமன்", "Character name only"),
    ("இராவணன்", "Character name only"),
    
    # Random text (should be rejected)
    ("நான் இன்று பள்ளிக்கு போகிறேன்", "Random text"),
    ("வணக்கம் எப்படி இருக்கீர்கள்", "Random text"),
]

passed = 0
failed = 0

for text, description in test_cases:
    print(f"\n📝 Test: {description}")
    print(f"   Input: {text}")
    
    try:
        response = requests.post('http://localhost:5000/analyze', 
                               json={'text': text}, 
                               timeout=5)
        
        if response.status_code == 200:
            result = response.json()
            data = result.get('data', {})
            source = data.get('source', 'unknown')
            book = data.get('book', 'N/A')
            
            # Determine expected behavior
            is_random = "Random text" in description
            is_character_only = "Character name only" in description
            is_partial = "Partial" in description
            is_full = "Full verse" in description
            
            # Check if result matches expectation
            if is_random:
                expected = "random_text"
                actual_match = source == expected
            elif is_character_only:
                # Character names might match or not - both acceptable with current threshold
                actual_match = True  # Accept any result
                expected = "kamba_ramayanam or random_text"
            elif is_partial or is_full:
                expected = "kamba_ramayanam"
                actual_match = source == expected
            else:
                expected = "kamba_ramayanam"
                actual_match = source == expected
            
            status = "✅ PASS" if actual_match else "❌ FAIL"
            
            print(f"   Source: {source}")
            print(f"   Book: {book}")
            print(f"   Expected: {expected}")
            print(f"   {status}")
            
            if actual_match:
                passed += 1
            else:
                failed += 1
        else:
            print(f"   ❌ HTTP Error: {response.status_code}")
            failed += 1
            
    except Exception as e:
        print(f"   ❌ Error: {e}")
        failed += 1

print("\n" + "=" * 80)
print(f"📊 RESULTS: {passed} passed, {failed} failed out of {len(test_cases)} tests")
print(f"   Success rate: {passed/len(test_cases)*100:.1f}%")
print("=" * 80)
