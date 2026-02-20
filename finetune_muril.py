"""
Fine-tune MURIL model for Tamil literature semantic search
Uses sentence-transformers with verse-meaning pairs
"""

import json
import random
from pathlib import Path
from sentence_transformers import SentenceTransformer, InputExample, losses, evaluation
from torch.utils.data import DataLoader

# Configuration
MODEL_NAME = "google/muril-base-cased"
OUTPUT_DIR = "muril_tamil_lit_final"
BATCH_SIZE = 8
EPOCHS = 3
MAX_LEN = 512
SEED = 42

def load_training_pairs(db_paths):
    """Load verse-meaning pairs from database files"""
    print("\n📚 Loading training data...")
    examples = []
    
    for p in db_paths:
        if not Path(p).exists():
            print(f"   ⚠️  File not found: {p}")
            continue
            
        data = json.loads(Path(p).read_text(encoding="utf-8"))
        
        # Handle different database structures
        verses = data.get("verses") or data.get("thirukkural", {})
        
        # Convert dict to list if needed
        if isinstance(verses, dict):
            verses = [v for k, v in sorted(verses.items(), key=lambda x: int(x[0]))]
        
        count = 0
        for v in verses:
            text = (v.get("verse") or v.get("text") or "").strip()
            meaning = (v.get("meaning") or v.get("porul") or "").strip()
            
            if text and meaning:
                # Create pairs for sentence-transformers training
                examples.append(InputExample(texts=[text, meaning]))
                count += 1
        
        print(f"   ✅ {Path(p).name}: {count} verse-meaning pairs")
    
    # Shuffle for better training
    random.seed(SEED)
    random.shuffle(examples)
    
    return examples

def main():
    print("=" * 70)
    print("🔥 MURIL Fine-tuning for Tamil Literature")
    print("=" * 70)
    
    # Database paths
    db_paths = [
        "database/thirukkural_db.json",
        "database/thiruvasagam_db.json"
    ]
    
    # Load training data
    train_examples = load_training_pairs(db_paths)
    
    if len(train_examples) == 0:
        print("\n❌ No training pairs found!")
        return
    
    print(f"\n📊 Total training pairs: {len(train_examples)}")
    
    # Load base MURIL model
    print(f"\n🔄 Loading base model: {MODEL_NAME}")
    model = SentenceTransformer(MODEL_NAME)
    model.max_seq_length = MAX_LEN
    print(f"   ✅ Model loaded (max length: {MAX_LEN})")
    
    # Split into train/dev (95/5)
    split = int(0.95 * len(train_examples))
    dev_examples = train_examples[split:]
    train_examples = train_examples[:split]
    
    print(f"\n📈 Training split:")
    print(f"   Train: {len(train_examples)} pairs")
    print(f"   Dev: {len(dev_examples)} pairs")
    
    # Create dataloader
    train_dataloader = DataLoader(train_examples, shuffle=True, batch_size=BATCH_SIZE)
    
    # Use MultipleNegativesRankingLoss for contrastive learning
    train_loss = losses.MultipleNegativesRankingLoss(model)
    
    # Create evaluator
    if dev_examples:
        evaluator = evaluation.EmbeddingSimilarityEvaluator(
            [ex.texts[0] for ex in dev_examples],
            [ex.texts[1] for ex in dev_examples],
            [1.0] * len(dev_examples),
            name="dev_eval"
        )
    else:
        evaluator = None
    
    # Calculate warmup steps
    warmup_steps = max(100, int(len(train_examples) // BATCH_SIZE * 0.1))
    
    print(f"\n⚙️  Training configuration:")
    print(f"   Batch size: {BATCH_SIZE}")
    print(f"   Epochs: {EPOCHS}")
    print(f"   Warmup steps: {warmup_steps}")
    print(f"   Output: {OUTPUT_DIR}")
    
    print(f"\n🚀 Starting fine-tuning...")
    print("=" * 70)
    
    # Fine-tune
    model.fit(
        train_objectives=[(train_dataloader, train_loss)],
        evaluator=evaluator,
        epochs=EPOCHS,
        output_path=OUTPUT_DIR,
        warmup_steps=warmup_steps,
        show_progress_bar=True,
        evaluation_steps=500,
        save_best_model=True
    )
    
    print("\n" + "=" * 70)
    print("✅ Fine-tuning completed!")
    print("=" * 70)
    print(f"\n📁 Model saved to: {OUTPUT_DIR}")
    print(f"\n💡 Next steps:")
    print(f"   1. Rebuild embeddings with fine-tuned model")
    print(f"   2. Update app.py to use: {OUTPUT_DIR}")
    print(f"   3. Restart server")

if __name__ == "__main__":
    main()
