"""
Direct MURIL fine-tuning using transformers only (no sentence-transformers)
Fine-tunes with contrastive learning on verse-meaning pairs
"""
import json
import os
import torch
from torch.utils.data import Dataset, DataLoader
from transformers import AutoTokenizer, AutoModel, AdamW, get_linear_schedule_with_warmup
import torch.nn.functional as F
from tqdm import tqdm
import numpy as np

print("=" * 70)
print("🔥 MURIL Fine-tuning for Tamil Literature (Direct Method)")
print("=" * 70)

# Configuration
MODEL_NAME = "google/muril-base-cased"
OUTPUT_DIR = "models/muril_finetuned"
BATCH_SIZE = 8
EPOCHS = 3
LEARNING_RATE = 2e-5
MAX_LENGTH = 256

# Check CUDA
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
print(f"\n🖥️  Device: {device}")

# Load data
print("\n1️⃣ Loading training data...")
db_paths = [
    "database/thirukkural_db.json",
    "database/thiruvasagam_db.json"
]

pairs = []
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
            pairs.append((verse, meaning))
            count += 1
    
    print(f"   ✅ {os.path.basename(db_path)}: {count} pairs")

if len(pairs) == 0:
    print("\n❌ No training data found!")
    exit(1)

print(f"\n   📊 Total: {len(pairs)} verse-meaning pairs")


# Dataset class
class TamilLiteratureDataset(Dataset):
    def __init__(self, pairs, tokenizer, max_length=256):
        self.pairs = pairs
        self.tokenizer = tokenizer
        self.max_length = max_length
    
    def __len__(self):
        return len(self.pairs)
    
    def __getitem__(self, idx):
        verse, meaning = self.pairs[idx]
        
        # Tokenize verse and meaning
        verse_enc = self.tokenizer(
            verse, 
            max_length=self.max_length, 
            padding='max_length', 
            truncation=True, 
            return_tensors='pt'
        )
        
        meaning_enc = self.tokenizer(
            meaning, 
            max_length=self.max_length, 
            padding='max_length', 
            truncation=True, 
            return_tensors='pt'
        )
        
        return {
            'verse_input_ids': verse_enc['input_ids'].squeeze(0),
            'verse_attention_mask': verse_enc['attention_mask'].squeeze(0),
            'meaning_input_ids': meaning_enc['input_ids'].squeeze(0),
            'meaning_attention_mask': meaning_enc['attention_mask'].squeeze(0)
        }


# Mean pooling function
def mean_pooling(model_output, attention_mask):
    token_embeddings = model_output[0]
    input_mask_expanded = attention_mask.unsqueeze(-1).expand(token_embeddings.size()).float()
    return torch.sum(token_embeddings * input_mask_expanded, 1) / torch.clamp(input_mask_expanded.sum(1), min=1e-9)


# Contrastive loss function
def contrastive_loss(verse_embeddings, meaning_embeddings, temperature=0.07):
    # Normalize embeddings
    verse_embeddings = F.normalize(verse_embeddings, p=2, dim=1)
    meaning_embeddings = F.normalize(meaning_embeddings, p=2, dim=1)
    
    # Compute similarity matrix
    similarity_matrix = torch.matmul(verse_embeddings, meaning_embeddings.T) / temperature
    
    # Labels: diagonal elements are positive pairs
    batch_size = verse_embeddings.size(0)
    labels = torch.arange(batch_size, device=verse_embeddings.device)
    
    # Cross-entropy loss
    loss = F.cross_entropy(similarity_matrix, labels)
    
    return loss


# Load model and tokenizer
print("\n2️⃣ Loading MURIL model and tokenizer...")
try:
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    model = AutoModel.from_pretrained(MODEL_NAME)
    model.to(device)
    print(f"   ✅ Model loaded: {MODEL_NAME}")
except Exception as e:
    print(f"   ❌ Failed to load model: {e}")
    exit(1)


# Prepare dataset
print("\n3️⃣ Preparing dataset...")
split = int(0.95 * len(pairs))
train_pairs = pairs[:split]
dev_pairs = pairs[split:]

train_dataset = TamilLiteratureDataset(train_pairs, tokenizer, MAX_LENGTH)
dev_dataset = TamilLiteratureDataset(dev_pairs, tokenizer, MAX_LENGTH)

