#!/usr/bin/env python3
"""
Setup script to download and cache ML models for offline use.
Run this once with internet connection to download all required models.
"""

import os
import sys
from transformers import AutoTokenizer, AutoModelForSequenceClassification, AutoModel

def create_directories():
    """Create necessary directories for models and database."""
    directories = [
        'models',
        'database',
        'static/css',
        'static/js',
        'templates',
        'cache/xlm-roberta',
        'cache/muril'
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"✅ Created directory: {directory}")

def download_models():
    """Download and cache IndicBERT and MuRIL models."""
    print("\n📥 Downloading ML models (this may take a few minutes)...\n")
    
    try:
        # Download XLM-RoBERTa for sentiment analysis (publicly available)
        print("1️⃣ Downloading XLM-RoBERTa for sentiment analysis...")
        xlm_tokenizer = AutoTokenizer.from_pretrained(
            "xlm-roberta-base",
            cache_dir="./cache/xlm-roberta"
        )
        xlm_model = AutoModel.from_pretrained(
            "xlm-roberta-base",
            cache_dir="./cache/xlm-roberta"
        )
        print("✅ XLM-RoBERTa downloaded successfully!\n")
        
        # Download MuRIL for semantic understanding
        print("2️⃣ Downloading MuRIL for semantic analysis...")
        muril_tokenizer = AutoTokenizer.from_pretrained(
            "google/muril-base-cased",
            cache_dir="./cache/muril"
        )
        muril_model = AutoModel.from_pretrained(
            "google/muril-base-cased",
            cache_dir="./cache/muril"
        )
        print("✅ MuRIL downloaded successfully!\n")
        
        return True
        
    except Exception as e:
        print(f"❌ Error downloading models: {e}")
        return False

def check_database():
    """Check if திருக்குறள் database exists."""
    db_path = "database/thirukkural_db.json"
    
    if os.path.exists(db_path):
        print(f"✅ திருக்குறள் database found at {db_path}")
        return True
    else:
        print(f"⚠️  திருக்குறள் database will be created on first run")
        return True

def main():
    """Main setup function."""
    print("=" * 60)
    print("🚀 Tamil Semantic & Sentiment Analyzer - Setup")
    print("=" * 60)
    print("\nThis will download ~2GB of ML models for offline use.")
    print("Make sure you have a stable internet connection.\n")
    
    # Create directories
    print("📁 Creating project directories...")
    create_directories()
    
    # Download models
    if not download_models():
        print("\n❌ Setup failed. Please check your internet connection and try again.")
        sys.exit(1)
    
    # Check database
    print("\n📚 Checking database...")
    check_database()
    
    # Success message
    print("\n" + "=" * 60)
    print("✅ Setup completed successfully!")
    print("=" * 60)
    print("\n📝 Next steps:")
    print("   1. Run: python app.py")
    print("   2. Open browser: http://localhost:5000")
    print("   3. Start analyzing Tamil text offline!")
    print("\n💡 The system is now 100% offline-capable.")
    print("=" * 60)

if __name__ == "__main__":
    main()
