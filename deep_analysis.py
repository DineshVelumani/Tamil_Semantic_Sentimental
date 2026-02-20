"""
Deep Analysis Tool for Tamil Semantic Analyzer
Performs comprehensive analysis of verse matching, embeddings quality, and system performance
"""

import sys
import io

# Set UTF-8 encoding for stdout to handle Tamil and emoji characters
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import json
import numpy as np
from pathlib import Path
from models.muril_analyzer import MurilAnalyzer
import time
from collections import defaultdict

print("=" * 80)
print("🔬 Deep Analysis - Tamil Semantic Analyzer")
print("=" * 80)

# Initialize analyzer
print("\n1️⃣ Initializing MURIL Analyzer...")
analyzer = MurilAnalyzer(use_muril=True)
stats = analyzer.get_statistics()
print(f"   ✅ Loaded {stats['total_loaded_verses']} verses from {stats['total_books']} books")

# ============================================================================
# 2. Database Analysis
# ============================================================================
print("\n2️⃣ Database Structure Analysis...")
for book_key in analyzer.books:
    verses = analyzer.books[book_key]
    print(f"\n   📚 {book_key.upper()}")
    print(f"      Total verses: {len(verses)}")
    
    # Field analysis
    has_verse = sum(1 for v in verses if v.get('verse') or v.get('text'))
    has_meaning = sum(1 for v in verses if v.get('meaning'))
    has_chapter = sum(1 for v in verses if v.get('chapter'))
    has_section = sum(1 for v in verses if v.get('section'))
    
    print(f"      With verse text: {has_verse} ({has_verse/len(verses)*100:.1f}%)")
    print(f"      With meanings: {has_meaning} ({has_meaning/len(verses)*100:.1f}%)")
    print(f"      With chapters: {has_chapter} ({has_chapter/len(verses)*100:.1f}%)")
    print(f"      With sections: {has_section} ({has_section/len(verses)*100:.1f}%)")
    
    # Length analysis
    verse_lengths = [len(v.get('verse', '') or v.get('text', '')) for v in verses]
    meaning_lengths = [len(v.get('meaning', '')) for v in verses]
    
    print(f"      Verse length: avg={np.mean(verse_lengths):.0f}, min={min(verse_lengths)}, max={max(verse_lengths)}")
    print(f"      Meaning length: avg={np.mean(meaning_lengths):.0f}, min={min(meaning_lengths)}, max={max(meaning_lengths)}")

# ============================================================================
# 3. Embeddings Quality Analysis
# ============================================================================
print("\n3️⃣ Embeddings Quality Analysis...")
for book_key in analyzer.embeddings:
    embs = analyzer.embeddings[book_key]
    print(f"\n   📊 {book_key.upper()} Embeddings")
    print(f"      Shape: {embs.shape}")
    print(f"      Dimension: {embs.shape[1]}")
    print(f"      Data type: {embs.dtype}")
    
    # Statistical analysis
    print(f"      Mean: {np.mean(embs):.6f}")
    print(f"      Std: {np.std(embs):.6f}")
    print(f"      Min: {np.min(embs):.6f}")
    print(f"      Max: {np.max(embs):.6f}")
    
    # Check for NaN or Inf
    has_nan = np.any(np.isnan(embs))
    has_inf = np.any(np.isinf(embs))
    print(f"      Has NaN: {has_nan}")
    print(f"      Has Inf: {has_inf}")
    
    # Check normalization (L2 norm should be ~1 if normalized)
    norms = np.linalg.norm(embs, axis=1)
    print(f"      L2 norms: avg={np.mean(norms):.4f}, min={np.min(norms):.4f}, max={np.max(norms):.4f}")

# ============================================================================
# 4. Performance Testing
# ============================================================================
print("\n4️⃣ Performance Testing...")
test_queries = [
    ("thirukkural", "அகர முதல எழுத்தெல்லாம் ஆதி"),
    ("thirukkural", "அறத்துப்பால்"),
    ("thiruvasagam", "தில்லை வாழ் அந்தணர் தம்"),
    ("thirukkural", "நன்றி"),  # Short query
    ("thirukkural", "கற்க கசடறக் கற்பவை கற்றபின் நிற்க அதற்குத் தக"),  # Long query
]

print(f"\n   🧪 Running {len(test_queries)} test queries...")
response_times = []

for book, query in test_queries:
    start = time.time()
    result = analyzer.search(book, query, top_k=3)
    elapsed = (time.time() - start) * 1000  # Convert to ms
    response_times.append(elapsed)
    
    if result.get('success') and result.get('results'):
        top_result = result['results'][0]
        print(f"\n   Query: '{query[:40]}...' in {book}")
        print(f"      ⏱️  Response time: {elapsed:.2f}ms")
        print(f"      📈 Similarity: {top_result.get('similarity', 0):.1f}%")
        print(f"      📊 Confidence: {top_result.get('confidence', 0):.1f}%")
        print(f"      ✨ Match quality: {top_result.get('match_quality', 'unknown')}")
        print(f"      🔍 Search method: {result.get('search_method', 'unknown')}")
    else:
        print(f"\n   Query: '{query}' in {book}")
        print(f"      ❌ No results found")

