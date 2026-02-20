import json

# Load database
with open('database/thiruvasagam_db.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# Search for your verse in verse field
verse_matches = [v for v in data['verses'] if 'நரியைக்' in v['verse']]
print(f"Found {len(verse_matches)} verses containing 'நரியைக்' in VERSE field")
for v in verse_matches:
    print(f"  Verse #{v['verse_number']}: {v['verse'][:100]}...")

# Search for your verse in meaning field
meaning_matches = [v for v in data['verses'] if 'நரியைக்' in v['meaning']]
print(f"\nFound {len(meaning_matches)} verses containing 'நரியைக்' in MEANING field")
for v in meaning_matches:
    print(f"  Verse #{v['verse_number']}")
    print(f"    Verse: {v['verse'][:80]}...")
    print(f"    Meaning: {v['meaning'][:100]}...")
