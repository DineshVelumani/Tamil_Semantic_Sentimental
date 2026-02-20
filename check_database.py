"""Check database for missing verses and mismatched meanings"""
import json

# Check Thiruvasagam
print("="*80)
print("THIRUVASAGAM DATABASE VALIDATION")
print("="*80)

with open('database/thiruvasagam_db.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

verses = data['verses'] if isinstance(data, dict) else data

print(f"\n📊 Statistics:")
print(f"   Total verses: {len(verses)}")
print(f"   With meanings: {sum(1 for v in verses if v.get('meaning'))}")
print(f"   Missing meanings: {sum(1 for v in verses if not v.get('meaning'))}")

# Check for verse-meaning alignment issues
print(f"\n🔍 Checking first 10 verses for alignment:")
for i, v in enumerate(verses[:10]):
    verse_num = v.get('verse_number', i+1)
    verse_text = v.get('verse', '')
    meaning = v.get('meaning', '')
    
    # Check if verse and meaning seem aligned
    verse_preview = verse_text[:60] if verse_text else '[Empty]'
    meaning_preview = meaning[:80] if meaning else '[No meaning]'
    
    print(f"\n{verse_num}. {verse_preview}")
    print(f"   பொருள்: {meaning_preview}")
    
    # Flag potential issues
    if not verse_text:
        print("   ⚠️ WARNING: Empty verse")
    if not meaning:
        print("   ⚠️ WARNING: Missing meaning")
    if verse_text and meaning and len(verse_text) < 10:
        print("   ⚠️ WARNING: Very short verse (possible fragment)")

# Check for duplicate verse numbers
verse_numbers = [v.get('verse_number') for v in verses if v.get('verse_number')]
duplicates = [n for n in verse_numbers if verse_numbers.count(n) > 1]
if duplicates:
    print(f"\n⚠️ DUPLICATE VERSE NUMBERS FOUND: {set(duplicates)}")
else:
    print(f"\n✅ No duplicate verse numbers")

# Check verse numbering sequence
expected = list(range(1, len(verses) + 1))
actual = [v.get('verse_number', 0) for v in verses]
if actual != expected:
    print(f"\n⚠️ WARNING: Verse numbering is not sequential")
    print(f"   Expected: 1 to {len(verses)}")
    print(f"   Gaps or issues detected")
else:
    print(f"\n✅ Verse numbering is sequential (1 to {len(verses)})")

print("\n" + "="*80)
