"""
text_cleaner.py - Clean and format OCR extracted text
"""

import re
import os

class TextCleaner:
    """Clean and improve OCR text output"""
    
    def __init__(self):
        self.common_fixes = {
            '|': 'I',
            '0': 'O',
            '1': 'l',
            '!': 'i',
            '@': 'a',
            '$': 'S',
            '#' : 'H',
        }
    
    def clean_text(self, text):
        """
        Apply multiple cleaning steps to OCR text
        """
        if not text:
            return text
        
        original = text
        cleaned = text
        
        # Step 1: Fix common character mistakes
        for wrong, right in self.common_fixes.items():
            cleaned = cleaned.replace(wrong, right)
        
        # Step 2: Remove isolated single characters
        cleaned = re.sub(r'\s+[a-zA-Z]\s+', ' ', cleaned)
        
        # Step 3: Fix multiple spaces
        cleaned = re.sub(r'\s+', ' ', cleaned)
        
        # Step 4: Fix spaces before punctuation
        cleaned = re.sub(r'\s+([.,!?;:])', r'\1', cleaned)
        
        # Step 5: Fix multiple punctuation
        cleaned = re.sub(r'([.,!?;:])\1+', r'\1', cleaned)
        
        # Step 6: Remove weird characters
        cleaned = re.sub(r'[^\x00-\x7F]+', '', cleaned)  # Remove non-ASCII
        
        # Step 7: Fix line breaks
        cleaned = re.sub(r'(?<=[.!?])\s+', '\n', cleaned)
        
        # Step 8: Remove empty lines
        lines = [line.strip() for line in cleaned.split('\n') if line.strip()]
        cleaned = '\n'.join(lines)
        
        # Print what was fixed
        if original != cleaned:
            print("✓ Text cleaned and formatted")
        
        return cleaned
    
    def clean_file(self, input_file, output_file=None):
        """
        Clean text from a file
        """
        if not os.path.exists(input_file):
            print(f"❌ File not found: {input_file}")
            return None
        
        # Read file
        with open(input_file, 'r', encoding='utf-8') as f:
            text = f.read()
        
        # Clean text
        cleaned = self.clean_text(text)
        
        # Determine output file
        if not output_file:
            base, ext = os.path.splitext(input_file)
            output_file = f"{base}_cleaned{ext}"
        
        # Save cleaned text
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(cleaned)
        
        print(f"✅ Cleaned text saved to: {output_file}")
        
        # Statistics
        print("\n📊 Cleaning Statistics:")
        print(f"   Original: {len(text)} chars, {len(text.split())} words")
        print(f"   Cleaned:  {len(cleaned)} chars, {len(cleaned.split())} words")
        
        return cleaned
    
    def clean_all_in_folder(self, folder='output'):
        """
        Clean all text files in a folder
        """
        if not os.path.exists(folder):
            print(f"❌ Folder not found: {folder}")
            return
        
        text_files = [f for f in os.listdir(folder) 
                     if f.endswith('.txt') and not f.endswith('_cleaned.txt')]
        
        if not text_files:
            print(f"No text files found in {folder}")
            return
        
        print(f"Found {len(text_files)} text files to clean")
        
        for file in text_files:
            file_path = os.path.join(folder, file)
            print(f"\n📄 Cleaning: {file}")
            self.clean_file(file_path)


def main():
    cleaner = TextCleaner()
    
    print("=" * 60)
    print("         TEXT CLEANER UTILITY")
    print("=" * 60)
    
    while True:
        print("\nOptions:")
        print("  1. Clean a specific file")
        print("  2. Clean all files in output folder")
        print("  3. Exit")
        
        choice = input("\nChoice (1-3): ").strip()
        
        if choice == '1':
            file = input("Enter filename to clean: ").strip()
            if os.path.exists(file):
                cleaner.clean_file(file)
            else:
                print(f"❌ File not found: {file}")
        
        elif choice == '2':
            cleaner.clean_all_in_folder('output')
        
        elif choice == '3':
            print("\n👋 Goodbye!")
            break
        
        if choice != '3':
            input("\nPress Enter to continue...")

if __name__ == "__main__":
    main()