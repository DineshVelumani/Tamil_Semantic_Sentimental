"""
Direct test of semantic analyzer to debug Kamba matching
"""

from models.semantic_analyzer_multi import MultiLiteratureSemanticAnalyzer

# Initialize analyzer
analyzer = MultiLiteratureSemanticAnalyzer(
    thirukkural_db='database/tamil_literature_db.json',
    kamba_db='database/kamba_ramayanam_db.json'
)

# Test 1: Thirukkural verse
print("="*60)
print("TEST 1: Thirukkural verse")
print("="*60)
text1 = "அகர முதல எழுத்தெல்லாம் ஆதி"
result1 = analyzer.analyze(text1)
print(f"Found: {result1['found']}")
print(f"Source: {result1['source']}")
print(f"Book: {result1['book']}")
print()

# Test 2: Kamba verse (exact match from database)
print("="*60)
print("TEST 2: Kamba Ramayanam verse (exact)")
print("="*60)
text2 = """இராமன் அவதரித்தான் இகல் அரக்கர்
தீமை அழிக்க தேவர் மகிழ்ந்தனர்"""
result2 = analyzer.analyze(text2)
print(f"Input: {text2.replace(chr(10), ' ')}")
print(f"Found: {result2['found']}")
print(f"Source: {result2['source']}")
print(f"Book: {result2['book']}")
if result2['found']:
    print(f"Matched verse: {result2.get('verse', '')[:80]}")
print()

# Test 3: Kamba verse (first line only)
print("="*60)
print("TEST 3: Kamba Ramayanam verse (partial)")
print("="*60)
text3 = "இராமன் அவதரித்தான்"
result3 = analyzer.analyze(text3)
print(f"Input: {text3}")
print(f"Found: {result3['found']}")
print(f"Source: {result3['source']}")
print(f"Book: {result3['book']}")
print()

# Check database stats
print("="*60)
print("DATABASE STATS")
print("="*60)
stats = analyzer.get_statistics()
print(f"Total books: {stats['total_books']}")
print(f"Total verses: {stats['total_loaded_verses']}")
for book in stats['books']:
    print(f"  - {book['title']}: {book['verse_count']} verses")
