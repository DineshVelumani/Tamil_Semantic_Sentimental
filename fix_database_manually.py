"""
Manual fix for verse-meaning swaps in database
This script identifies and fixes entries where verse and meaning are swapped
"""

import json
import os

def is_verse_like(text):
    """Check if text looks like a verse (not an explanation)"""
    text = text.strip()
    
    # Verses typically:
    # - End with specific patterns
    # - Are poetry-like (have meter/rhythm)
    # - Don't have explanation markers
    
    # Check for explanation indicators
    explanation_markers = ['விளக்கம்', 'என்று', 'என்கிறார்', 'என்பார்', 'கூறுகிறார்', 'உணர்த்துகிறது']
    has_explanation = any(marker in text for marker in explanation_markers)
    
    # Verses typically end with these
    verse_endings = ['ே', 'ா', 'யே', 'மே', 'வே', 'ோ', '.']
    ends_like_verse = any(text.endswith(ending) for ending in verse_endings)
    
    # Verses are typically 4 lines (have 3 newlines)
    line_count = text.count('\n')
    
    return not has_explanation and ends_like_verse and line_count >= 2

def analyze_and_fix():
    print("="*80)
    print("ANALYZING AND FIXING VERSE-MEANING SWAPS")
    print("="*80)
    
    with open('database/thiruvasagam_db.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    verses = data['verses']
    fixed_count = 0
    issues = []
    
    print(f"\nAnalyzing {len(verses)} verses...")
    
    for v in verses:
        verse_text = v.get('verse', '')
        meaning_text = v.get('meaning', '')
        
        verse_looks_like_verse = is_verse_like(verse_text)
        meaning_looks_like_verse = is_verse_like(meaning_text)
        
        # Case 1: Meaning field has verse, verse field has explanation - SWAP
        if meaning_looks_like_verse and not verse_looks_like_verse:
            issues.append({
                'num': v['verse_number'],
                'type': 'swap_needed',
                'verse_preview': verse_text[:60],
                'meaning_preview': meaning_text[:60]
            })
            
            # Swap them
            v['verse'], v['meaning'] = v['meaning'], v['verse']
            fixed_count += 1
            
            print(f"\n✅ Fixed #{v['verse_number']}: Swapped verse and meaning")
        
        # Case 2: Verse field has verse + explanation mixed - SPLIT
        elif '\n\n' in verse_text or 'விளக்கம்:' in verse_text:
            parts = verse_text.split('\n\n') if '\n\n' in verse_text else verse_text.split('விளக்கம்:')
            if len(parts) >= 2:
                issues.append({
                    'num': v['verse_number'],
                    'type': 'split_needed',
                    'verse_preview': verse_text[:60]
                })
                
                v['verse'] = parts[0].strip()
                v['meaning'] = parts[1].strip()
                fixed_count += 1
                
                print(f"\n✅ Fixed #{v['verse_number']}: Split verse and meaning")
        
        # Case 3: Meaning is too short (less than 30 chars) - likely incomplete
        elif len(meaning_text) < 30:
            print(f"\n⚠️ Verse #{v['verse_number']}: Meaning too short ({len(meaning_text)} chars)")
            print(f"   Meaning: {meaning_text}")
    
    # Save backup
    backup_path = 'database/thiruvasagam_db_before_manual_fix.json'
    with open(backup_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"\n💾 Backup created: {backup_path}")
    
    # Save fixed database
    with open('database/thiruvasagam_db.json', 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    print("\n" + "="*80)
    print("FIX SUMMARY")
    print("="*80)
    print(f"   Total verses analyzed: {len(verses)}")
    print(f"   Issues fixed: {fixed_count}")
    print(f"   Database saved: database/thiruvasagam_db.json")
    
    if issues:
        print(f"\n   Fixed issues by type:")
        swap_count = sum(1 for i in issues if i['type'] == 'swap_needed')
        split_count = sum(1 for i in issues if i['type'] == 'split_needed')
        print(f"      Swapped: {swap_count}")
        print(f"      Split: {split_count}")
    
    print("\n✅ Manual fix complete!")
    return fixed_count

if __name__ == "__main__":
    fixed = analyze_and_fix()
    
    if fixed > 0:
        print("\n💡 Next steps:")
        print("   1. Restart the server: Stop current server and run 'python app.py'")
        print("   2. Test the fixes by searching for specific verses")
        print("   3. Verify meanings are correct")
