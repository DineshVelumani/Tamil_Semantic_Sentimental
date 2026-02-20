"""
Simplified MURIL fine-tuning script
"""
import json
import os

print("=" * 70)
print("🔥 MURIL Fine-tuning for Tamil Literature")
print("=" * 70)

# Step 1: Check imports
print("\n1️⃣ Checking dependencies...")
try:
    import torch
    print(f"   ✅ PyTorch {torch.__version__}")
except ImportError as e:
    print(f"   ❌ PyTorch not found: {e}")
    exit(1)

try:
    from sentence_transformers import SentenceTransformer, InputExample, losses
    from torch.utils.data import DataLoader
    print(f"   ✅ sentence-transformers installed")
except ImportError as e:
    print(f"   ❌ sentence-transformers not found: {e}")
    print(f"   💡 Install with: pip install sentence-transformers")
    exit(1)

# Step 2: Load data
print("\n2️⃣ Loading training data...")
db_paths = [
    "database/thirukkural_db.json",
    "database/thiruvasagam_db.json"
]

examples = []
for db_path in db_paths:
    if not os.path.exists(db_path):
        print(f"   ⚠️  Skipping {db_path} (not found)")
        continue
    
    with open(db_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    verses = data.get('verses', [])
    count = 0
    for v in verses:
        verse = v.get('verse', '').strip()
        meaning = v.get('meaning', '').strip()
        if verse and meaning:
            examples.append(InputExample(texts=[verse, meaning]))
            count += 1
    
    print(f"   ✅ {os.path.basename(db_path)}: {count} pairs")

if len(examples) == 0:
    print("\n❌ No training data found!")
    exit(1)

print(f"\n   📊 Total: {len(examples)} verse-meaning pairs")

# Step 3: Load model
print("\n3️⃣ Loading MURIL model...")
MODEL_NAME = "google/muril-base-cased"
OUTPUT_DIR = "muril_tamil_lit_final"

try:
    model = SentenceTransformer(MODEL_NAME)
    model.max_seq_length = 512
    print(f"   ✅ Model loaded: {MODEL_NAME}")
except Exception as e:
    print(f"   ❌ Failed to load model: {e}")
    exit(1)

# Step 4: Prepare training
print("\n4️⃣ Preparing training...")
BATCH_SIZE = 8
EPOCHS = 3

split = int(0.95 * len(examples))
train_examples = examples[:split]
dev_examples = examples[split:]

print(f"   Train: {len(train_examples)} pairs")
print(f"   Dev: {len(dev_examples)} pairs")
print(f"   Batch size: {BATCH_SIZE}")
print(f"   Epochs: {EPOCHS}")

train_dataloader = DataLoader(train_examples, shuffle=True, batch_size=BATCH_SIZE)
train_loss = losses.MultipleNegativesRankingLoss(model)

# Step 5: Fine-tune
print("\n5️⃣ Starting fine-tuning...")
print("=" * 70)

try:
    model.fit(
        train_objectives=[(train_dataloader, train_loss)],
        epochs=EPOCHS,
        output_path=OUTPUT_DIR,
        warmup_steps=100,
        show_progress_bar=True,
        save_best_model=True
    )
    
    print("\n" + "=" * 70)
    print("✅ Fine-tuning completed!")
    print("=" * 70)
    print(f"\n📁 Model saved to: {OUTPUT_DIR}/")
    print(f"\n💡 Next steps:")
    print(f"   1. Update models/muril_analyzer.py to use '{OUTPUT_DIR}'")
    print(f"   2. Rebuild embeddings")
    print(f"   3. Restart server")
    
except Exception as e:
    print(f"\n❌ Fine-tuning failed: {e}")
    import traceback
    traceback.print_exc()
    exit(1)
