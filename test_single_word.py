"""Test clean display for ALL random words"""
import sys
sys.path.insert(0, '.')

from models.semantic_analyzer_multi import MultiLiteratureSemanticAnalyzer

print("🧪 Testing Clean பொருள் Display for Random Words")
print("=" * 70)

analyzer = MultiLiteratureSemanticAnalyzer()

test_cases = [
    "மனபாரங்களால்",  # Single word (in dictionary)
    "மகிழ்ச்சி",        # Single word (in dictionary)
    "அன்பு நீதி",      # Two words
    "கவலை துக்கம் பயம்",  # Three words
    "சொல்லாசிரியர்"    # Word not in dictionary
]

for i, word in enumerate(test_cases, 1):
    print(f"\n{'─' * 70}")
    print(f"Test {i}: {word}")
    print('─' * 70)
    
    result = analyzer.analyze(word)
    
    meaning = result.get('meaning', '')
    clean = meaning.replace('<strong>', '').replace('</strong>', '').replace('<br>', '\n')
    
    print(clean)

print("\n" + "=" * 70)
print("\n✅ All tests complete!")
print("\n💡 Expected: Clean, simple பொருள் for ALL cases")
print("   NO long explanations about 'general Tamil sentence'!")
print("   NO sentence structure analysis for random words!")
