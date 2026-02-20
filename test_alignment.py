"""Comprehensive accuracy test - verify verse-meaning alignment"""
import requests
import json

BASE_URL = "http://localhost:5000"

# Load database to compare
with open('database/thiruvasagam_db.json', 'r', encoding='utf-8') as f:
    db = json.load(f)

verses_db = {v['verse_number']: v for v in db['verses']}

print("="*80)
print("COMPREHENSIVE VERSE-MEANING ALIGNMENT TEST")
print("="*80)

# Test multiple verses from different sections
test_verses = [
    verses_db[1]['verse'],   # Verse 1
    verses_db[2]['verse'],   # Verse 2
    verses_db[3]['verse'],   # Verse 3
    verses_db[5]['verse'],   # Verse 5
    verses_db[10]['verse'],  # Verse 10
    verses_db[20]['verse'],  # Verse 20
    verses_db[50]['verse'],  # Verse 50
]

mismatches = []

for i, test_verse in enumerate(test_verses, 1):
    # Find expected verse in database
    expected = None
    for v in db['verses']:
        if v['verse'].strip() == test_verse.strip():
            expected = v
            break
    
    if not expected:
        print(f"\n❌ Test {i}: Could not find verse in database!")
        continue
    
    # Search via API
    try:
        response = requests.post(f"{BASE_URL}/analyze", 
                                json={"query": test_verse, "book_type": "thiruvasagam"},
                                timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            
            if data.get('success'):
                returned_verse = data.get('verse', '').strip()
                returned_meaning = data.get('meaning', '').strip()
                returned_number = data.get('verse_number')
                
                expected_verse = expected['verse'].strip()
                expected_meaning = expected['meaning'].strip()
                expected_number = expected['verse_number']
                
                print(f"\n{'='*80}")
                print(f"Test {i}: Verse #{expected_number}")
                print(f"{'='*80}")
                print(f"Query: {test_verse[:60]}...")
                
                # Check if verse matches
                verse_match = returned_verse == expected_verse
                meaning_match = returned_meaning == expected_meaning
                number_match = returned_number == expected_number
                
                print(f"\n📖 Expected Verse #{expected_number}:")
                print(f"   {expected_verse[:70]}...")
                print(f"\n📖 Returned Verse #{returned_number}:")
                print(f"   {returned_verse[:70]}...")
                
                if verse_match:
                    print(f"\n✅ VERSE MATCHES")
                else:
                    print(f"\n❌ VERSE MISMATCH")
                    mismatches.append({
                        'test': i,
                        'expected_num': expected_number,
                        'returned_num': returned_number,
                        'issue': 'verse_mismatch'
                    })
                
                print(f"\n💡 Expected Meaning:")
                print(f"   {expected_meaning[:100]}...")
                print(f"\n💡 Returned Meaning:")
                print(f"   {returned_meaning[:100]}...")
                
                if meaning_match:
                    print(f"\n✅ MEANING MATCHES")
                else:
                    print(f"\n❌ MEANING MISMATCH")
                    mismatches.append({
                        'test': i,
                        'expected_num': expected_number,
                        'returned_num': returned_number,
                        'issue': 'meaning_mismatch'
                    })
                
                if number_match and verse_match and meaning_match:
                    print(f"\n🎯 PERFECT MATCH - All correct!")
                else:
                    print(f"\n⚠️ ALIGNMENT ISSUE DETECTED")
                    
    except Exception as e:
        print(f"\n❌ Test {i} ERROR: {e}")
        mismatches.append({
            'test': i,
            'expected_num': expected['verse_number'],
            'issue': f'api_error: {e}'
        })

print("\n" + "="*80)
print("SUMMARY")
print("="*80)

if mismatches:
    print(f"\n⚠️ Found {len(mismatches)} issues:")
    for m in mismatches:
        print(f"   Test {m['test']}: Verse #{m.get('expected_num')} - {m['issue']}")
    print(f"\n❌ Accuracy: {((len(test_verses) - len(mismatches)) / len(test_verses) * 100):.1f}%")
else:
    print(f"\n✅ ALL TESTS PASSED - 100% accuracy!")
    print(f"   Tested {len(test_verses)} verses across the database")

print("\n" + "="*80)
