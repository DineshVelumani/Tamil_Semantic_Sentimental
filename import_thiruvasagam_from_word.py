import json
import re
from docx import Document
import shutil

def is_tamil_text(text, threshold=0.5):
    """Check if text is predominantly Tamil"""
    if not text:
        return False
    tamil_chars = sum(1 for c in text if '\u0B80' <= c <= '\u0BFF')
    return tamil_chars / len(text) > threshold

def is_section_header(text):
    """Check if line is a section header"""
    text = text.strip()
    if len(text) < 5 or len(text) > 100:
        return False
    
    section_patterns = [
        'PATHU', 'MALAI', 'PADHIKAM', 'THIRUVEMBAVAI',
        'Verses', '—', 'Full Verses'
    ]
    
    if any(pattern in text for pattern in section_patterns):
        return True
    
    if text.isupper() and not is_tamil_text(text, 0.3):
        return True
    
    return False

def extract_verses_with_vilakam(docx_path):
    """Extract verses with proper விளக்கம் separation"""
    doc = Document(docx_path)
    verses = []
    
    current_verse_lines = []
    current_meaning_lines = []
    in_meaning_section = False
    verse_count = 0
    
    print(f"\n📖 Processing: {docx_path}")
    
    for para in doc.paragraphs:
        text = para.text.strip()
        
        if not text:
            continue
        
        # Skip section headers
        if is_section_header(text):
            print(f"  ⏭️  Skipping header: {text[:60]}")
            continue
        
        # Check if this is the விளக்கம் marker
        if text.startswith('விளக்கம்:') or text.startswith('Explanation:'):
            if current_verse_lines:
                in_meaning_section = True
                meaning_text = text.split(':', 1)[1].strip() if ':' in text else ''
                if meaning_text:
                    current_meaning_lines.append(meaning_text)
                print(f"  ✓ Found விளக்கம் for verse (collected {len(current_verse_lines)} lines)")
            continue
        
        # If we're collecting meaning
        if in_meaning_section:
            explanation_markers = ['என்று', 'என்கிறார்', 'கூறுகிறார்', 'வியக்கிறார்', 'பணிவுடன்']
            looks_like_verse = (
                is_tamil_text(text, 0.7) and
                len(text) < 300 and
                not any(marker in text for marker in explanation_markers) and
                len(text) > 20
            )
            
            if looks_like_verse and len(current_verse_lines) > 0 and len(current_meaning_lines) > 0:
                # Save previous verse
                verse_text = '\n'.join(current_verse_lines)
                meaning_text = ' '.join(current_meaning_lines)
                
                if len(meaning_text) > 20:
                    verse_count += 1
                    verses.append({
                        'verse_number': verse_count,
                        'verse': verse_text,
                        'meaning': meaning_text,
                        'chapter': '',
                        'section': 'திருவாசகம்'
                    })
                    print(f"  ✅ Verse #{verse_count}: {len(verse_text)} chars verse, {len(meaning_text)} chars meaning")
                
                # Start new verse
                current_verse_lines = [text]
                current_meaning_lines = []
                in_meaning_section = False
            else:
                current_meaning_lines.append(text)
        else:
            # Collecting verse lines (before விளக்கம்)
            if is_tamil_text(text, 0.7) and len(text) < 300:
                current_verse_lines.append(text)
                
                if len(current_verse_lines) >= 4:
                    print(f"  📝 Collected 4 lines, waiting for விளக்கம்...")
    
    # Don't forget the last verse
    if current_verse_lines and current_meaning_lines:
        verse_text = '\n'.join(current_verse_lines)
        meaning_text = ' '.join(current_meaning_lines)
        
        if len(meaning_text) > 20:
            verse_count += 1
            verses.append({
                'verse_number': verse_count,
                'verse': verse_text,
                'meaning': meaning_text,
                'chapter': '',
                'section': 'திருவாசகம்'
            })
            print(f"  ✅ Verse #{verse_count}: {len(verse_text)} chars verse, {len(meaning_text)} chars meaning")
    
    return verses

# Main extraction
print("="*80)
print("THIRUVASAGAM RE-EXTRACTION WITH PROPER விளக்கம் FORMAT")
print("="*80)

# Backup current database
shutil.copy('database/thiruvasagam_db.json', 'database/thiruvasagam_db_before_proper_extraction.json')
print("\n✅ Backup created: thiruvasagam_db_before_proper_extraction.json")

# Process all three batches
batch_files = [
    r"C:\Users\guhan\Downloads\Thiruvasagam_Batch_1.docx",
    r"C:\Users\guhan\Downloads\Thiruvasagam_Batch_2.docx",
    r"C:\Users\guhan\Downloads\Thiruvasagam_Batch_3.docx"
]

all_verses = []
for batch_file in batch_files:
    verses = extract_verses_with_vilakam(batch_file)
    all_verses.extend(verses)
    print(f"  📊 Batch total: {len(verses)} verses")

# Renumber all verses sequentially
for i, verse in enumerate(all_verses, 1):
    verse['verse_number'] = i

print(f"\n{'='*80}")
print(f"EXTRACTION COMPLETE")
print(f"{'='*80}")
print(f"Total verses extracted: {len(all_verses)}")

# Show first verse as validation
if all_verses:
    print(f"\n📖 FIRST VERSE (for validation):")
    v = all_verses[0]
    print(f"Verse #{v['verse_number']}:")
    print(f"  Verse: {v['verse']}")
    print(f"  Meaning: {v['meaning'][:150]}...")

# Save to database
db = {
    'name': 'திருவாசகம்',
    'description': 'திருவாசகம் - மாணிக்கவாசகர் அருளிய திருமுறைகள்',
    'total_verses': len(all_verses),
    'verses': all_verses
}

with open('database/thiruvasagam_db.json', 'w', encoding='utf-8') as f:
    json.dump(db, f, ensure_ascii=False, indent=2)

print(f"\n💾 Database saved: database/thiruvasagam_db.json")
print(f"✅ Re-extraction complete!")
