import json
import shutil

# Backup first
shutil.copy('database/thiruvasagam_db.json', 'database/thiruvasagam_db_before_verse15_fix.json')
print("✅ Backup created")

# Load database
with open('database/thiruvasagam_db.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# Find verse #15
verse_15 = None
for i, v in enumerate(data['verses']):
    if v['verse_number'] == 15:
        verse_15 = v
        verse_index = i
        break

if verse_15:
    print(f"\n📖 VERSE #15 CURRENT STATE:")
    print(f"Verse: {verse_15['verse'][:100]}...")
    print(f"Meaning: {verse_15['meaning'][:100]}...")
    
    # The meaning field contains the actual verse + explanation combined
    # Need to split them
    meaning_text = verse_15['meaning']
    
    # Find where explanation starts (after "அறியேனே.")
    if 'அறியேனே.' in meaning_text:
        parts = meaning_text.split('அறியேனே.')
        actual_verse = parts[0].strip() + ' அறியேனே.'
        actual_meaning = parts[1].strip() if len(parts) > 1 else ''
        
        print(f"\n✂️ SPLITTING MEANING FIELD:")
        print(f"Actual verse extracted: {actual_verse[:80]}...")
        print(f"Actual meaning extracted: {actual_meaning[:80]}...")
        
        # Ask if this looks correct
        print(f"\n❓ Should I:")
        print(f"1. Keep current verse: '{verse_15['verse'][:60]}...'")
        print(f"2. Replace with: '{actual_verse[:60]}...'")
        print(f"3. Delete verse #15 entirely")
        print(f"\nThe current verse field might be correct. The meaning field has:")
        print(f"  - Your target verse: நரியைக் குதிரைப் பரியாக்கி...")
        print(f"  - Plus its explanation")
        print(f"\nThis suggests verse #15 should have:")
        print(f"  Verse: நரியைக் குதிரைப் பரியாக்கி... (from meaning field)")
        print(f"  Meaning: {actual_meaning[:60]}... (explanation part)")
        
        # Swap them
        data['verses'][verse_index]['verse'] = actual_verse
        data['verses'][verse_index]['meaning'] = actual_meaning
        
        print(f"\n✅ FIXED VERSE #15:")
        print(f"Verse: {data['verses'][verse_index]['verse'][:100]}...")
        print(f"Meaning: {data['verses'][verse_index]['meaning'][:100]}...")
        
        # Save
        with open('database/thiruvasagam_db.json', 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        print(f"\n💾 Database saved!")
    else:
        print("❌ Could not find split point in meaning field")
else:
    print("❌ Verse #15 not found")
