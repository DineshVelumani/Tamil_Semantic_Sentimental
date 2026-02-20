"""Check if the test verses are still in the new database"""
import json

with open('database/thiruvasagam_db.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

verses = data['verses']

print(f"Total verses in new database: {len(verses)}")
print("\n" + "="*80)

# Test verses from the accuracy test
test_verses = [
    "அத்தனெனக் கருளியவா றார்பெறுவார் அச்சோவே",
    "அறியும்வண்ணம் அருளியவா றார்பெறுவார் அச்சோவே",
    "ஐயன்எனக் கருளியவா றார்பெறுவார் அச்சோவே"
]

print("Searching for test verses:")
print("="*80)

for test_verse in test_verses:
    found = False
    for v in verses:
        if test_verse in v['verse'] or v['verse'] in test_verse:
            print(f"\n✅ FOUND: '{test_verse}'")
            print(f"   Verse #{v['verse_number']}: {v['verse']}")
            print(f"   Meaning: {v['meaning'][:80]}...")
            found = True
            break
    
    if not found:
        print(f"\n❌ NOT FOUND: '{test_verse}'")

# Check pattern
print("\n\n" + "="*80)
print("Verses ending with 'அச்சோவே':")
print("="*80)

ending_pattern = [v for v in verses if 'அச்சோவே' in v['verse']]
print(f"Found {len(ending_pattern)} verses with this pattern")

for v in ending_pattern[:10]:
    print(f"\n   #{v['verse_number']}: {v['verse'][:60]}...")
