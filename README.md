# Tamil Semantic & Sentiment Analyzer

End-to-end offline analyzer for classical Tamil literature. The app matches free-form Tamil text against curated corpora (திருக்குறள் + திருவாசகம்), surfaces canonical verse metadata, and returns lightweight sentiment cues without calling any external APIs.

## ✨ Features

- **Dual Corpus Coverage** – 1,330 திருக்குறள் verses + 810 திருவாசகம் verses (including the new பொன்னம்பலம் decade).
- **MurIL Embedding Search** – Fine-tuned multilingual encoder with RapidFuzz fallbacks for resilient matching.
- **Tamil-Aware Preprocessing** – `TamilTextProcessor` normalizes whitespace, enforces Tamil Unicode ranges, and feeds the matching pipeline.
- **Confidence Safeguards** – Structural heuristics, similarity thresholds, and cross-book validation prevent false positives.
- **Heuristic Sentiment** – Dictionary-based polarity for verse content plus quick sentiment-only responses for modern/non-corpus inputs.
- **Offline Ready** – Ships with JSON databases, cached embeddings, and start scripts; no Hugging Face tokens or internet access required.

## 📦 Data Sources

| Book | Verses | Files |
| --- | --- | --- |
| திருக்குறள் | 1,330 | `database/thirukkural_db.json` (plus backups)|
| திருவாசகம் | 810 | `database/thiruvasagam_db.json` (chapter dumps + history)|

Backups (`*.bak`) are retained in `database/` for provenance. Re-run `rebuild_embeddings_accurate.py` whenever verse data changes, especially after editing the latest chapters.

## 🚀 Getting Started

### Requirements
- Windows (tested) / Linux / macOS
- Python 3.10+
- Optional GPU for faster MurIL embedding search

### Setup & Run

```bash
# 1. Create & activate virtual env (Windows)
python -m venv .venv
.venv\Scripts\activate

# 2. Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# 3. Launch the server
python app.py  # or use start_server.bat
```

Visit <http://localhost:5000> for the UI (separate Thirukkural & Thiruvasagam pages). Use `start_app.bat` if you prefer launching via double-click.

### Health Check
```
GET /health -> {"status": "ok", "analyzer": "muril"}
```

## 🔌 API Usage

**Endpoint:** `POST /analyze`

Request:
```json
{
  "text": "அகர முதல எழுத்தெல்லாம் ஆதி",
  "book": "thirukkural"  // optional; defaults to thirukkural
}
```

Response (success):
```json
{
  "success": true,
  "book": "thirukkுறள்",
  "verse_number": 1,
  "verse": "அகர முதல...",
  "meaning": "...",
  "confidence": 92.4,
  "similarity": 87.1,
  "sentiment": "POSITIVE"
}
```

Response (non-corpus or low confidence) returns `error`, `reason`, and lightweight sentiment counts to guide the caller.

## 🧠 How It Works

1. **Input Validation** – Minimum Tamil characters, word count, and book hints ensure the query resembles expected literature.
2. **Preprocessing** – `TamilTextProcessor` cleans and normalizes, then MurIL embeddings + RapidFuzz partial ratios compare against cached verse vectors.
3. **Cross-Book Check** – If a verse aligns better with the opposite corpus (e.g., Thirukkுறள் text sent to திருவாசகம்), the request is rejected with a descriptive error.
4. **Sentiment Heuristics** – Positive/negative Tamil lexicons score both the query and matched verse; for modern motivational text detected early, the app returns sentiment-only guidance.
5. **Response Formatting** – Adds verse metadata (chapter, section, meaning), similarity, and match-quality flags for UI and API consumers.

## 🗂️ Project Layout

```
tamil-sematic/
├── app.py                  # Flask app + routing + heuristics
├── models/
│   ├── muril_analyzer.py   # Primary embedding + search class
│   ├── muril_vector_analyzer.py
│   ├── semantic_analyzer.py# Legacy fallback
│   └── text_processor.py   # Tamil-aware preprocessing
├── database/
│   ├── thirukkural_db.json
│   ├── thiruvasagam_db.json
│   └── ... backups / caches ...
├── scripts/                # Data cleanup & re-import helpers
├── static/                 # CSS/JS assets
├── templates/              # index, thirukkural, thiruvasagam
├── requirements.txt
├── start_app.bat
└── start_server.bat
```

## 🧪 Testing & Maintenance

- `test_server.py` – Smoke tests for Flask routes.
- `test_alignment.py`, `test_accuracy.py` – Validate embeddings vs. databases.
- `rebuild_embeddings_accurate.py` – Re-run after modifying verse databases.
- `verify_new_db.py` – Sanity-check new imports before going live.

Recommended workflow after editing JSON data:
1. Run `python rebuild_embeddings_accurate.py`
2. Execute `python test_alignment.py`
3. Launch the app and spot-check the new verses via UI/API.

## 🛣️ Roadmap

- Integrate the cached Tamil sentiment dataset with a proper classifier (currently heuristics only)
- Expand corpora (Saiva literature, Sangam poetry)
- Ship a guided annotation tool for verse sentiment labels
- Wrap MurIL inference into a FastAPI microservice for horizontal scaling

## 🙏 Credits

- திருவள்ளுவர் & மாணிக்கவாசகர் works sourced from public-domain editions
- MuRIL (Google Research) for multilingual embeddings
- RapidFuzz team for fast similarity search

Built for preserving Tamil classical literature with practical, fully-offline tooling.
