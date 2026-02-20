from models.muril_analyzer import MurilAnalyzer

# Initialize analyzer
analyzer = MurilAnalyzer()

# Test with your verse
test_verse = "நரியைக் குதிரைப் பரியாக்கி ஞால மெல்லாம் நிகழ்வித்துப் பெரிய தென்னன் மதுரையல்லாம் பிச்ச தேற்றும் பெருந்துறையாய் அரிய பொருளே அவிநாசி அப்பா பாண்டி வெள்ளமே தெரிய அரிய பரஞ்சோதி செய்வ தொன்றும் அறியேனே"

print(f"🔍 Testing with your verse:")
print(f"Query: {test_verse[:80]}...\n")

result = analyzer.search('thiruvasagam', test_verse, top_k=3)

if result and result.get('success'):
    print(f"✅ Search successful! Found {len(result['results'])} matches\n")
    
    for i, match in enumerate(result['results'], 1):
        print(f"Result #{i}:")
        print(f"  Verse #: {match['verse_number']}")
        print(f"  Confidence: {match['confidence']:.2f}%")
        print(f"  Similarity: {match['similarity']:.2f}")
        print(f"  Match Quality: {match['match_quality']}")
        print(f"  Verse: {match['verse_text'][:80]}...")
        print(f"  Meaning: {match['meaning'][:80]}...")
        print()
else:
    print("❌ Search failed")
