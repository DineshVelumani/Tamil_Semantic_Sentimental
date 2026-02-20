"""
Fine-tune MURIL via Flask API endpoint
Avoids direct transformers import issues
"""
import json
import requests
import time

print("=" * 70)
print("🔥 MURIL Fine-tuning via API")
print("=" * 70)

# Check if server is running
try:
    response = requests.get("http://127.0.0.1:5000", timeout=2)
    print("✅ Server is running")
except:
    print("❌ Server not running. Please start the server first with: python app.py")
    exit(1)

# Load training data
print("\n1️⃣ Loading training data...")
db_paths = [
    "database/thirukkural_db.json",
    "database/thiruvasagam_db.json"
]

pairs = []
for db_path in db_paths:
    with open(db_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    verses = data.get('verses', [])
    count = 0
    for v in verses:
        verse = v.get('verse', '').strip()
        meaning = v.get('meaning', '').strip()
        if verse and meaning:
            pairs.append({"verse": verse, "meaning": meaning})
            count += 1
    
    print(f"   ✅ {db_path}: {count} pairs")

print(f"\n   📊 Total: {len(pairs)} verse-meaning pairs")

# Send fine-tuning request
print("\n2️⃣ Sending fine-tuning request to server...")
print("   This will take 10-15 minutes...")

try:
    response = requests.post(
        "http://127.0.0.1:5000/finetune",
        json={
            "pairs": pairs,
            "epochs": 3,
            "batch_size": 8,
            "learning_rate": 2e-5
        },
        timeout=1800  # 30 minutes
    )
    
    if response.status_code == 200:
        result = response.json()
        print("\n" + "=" * 70)
        print("✅ Fine-tuning completed!")
        print("=" * 70)
        print(f"\n📊 Results:")
        print(f"   Epochs: {result.get('epochs')}")
        print(f"   Final loss: {result.get('final_loss', 'N/A')}")
        print(f"   Model saved: {result.get('model_path')}")
        print(f"\n💡 Server will automatically use the fine-tuned model")
    else:
        print(f"\n❌ Fine-tuning failed: {response.text}")
        
except requests.exceptions.Timeout:
    print("\n⏱️  Request timed out. Fine-tuning may still be running on server.")
except Exception as e:
    print(f"\n❌ Error: {e}")
