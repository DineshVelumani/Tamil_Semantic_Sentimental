"""Find duplicate or similar verse patterns"""
import json

with open('database/thiruvasagam_db.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

verses = data['verses']

# Find verses with similar patterns
pattern = 'ஐயன்'
print(f"Searching for verses containing '{pattern}':")
print("="*80)

matches = [v for v in verses if pattern in v.get('verse', '')]

print(f"\nFound {len(matches)} verses:")
for v in matches:
    print(f"\n#{v['verse_number']}: {v['verse']}")
    print(f"   Meaning: {v['meaning'][:100]}...")

# Check for verses ending with similar patterns
ending_pattern = 'அச்சோவே'
print(f"\n\nVerses ending with '{ending_pattern}':")
print("="*80)

similar = [v for v in verses if ending_pattern in v.get('verse', '')][:15]
for v in similar:
    print(f"\n#{v['verse_number']}: {v['verse'][:60]}...")
