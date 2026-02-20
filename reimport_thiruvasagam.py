"""
Improved Thiruvasagam extraction with better verse/meaning detection
"""

import json
import os
from docx import Document

def is_verse_line(text):
    """Determine if text is a verse (not a meaning/explanation)"""
    # Verses are typically:
    # - Shorter (under 100 chars usually)
    # - Don't start with "விளக்கம்:" or "பொருள்:"
    # - High Tamil character density
    # - May have numbers like "1.", "2." etc
    
    if text.startswith('விளக்கம்:') or text.startswith('பொருள்:'):
        return False
    
    # Remove leading numbers if present
    cleaned = text.lstrip('0123456789). ')
    
    tamil_chars = sum(1 for c in cleaned if '\u0B80' <= c <= '\u0BFF')
    total_chars = len(cleaned)
    
    if total_chars == 0:
        return False
    
    # Verses have high Tamil density and are relatively short
    tamil_ratio = tamil_chars / total_chars
    
    return tamil_ratio > 0.7 and len(cleaned) < 150

def extract_from_docx_improved(docx_path):
    """Extract verses and meanings with improved detection"""
    print(f"\n📄 Processing: {os.path.basename(docx_path)}")
    
    try:
        doc = Document(docx_path)
        verses = []
        
        current_verse = None
        current_meaning = []
        lines = []
        
        # First pass: collect all non-empty lines
        for para in doc.paragraphs:
            text = para.text.strip()
            if text:
                lines.append(text)
        
        print(f"   Found {len(lines)} non-empty lines")
        
        i = 0
        verse_count = 0
        
        while i < len(lines):
            line = lines[i]
            
            # Check if this is a verse
            if is_verse_line(line):
                # Save previous verse if exists
                if current_verse and current_meaning:
                    verse_count += 1
                    verses.append({
                        "verse_number": verse_count,
                        "verse": current_verse,
                        "meaning": ' '.join(current_meaning).replace('விளக்கம்:', '').replace('பொருள்:', '').strip(),
                        "chapter": "",
                        "section": "திருவாசகம்"
                    })
                
                # Start new verse
                current_verse = line.lstrip('0123456789). ').strip()
                current_meaning = []
                
            else:
                # This is meaning/explanation
                if current_verse:  # Only add if we have a verse
                    current_meaning.append(line)
            
            i += 1
        
        # Save last verse
        if current_verse and current_meaning:
            verse_count += 1
            verses.append({
                "verse_number": verse_count,
                "verse": current_verse,
                "meaning": ' '.join(current_meaning).replace('விளக்கம்:', '').replace('பொருள்:', '').strip(),
                "chapter": "",
                "section": "திருவாசகம்"
            })
        
        print(f"   ✅ Extracted {len(verses)} verses with meanings")
        return verses
        
    except Exception as e:
        print(f"   ❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return []

def main():
    print("=" * 70)
    print("திருவாசகம் IMPROVED Data Import")
    print("=" * 70)
    
    # File paths
    files = [
        r"C:\Users\guhan\Downloads\Thiruvasagam_Batch_1.docx",
        r"C:\Users\guhan\Downloads\Thiruvasagam_Batch_2.docx",
        r"C:\Users\guhan\Downloads\Thiruvasagam_Batch_3.docx"
    ]
    
    all_verses = []
    
    for file_path in files:
        if os.path.exists(file_path):
            verses = extract_from_docx_improved(file_path)
            all_verses.extend(verses)
        else:
            print(f"\n⚠️ File not found: {file_path}")
    
    if not all_verses:
        print("\n❌ No verses extracted. Please check file paths.")
        return
    
    # Renumber verses sequentially
    for i, verse in enumerate(all_verses, 1):
        verse['verse_number'] = i
    
    # Create database
    db = {
        "metadata": {
            "title": "திருவாசகம்",
            "author": "மாணிக்கவாசகர்",
            "total_verses": len(all_verses),
            "source": "Thiruvasagam_Batch_1.docx, Thiruvasagam_Batch_2.docx, Thiruvasagam_Batch_3.docx",
            "description": "திருவாசகம் - மாணிக்கவாசகர் அருளிய தமிழ் சைவ இலக்கியம் - பொருளுடன்"
        },
        "verses": all_verses
    }
    
    # Save to database
    output_path = "database/thiruvasagam_db.json"
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(db, f, ensure_ascii=False, indent=2)
    
    # Statistics
    with_meanings = sum(1 for v in all_verses if v.get('meaning'))
    file_size = os.path.getsize(output_path) / 1024
    
    print("\n" + "=" * 70)
    print("✅ SUCCESS! Thiruvasagam database created")
    print("=" * 70)
    print(f"\n📊 Statistics:")
    print(f"   Total verses: {len(all_verses)}")
    print(f"   With meanings: {with_meanings} ({with_meanings/len(all_verses)*100:.1f}%)")
    print(f"   Database size: {file_size:.2f} KB")
    print(f"\n💾 Saved to: {output_path}")
    
    # Show sample
    print(f"\n📝 Sample verses:")
    for v in all_verses[:3]:
        print(f"\n   {v['verse_number']}. {v['verse'][:60]}...")
        print(f"      பொருள்: {v['meaning'][:80]}...")

if __name__ == "__main__":
    main()
