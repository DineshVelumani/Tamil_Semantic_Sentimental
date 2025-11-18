"""Simple test to verify பொருள் generation"""
import requests
import json

def test(text, name):
    print(f"\n{'='*70}")
    print(f"Test: {name}")
    print(f"{'='*70}")
    print(f"Input: {text}\n")
    
    try:
        r = requests.post('http://localhost:5000/analyze', json={'text': text})
        if r.status_code == 200:
            result = r.json()
            
            # Check if it's in 'data' or direct response
            if 'data' in result:
                data = result['data']
            else:
                data = result
            
            # Print the meaning
            if 'meaning' in data:
                print("பொருள்/Meaning:")
                # Remove HTML tags for console display
                meaning_text = data['meaning'].replace('<strong>', '').replace('</strong>', '')
                meaning_text = meaning_text.replace('<br>', '\n')
                print(meaning_text)
            
            # Print summary if available
            if 'summary' in data and data['summary']:
                print("\n" + "="*70)
                print("Summary:")
                summary_text = data['summary'].replace('<strong>', '').replace('</strong>', '')
                summary_text = summary_text.replace('<br>', '\n').replace('<hr>', '\n---')
                print(summary_text)
            
            print("\n" + "="*70)
        else:
            print(f"✗ Error: {r.status_code}")
    except Exception as e:
        print(f"✗ Error: {e}")

print("\n🔍 Testing Improved பொருள் Generation System")

# Test 1: Thirukkural
test("அகர முதல எழுத்தெல்லாம் ஆதி பகவன் முதற்றே உலகு", 
     "Thirukkural Verse - Should show authentic பொருள்")

# Test 2: Modern sentence
test("நான் இன்று பள்ளிக்கு சென்றேன்", 
     "Modern Sentence - Should show word-by-word பொருள்")

# Test 3: Simple greeting
test("நல்ல காலை வணக்கம்", 
     "Simple Text - Should show translation")

# Test 4: Random words
test("அன்பு நீதி மகிழ்ச்சி", 
     "Random Words - Should show word meanings")

print("\n✅ Testing Complete!")
print(f"\n🌐 Server: http://localhost:5000")
