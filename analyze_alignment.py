"""Fix verse-meaning structural misalignment in database"""
import json
import os
import datetime

def is_likely_verse(text):
    """Check if text looks like a verse (not an explanation)"""
    text = text.strip()
    
    # Verses are typically:
    # - Short (<200 chars)
    # - High Tamil density
    # - End with verse-like punctuation
    # - Don't contain long explanatory text
    
    if len(text) > 300:
        return False  # Too long to be a verse
    
    # Check for explanation markers
    if 'Explanation:' in text or 'விளக்கம்:' in text:
        return False
    
    # Check Tamil density
    tamil_chars = sum(1 for c in text if '\u0B80' <= c <= '\u0BFF')
    total_chars = len(text) if len(text) > 0 else 1
    tamil_ratio = tamil_chars / total_chars
    
    if tamil_ratio < 0.5:  # Less than 50% Tamil = likely not a verse
        return False
    
    # Verses typically end with certain patterns
    verse_endings = ['.', 'ே', 'ா', 'யே', 'மே', 'வே', 'ோ']
    ends_like_verse = any(text.endswith(ending) for ending in verse_endings)
    
    return len(text) < 200 and ends_like_verse

def analyze_and_fix():
    print("="*80)
    print("ANALYZING VERSE-MEANING ALIGNMENT")
    print("="*80)
    
    with open('database/thiruvasagam_db.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    verses = data['verses']
    issues = []
    
    print(f"\nAnalyzing {len(verses)} verses...")
    
    for i, v in enumerate(verses[:30]):  # Check first 30
        verse_text = v.get('verse', '')
        meaning_text = v.get('meaning', '')
        
        verse_looks_like_verse = is_likely_verse(verse_text)
        meaning_looks_like_verse = is_likely_verse(meaning_text)
        
        if not verse_looks_like_verse:
            issues.append({
                'num': v['verse_number'],
                'issue': 'verse_field_not_verse',
                'verse_len': len(verse_text),
                'meaning_len': len(meaning_text)
            })
            print(f"\n⚠️ Verse #{v['verse_number']}: Verse field doesn't look like a verse")
            print(f"   Verse length: {len(verse_text)} chars")
            print(f"   First 80 chars: {verse_text[:80]}...")
            
        if meaning_looks_like_verse:
            issues.append({
                'num': v['verse_number'],
                'issue': 'meaning_field_has_verse',
                'verse_len': len(verse_text),
                'meaning_len': len(meaning_text)
            })
            print(f"\n⚠️ Verse #{v['verse_number']}: Meaning field looks like a verse")
            print(f"   Meaning: {meaning_text[:80]}...")
    
    print(f"\n{'='*80}")
    print(f"FOUND {len(issues)} ALIGNMENT ISSUES")
    print(f"{'='*80}")
    
    if issues:
        print("\nIssue Summary:")
        for issue in issues[:10]:
            print(f"   Verse #{issue['num']}: {issue['issue']}")
        
        response = input("\n\nThe database has structural issues that need manual correction.\nThis requires re-extracting from the original Word files.\n\nDo you want to see more details? (y/n): ")
        
        if response.lower() == 'y':
            print("\n" + "="*80)
            print("DETAILED INSPECTION")
            print("="*80)
            
            for i in range(min(5, len(verses))):
                v = verses[i + 10]  # Check verses 11-15
                print(f"\n\nVERSE #{v['verse_number']}:")
                print(f"{'='*80}")
                print(f"Verse field ({len(v['verse'])} chars):")
                print(f"{v['verse'][:200]}...")
                print(f"\nMeaning field ({len(v['meaning'])} chars):")
                print(f"{v['meaning'][:200]}...")
                print(f"\nVerse field looks like verse: {is_likely_verse(v['verse'])}")
                print(f"Meaning field looks like verse: {is_likely_verse(v['meaning'])}")
    else:
        print("\n✅ No alignment issues found in first 30 verses!")
    
    return issues

if __name__ == "__main__":
    issues = analyze_and_fix()
    
    if issues:
        print("\n" + "="*80)
        print("RECOMMENDATION")
        print("="*80)
        print("\n⚠️ The database has significant structural misalignment.")
        print("\n📋 Options:")
        print("   1. Re-extract from original Word files with better parsing")
        print("   2. Manually correct the misaligned verses")
        print("   3. Use a backup if available")
        print("\n💡 The issue likely occurred during the original extraction.")
        print("   Some verses and meanings got swapped or mixed together.")
