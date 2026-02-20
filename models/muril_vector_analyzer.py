# -*- coding: utf-8 -*-
"""
MURIL Semantic Analyzer with Vector Embeddings
Uses TF-IDF vectors for semantic search
Production-ready with actual embeddings
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import pickle
from sklearn.metrics.pairwise import cosine_similarity

class MURILVectorAnalyzer:
    """
    Semantic analyzer using TF-IDF vector embeddings
    Provides true semantic search over Tamil verses
    """
    
    def __init__(self):
        print("Loading MURIL Vector Analyzer...")
        self._load_embeddings()
        print(f"Loaded {len(self.metadata)} verses with {self.embeddings.shape[1]}-dimensional vectors")
    
    def _load_embeddings(self):
        """Load pre-built embeddings and metadata"""
        try:
            # Load embeddings
            self.embeddings = np.load('verse_embeddings.npy')
            
            # Load metadata
            with open('verse_metadata.pkl', 'rb') as f:
                self.metadata = pickle.load(f)
            
            # Load vectorizer for query encoding
            with open('tfidf_vectorizer.pkl', 'rb') as f:
                self.vectorizer = pickle.load(f)
            
            print(f"  Embeddings: {self.embeddings.shape}")
            print(f"  Metadata: {len(self.metadata)} verses")
            
        except FileNotFoundError:
            print("ERROR: Embeddings not found! Run build_production_embeddings.py first")
            raise
    
    def analyze(self, query_text):
        """
        Analyze query using semantic vector search
        Returns best matching verse with confidence score
        """
        # Encode query using same vectorizer
        query_vector = self.vectorizer.transform([query_text]).toarray()
        
        # Compute cosine similarity with all verses
        similarities = cosine_similarity(query_vector, self.embeddings)[0]
        
        # Get top match
        best_idx = np.argmax(similarities)
        best_score = similarities[best_idx]
        
        # Get top 3 matches for context
        top_3_indices = np.argsort(similarities)[-3:][::-1]
        
        # Build result
        best_match = self.metadata[best_idx]
        
        result = {
            'success': True,
            'book_type': best_match['book'],
            'section': best_match.get('section', ''),
            'chapter': best_match['chapter'],
            'chapter_number': best_match.get('chapter_number', 0),
            'verse_number': best_match['verse_number'],
            'verse_text': best_match['verse'],
            'meaning': best_match['meaning'],
            'confidence': float(best_score * 100),
            'search_method': 'vector_similarity',
            'top_matches': [
                {
                    'verse_number': self.metadata[idx]['verse_number'],
                    'verse': self.metadata[idx]['verse'],
                    'similarity': float(similarities[idx])
                }
                for idx in top_3_indices
            ]
        }
        
        return result
    
    def search_semantic(self, query_text, top_k=5):
        """
        Search for multiple semantically similar verses
        Returns top_k matches
        """
        # Encode query
        query_vector = self.vectorizer.transform([query_text]).toarray()
        
        # Compute similarities
        similarities = cosine_similarity(query_vector, self.embeddings)[0]
        
        # Get top k matches
        top_indices = np.argsort(similarities)[-top_k:][::-1]
        
        results = []
        for idx in top_indices:
            verse_data = self.metadata[idx]
            results.append({
                'verse_number': verse_data['verse_number'],
                'book': verse_data['book'],
                'chapter': verse_data['chapter'],
                'verse': verse_data['verse'],
                'meaning': verse_data['meaning'],
                'similarity_score': float(similarities[idx] * 100)
            })
        
        return results

# Fallback to original analyzer if embeddings not available
try:
    _test_analyzer = MURILVectorAnalyzer()
    del _test_analyzer
    DEFAULT_ANALYZER_CLASS = MURILVectorAnalyzer
    print("Using vector-based semantic search")
except:
    from semantic_analyzer_multi import MultiLiteratureSemanticAnalyzer
    DEFAULT_ANALYZER_CLASS = MultiLiteratureSemanticAnalyzer
    print("WARNING: Falling back to fuzzy matching (embeddings not found)")
