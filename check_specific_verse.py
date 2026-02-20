"""Search for specific verse and compare with expected meaning"""
import json

# The verse user provided
search_verse = "நரியைக் குதிரைப் பரியாக்கி ஞால மெல்லாம் நிகழ்வித்துப்"

with open('database/thiruvasagam_db.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

verses = data['verses']

print("="*80)
print("SEARCHING FOR VERSE")
print("="*80)
print(f"\nQuery: {search_verse}")

# Search for the verse
found = False
for v in verses:
    if search_verse in v['verse'] or any(line in v['verse'] for line in search_verse.split('\n')):
        found = True
        print(f"\n✅ FOUND in database:")
        print(f"{'='*80}")
        print(f"Verse #{v['verse_number']}")
        print(f"\n📖 Verse in database:")
        print(v['verse'])
        print(f"\n💡 Meaning in database:")
        print(v['meaning'])
        print(f"\n{'='*80}")
        break

if not found:
    print("\n❌ NOT FOUND in current database")
    print("\nSearching for partial matches...")
    
    # Try partial search
    keywords = ["நரியைக்", "குதிரைப்", "பரியாக்கி"]
    for keyword in keywords:
        print(f"\nSearching for: {keyword}")
        matches = [v for v in verses if keyword in v['verse']]
        if matches:
            for v in matches[:3]:
                print(f"\n  Verse #{v['verse_number']}: {v['verse'][:60]}...")
        else:
            print(f"  No matches")

print("\n" + "="*80)
print("PLEASE PROVIDE THE CORRECT MEANING")
print("="*80)
print("\nThe verse you provided:")
print("நரியைக் குதிரைப் பரியாக்கி ஞால மெல்லாம் நிகழ்வித்துப்")
print("பெரிய தென்னன் மதுரையல்லாம் பிச்ச தேற்றும் பெருந்துறையாய்")
print("அரிய பொருளே அவிநாசி அப்பா பாண்டி வெள்ளமே")
print("தெரிய அரிய பரஞ்சோதி செய்வ தொன்றும் அறியேனே.")
print("\nWhat is the CORRECT meaning (porul) for this verse from the Word file?")
print("Please paste it here so we can update the database.")
