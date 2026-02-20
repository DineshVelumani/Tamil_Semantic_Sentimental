"""
Rebuild embeddings with improved configuration for higher accuracy
- Uses 512 token context (increased from 256)
- Better normalization for cosine similarity
"""

import os
import sys

# Add models directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'models'))

from models.muril_analyzer import MurilAnalyzer

if __name__ == "__main__":
    print("=" * 70)
    print("🔄 Rebuilding Embeddings with Enhanced Configuration")
    print("=" * 70)
    print("\n📊 Improvements:")
    print("   • Max token length: 256 → 512 (2x context)")
    print("   • L2 normalized embeddings for better cosine similarity")
    print("   • Exact/substring match boosting")
    print("   • Enhanced fuzzy fallback with multi-metric scoring")
    
    print("\n⏳ This will take a few minutes...")
    print("   • Thirukkural: 1,330 verses")
    print("   • Thiruvasagam: 4,327 verses")
    print("   • Total: 5,657 verses to re-embed\n")
    
    # Initialize analyzer with MURIL enabled
    analyzer = MurilAnalyzer(use_muril=True)
    
    if analyzer.transformers_available:
        print("\n🔧 Rebuilding embeddings...")
        
        # Rebuild for both books
        analyzer.rebuild_embeddings("thirukkural")
        analyzer.rebuild_embeddings("thiruvasagam")
        
        print("\n" + "=" * 70)
        print("✅ SUCCESS! Embeddings rebuilt with enhanced configuration")
        print("=" * 70)
        print("\n📊 Next Steps:")
        print("   1. Restart the server")
        print("   2. Try searching - accuracy should be noticeably improved")
        print("   3. Exact matches and similar verses will rank higher")
        print("\n💡 Benefits:")
        print("   • Better context understanding (512 vs 256 tokens)")
        print("   • Exact matches prioritized")
        print("   • Improved semantic similarity scoring")
        print("   • Enhanced fallback fuzzy matching")
    else:
        print("\n❌ MURIL not available - cannot rebuild embeddings")
        print("   System will continue using fallback fuzzy matching")
    
    print("\n" + "=" * 70)
