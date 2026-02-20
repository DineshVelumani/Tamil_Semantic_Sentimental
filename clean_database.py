"""Clean existing database by removing invalid entries"""
import json
import os
import datetime

def is_invalid_verse(verse_text):
    """Check if verse text is actually a header or invalid"""
    text = verse_text.strip()
    
    # Remove entries that are clearly headers
    invalid_patterns = [
        '➡ விளக்கம்:',
        'பாட்டு ',
        'Explanation:',
        ':::'
    ]
    
    for pattern in invalid_patterns:
        if pattern in text:
            return True
    
    # Remove very short entries (less than 10 chars)
    if len(text) < 10:
        return True
    
    return False

def clean_database():
    print("=" * 70)
    print("CLEANING EXISTING DATABASE")
    print("=" * 70)
    
    # Load existing database
    with open('database/thiruvasagam_db.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    original_count = len(data['verses'])
    print(f"\nOriginal verses: {original_count}")
    
    # Filter out invalid verses
    valid_verses = []
    removed_verses = []
    
    for v in data['verses']:
        if is_invalid_verse(v['verse']):
            removed_verses.append(v)
        else:
            valid_verses.append(v)
    
    print(f"Valid verses: {len(valid_verses)}")
    print(f"Removed verses: {len(removed_verses)}")
    
    if removed_verses:
        print("\nRemoved entries (first 10):")
        for v in removed_verses[:10]:
            print(f"   #{v['verse_number']}: {v['verse'][:60]}...")
    
    # Renumber
    for i, verse in enumerate(valid_verses, 1):
        verse['verse_number'] = i
    
    # Update metadata
    data['verses'] = valid_verses
    data['metadata']['total_verses'] = len(valid_verses)
    
    # Backup first
    backup_path = f"database/thiruvasagam_db_before_cleaning_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(backup_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"\n💾 Backup created: {backup_path}")
    
    # Save cleaned database
    with open('database/thiruvasagam_db.json', 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    file_size = os.path.getsize('database/thiruvasagam_db.json') / 1024
    print(f"\n✅ Cleaned database saved: {file_size:.2f} KB")
    
    # Verify test verses still exist
    print("\n" + "=" * 70)
    print("VERIFICATION - Checking test verses")
    print("=" * 70)
    
    test_verses = [
        "அத்தனெனக் கருளியவா றார்பெறுவார் அச்சோவே",
        "அறியும்வண்ணம் அருளியவா றார்பெறுவார் அச்சோவே",
        "ஐயன்எனக் கருளியவா றார்பெறுவார் அச்சோவே"
    ]
    
    for test in test_verses:
        found = any(test in v['verse'] for v in valid_verses)
        status = "✅" if found else "❌"
        print(f"{status} {test[:50]}...")
    
    # Check for duplicate verses
    print("\n" + "=" * 70)
    print("DUPLICATE CHECK")
    print("=" * 70)
    
    verse_texts = {}
    for v in valid_verses:
        text = v['verse']
        if text not in verse_texts:
            verse_texts[text] = []
        verse_texts[text].append(v['verse_number'])
    
    duplicates = {text: nums for text, nums in verse_texts.items() if len(nums) > 1}
    
    if duplicates:
        print(f"Found {len(duplicates)} duplicate verse texts:")
        for text, numbers in list(duplicates.items())[:5]:
            print(f"\n   Verse: {text}")
            print(f"   Numbers: {numbers}")
            
            # Show their meanings
            for num in numbers:
                verse = next(v for v in valid_verses if v['verse_number'] == num)
                print(f"      #{num}: {verse['meaning'][:80]}...")
    else:
        print("✅ No duplicates found")
    
    print("\n✅ Database cleaning complete!")

if __name__ == "__main__":
    clean_database()
