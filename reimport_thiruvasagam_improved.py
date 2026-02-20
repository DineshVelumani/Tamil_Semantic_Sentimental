"""
IMPROVED Thiruvasagam extraction - handles multiple formats and skips headers
"""

import json
import os
from docx import Document

def is_header_line(text):
    """Check if line is a header (பாட்டு, விளக்கம், etc)"""
    text = text.strip()
    
    # Skip section headers
    if text.startswith('பாட்டு') or text.startswith('➡ விளக்கம்'):
        return True
    if text.startswith('விளக்கம்:') or text.startswith('பொருள்:'):
        return True
    
    # Skip verse numbers alone
    if text.replace('.', '').replace(')', '').strip().isdigit():
        return True
    
    return False

def is_verse_line(text):
    """Determine if text is a verse (not a meaning/explanation)"""
    text = text.strip()
    
    # Skip empty
    if not text:
        return False
    
    # Skip headers
    if is_header_line(text):
        return False
    
    # Remove leading numbers/punctuation
    cleaned = text.lstrip('0123456789). ')
    
    if not cleaned:
        return False
    
    # Check Tamil character density
    tamil_chars = sum(1 for c in cleaned if '\u0B80' <= c <= '\u0BFF')
    total_chars = len(cleaned)
    
    if total_chars == 0:
        return False
    
    tamil_ratio = tamil_chars / total_chars
    
    # Verses are typically:
    # - High Tamil density (>70%)
    # - Short (<200 chars)
    # - End with punctuation like . or ! or ா or வே
    
    is_short_tamil = tamil_ratio > 0.7 and len(cleaned) < 200
    
    # Additional check: verses often end with specific patterns
    ends_like_verse = cleaned.endswith(('.', '!', 'ே', 'ா', 'வே', 'யே', 'மே'))
    
    return is_short_tamil and (len(cleaned) < 100 or ends_like_verse)

def extract_from_docx_smart(docx_path):
    """Extract verses and meanings with smart format detection"""
    print(f"\n📄 Processing: {os.path.basename(docx_path)}")
    
    try:
        doc = Document(docx_path)
        verses = []
        
        # Collect all non-empty lines
        lines = []
        for para in doc.paragraphs:
            text = para.text.strip()
            if text and not is_header_line(text):  # Skip headers immediately
                lines.append(text)
        
        print(f"   Found {len(lines)} content lines (headers excluded)")
        
        current_verse = None
        current_meaning = []
        verse_count = 0
        
        i = 0
        while i < len(lines):
            line = lines[i]
            
            if is_verse_line(line):
                # Save previous verse if exists
                if current_verse and current_meaning:
                    verse_count += 1
                    meaning_text = ' '.join(current_meaning).strip()
                    
                    # Clean up meaning text
                    meaning_text = meaning_text.replace('விளக்கம்:', '').replace('பொருள்:', '').strip()
                    
                    verses.append({
                        "verse_number": verse_count,
                        "verse": current_verse,
                        "meaning": meaning_text,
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
            meaning_text = ' '.join(current_meaning).strip()
            meaning_text = meaning_text.replace('விளக்கம்:', '').replace('பொருள்:', '').strip()
            
            verses.append({
                "verse_number": verse_count,
                "verse": current_verse,
                "meaning": meaning_text,
                "chapter": "",
                "section": "திருவாசகம்"
            })
        
        # Validate extraction
        verses_with_meanings = [v for v in verses if v['meaning']]
        print(f"   ✅ Extracted {len(verses)} verses ({len(verses_with_meanings)} with meanings)")
        
        return verses
        
    except Exception as e:
        print(f"   ❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return []

def main():
    print("=" * 70)
    print("திருவாசகம் SMART EXTRACTION (Format-Aware)")
    print("=" * 70)
    
    # File paths
    files = [
        r"C:\Users\guhan\Downloads\Thiruvasagam_Batch_1.docx",
        r"C:\Users\guhan\Downloads\Thiruvasagam_Batch_2.docx",
        r"C:\Users\guhan\Downloads\Thiruvasagam_Batch_3.docx"
    ]
    
    all_verses = []
    batch_info = []
    
    for file_path in files:
        if os.path.exists(file_path):
            verses = extract_from_docx_smart(file_path)
            batch_info.append((os.path.basename(file_path), len(verses)))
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
    
    # Backup existing database first
    if os.path.exists(output_path):
        import shutil
        import datetime
        backup_path = f"database/thiruvasagam_db_backup_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        shutil.copy(output_path, backup_path)
        print(f"\n💾 Backed up existing database to: {backup_path}")
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(db, f, ensure_ascii=False, indent=2)
    
    # Statistics
    file_size = os.path.getsize(output_path) / 1024
    
    print("\n" + "=" * 70)
    print("EXTRACTION SUMMARY")
    print("=" * 70)
    
    for filename, count in batch_info:
        print(f"   {filename}: {count} verses")
    
    print(f"\n   Total verses: {len(all_verses)}")
    
    verses_with_meanings = [v for v in all_verses if v.get('meaning')]
    print(f"   Verses with meanings: {len(verses_with_meanings)} ({len(verses_with_meanings)*100//len(all_verses)}%)")
    
    print(f"   Database saved: {file_size:.2f} KB")
    print(f"   Location: {output_path}")
    
    # Check for potential issues
    print("\n" + "=" * 70)
    print("QUALITY CHECKS")
    print("=" * 70)
    
    # Check for duplicate verses
    verse_texts = {}
    for v in all_verses:
        text = v['verse']
        if text not in verse_texts:
            verse_texts[text] = []
        verse_texts[text].append(v['verse_number'])
    
    duplicates = {text: nums for text, nums in verse_texts.items() if len(nums) > 1}
    
    if duplicates:
        print(f"   ⚠️ Found {len(duplicates)} duplicate verse texts:")
        for text, numbers in list(duplicates.items())[:5]:
            print(f"      '{text[:50]}...' appears as verses: {numbers}")
    else:
        print("   ✅ No duplicate verses found")
    
    # Check for very short meanings (might be incomplete)
    short_meanings = [v for v in all_verses if len(v.get('meaning', '')) < 20]
    if short_meanings:
        print(f"   ⚠️ {len(short_meanings)} verses have very short meanings (<20 chars)")
    else:
        print("   ✅ All verses have substantial meanings")
    
    # Show first 3 verses as sample
    print("\n" + "=" * 70)
    print("SAMPLE VERSES (First 3)")
    print("=" * 70)
    
    for v in all_verses[:3]:
        print(f"\n   #{v['verse_number']}: {v['verse']}")
        print(f"   Meaning: {v['meaning'][:100]}...")
    
    print("\n✅ Extraction complete!")

if __name__ == "__main__":
    main()
