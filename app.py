"""
Flask Web Application for Tamil Semantic & Sentiment Analyzer
100% Offline - No API Required
"""

import sys
import io

# Set UTF-8 encoding for stdout to handle Tamil and emoji characters
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from flask import Flask, render_template, request, jsonify
from models.muril_analyzer import MurilAnalyzer
import traceback
import re

app = Flask(__name__)

# Initialize analyzers (loaded once at startup)
print("🚀 Initializing Tamil Semantic & Sentiment Analyzer...")
print("=" * 60)

try:
    # Use MURIL model for semantic embeddings (primary mode)
    analyzer = MurilAnalyzer(use_muril=True)
    stats = analyzer.get_statistics()
    print(f"📊 Loaded {stats['total_loaded_verses']} verses from {stats['total_books']} books")
    print(f"📚 Books: {', '.join(stats['books'])}")
    print("=" * 60)
    print("✅ MURIL Analyzer ready! Using semantic embeddings for search.")
    print("=" * 60)
    
except Exception as e:
    print(f"❌ Error initializing analyzers: {e}")
    print("\n⚠️  Please run 'python setup_models.py' first to download models.")
    traceback.print_exc()
    exit(1)

@app.route('/')
def index():
    """Render landing page chooser."""
    return render_template('index.html')


@app.route('/thirukkural')
def thirukkural_page():
    """Render Thirukkural-only UI."""
    return render_template('thirukkural.html')


