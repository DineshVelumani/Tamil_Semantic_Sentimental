import json

# Check Thirukkural database
with open('database/thirukkural_db.json', 'r', encoding='utf-8') as f:
    tk_data = json.load(f)
    print(f"Thirukkural verses: {len(tk_data.get('verses', []))}")
    print(f"Thirukkural metadata: {tk_data.get('metadata', {}).get('title', 'N/A')}")

# Check Kamba Ramayanam database  
with open('database/kamba_ramayanam_db.json', 'r', encoding='utf-8') as f:
    kr_data = json.load(f)
    print(f"Kamba Ramayanam verses: {len(kr_data.get('verses', []))}")
    print(f"Kamba metadata: {kr_data.get('metadata', {}).get('title', 'N/A')}")
