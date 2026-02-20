import json

# Load database
with open('database/thiruvasagam_db.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

print(f"📊 THIRUVASAGAM DATABASE ANALYSIS")
print(f"{'='*80}\n")
print(f"Total verses: {len(data['verses'])}\n")

# Analyze structure issues
issues = {
    'short_meanings': [],
    'long_meanings': [],
    'has_vilakam_marker': [],
    'meaning_starts_with_verse': [],
    'verse_has_explanation_words': []
}

for v in data['verses']:
    verse_num = v['verse_number']
    verse = v['verse']
    meaning = v['meaning']
    
    # Check for short meanings (<50 chars)
    if len(meaning) < 50:
        issues['short_meanings'].append(verse_num)
    
    # Check for very long meanings (>500 chars)
    if len(meaning) > 500:
        issues['long_meanings'].append(verse_num)
    
    # Check if meaning has விளக்கம் marker
    if 'விளக்கம்' in meaning:
        issues['has_vilakam_marker'].append(verse_num)
    
    # Check if verse has explanation words
    explanation_words = ['என்று', 'என்கிறார்', 'கூறுகிறார்', 'வியக்கிறார்', 'பணிவுடன்']
    if any(word in verse for word in explanation_words):
        issues['verse_has_explanation_words'].append(verse_num)

print(f"🔍 ISSUES FOUND:\n")
print(f"Short meanings (<50 chars): {len(issues['short_meanings'])} verses")
if issues['short_meanings'][:10]:
    print(f"   Examples: {issues['short_meanings'][:10]}")

print(f"\nLong meanings (>500 chars): {len(issues['long_meanings'])} verses")
if issues['long_meanings'][:10]:
    print(f"   Examples: {issues['long_meanings'][:10]}")

print(f"\nMeanings with 'விளக்கம்' marker: {len(issues['has_vilakam_marker'])} verses")
if issues['has_vilakam_marker'][:10]:
    print(f"   Examples: {issues['has_vilakam_marker'][:10]}")

print(f"\nVerses with explanation words: {len(issues['verse_has_explanation_words'])} verses")
if issues['verse_has_explanation_words'][:10]:
    print(f"   Examples: {issues['verse_has_explanation_words'][:10]}")

# Show first 5 verses as examples
print(f"\n{'='*80}")
print(f"SAMPLE VERSES (First 5):\n")
for i in range(min(5, len(data['verses']))):
    v = data['verses'][i]
    print(f"Verse #{v['verse_number']}:")
    print(f"  Verse ({len(v['verse'])} chars): {v['verse'][:80]}...")
    print(f"  Meaning ({len(v['meaning'])} chars): {v['meaning'][:80]}...")
    print()