@app.route('/thiruvasagam')
def thiruvasagam_page():
    """Render Thiruvasagam-only UI."""
    return render_template('thiruvasagam.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    """
    Analyze Tamil text using MURIL embeddings
    Supports book selection: thirukkural or thiruvasagam
    """
    try:
        data = request.get_json() or {}
        # Support different payload shapes:
        # - {"text": "..."}
        # - full /search response: {"data": {"verse": "..."}, ...}
        raw_text = data.get('text', None)
        if raw_text is None:
            # try nested shapes
            nested = data.get('data') if isinstance(data.get('data'), dict) else data
            if isinstance(nested, dict):
                raw_text = nested.get('verse') or nested.get('verse_text')

        # If client accidentally sent the whole verse object as 'text', handle that
        if isinstance(raw_text, dict):
            raw_text = raw_text.get('verse') or raw_text.get('verse_text')

        if not isinstance(raw_text, str):
            return jsonify({
                'success': False,
                'error': 'Invalid payload: expected a string under "text"',
                'hint': 'Send {"text": "your tamil text", "book": "thiruvasagam"}'
            }), 400

        text = raw_text.strip()
        book = data.get('book', 'thirukkural').strip().lower()
        
        print(f"📝 Analyze request: book={book}, text={text[:50]}...")
        
        if not text:
            return jsonify({
                'success': False,
                'error': 'உரையை உள்ளிடவும் (Please enter text)'
            }), 400
        
        # Perform MURIL semantic search
        print(f"🔍 Searching in {book}...")
        result = analyzer.search(book, text, top_k=1)
        print(f"✅ Search result: {result.get('success')}, {len(result.get('results', []))} results")

        # --- Pre-checks: basic input validation and corpus-specific hints ---
        MIN_CHARS = 10
        MIN_WORDS = 3

        # Ensure some Tamil characters are present
        if len(text) < MIN_CHARS or len(text.split()) < MIN_WORDS:
            return jsonify({
                'success': False,
                'error': 'நுண் உள்ளீடு (Input too short)',
                'reason': 'input_too_short',
                'min_chars': MIN_CHARS,
                'min_words': MIN_WORDS
            }), 400

        if not re.search(r'[\u0B80-\u0BFF]', text):
            return jsonify({
                'success': False,
                'error': 'தமிழ் எழுத்துக்கள் தேவை (Tamil text required)',
                'reason': 'non_tamil_text'
            }), 400

        # Corpus-specific lightweight hint filters
        # Expanded hint lists (common words/themes present in each corpus)
        THIRUKKURAL_HINTS = [
            'அறம்', 'பொருள்', 'இன்பம்', 'குறள்', 'நீதி', 'தவம்', 'தன்னிலை', 'நடை', 'அறிவு',
            'நன்மை', 'நெறி', 'தடை', 'பயன்', 'மன்றம்', 'தாய்', 'தத்துவம்', 'நூல்',
            'அறத்துப்பால்', 'பொருட்பால்', 'இன்பப்பால்', 'ஓவியம்', 'மொழி', 'எழுத்து', 'குறள் வரி',
            'பொருத்தம்', 'தீர்வு', 'குறிப்பு', 'பிரிவு', 'பொருளியல்', 'கற்பனை', 'ஒழுங்கு', 'வசம்',
            'மரபு', 'நெறிமுறை', 'நடைமுறை', 'பொருளடக்கம்', 'கூற்று', 'தோற்றம்', 'விருத்தம்',
            'அறநெறி', 'அறநூல்', 'நெறிகேட்டை', 'ஆறுதல்', 'நெறிப்படி'
        ]

        THIRUVASAGAM_HINTS = [
            'பகவன்', 'சிவன்', 'ஆண்டவன்', 'அன்பு', 'புகழ்', 'புண்னியம்', 'இசை', 'பாடல்', 'மந்திரம்',
            'ஆரோகியம்', 'அருள்', 'தூய்மை', 'பாவம்', 'திருவாசகம்', 'பரமன்', 'தூதுவர்', 'ஆவடி',
            'சிவபுராணம்', 'ஞானம்', 'பக்தி', 'சிவபெருமான்', 'திருவடி', 'வணக்கம்', 'சமாதி',
            'தியானம்', 'ஆசாரம்', 'கவிதை', 'அனுபவம்', 'ஆன்மிகம்', 'அருள்மொழி', 'பழமொழி'
        ]

        # If the input is very short and doesn't contain a newline (many Thirukkural
        # verses are 2-line structures) and lacks hint words, mark it as suspicious
        # but don't block immediately. We'll use this flag later with confidence
        # and similarity thresholds to reduce false positives while keeping behavior
        # consistent across both books.
        precheck_suspect = False
        if '\n' not in text and len(text) < 30:
            if book == 'thirukkural' and not any(h in text for h in THIRUKKURAL_HINTS):
                precheck_suspect = True
            elif book == 'thiruvasagam' and not any(h in text for h in THIRUVASAGAM_HINTS):
                precheck_suspect = True

        # Minimum confidence threshold (percent) to accept a verse match
        # Raise threshold to reduce false-positives for out-of-corpus inputs
        MIN_CONFIDENCE = 0.75  # 75%
        # Minimum similarity (percent) required to accept a match
        MIN_SIMILARITY = 70  # 70%

        # Non-corpus / motivational indicators (modern posts, social media phrasing)
        NON_CORPUS_HINTS = [
            'மாணவர்கள்', 'மாணவர்களுக்கு', 'மாதிரி', 'ஊக்கம்', 'உத்வேக', 'motivation', 'inspire',
            'motivate', 'tips', 'guide', 'training', 'பயிற்சி', 'study', 'subscribe', 'follow',
            'share', 'lesson', 'exercise', 'போஸ்டு', 'பிளாக்', 'social', 'media', 'blog'
        ]

        # Quick early check for non-corpus content: if matched, return sentiment-only
        text_lower = text.lower()
        if any(nc in text_lower for nc in NON_CORPUS_HINTS) or re.search(r'\.\.\.|\.{2,}|!{2,}|\?{2,}', text):
            pos_words_q = ['நன்மை', 'இன்பம்', 'மகிழ்ச்சி', 'அன்பு', 'ஆனந்தம்', 'நன்றி']
            neg_words_q = ['துன்பம்', 'வேதனை', 'துக்கம்', 'பயம்', 'கவலை', 'கோபம்']
            pos_count_q = sum(1 for w in pos_words_q if w in text_lower)
            neg_count_q = sum(1 for w in neg_words_q if w in text_lower)
            sentiment_q = 'NEUTRAL'
            if pos_count_q > neg_count_q:
                sentiment_q = 'POSITIVE'
            elif neg_count_q > pos_count_q:
                sentiment_q = 'NEGATIVE'

            return jsonify({
                'success': False,
                'error': 'non_corpus_detected',
                'reason': 'likely_motivational_or_modern_text',
                'sentiment': sentiment_q,
                'pos_count': pos_count_q,
                'neg_count': neg_count_q,
                'suggestion': 'This looks like a motivational/modern post; set book explicitly or provide a verse-like input.'
            }), 200

        # If search returned low-confidence result, provide structured low-confidence response
        if result.get('success') and result.get('results'):
            first_conf = float(result['results'][0].get('confidence', 0.0))
            first_sim = float(result['results'][0].get('similarity', 0.0)) if result['results'][0].get('similarity') is not None else 0.0

            # If confidence or similarity are too low, return structured low-confidence
            # response. If precheck flagged the input as suspicious, be stricter.
            required_conf = (MIN_CONFIDENCE * 100)
            required_sim = MIN_SIMILARITY
            if precheck_suspect:
                # Be stricter for suspicious short inputs
                required_conf = max(required_conf, 85)
                required_sim = max(required_sim, 80)

            if first_conf < required_conf or first_sim < required_sim:
                print(f"🔎 Low confidence/similarity (conf={first_conf}%, sim={first_sim}%) — returning low-confidence response")
                return jsonify({
                    'success': False,
                    'error': 'low_confidence',
                    'reason': 'match_below_threshold',
                    'confidence': first_conf,
                    'similarity': first_sim,
                    'suggestion': 'Provide a longer or more specific input, or set book to the correct corpus.'
                }), 200
        
        if not result.get('success'):
            print(f"❌ Search failed: {result.get('error')}")
            return jsonify(result), 400
        
        # Check if the text belongs to the opposite book (strict validation)
        opposite_book = 'thiruvasagam' if book == 'thirukkural' else 'thirukkural'
        opposite_result = analyzer.search(opposite_book, text, top_k=1)
        
        # Get current book match
        current_verse = result['results'][0].get('verse_text', '') if result.get('results') else ''
        current_similarity = result['results'][0].get('similarity', 0) if result.get('results') else 0
        
        # If text matches better in the opposite book, return error
        if opposite_result.get('success') and opposite_result.get('results'):
            opposite_verse = opposite_result['results'][0].get('verse_text', '')
            opposite_similarity = opposite_result['results'][0].get('similarity', 0)
            
            # Normalize text for comparison (remove spaces, punctuation, newlines)
            def normalize(s):
                return s.lower().strip().replace(' ', '').replace('!', '').replace('.', '').replace(',', '').replace('\n', '').replace('?', '').replace(';', '').replace(':', '')
            
            text_norm = normalize(text)
            current_verse_norm = normalize(current_verse)
            opposite_verse_norm = normalize(opposite_verse)
            
            # Calculate character-level similarity using longest common substring
            def calc_overlap(text1, text2):
                """Calculate percentage of characters from text1 that appear consecutively in text2"""
                if not text1 or not text2:
                    return 0
                # Find longest common substring
                max_len = 0
                for i in range(len(text1)):
                    for j in range(len(text2)):
                        length = 0
                        while (i + length < len(text1) and j + length < len(text2) and 
                               text1[i + length] == text2[j + length]):
                            length += 1
                        max_len = max(max_len, length)
                return max_len / len(text1) if len(text1) > 0 else 0
            
            # Calculate overlap percentages
            current_overlap = calc_overlap(text_norm, current_verse_norm)
            opposite_overlap = calc_overlap(text_norm, opposite_verse_norm)
            
            # Also check for substring matches (check first 20 chars or 30% of text)
            check_len = max(20, int(len(text_norm) * 0.3))
            current_substring = text_norm[:check_len] in current_verse_norm if len(text_norm) >= 10 else text_norm in current_verse_norm
            opposite_substring = text_norm[:check_len] in opposite_verse_norm if len(text_norm) >= 10 else text_norm in opposite_verse_norm
            
            # STRICT VALIDATION - If the opposite book has better match, reject it
            # Reject if: 
            # 1. Opposite has exact or very high match (>70% overlap or similarity >90)
            # 2. Opposite has substring match but current doesn't
            # 3. Opposite overlap/similarity is significantly better (>15% difference)
            if (opposite_overlap > 0.7 or opposite_similarity > 90) or \
               (opposite_substring and not current_substring) or \
               (opposite_overlap > current_overlap + 0.15 and opposite_overlap > 0.3) or \
               (opposite_similarity > current_similarity + 15 and opposite_similarity > 70):
                book_names = {
                    'thirukkural': 'திருக்குறள்',
                    'thiruvasagam': 'திருவாசகம்'
                }
                return jsonify({
                    'success': False,
                    'error': f'பகுப்பாய்வு தோல்வி (Analysis failed): இந்த பாடல் {book_names[opposite_book]} இல் உள்ளது, நீங்கள் {book_names[book]} தேர்ந்தெடுத்துள்ளீர்கள்'
                }), 400
        
        # Format response
        if result['results']:
            verse_data = result['results'][0]
            
            # Determine sentiment based on verse content
            verse_text = verse_data.get('verse_text', '')
            meaning = verse_data.get('meaning', '')
            sentiment = 'Neutral'

            # Split lexical cues into devotional vs moral (positive/negative) buckets
            positive_dev_words = [
                'அருள்', 'அருளால்', 'இறைவன்', 'சிவன்', 'பெருமான்',
                'பக்தி', 'பரவசம்', 'திரு', 'திருவடி', 'தூய்மை',
                'புண்ணியம்', 'பரிசு', 'ஆதி', 'பிரான்',
                'ஆனந்தம்', 'அமுது', 'நாதன்', 'கடவுள்',
                'சிவானுபவம்', 'சிவபெருமான்', 'அருளைப்', 'அடியார்',
                'பகவான்', 'பக்தன்', 'ஆசீர்வாதம்', 'அமைதி', 'பேறு'
            ]
            positive_moral_words = [
                'அறம்', 'அறிவு', 'நல்லது', 'நன்மை', 'ஒழுக்கு', 'ஒழுக்கம்',
                'கருணை', 'இரக்கம்', 'அன்பு', 'இனியம்', 'புகழ்', 'மதி',
                'வழி', 'வாழ்வு', 'சாந்தம்', 'நீதி', 'உயர்வு', 'செம்மை',
                'வீரம்', 'வளமை', 'பேரின்பம்', 'இன்பம்', 'சமாதானம்',
                'வாழ்த்து', 'ஆரோக்கியம்', 'சிறப்பு', 'நம்பிக்கை', 'ஒற்றுமை',
                'சக்தி', 'உற்சாகம்', 'வெகுதல்', 'செழிப்பு', 'மலர்ச்சி',
                'அருளாட்சி', 'காவல்', 'துணை', 'உதவி', 'மன்னிப்பு', 'திருப்தி',
                'பரிவு', 'போதகம்', 'சாந்தி', 'நல்ல'
            ]
            positive_philo_words = [
                'ஞானம்', 'தத்துவம்', 'பொருள்', 'உண்மை', 'ஞானஒளி', 'சிந்தனை',
                'சோமனம்', 'அமைதி சிந்தனை', 'தீர்வு', 'தத்துவஞானம்', 'இயற்கை', 'வாழ்க்கைபாதை',
                'கண்ணியம்', 'சுயஅறிவு', 'சுயநலம்', 'உயர்சிந்தனை', 'அறிவுறு', 'ஒளி'
            ]
            negative_dev_words = [
                'பாவி', 'மாயை', 'பிறவி', 'வினை', 'கர்மம்',
                'துன்மை', 'அகம்பாவம்', 'அவநதி', 'தாழ்வு',
                'பிரிவு', 'அருளின்மை', 'இருள்', 'சாபம்'
            ]
            negative_moral_words = [
                'தீமை', 'தீது', 'பாவம்', 'குற்றம்', 'அழிவு',
                'துன்பம்', 'துயரம்', 'வருத்தம்', 'இழிவு', 'அவலம்',
                'அறியாமை', 'மடமை', 'பொய்', 'பகை', 'கோபம்',
                'கேடு', 'இகழ்ச்சி', 'அச்சம்', 'தவறு', 'சோர்வு',
                'வேதனை', 'துக்கம்', 'பயம்', 'கவலை', 'அவமதிப்பு', 'பாதிப்பு',
                'அழுகை', 'அபாயம்', 'கெடு', 'அவதி', 'உறுப்பு', 'வரப்பிரச்னை',
                'பாதகம்', 'துன்மரணம்', 'பசியாற்றல்', 'பேரழிவு', 'அழச்சல்', 'அபேக்ஷை',
                'கஷ்டம்', 'வெட்கம்', 'பரிகாசம்', 'முறிவு', 'மோசடி', 'முரண்', 'நஷ்டம்', 'அருவருப்பு',
                'இடும்பை', 'இடர்', 'இடர்பாடு', 'இடையூறு', 'இன்னா', 'துன்பத்தை', 'துன்பத்துள்',
                'கொடுமை', 'இழப்பு', 'பசி', 'தோல்வி', 'இடர்ச்சல்'
            ]
            negative_philo_words = [
                'பொருளின்மை', 'அறியாமை', 'இருள் சிந்தனை', 'மயக்கம்', 'நிராசை',
                'வெறுமை', 'ஏக்கம்', 'அகங்காரம்', 'துரிதம்', 'முடங்கல்', 'சிக்கல்',
                'சந்தேகம்', 'மனஅழுத்தம்', 'மனச்சோர்வு'
            ]

            combined_text = (verse_text + ' ' + meaning).lower()
            counts = {
                'Positive-Devotional': sum(1 for w in positive_dev_words if w in combined_text),
                'Positive-Moral': sum(1 for w in positive_moral_words if w in combined_text),
                'Positive-Philosophical': sum(1 for w in positive_philo_words if w in combined_text),
                'Negative-Devotional': sum(1 for w in negative_dev_words if w in combined_text),
                'Negative-Moral': sum(1 for w in negative_moral_words if w in combined_text),
                'Negative-Philosophical': sum(1 for w in negative_philo_words if w in combined_text),
            }

            max_count = max(counts.values()) if counts else 0
            if max_count > 0:
                top_labels = [k for k, v in counts.items() if v == max_count]

                # Bias ties toward the selected corpus (Thirukkural → moral, Thiruvasagam → devotional)
                if len(top_labels) == 1:
                    sentiment = top_labels[0]
                else:
                    if book == 'thirukkural':
                        bias_order = [
                            'Positive-Moral', 'Negative-Moral',
                            'Positive-Philosophical', 'Negative-Philosophical',
                            'Positive-Devotional', 'Negative-Devotional'
                        ]
                    elif book == 'thiruvasagam':
                        bias_order = [
                            'Positive-Devotional', 'Negative-Devotional',
                            'Positive-Philosophical', 'Negative-Philosophical',
                            'Positive-Moral', 'Negative-Moral'
                        ]
                    else:
                        bias_order = [
                            'Positive-Moral', 'Positive-Devotional', 'Positive-Philosophical',
                            'Negative-Moral', 'Negative-Devotional', 'Negative-Philosophical'
                        ]
                    sentiment = next((label for label in bias_order if label in top_labels), top_labels[0])
            
            return jsonify({
                'success': True,
                'book_type': result.get('book_title', book),
                'book': book,
                'verse_number': verse_data.get('verse_number'),
                'verse': verse_text,  # Frontend expects 'verse' not 'verse_text'
                'verse_text': verse_text,  # Keep both for compatibility
                'meaning': meaning,
                'chapter': verse_data.get('chapter'),
                'chapter_index': verse_data.get('chapter_index'),
                'section': verse_data.get('section'),
                'sentiment': sentiment,
                'confidence': verse_data.get('confidence'),  # Add confidence score
                'similarity': verse_data.get('similarity'),  # Add similarity score
                'match_quality': verse_data.get('match_quality')  # Add match quality indicator
            })
        else:
            return jsonify({
                'success': False,
                'error': 'பாடல் கிடைக்கவில்லை (No verse found)'
            }), 404
        
    except Exception as e:
        print(f"Error in analysis: {e}")
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': f'பிழை ஏற்பட்டது: {str(e)}'
        }), 500

@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({'status': 'ok', 'analyzer': 'muril'})

def format_response_old(semantic: dict, sentiment: dict) -> dict:
    """
    Format analysis results in standard output format for ALL Tamil literature.
    
    Args:
        semantic: Semantic analysis results
        sentiment: Sentiment analysis results
        
    Returns:
        Formatted response dictionary with all available fields
    """
    if semantic.get('found', False):
        # Found in Tamil literature database
        header = f"நூல்: {semantic['book']}"
        
        if semantic.get('section'):
            header += f" | பகுதி: {semantic['section']}"
        
        if semantic.get('number'):
            header += f" | பாடல்: {semantic['number']}"
        
        formatted = {
            'header': header,
            'verse': semantic.get('verse', ''),
            'meaning': semantic.get('meaning', ''),
            'summary': semantic.get('summary', ''),
            'sentiment': sentiment.get('sentiment', 'NEUTRAL'),
            'sentiment_confidence': sentiment.get('confidence', 0.0),
            'source': semantic.get('source', 'unknown'),
            'confidence': semantic.get('confidence', 0.0)
        }
        
        # Add all optional rich fields
        if 'english_meaning' in semantic:
            formatted['english_meaning'] = semantic['english_meaning']
        
        if 'theme' in semantic:
            formatted['theme'] = semantic['theme']
        
        if 'moral' in semantic:
            formatted['moral'] = semantic['moral']
        
        if 'author' in semantic:
            formatted['author'] = semantic['author']
        
        if 'characters' in semantic:
            formatted['characters'] = semantic['characters']
        
        if 'book_metadata' in semantic:
            formatted['book_metadata'] = semantic['book_metadata']
        
    else:
        # Not found in database - random text analysis
        formatted = {
            'header': f"நூல்: {semantic.get('book', 'பொது தமிழ் உரை')}",
            'verse': '',  # No verse for random text
            'meaning': semantic.get('meaning', ''),
            'summary': semantic.get('summary', ''),
            'sentiment': semantic.get('sentiment', {}),  # Include full sentiment object
            'source': semantic.get('source', 'random_text'),  # Use actual source
            'confidence': 0.0
        }
        
        # Add optional analysis fields if available
        if 'english_meaning' in semantic:
            formatted['english_meaning'] = semantic['english_meaning']
        
        if 'theme' in semantic:
            formatted['theme'] = semantic['theme']
        
        if 'moral' in semantic:
            formatted['moral'] = semantic['moral']
    
    return formatted

@app.route('/search/<string:book_key>/<int:verse_number>', methods=['GET'])
def search_verse(book_key, verse_number):
    """
    Search for verse by book name and verse number.
    
    Args:
        book_key: Book identifier (e.g., 'thirukkural', 'kambaramayanam')
        verse_number: Verse number
        
    Returns:
        JSON with verse data
    """
    try:
        # Search by verse number directly in the books
        if book_key in analyzer.books:
            verses = analyzer.books[book_key]
            verse_data = next((v for v in verses if v.get('verse_number') == verse_number), None)
        else:
            verse_data = None
        
        if verse_data:
            return jsonify({
                'error': False,
                'data': verse_data
            })
        else:
            return jsonify({
                'error': True,
                'message': f'{book_key} - குறள்/பாட்டு எண் {verse_number} கிடைக்கவில்லை'
            }), 404
            
    except Exception as e:
        return jsonify({
            'error': True,
            'message': str(e)
        }), 500

@app.route('/books', methods=['GET'])
def get_books():
    """
    Get list of all available Tamil literature books.
    
    Returns:
        JSON with books list and metadata
    """
    try:
        books = list(analyzer.books.keys())
        return jsonify({
            'error': False,
            'data': books,
            'total_books': len(books)
        })
    except Exception as e:
        return jsonify({
            'error': True,
            'message': str(e)
        }), 500

@app.route('/book/<string:book_key>', methods=['GET'])
def get_book_info(book_key):
    """
    Get metadata for a specific book.
    
    Args:
        book_key: Book identifier
        
    Returns:
        JSON with book metadata
    """
    try:
        # Generate metadata from book data
        if book_key in analyzer.books:
            verses = analyzer.books[book_key]
            metadata = {
                'book_key': book_key,
                'book_name': 'திருக்குறள்' if book_key == 'thirukkural' else 'திருவாசகம்',
                'total_verses': len(verses),
                'has_meanings': sum(1 for v in verses if v.get('meaning'))
            }
        else:
            metadata = None
        
        if metadata:
            return jsonify({
                'error': False,
                'data': metadata
            })
        else:
            return jsonify({
                'error': True,
                'message': f'நூல் {book_key} கிடைக்கவில்லை'
            }), 404
    except Exception as e:
        return jsonify({
            'error': True,
            'message': str(e)
        }), 500

@app.route('/statistics', methods=['GET'])
def get_statistics():
    """
    Get database statistics.
    
    Returns:
        JSON with comprehensive statistics
    """
    try:
        stats = analyzer.get_statistics()
        return jsonify({
            'error': False,
            'data': stats
        })
    except Exception as e:
        return jsonify({
            'error': True,
            'message': str(e)
        }), 500

@app.route('/health', methods=['GET'])
def health_check():
    """
    Health check endpoint.
    
    Returns:
        JSON with system status
    """
    stats = analyzer.get_statistics()
    return jsonify({
        'status': 'healthy',
        'offline_mode': True,
        'models_loaded': True,
        'database_loaded': stats['total_books'] > 0,
        'total_books': stats['total_books'],
        'total_verses': stats['total_loaded_verses'],
        'coverage_percent': stats['coverage_percent']
    })

if __name__ == '__main__':
    import sys
    
    print("\n🌐 Starting Flask server...")
    print("📱 Open browser: http://localhost:5000")
    print("💡 System is 100% offline - no internet required!")
    print("\nPress Ctrl+C to stop the server.\n")
    
    sys.stdout.flush()
    
    app.run(debug=False, host='0.0.0.0', port=5000, use_reloader=False, threaded=True)
