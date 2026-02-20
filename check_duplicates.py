"""Detailed inspection of verse #3 and #7"""
import json

with open('database/thiruvasagam_db.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

verses = data['verses']

# Get verses 3 and 7
v3 = next((v for v in verses if v['verse_number'] == 3), None)
v7 = next((v for v in verses if v['verse_number'] == 7), None)

print("VERSE #3:")
print("="*80)
print(f"Verse: {v3['verse']}")
print(f"\nMeaning: {v3['meaning']}")

print("\n\nVERSE #7:")
print("="*80)
print(f"Verse: {v7['verse']}")
print(f"\nMeaning: {v7['meaning']}")

print("\n\nCOMPARISON:")
print("="*80)
if v3['verse'] == v7['verse']:
    print("⚠️ VERSES ARE IDENTICAL!")
    print("This means the database has duplicate verse text with different meanings.")
    print("This is likely correct - the same verse line may appear in different contexts.")
else:
    print("✅ Verses are different")

# Find all duplicate verse texts
print("\n\nCHECKING FOR ALL DUPLICATE VERSES:")
print("="*80)
verse_texts = {}
for v in verses:
    text = v['verse']
    if text not in verse_texts:
        verse_texts[text] = []
    verse_texts[text].append(v['verse_number'])

duplicates = {text: nums for text, nums in verse_texts.items() if len(nums) > 1}

print(f"\nFound {len(duplicates)} duplicate verse texts:")
for text, numbers in sorted(duplicates.items(), key=lambda x: min(x[1]))[:10]:
    print(f"\nVerse: {text[:70]}...")
    print(f"   Appears as: {numbers}")
