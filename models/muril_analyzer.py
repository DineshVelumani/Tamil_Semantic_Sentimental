# -*- coding: utf-8 -*-
"""
MURIL-based Semantic Analyzer
Uses google/muril-base-cased model for Tamil semantic search
Supports Thirukkural and Thiruvasagam with cosine similarity
"""

import os
import json
import pickle
import numpy as np
from typing import List, Dict

class MurilAnalyzer:
    """MURIL-based semantic analyzer for Tamil literature"""
    
    def __init__(self, model_name=None, db_dir=None, cache_dir=None, device=None, use_muril=False):
        """Initialize MURIL analyzer"""
        print("🔄 Initializing MURIL Analyzer...")
        
        # Import heavy libraries only when needed
        if use_muril:
            try:
                print("📥 Attempting to load transformers library...")
                from transformers import AutoTokenizer, AutoModel
                import torch
                self.torch = torch
                self.transformers_available = True
                print("✅ Transformers library loaded")
            except (ImportError, Exception) as e:
                print(f"⚠️  transformers/torch not available: {e}")
                print("🔄 Using fallback mode (RapidFuzz)")
                self.transformers_available = False
                self.torch = None
        else:
            print("🔄 MURIL disabled, using fallback mode (RapidFuzz)")
            self.transformers_available = False
            self.torch = None
        
        # Check for fine-tuned model first, then fallback to base model
        finetuned_path = os.path.join(os.path.dirname(__file__), "muril_finetuned")
        if model_name:
            self.model_name = model_name
        elif os.path.exists(finetuned_path) and os.path.exists(os.path.join(finetuned_path, "config.json")):
            self.model_name = finetuned_path
            print(f"🎯 Using fine-tuned model: {finetuned_path}")
        else:
            self.model_name = "google/muril-base-cased"
        self.db_dir = db_dir or os.path.join(os.path.dirname(__file__), "..", "database")
        self.cache_dir = cache_dir or os.path.join(self.db_dir, "embeddings_cache")
        os.makedirs(self.cache_dir, exist_ok=True)
        
        if self.transformers_available and self.torch:
            self.device = device or ("cuda" if self.torch.cuda.is_available() else "cpu")
        else:
            self.device = "cpu"
        
        self.books = {}
        self.embeddings = {}
        self.tokenizer = None
        self.model = None
        self._model_loaded = False
        
        self.load_databases()
        
        if self.transformers_available:
            self._ensure_embeddings()
    
    def load_databases(self):
        """Load Thirukkural and Thiruvasagam databases"""
        print("📚 Loading databases...")
        
        for fname in ["thirukkural_db.json", "thiruvasagam_db.json"]:
            path = os.path.join(self.db_dir, fname)
            book_key = fname.replace("_db.json", "")
            
            if os.path.exists(path):
                try:
                    with open(path, "r", encoding="utf-8") as f:
                        data = json.load(f)
                    
                    verses = []
                    if isinstance(data, dict):
                        # Check for nested structure like {"thirukkural": {"1": {...}, "2": {...}}}
                        if "thirukkural" in data and isinstance(data["thirukkural"], dict):
                            # Sort by number to maintain order
                            for num in sorted(data["thirukkural"].keys(), key=lambda x: int(x)):
                                v = data["thirukkural"][num]
                                # Normalize fields: use "verse" for text, add verse_number
                                verses.append({
                                    "verse_number": int(v.get("number", num)),
                                    "text": v.get("verse", ""),
                                    "verse": v.get("verse", ""),
                                    "meaning": v.get("meaning", ""),
                                    "chapter": v.get("chapter", ""),
                                    "chapter_index": v.get("chapter_index"),
                                    "section": v.get("section", ""),
                                    "book": v.get("book", "")
                                })
                        # Check for array structure like {"verses": [...]}
                        elif "verses" in data and isinstance(data["verses"], list):
                            verses = data["verses"]
                        # Direct array
                        elif isinstance(data, list):
                            verses = data
                    elif isinstance(data, list):
                        verses = data
                    
                    self.books[book_key] = verses
                    print(f"   ✅ {book_key}: {len(verses)} verses")
                except Exception as e:
                    print(f"   ❌ Error loading {fname}: {e}")
                    self.books[book_key] = []
            else:
                print(f"   ⚠️  {fname} not found")
                self.books[book_key] = []
        
        total = sum(len(v) for v in self.books.values())
        print(f"✅ Total verses: {total}")
    
    def _mean_pool(self, outputs, attention_mask):
        """Mean pooling"""
        if not self.torch:
            return None
        token_embeddings = outputs.last_hidden_state
        mask = attention_mask.unsqueeze(-1).expand(token_embeddings.size()).float()
        summed = self.torch.sum(token_embeddings * mask, 1)
        counts = self.torch.clamp(mask.sum(1), min=1e-9)
        return (summed / counts).cpu().numpy()
    
    def _load_model_if_needed(self):
        """Lazy load MURIL model only when needed"""
        if not self.transformers_available or self._model_loaded:
            return
        
        try:
            print(f"📥 Loading MURIL model: {self.model_name}")
            
            from transformers import AutoTokenizer, AutoModel
            import torch
            
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
            self.model = AutoModel.from_pretrained(self.model_name)
            self.model.to(self.device)
            self.model.eval()
            self._model_loaded = True
            print(f"✅ MURIL model loaded successfully on {self.device}")
        except Exception as e:
            print(f"❌ Error loading MURIL model: {e}")
            print("🔄 Falling back to fuzzy matching mode")
            self.transformers_available = False
    
    def _embed_texts(self, texts: List[str], batch_size=8) -> np.ndarray:
        """Generate embeddings with longer context for better accuracy"""
        if not self.transformers_available or not self.torch:
            return np.zeros((len(texts), 768))
        
        # Ensure model is loaded
        self._load_model_if_needed()
        if not self._model_loaded:
            return np.zeros((len(texts), 768))
        
        embeddings = []
        self.model.eval()
        
        with self.torch.no_grad():
            for i in range(0, len(texts), batch_size):
                batch = texts[i:i + batch_size]
                # Increased max_length to 512 for better Tamil verse context
                encoded = self.tokenizer(batch, padding=True, truncation=True, 
                                        return_tensors="pt", max_length=512)
                input_ids = encoded["input_ids"].to(self.device)
                attention_mask = encoded["attention_mask"].to(self.device)
                outputs = self.model(input_ids=input_ids, attention_mask=attention_mask)
                pooled = self._mean_pool(outputs, attention_mask)
                embeddings.append(pooled)
        
        return np.vstack(embeddings).astype("float32")
    
    def _ensure_embeddings(self):
        """Load or generate embeddings"""
        print("🔍 Checking embeddings...")
        
        for book_key, verses in self.books.items():
            cache_emb = os.path.join(self.cache_dir, f"{book_key}_emb.npy")
            cache_meta = os.path.join(self.cache_dir, f"{book_key}_meta.pkl")
            
            if os.path.exists(cache_emb):
                try:
                    emb = np.load(cache_emb)
                    # If cached embeddings don't match current verses count, regenerate
                    if emb.shape[0] != len(verses):
                        print(f"   ⚠️  Cached embeddings ({emb.shape[0]}) != verses ({len(verses)}), regenerating")
                    else:
                        self.embeddings[book_key] = emb
                        print(f"   ✅ Cached: {book_key}")
                        continue
                except:
                    pass
            
            print(f"   🔄 Generating: {book_key}...")
            texts = []
            for v in verses:
                text = v.get("text") or v.get("verse") or v.get("verse_text") or ""
                texts.append(text.strip())
            
            if texts:
                embs = self._embed_texts(texts)
                np.save(cache_emb, embs)
                with open(cache_meta, "wb") as f:
                    pickle.dump({"count": len(texts)}, f)
                self.embeddings[book_key] = embs
                print(f"   ✅ Generated: {book_key}")
    
    
    def _expand_query(self, query: str) -> List[str]:
        """Generate query variations for better matching"""
        queries = [query]
        
        # Remove common stopwords
        stopwords = ['என்', 'அந்த', 'இந்த', 'ஒரு', 'அவர்', 'அவள்', 'நான்', 'நாம்']
        words = query.split()
        filtered_words = [w for w in words if w not in stopwords]
        if len(filtered_words) > 0 and len(filtered_words) < len(words):
            queries.append(' '.join(filtered_words))
        
        # Add partial queries (first N words)
        if len(words) > 3:
            queries.append(' '.join(words[:3]))  # First 3 words
            queries.append(' '.join(words[-3:]))  # Last 3 words
        
        # Add query without common suffixes
        for suffix in ['கள்', 'ஆன', 'என்று', 'இல்', 'உள்ள']:
            if query.endswith(suffix):
                queries.append(query[:-len(suffix)].strip())
        
        return list(set(queries))  # Remove duplicates
    
    def _calculate_confidence(self, similarity: float, exact_match: bool, 
                            query_len: int, result_len: int) -> float:
        """Calculate confidence score based on multiple factors"""
        confidence = similarity
        
        # Boost for exact matches
        if exact_match:
            confidence = min(confidence * 1.3, 1.0)
        
        # Consider query length - longer queries are more specific
        if query_len > 20:  # Long query
            confidence = min(confidence * 1.1, 1.0)
        
        # Consider result length - closer length match is better
        len_ratio = min(query_len, result_len) / max(query_len, result_len)
        if len_ratio > 0.7:  # Similar lengths
            confidence = min(confidence * 1.05, 1.0)
        
        return confidence
    
    def search(self, book_key: str, query: str, top_k=1) -> Dict:
        """Search for verses using enhanced semantic similarity with exact match boost"""
        book_key = book_key.strip().lower()
        
        if book_key not in self.books:
            return {"success": False, "error": "unknown_book", "book": book_key}
        
        verses = self.books[book_key]
        if not verses:
            return {"success": False, "error": "empty_book", "book": book_key}
        
        if not self.transformers_available:
            return self._fallback_search(book_key, query, verses, top_k)
        
        # Check if embeddings are loaded
        if book_key not in self.embeddings or self.embeddings[book_key] is None:
            print(f"⚠️  Embeddings not loaded for {book_key}, using fallback")
            return self._fallback_search(book_key, query, verses, top_k)
        
        # Get verse texts (use "verse" field which contains the actual verse text)
        texts = [v.get("verse") or v.get("text") or "" for v in verses]
        query_clean = query.strip().lower().replace('\n', ' ')
        
        # Generate query embedding - with error handling
        try:
            query_emb = self._embed_texts([query])[0]
            book_embs = self.embeddings[book_key]
        except Exception as e:
            print(f"⚠️  Error generating query embedding: {e}")
            print(f"🔄 Falling back to RapidFuzz search")
            return self._fallback_search(book_key, query, verses, top_k)
        
        # Enhanced cosine similarity with L2 normalization
        query_emb_norm = query_emb / (np.linalg.norm(query_emb) + 1e-9)
        book_embs_norm = book_embs / (np.linalg.norm(book_embs, axis=1, keepdims=True) + 1e-9)
        sims = np.dot(book_embs_norm, query_emb_norm)
        
        # Boost exact and substring matches for maximum accuracy
        for i, text in enumerate(texts):
            text_clean = text.strip().lower().replace('\n', ' ')
            text_words = set(text_clean.split())
            query_words = set(query_clean.split())
            
            if query_clean == text_clean:
                sims[i] = min(sims[i] + 0.4, 1.0)  # Exact match boost
            elif query_clean in text_clean:
                sims[i] = min(sims[i] + 0.25, 1.0)  # Query is substring boost
            elif text_clean in query_clean:
                sims[i] = min(sims[i] + 0.2, 1.0)  # Text is substring boost
            elif len(query_words & text_words) >= min(len(query_words), 3):
                sims[i] = min(sims[i] + 0.1, 1.0)  # Word overlap boost
        
        # Calculate confidence scores
        confidences = []
        for i, sim in enumerate(sims):
            text_clean = texts[i].strip().lower().replace('\n', ' ')
            exact = query_clean == text_clean
            conf = self._calculate_confidence(sim, exact, len(query_clean), len(text_clean))
            confidences.append(conf)
        
        confidences = np.array(confidences)
        
        # Sort by confidence (not just similarity)
        top_idx = np.argsort(-confidences)[:top_k]
        
        results = []
        for idx in top_idx:
            idx = int(idx)
            v = verses[idx]
            meaning = v.get("meaning") or v.get("porul") or v.get("explanation") or ""
            
            sim_score = float(sims[idx])
            conf_score = float(confidences[idx])
            
            # Determine match quality
            if conf_score >= 0.8:
                match_quality = 'excellent'
            elif conf_score >= 0.6:
                match_quality = 'good'
            elif conf_score >= 0.4:
                match_quality = 'fair'
            else:
                match_quality = 'weak'
            
            results.append({
                "verse_number": v.get("verse_number", idx + 1),
                "verse_text": texts[idx],
                "meaning": meaning,
                "chapter": v.get("chapter", ""),
                "chapter_index": v.get("chapter_index"),
                "section": v.get("section", ""),
                "similarity": float(sim_score * 100),
                "confidence": float(conf_score * 100),
                "match_quality": match_quality
            })
        
        return {
            "success": True,
            "book_type": "திருக்குறள்" if book_key == "thirukkural" else "திருவாசகம்",
            "results": results,
            "search_method": "muril_embeddings"
        }
    
    def _fallback_search(self, book_key, query, verses, top_k):
        """Enhanced fallback fuzzy search with beginning-word priority"""
        # Robust import: try rapidfuzz, then fuzzywuzzy, otherwise use difflib fallback
        try:
            from rapidfuzz import fuzz  # type: ignore
        except Exception:
            try:
                from fuzzywuzzy import fuzz  # type: ignore
            except Exception:
                import difflib

                class _FallbackFuzz:
                    @staticmethod
                    def ratio(a: str, b: str) -> int:
                        if not a or not b:
                            return 0
                        return int(difflib.SequenceMatcher(None, a, b).ratio() * 100)

                    @staticmethod
                    def token_sort_ratio(a: str, b: str) -> int:
                        # approximate token sort by sorting words
                        a2 = ' '.join(sorted(a.split()))
                        b2 = ' '.join(sorted(b.split()))
                        return _FallbackFuzz.ratio(a2, b2)

                    @staticmethod
                    def token_set_ratio(a: str, b: str) -> int:
                        # approximate token set by unique sorted words
                        a2 = ' '.join(sorted(set(a.split())))
                        b2 = ' '.join(sorted(set(b.split())))
                        return _FallbackFuzz.ratio(a2, b2)

                    @staticmethod
                    def partial_ratio(a: str, b: str) -> int:
                        if not a or not b:
                            return 0
                        # ensure shorter is a
                        if len(a) > len(b):
                            a, b = b, a
                        best = 0
                        la = len(a)
                        for i in range(0, len(b) - la + 1):
                            sub = b[i:i+la]
                            score = int(difflib.SequenceMatcher(None, a, sub).ratio() * 100)
                            if score > best:
                                best = score
                                if best == 100:
                                    break
                        return best

                fuzz = _FallbackFuzz()
        
        # Get verse texts (use "verse" field which contains the actual verse text)
        texts = [v.get("verse") or v.get("text") or "" for v in verses]
        query_clean = query.strip()
        query_lower = query_clean.lower()
        
        # Calculate multiple similarity scores with improved weights
        scores = []
        for i, text in enumerate(texts):
            text_clean = text.strip()
            text_lower = text_clean.lower()
            
            # Exact match gets highest score
            if query_lower == text_lower:
                scores.append(100.0)
            # Check if query is exact substring
            elif query_lower in text_lower:
                scores.append(97.0)
            # Check if text is substring of query
            elif text_lower in query_lower:
                scores.append(94.0)
            else:
                # Use multiple fuzzy metrics for better Tamil matching
                token_sort = fuzz.token_sort_ratio(query_clean, text_clean)
                token_set = fuzz.token_set_ratio(query_clean, text_clean)
                ratio = fuzz.ratio(query_clean, text_clean)
                partial = fuzz.partial_ratio(query_clean, text_clean)
                
                # Weighted combination optimized for Tamil verse matching
                # Token-based methods work better for Tamil word order variations
                combined = (token_sort * 0.4 + token_set * 0.3 + 
                           ratio * 0.2 + partial * 0.1)
                
                # CRITICAL FIX: Prioritize beginning-word matching
                # Many Tamil verses share common endings, so beginning words are CRUCIAL
                query_words = query_clean.split()
                text_words = text_clean.split()
                
                if len(query_words) >= 1 and len(text_words) >= 1:
                    first_word_query = query_words[0].lower()
                    first_word_text = text_words[0].lower()
                    
                    # Check first word exact match - HUGE boost
                    if first_word_query == first_word_text:
                        combined = min(combined + 35.0, 100.0)  # Massive boost for exact first word
                    # Check if first words are similar (>80% match)
                    elif fuzz.ratio(query_words[0], text_words[0]) > 80:
                        combined = min(combined + 20.0, 100.0)  # Still good boost for similar first word
                    # First words are different - PENALTY for verses with common patterns
                    elif combined > 60:  # Only penalize if the overall score is high (likely due to common ending)
                        combined = max(combined - 25.0, 0.0)  # Penalty for different first word when overall similarity is high
                
                # Additional boost if first 2 words match
                if len(query_words) >= 2 and len(text_words) >= 2:
                    first_two_query = ' '.join(query_words[:2]).lower()
                    first_two_text = ' '.join(text_words[:2]).lower()
                    if first_two_query == first_two_text:
                        combined = min(combined + 20.0, 100.0)  # Extra boost for first 2 words match
                
                scores.append(combined)
        
        # Calculate confidence from scores
        confidences = []
        for i, score in enumerate(scores):
            text_clean = texts[i].strip().lower()
            exact = query_lower == text_clean
            # Normalize score to 0-1 range for confidence calculation
            normalized_sim = score / 100.0
            conf = self._calculate_confidence(normalized_sim, exact, len(query_clean), len(text_clean))
            confidences.append(conf * 100)  # Back to 0-100 scale
        
        # Sort by confidence
        top_idx = np.argsort(confidences)[::-1][:top_k]
        
        results = []
        for idx in top_idx:
            idx = int(idx)
            v = verses[idx]
            
            conf_score = confidences[idx]
            
            # Determine match quality
            if conf_score >= 80:
                match_quality = 'excellent'
            elif conf_score >= 60:
                match_quality = 'good'
            elif conf_score >= 40:
                match_quality = 'fair'
            else:
                match_quality = 'weak'
            
            results.append({
                "verse_number": v.get("verse_number", idx + 1),
                "verse_text": texts[idx],
                "meaning": v.get("meaning") or v.get("porul") or "",
                "chapter": v.get("chapter", ""),
                "section": v.get("section", ""),
                "similarity": float(scores[idx]),
                "confidence": float(conf_score),
                "match_quality": match_quality
            })
        
        return {
            "success": True,
            "book_type": book_key,
            "results": results,
            "search_method": "fallback_fuzzy"
        }
    
    def rebuild_embeddings(self, book_key=None):
        """Rebuild embeddings"""
        if not self.transformers_available:
            print("❌ Cannot rebuild")
            return
        
        books = [book_key] if book_key else list(self.books.keys())
        for bk in books:
            verses = self.books.get(bk, [])
            texts = [v.get("text") or v.get("verse") or "" for v in verses]
            if texts:
                embs = self._embed_texts(texts)
                np.save(os.path.join(self.cache_dir, f"{bk}_emb.npy"), embs)
                self.embeddings[bk] = embs
                print(f"✅ Rebuilt: {bk}")
    
    def get_statistics(self):
        """Get statistics"""
        return {
            "total_books": len(self.books),
            "total_loaded_verses": sum(len(v) for v in self.books.values()),
            "books": list(self.books.keys())
        }
