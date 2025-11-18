from models.semantic_analyzer_multi import MultiLiteratureSemanticAnalyzer

analyzer = MultiLiteratureSemanticAnalyzer()

# Test random Tamil text
test_cases = [
    "நான் பள்ளிக்கு போகிறேன்",
    "அவன் சாப்பிடுகிறான்",
    "மழை பெய்கிறது",
    "நல்ல பையன்"
]

print("🧪 Testing Random Tamil Text")
print("="*70)

for text in test_cases:
    print(f"\n📝 Input: {text}")
    result = analyzer.analyze(text)
    print(f"Source: {result.get('source', 'unknown')}")
    print(f"பொருள்:\n{result.get('meaning', 'No meaning')}")
    print("-"*70)
