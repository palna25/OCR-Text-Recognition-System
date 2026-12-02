"""
app.py - Main OCR Application
Simple interface for extracting text from images
"""

from ocr_enhanced import OCREnhanced
import os
from datetime import datetime

def clear_screen():
    """Clear terminal screen"""
    os.system('cls' if os.name == 'nt' else 'clear')

def print_header():
    """Print application header"""
    print("=" * 60)
    print("           OCR TEXT EXTRACTION SYSTEM")
    print("=" * 60)
    print()

def list_images():
    """List all images in current directory"""
    extensions = ('.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.gif')
    images = [f for f in os.listdir() if f.lower().endswith(extensions)]
    return images

def main():
    """Main application function"""
    
    # Create output directory if it doesn't exist
    if not os.path.exists('output'):
        os.makedirs('output')
        print("📁 Created output directory")
    
    # Initialize OCR
    print_header()
    print("Initializing OCR engine...")
    ocr = OCREnhanced()
    
    while True:
        print_header()
        
        # Show available images
        images = list_images()
        
        if images:
            print("📷 Available images in current folder:")
            for i, img in enumerate(images, 1):
                size = os.path.getsize(img) / 1024  # Size in KB
                print(f"  {i}. {img} ({size:.1f} KB)")
        else:
            print("⚠️ No images found in current folder!")
            print("   Please add images (.jpg, .png) to this folder.")
            input("\nPress Enter to refresh...")
            continue
        
        print("\n" + "-" * 60)
        print("Options:")
        print("  1. Enter image filename")
        print("  2. Select by number")
        print("  3. Process all images")
        print("  4. Exit")
        print("-" * 60)
        
        choice = input("\nYour choice (1-4): ").strip()
        
        if choice == '4':
            print("\n👋 Goodbye!")
            break
        
        elif choice == '3':
            # Process all images
            print("\n🔄 Processing all images...")
            for img in images:
                print(f"\n📷 Processing: {img}")
                text = ocr.extract_text_enhanced(img)
                
                if text:
                    # Save to file
                    base_name = os.path.splitext(img)[0]
                    output_file = f"output/{base_name}_text.txt"
                    
                    with open(output_file, "w", encoding="utf-8") as f:
                        f.write(text)
                    
                    print(f"  ✅ Saved to: {output_file}")
                    print(f"  📊 Words: {len(text.split())}, Characters: {len(text)}")
                else:
                    print(f"  ❌ No text extracted")
            
            input("\nPress Enter to continue...")
        
        elif choice == '2':
            # Select by number
            try:
                num = int(input(f"Enter image number (1-{len(images)}): "))
                if 1 <= num <= len(images):
                    image_name = images[num-1]
                else:
                    print("❌ Invalid number!")
                    input("Press Enter to continue...")
                    continue
            except:
                print("❌ Invalid input!")
                input("Press Enter to continue...")
                continue
            
            # Process single image
            process_single_image(ocr, image_name)
        
        else:
            # Enter filename directly
            image_name = input("Enter image filename: ").strip()
            
            if not os.path.exists(image_name):
                print(f"❌ File '{image_name}' not found!")
                input("Press Enter to continue...")
                continue
            
            # Process single image
            process_single_image(ocr, image_name)

def process_single_image(ocr, image_name):
    """Process a single image"""
    print(f"\n📷 Processing: {image_name}")
    print("-" * 40)
    
    # Extract text
    text = ocr.extract_text_enhanced(image_name)
    
    if text:
        # Save to file
        base_name = os.path.splitext(image_name)[0]
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = f"output/{base_name}_{timestamp}.txt"
        
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(text)
        
        # Display preview
        print("\n📝 EXTRACTED TEXT PREVIEW:")
        print("-" * 40)
        
        # Show first 500 characters
        preview = text[:500] + "..." if len(text) > 500 else text
        print(preview)
        print("-" * 40)
        
        print(f"\n✅ Full text saved to: {output_file}")
        print(f"📊 Statistics:")
        print(f"   • Words: {len(text.split())}")
        print(f"   • Characters: {len(text)}")
        print(f"   • Lines: {len(text.split(chr(10)))}")
    else:
        print("❌ No text could be extracted from this image")
    
    input("\nPress Enter to continue...")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye!")
    except Exception as e:
        print(f"\n❌ An error occurred: {e}")
        input("Press Enter to exit...")