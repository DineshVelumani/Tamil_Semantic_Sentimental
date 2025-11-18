from models.semantic_analyzer_multi import MultiLiteratureSemanticAnalyzer

analyzer = MultiLiteratureSemanticAnalyzer()

# Test random words (should NOT match Thirukkural)
test_cases = [
    ("மகிழ்ச்சி", "Single positive word"),
    ("கவலை துக்கம்", "Negative words"),
    ("நான் பள்ளிக்கு போகிறேன்", "Full sentence"),
    ("நல்ல பையன்", "Short phrase"),
]

print("🧪 Testing Random Words - Should NOT Show Thirukkural")
print("="*70)

for text, description in test_cases:
    print(f"\n📝 Test: {description}")
    print(f"Input: {text}")
    result = analyzer.analyze(text)
    print(f"Source: {result.get('source', 'unknown')}")
    print(f"Found in DB: {result.get('found', False)}")
    
    if result.get('sentiment'):
        sent = result['sentiment']
        print(f"Sentiment: {sent['emoji']} {sent['label']}")
        print(f"  Positive: {sent['positive_words']}, Negative: {sent['negative_words']}")
    
    if result.get('found'):
        print(f"⚠️  WARNING: Random text matched Thirukkural!")
        print(f"   Verse: {result.get('verse', '')[:50]}...")
    else:
        print(f"✅ Correct: Treated as random text")
    
    print("-"*70)
