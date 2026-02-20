"""
Pre-load MURIL model to avoid import issues
Run this once to ensure model is cached
"""
import sys
import os

print("🔄 Pre-loading MURIL model...")

try:
    # Set minimal imports
    os.environ['TRANSFORMERS_OFFLINE'] = '1'
    
    from transformers import AutoTokenizer, AutoModel
    import torch
    
    MODEL_NAME = "google/muril-base-cased"
    print(f"📥 Loading {MODEL_NAME}...")
    
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    model = AutoModel.from_pretrained(MODEL_NAME)
    
    print("✅ MURIL model loaded successfully")
    print(f"   Model: {MODEL_NAME}")
    print(f"   Device: {'cuda' if torch.cuda.is_available() else 'cpu'}")
    print("\n💡 Model is now cached and ready to use")
    
except Exception as e:
    print(f"❌ Failed to load model: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
