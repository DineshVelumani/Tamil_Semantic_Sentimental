#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Test script to verify Tamil Semantic Analyzer setup
"""

import requests
import json
import sys

def test_server():
    """Test if the server is running and responsive"""
    base_url = "http://localhost:5000"
    
    print("🧪 Testing Tamil Semantic Analyzer Setup...")
    print("=" * 50)
    
    try:
        # Test health endpoint
        print("1️⃣ Testing health endpoint...")
        health_response = requests.get(f"{base_url}/health", timeout=5)
        if health_response.status_code == 200:
            print("   ✅ Health check passed")
        else:
            print(f"   ❌ Health check failed: {health_response.status_code}")
            return False
        
        # Test analyze endpoint with Thirukkural verse
        print("\n2️⃣ Testing Thirukkural analysis...")
        test_data = {
            "text": "அகர முதல எழுத்தெல்லாம் ஆதி",
            "book": "thirukkural"
        }
        
        analyze_response = requests.post(
            f"{base_url}/analyze", 
            json=test_data,
            headers={'Content-Type': 'application/json'},
            timeout=10
        )
        
        if analyze_response.status_code == 200:
            result = analyze_response.json()
            print("   ✅ Thirukkural analysis successful")
            print(f"   📖 Found: {result.get('verse', '')[:50]}...")
            print(f"   📊 Confidence: {result.get('confidence', 0):.1f}%")
        else:
            print(f"   ❌ Thirukkural analysis failed: {analyze_response.status_code}")
            print(f"   Error: {analyze_response.text}")
            return False
        
        # Test analyze endpoint with Thiruvasagam
        print("\n3️⃣ Testing Thiruvasagam analysis...")
        test_data = {
            "text": "தில்லை வாழ் அந்தணர் தம்",
            "book": "thiruvasagam"
        }
        
        analyze_response = requests.post(
            f"{base_url}/analyze", 
            json=test_data,
            headers={'Content-Type': 'application/json'},
            timeout=10
        )
        
        if analyze_response.status_code == 200:
            result = analyze_response.json()
            print("   ✅ Thiruvasagam analysis successful")
            print(f"   📖 Found: {result.get('verse', '')[:50]}...")
            print(f"   📊 Confidence: {result.get('confidence', 0):.1f}%")
        else:
            print(f"   ❌ Thiruvasagam analysis failed: {analyze_response.status_code}")
            print(f"   Error: {analyze_response.text}")
            return False
        
        # Test statistics endpoint
        print("\n4️⃣ Testing statistics endpoint...")
        stats_response = requests.get(f"{base_url}/statistics", timeout=5)
        if stats_response.status_code == 200:
            stats = stats_response.json()
            data = stats.get('data', {})
            print("   ✅ Statistics retrieved successfully")
            print(f"   📚 Total books: {data.get('total_books', 0)}")
            print(f"   📖 Total verses: {data.get('total_loaded_verses', 0)}")
            print(f"   📋 Books: {', '.join(data.get('books', []))}")
        else:
            print(f"   ❌ Statistics failed: {stats_response.status_code}")
            return False
        
        print("\n" + "=" * 50)
        print("🎉 All tests passed! Tamil Semantic Analyzer is ready to use.")
        print("🌐 Open your browser and visit: http://localhost:5000")
        print("💡 The system is 100% offline and ready for Tamil literature analysis!")
        
        return True
        
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to server. Make sure the Flask app is running.")
        print("💡 Run: python app.py")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

if __name__ == "__main__":
    success = test_server()
    sys.exit(0 if success else 1)