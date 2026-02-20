"""
COMPREHENSIVE RE-EXTRACTION - Properly separate verses from meanings
This script handles the actual structure of the Thiruvasagam Word files
"""

import json
import os
from docx import Document
import datetime

def extract_verses_proper(docx_path):
    """
    Extract verses with proper verse-meaning separation
    Format in Word file:
    - 4-line verse (poem)
    - விளக்கம்: or Explanation: (marker)
    - Meaning/explanation text (porul)
    """
    print(f"\n📄 Processing: {os.path.basename(docx_path)}")
    
    try:
        doc = Document(docx_path)
        verses = []
        
        # Collect all paragraphs
        paragraphs = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
        
        print(f"   Found {len(paragraphs)} paragraphs")
        
        i = 0
        verse_count = 0
        
        while i < len(paragraphs):
            para = paragraphs[i]
            
            # Skip section headers
            if para.startswith('பாட்டு') or para == '➡ விளக்கம்:' or len(para) < 5:
                i += 1
                continue
            
            # Skip number-only lines
            if para.replace('.', '').replace(')', '').strip().isdigit():
                i += 1
                continue
            
            # Check if this looks like a verse line (Tamil text ending with punctuation)
            tamil_chars = sum(1 for c in para if '\u0B80' <= c <= '\u0BFF')
            total_chars = len(para) if len(para) > 0 else 1
            tamil_ratio = tamil_chars / total_chars
            
            is_verse_line = (
                tamil_ratio > 0.7 and
                len(para) < 300 and
                not para.startswith('விளக்கம்:') and
                not para.startswith('Explanation:')
            )
            
            if is_verse_line:
                # Collect verse lines (up to 4 lines or until விளக்கம்)
                verse_lines = [para.lstrip('0123456789). ').strip()]
                j = i + 1
                
                # Collect remaining verse lines
                while j < len(paragraphs) and len(verse_lines) < 10:
                    next_para = paragraphs[j]
                    
                    # Stop at விளக்கம் marker
                    if next_para.startswith('விளக்கம்:') or next_para.startswith('Explanation:'):
                        j += 1  # Skip the விளக்கம் marker itself
                        break
                    
                    # Stop at ➡ விளக்கம்:
                    if next_para == '➡ விளக்கம்:':
                        j += 1
                        break
                    
                    # Check if it's a verse line
                    next_tamil = sum(1 for c in next_para if '\u0B80' <= c <= '\u0BFF')
                    next_total = len(next_para) if len(next_para) > 0 else 1
                    next_tamil_ratio = next_tamil / next_total
                    
                    if next_tamil_ratio > 0.7 and len(next_para) < 300:
                        verse_lines.append(next_para.lstrip('0123456789). ').strip())
                        j += 1
                    else:
                        # This might be the விளக்கம (meaning) starting without marker
                        break
                
                # Now collect the meaning (விளக்கம்/porul)
                meaning_lines = []
                
                while j < len(paragraphs):
                    next_para = paragraphs[j]
                    
                    # Skip section headers like "ARPUTHA PATHU 1)", "ANANDHA MALAI", etc.
                    if (next_para.isupper() or 
                        'PATHU' in next_para.upper() or 
                        'MALAI' in next_para.upper() or
                        next_para.endswith(')') and len(next_para) < 30):
                        j += 1
                        continue
                    
                    # Skip விளக்கம் marker if present
                    if next_para.startswith('விளக்கம்:'):
                        next_para = next_para.replace('விளக்கம்:', '').strip()
                        if next_para:
                            meaning_lines.append(next_para)
                        j += 1
                        continue
                    
                    if next_para.startswith('Explanation:'):
                        next_para = next_para.replace('Explanation:', '').strip()
                        if next_para:
                            meaning_lines.append(next_para)
                        j += 1
                        continue
                    
                    # Check if this is another verse (start of next entry)
                    next_tamil = sum(1 for c in next_para if '\u0B80' <= c <= '\u0BFF')
                    next_total = len(next_para) if len(next_para) > 0 else 1
                    next_tamil_ratio = next_tamil / next_total
                    
                    # Stop if we hit another verse
                    is_likely_new_verse = (
                        next_tamil_ratio > 0.7 and
                        len(next_para) < 300 and
                        not any(marker in next_para for marker in ['விளக்கம்', 'Explanation'])
                    )
                    
                    if is_likely_new_verse and len(meaning_lines) > 0:
                        break
                    
                    # This is part of meaning
                    meaning_lines.append(next_para)
                    j += 1
                
                # Combine verse lines into single verse
                verse_text = '\n'.join(verse_lines)
                meaning_text = ' '.join(meaning_lines).strip()
                
                # Clean up meaning - remove section headers
                meaning_text = meaning_text.replace('விளக்கம்:', '').replace('Explanation:', '').strip()
                
                # Remove section headers from meaning
                for section in ['ANANDHA MALAI', 'ARPUTHA PATHU', 'Aasaip Pathu', 'Adaikkala Pathu', 'Chennip Pathu']:
                    if meaning_text.startswith(section):
                        meaning_text = meaning_text.split(')', 1)[-1].strip() if ')' in meaning_text else meaning_text
                
                # Only add if we have both verse and meaningful meaning
                if verse_text and meaning_text and len(meaning_text) > 20:
                    verse_count += 1
                    verses.append({
                        "verse_number": verse_count,
                        "verse": verse_text,
                        "meaning": meaning_text,
                        "chapter": "",
                        "section": "திருவாசகம்"
                    })
                
                i = j  # Jump to next verse
            else:
                i += 1
        
        print(f"   ✅ Extracted {len(verses)} verses")
        return verses
        
    except Exception as e:
        print(f"   ❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return []

def main():
    print("="*80)
    print("திருவாசகம் PROPER RE-EXTRACTION")
    print("="*80)
    
    files = [
        r"C:\Users\guhan\Downloads\Thiruvasagam_Batch_1.docx",
        r"C:\Users\guhan\Downloads\Thiruvasagam_Batch_2.docx",
        r"C:\Users\guhan\Downloads\Thiruvasagam_Batch_3.docx"
    ]
    
    all_verses = []
    batch_info = []
    
    for file_path in files:
        if os.path.exists(file_path):
            verses = extract_verses_proper(file_path)
            batch_info.append((os.path.basename(file_path), len(verses)))
            all_verses.extend(verses)
        else:
            print(f"\n⚠️ File not found: {file_path}")
            print(f"   Please ensure Word files are in Downloads folder")
    
    if not all_verses:
        print("\n❌ No verses extracted. Please check:")
        print("   1. Word files are in C:\\Users\\guhan\\Downloads\\")
        print("   2. Files are named: Thiruvasagam_Batch_1.docx, Thiruvasagam_Batch_2.docx, Thiruvasagam_Batch_3.docx")
        return
    
    # Renumber sequentially
    for i, verse in enumerate(all_verses, 1):
        verse['verse_number'] = i
    
    # Create database
    db = {
        "metadata": {
            "title": "திருவாசகம்",
            "author": "மாணிக்கவாசகர்",
            "total_verses": len(all_verses),
            "source": "Thiruvasagam_Batch_1.docx, Thiruvasagam_Batch_2.docx, Thiruvasagam_Batch_3.docx",
            "extraction_date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "description": "திருவாசகம் - மாணிக்கவாசகர் அருளிய தமிழ் சைவ இலக்கியம் - பொருளுடன்"
        },
        "verses": all_verses
    }
    
    # Backup existing
    output_path = "database/thiruvasagam_db.json"
    if os.path.exists(output_path):
        backup_path = f"database/thiruvasagam_db_backup_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        import shutil
        shutil.copy(output_path, backup_path)
        print(f"\n💾 Backed up existing database: {backup_path}")
    
    # Save new database
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(db, f, ensure_ascii=False, indent=2)
    
    file_size = os.path.getsize(output_path) / 1024
    
    print("\n" + "="*80)
    print("EXTRACTION SUMMARY")
    print("="*80)
    
    for filename, count in batch_info:
        print(f"   {filename}: {count} verses")
    
    print(f"\n   Total verses: {len(all_verses)}")
    print(f"   Database size: {file_size:.2f} KB")
    print(f"   Location: {output_path}")
    
    # Validate first 5 verses
    print("\n" + "="*80)
    print("VALIDATION - First 5 Verses")
    print("="*80)
    
    for v in all_verses[:5]:
        print(f"\n#{v['verse_number']}: {v['verse'][:70]}...")
        print(f"   Verse length: {len(v['verse'])} chars")
        print(f"   Meaning length: {len(v['meaning'])} chars")
        print(f"   Meaning: {v['meaning'][:100]}...")
        
        # Check if looks correct
        if len(v['verse']) > 200:
            print(f"   ⚠️ WARNING: Verse too long!")
        if len(v['meaning']) < 20:
            print(f"   ⚠️ WARNING: Meaning too short!")
        if not v['verse'].endswith(('.', 'ே', 'வே', 'யே', 'மே', 'ா', 'ோ')):
            print(f"   ⚠️ WARNING: Verse doesn't end with typical pattern!")
    
    print("\n✅ Re-extraction complete!")
    print("\n💡 Next steps:")
    print("   1. Verify the extraction looks correct above")
    print("   2. Restart the server: python app.py")
    print("   3. Test accuracy: python test_accuracy.py")

if __name__ == "__main__":
    main()