print(f"\n   ⏱️  Performance Summary:")
print(f"      Average response time: {np.mean(response_times):.2f}ms")
print(f"      Min response time: {np.min(response_times):.2f}ms")
print(f"      Max response time: {np.max(response_times):.2f}ms")
print(f"      Median response time: {np.median(response_times):.2f}ms")

# ============================================================================
# 5. Similarity Distribution Analysis
# ============================================================================
print("\n5️⃣ Similarity Distribution Analysis...")
print("   (Testing self-similarity and cross-book similarity)")

for book_key in list(analyzer.books.keys())[:1]:  # Just test first book
    verses = analyzer.books[book_key]
    embs = analyzer.embeddings[book_key]
    
    # Sample 10 verses for analysis
    sample_indices = np.random.choice(len(verses), min(10, len(verses)), replace=False)
    
    print(f"\n   📚 {book_key.upper()} - Testing {len(sample_indices)} sample verses")
    
    self_similarities = []
    for idx in sample_indices:
        verse_text = verses[idx].get('verse') or verses[idx].get('text', '')
        result = analyzer.search(book_key, verse_text, top_k=1)
        
        if result.get('success') and result.get('results'):
            similarity = result['results'][0].get('similarity', 0)
            self_similarities.append(similarity)
    
    print(f"      Self-match similarity: avg={np.mean(self_similarities):.1f}%, min={np.min(self_similarities):.1f}%, max={np.max(self_similarities):.1f}%")

# ============================================================================
# 6. Model Information
# ============================================================================
print("\n6️⃣ Model Information...")
print(f"   Model name: {analyzer.model_name}")
print(f"   Device: {analyzer.device}")
print(f"   Transformers available: {analyzer.transformers_available}")
print(f"   Model loaded: {analyzer._model_loaded}")

if analyzer._model_loaded and analyzer.model:
    print(f"   Model type: {type(analyzer.model).__name__}")
    
# ============================================================================
# 7. Fine-tuning Status
# ============================================================================
print("\n7️⃣ Fine-tuning Status...")
finetuned_path = Path("models/muril_finetuned")
if finetuned_path.exists():
    print(f"   ✅ Fine-tuned model found at: {finetuned_path}")
    print(f"   Files:")
    for f in sorted(finetuned_path.iterdir()):
        if f.is_file():
            size_mb = f.stat().st_size / (1024 * 1024)
            print(f"      - {f.name}: {size_mb:.2f} MB")
else:
    print(f"   ⚠️  No fine-tuned model found")

# ============================================================================
# 8. Cache Analysis
# ============================================================================
print("\n8️⃣ Cache Analysis...")
cache_dir = Path(analyzer.cache_dir)
if cache_dir.exists():
    print(f"   Cache directory: {cache_dir}")
    cache_files = list(cache_dir.glob("*.npy"))
    total_size = sum(f.stat().st_size for f in cache_files)
    print(f"   Total cache files: {len(cache_files)}")
    print(f"   Total cache size: {total_size / (1024*1024):.2f} MB")
    for f in sorted(cache_files):
        size_mb = f.stat().st_size / (1024 * 1024)
        print(f"      - {f.name}: {size_mb:.2f} MB")

# ============================================================================
# 9. Recommendations
# ============================================================================
print("\n9️⃣ Recommendations...")
recommendations = []

# Check embedding quality
for book_key in analyzer.embeddings:
    embs = analyzer.embeddings[book_key]
    norms = np.linalg.norm(embs, axis=1)
    if abs(np.mean(norms) - 1.0) > 0.1:
        recommendations.append(f"⚠️  {book_key} embeddings may need normalization (avg norm: {np.mean(norms):.4f})")

# Check performance
avg_time = np.mean(response_times)
if avg_time > 200:
    recommendations.append(f"⚠️  Average response time is high ({avg_time:.0f}ms). Consider optimizing.")
elif avg_time < 50:
    recommendations.append(f"✅ Excellent response time ({avg_time:.0f}ms)")

# Check fine-tuning
if not finetuned_path.exists():
    recommendations.append("💡 Consider fine-tuning the model for better Tamil literature understanding")
else:
    recommendations.append("✅ Fine-tuned model is in use")

# Check coverage
for book_key in analyzer.books:
    verses = analyzer.books[book_key]
    has_meaning = sum(1 for v in verses if v.get('meaning'))
    coverage = has_meaning / len(verses) * 100
    if coverage < 90:
        recommendations.append(f"⚠️  {book_key} has {coverage:.1f}% meaning coverage. Some verses missing meanings.")

if recommendations:
    for rec in recommendations:
        print(f"   {rec}")
else:
    print("   ✅ All systems optimal!")

print("\n" + "=" * 80)
print("✅ Deep Analysis Complete!")
print("=" * 80)