train_loader = DataLoader(train_dataset, batch_size=BATCH_SIZE, shuffle=True)
dev_loader = DataLoader(dev_dataset, batch_size=BATCH_SIZE, shuffle=False)

print(f"   Train: {len(train_pairs)} pairs ({len(train_loader)} batches)")
print(f"   Dev: {len(dev_pairs)} pairs ({len(dev_loader)} batches)")


# Setup optimizer
print("\n4️⃣ Setting up optimizer...")
optimizer = AdamW(model.parameters(), lr=LEARNING_RATE)
total_steps = len(train_loader) * EPOCHS
scheduler = get_linear_schedule_with_warmup(optimizer, num_warmup_steps=100, num_training_steps=total_steps)
print(f"   Optimizer: AdamW (lr={LEARNING_RATE})")
print(f"   Total steps: {total_steps}")


# Training loop
print("\n5️⃣ Starting fine-tuning...")
print("=" * 70)

best_dev_loss = float('inf')
model.train()

for epoch in range(EPOCHS):
    print(f"\n📅 Epoch {epoch+1}/{EPOCHS}")
    
    total_train_loss = 0
    progress_bar = tqdm(train_loader, desc=f"Training")
    
    for batch in progress_bar:
        # Move to device
        verse_input_ids = batch['verse_input_ids'].to(device)
        verse_attention_mask = batch['verse_attention_mask'].to(device)
        meaning_input_ids = batch['meaning_input_ids'].to(device)
        meaning_attention_mask = batch['meaning_attention_mask'].to(device)
        
        # Forward pass
        verse_output = model(input_ids=verse_input_ids, attention_mask=verse_attention_mask)
        meaning_output = model(input_ids=meaning_input_ids, attention_mask=meaning_attention_mask)
        
        # Get embeddings
        verse_embeddings = mean_pooling(verse_output, verse_attention_mask)
        meaning_embeddings = mean_pooling(meaning_output, meaning_attention_mask)
        
        # Compute loss
        loss = contrastive_loss(verse_embeddings, meaning_embeddings)
        
        # Backward pass
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
        scheduler.step()
        
        total_train_loss += loss.item()
        progress_bar.set_postfix({'loss': f'{loss.item():.4f}'})
    
    avg_train_loss = total_train_loss / len(train_loader)
    
    # Validation
    model.eval()
    total_dev_loss = 0
    
    with torch.no_grad():
        for batch in tqdm(dev_loader, desc=f"Validation"):
            verse_input_ids = batch['verse_input_ids'].to(device)
            verse_attention_mask = batch['verse_attention_mask'].to(device)
            meaning_input_ids = batch['meaning_input_ids'].to(device)
            meaning_attention_mask = batch['meaning_attention_mask'].to(device)
            
            verse_output = model(input_ids=verse_input_ids, attention_mask=verse_attention_mask)
            meaning_output = model(input_ids=meaning_input_ids, attention_mask=meaning_attention_mask)
            
            verse_embeddings = mean_pooling(verse_output, verse_attention_mask)
            meaning_embeddings = mean_pooling(meaning_output, meaning_attention_mask)
            
            loss = contrastive_loss(verse_embeddings, meaning_embeddings)
            total_dev_loss += loss.item()
    
    avg_dev_loss = total_dev_loss / len(dev_loader)
    
    print(f"\n   Train Loss: {avg_train_loss:.4f}")
    print(f"   Dev Loss: {avg_dev_loss:.4f}")
    
    # Save best model
    if avg_dev_loss < best_dev_loss:
        best_dev_loss = avg_dev_loss
        print(f"   💾 Saving best model (dev_loss={avg_dev_loss:.4f})...")
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        model.save_pretrained(OUTPUT_DIR)
        tokenizer.save_pretrained(OUTPUT_DIR)
        print(f"   ✅ Model saved to {OUTPUT_DIR}/")
    
    model.train()


print("\n" + "=" * 70)
print("✅ Fine-tuning completed!")
print("=" * 70)
print(f"\n📁 Best model saved to: {OUTPUT_DIR}/")
print(f"📊 Best dev loss: {best_dev_loss:.4f}")
print(f"\n💡 Next steps:")
print(f"   1. Model will be used automatically (already configured)")
print(f"   2. Delete old embeddings: database/embeddings_cache/*.npy")
print(f"   3. Restart server to rebuild embeddings with fine-tuned model")
