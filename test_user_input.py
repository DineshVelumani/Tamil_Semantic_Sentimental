"""Test output for user's specific words"""
import sys
sys.path.insert(0, '.')

from models.semantic_analyzer_multi import MultiLiteratureSemanticAnalyzer

print("🧪 Testing Output for Your Words")
print("=" * 70)

analyzer = MultiLiteratureSemanticAnalyzer()

# Test the exact input
text = """மனபாரங்களால்
வீழ்ந்திடாமல்
தாங்கிக்கொள்ள
செய்கிறதே"""

print(f"\nInput:\n{text}")
print("\n" + "─" * 70)

result = analyzer.analyze(text)

print(f"\nSource: {result.get('source')}")
print(f"\n{'─' * 70}")
print("Output (பொருள்):")
print("─" * 70)

meaning = result.get('meaning', '')
clean = meaning.replace('<strong>', '').replace('</strong>', '').replace('<br>', '\n')

print(clean)
print("\n" + "=" * 70)
