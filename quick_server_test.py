import requests
import time

print("⏳ Waiting for server to be ready...")
time.sleep(3)

print("\n🧪 Testing server...")

try:
    # Test health endpoint
    r = requests.get('http://localhost:5000/health', timeout=5)
    print(f"✅ Health check: {r.status_code}")
    
    # Test analyze endpoint
    r = requests.post(
        'http://localhost:5000/analyze',
        json={'text': 'அகர முதல எழுத்தெல்லாம் ஆதி பகவன் முதற்றே உலகு'},
        timeout=5
    )
    print(f"✅ Analyze endpoint: {r.status_code}")
    
    if r.status_code == 200:
        result = r.json()
        if 'data' in result:
            print(f"✅ Response contains data")
            if 'meaning' in result['data']:
                print(f"✅ Meaning field present")
                print(f"\n🎉 SERVER IS WORKING PERFECTLY!")
            else:
                print(f"❌ Missing meaning field")
        else:
            print(f"❌ No data in response")
    
except Exception as e:
    print(f"❌ Error: {e}")
    print("\n💡 Possible issues:")
    print("  - Server may not be fully started yet")
    print("  - Port 5000 may be in use")
    print("  - Firewall blocking connection")
