"""
Test Multi-Book Architecture - Quick Validation
Tests Thirukkural and Kamba Ramayanam verse matching
"""

import requests
import json

BASE_URL = "http://localhost:5000"

def test_server():
    """Test if server is running"""
    try:
        response = requests.get(f"{BASE_URL}/", timeout=5)
        print("✅ Server is running")
        return True
    except:
        print("❌ Server is not responding")
        return False

def test_thirukkural():
    """Test Thirukkural verse matching"""
    print("\n📖 Testing Thirukkural...")
    test_text = "அகர முதல எழுத்தெல்லாம்"
    
    response = requests.post(
        f"{BASE_URL}/analyze",
        json={"text": test_text},
        headers={"Content-Type": "application/json"}
    )
    
    if response.status_code == 200:
        data = response.json()
        if data.get('found'):
            print(f"✅ Match found: {data.get('book', 'Unknown')}")
            print(f"   Book Key: {data.get('source', 'Unknown')}")
            print(f"   Verse: {data.get('verse', '')[:50]}...")
            return data.get('source') == 'thirukkural'
        else:
            print("❌ No match found")
            return False
    else:
        print(f"❌ Error: {response.status_code}")
        return False

def test_kamba():
    """Test Kamba Ramayanam verse matching"""
    print("\n📖 Testing Kamba Ramayanam...")
    test_text = "இராமன் அவதரித்தான்"
    
    response = requests.post(
        f"{BASE_URL}/analyze",
        json={"text": test_text},
        headers={"Content-Type": "application/json"}
    )
    
    if response.status_code == 200:
        data = response.json()
        if data.get('found'):
            print(f"✅ Match found: {data.get('book', 'Unknown')}")
            print(f"   Book Key: {data.get('source', 'Unknown')}")
            print(f"   Verse: {data.get('verse', '')[:50]}...")
            return data.get('source') == 'kamba_ramayanam'
        else:
            print("❌ No match found")
            return False
    else:
        print(f"❌ Error: {response.status_code}")
        return False

def test_random_text():
    """Test random Tamil text (should not match verses)"""
    print("\n📖 Testing Random Text...")
    test_text = "நான் பள்ளிக்கு போகிறேன்"
    
    response = requests.post(
        f"{BASE_URL}/analyze",
        json={"text": test_text},
        headers={"Content-Type": "application/json"}
    )
    
    if response.status_code == 200:
        data = response.json()
        if not data.get('found') and data.get('source') == 'random_text':
            print(f"✅ Correctly identified as random text")
            print(f"   Meaning: {data.get('meaning', '')[:80]}...")
            return True
        else:
            print(f"❌ Incorrectly matched to: {data.get('source', 'Unknown')}")
            return False
    else:
        print(f"❌ Error: {response.status_code}")
        return False

if __name__ == "__main__":
    print("="*60)
    print("🔍 MULTI-BOOK ARCHITECTURE VALIDATION TEST")
    print("="*60)
    
    results = []
    
    # Test server
    if not test_server():
        print("\n❌ Server is not running. Please start the server first.")
        exit(1)
    
    # Run tests
    results.append(("Thirukkural Match", test_thirukkural()))
    results.append(("Kamba Ramayanam Match", test_kamba()))
    results.append(("Random Text Detection", test_random_text()))
    
    # Summary
    print("\n" + "="*60)
    print("📊 TEST RESULTS SUMMARY")
    print("="*60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 ALL TESTS PASSED! Multi-book architecture is working perfectly!")
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Please check the issues above.")
    
    print("="*60)
