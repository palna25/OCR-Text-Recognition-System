"""
batch_processor.py - Process multiple images at once
"""

from ocr_enhanced import OCREnhanced
import os
import time
from datetime import datetime

class BatchProcessor:
    def __init__(self):
        self.ocr = OCREnhanced()
        self.create_output_folders()
    
    def create_output_folders(self):
        """Create necessary output folders"""
        folders = ['output', 'output/text', 'output/preprocessed']
        for folder in folders:
            if not os.path.exists(folder):
                os.makedirs(folder)
                print(f"📁 Created folder: {folder}")
    
    def get_all_images(self):
        """Get all images from current directory"""
        extensions = ('.jpg', '.jpeg', '.png', '.bmp', '.tiff')
        images = [f for f in os.listdir() if f.lower().endswith(extensions)]
        return sorted(images)
    
    def process_single(self, image_path):
        """Process a single image"""
        print(f"\n📷 Processing: {image_path}")
        
        start_time = time.time()
        text = self.ocr.extract_text_enhanced(image_path)
        elapsed = time.time() - start_time
        
        if text:
            # Save text
            base_name = os.path.splitext(image_path)[0]
            output_file = f"output/text/{base_name}_text.txt"
            
            with open(output_file, "w", encoding="utf-8") as f:
                f.write(text)
            
            # Save preprocessed image for debugging
            preprocessed_file = f"output/preprocessed/{base_name}_processed.jpg"
            self.ocr.save_preprocessed_image(image_path, preprocessed_file)
            
            return {
                'image': image_path,
                'success': True,
                'words': len(text.split()),
                'chars': len(text),
                'time': elapsed,
                'output': output_file
            }
        else:
            return {
                'image': image_path,
                'success': False,
                'words': 0,
                'chars': 0,
                'time': elapsed,
                'output': None
            }
    
    def process_all(self):
        """Process all images in folder"""
        images = self.get_all_images()
        
        if not images:
            print("❌ No images found!")
            return
        
        print(f"\n🔍 Found {len(images)} images to process")
        print("=" * 60)
        
        results = []
        start_total = time.time()
        
        for i, image in enumerate(images, 1):
            print(f"\n[{i}/{len(images)}] ", end="")
            result = self.process_single(image)
            results.append(result)
            
            # Show result summary
            if result['success']:
                print(f"  ✅ {result['words']} words in {result['time']:.2f}s")
            else:
                print(f"  ❌ Failed")
        
        # Print summary
        total_time = time.time() - start_total
        successful = [r for r in results if r['success']]
        
        print("\n" + "=" * 60)
        print("BATCH PROCESSING COMPLETE")
        print("=" * 60)
        print(f"📊 Summary:")
        print(f"   • Total images: {len(images)}")
        print(f"   • Successful: {len(successful)}")
        print(f"   • Failed: {len(images) - len(successful)}")
        print(f"   • Total time: {total_time:.2f}s")
        
        if successful:
            total_words = sum(r['words'] for r in successful)
            print(f"   • Total words extracted: {total_words}")
        
        # Save report
        report_file = f"output/batch_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        with open(report_file, "w") as f:
            f.write("BATCH PROCESSING REPORT\n")
            f.write("=" * 40 + "\n")
            for r in results:
                status = "[OK]" if r['success'] else "[FAIL]"
                f.write(f"{status} {r['image']}: {r['words']} words in {r['time']:.2f}s\n")
        
        print(f"\n📄 Report saved to: {report_file}")

def main():
    print("=" * 60)
    print("     BATCH OCR PROCESSOR")
    print("=" * 60)
    
    processor = BatchProcessor()
    
    while True:
        print("\nOptions:")
        print("  1. Process all images")
        print("  2. Process specific image")
        print("  3. Show image list")
        print("  4. Exit")
        
        choice = input("\nChoice (1-4): ").strip()
        
        if choice == '1':
            processor.process_all()
        elif choice == '2':
            images = processor.get_all_images()
            if images:
                print("\nAvailable images:")
                for i, img in enumerate(images, 1):
                    print(f"  {i}. {img}")
                
                try:
                    idx = int(input("\nEnter number: ")) - 1
                    if 0 <= idx < len(images):
                        result = processor.process_single(images[idx])
                        if result['success']:
                            print(f"\n✅ Text saved to: {result['output']}")
                    else:
                        print("❌ Invalid number")
                except:
                    print("❌ Invalid input")
            else:
                print("❌ No images found")
        elif choice == '3':
            images = processor.get_all_images()
            if images:
                print("\n📷 Images in folder:")
                for img in images:
                    size = os.path.getsize(img) / 1024
                    print(f"  • {img} ({size:.1f} KB)")
            else:
                print("❌ No images found")
        elif choice == '4':
            print("\n👋 Goodbye!")
            break
        else:
            print("❌ Invalid choice")
        
        if choice != '4':
            input("\nPress Enter to continue...")

if __name__ == "__main__":
    main()