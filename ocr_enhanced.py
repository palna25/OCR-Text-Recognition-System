"""
ocr_enhanced.py - Enhanced OCR Engine
Extended functionality with advanced preprocessing techniques
"""

from ocr_engine import OCREngine
import cv2
import pytesseract
import numpy as np

class OCREnhanced(OCREngine):
    """
    Enhanced OCR class with advanced preprocessing methods
    Inherits from OCREngine
    """
    
    def __init__(self):
        """Initialize enhanced OCR"""
        super().__init__()
        print("✓ Enhanced OCR features available")
    
    def preprocess_advanced(self, image):
        """
        Advanced preprocessing pipeline
        Returns multiple processed versions for best results
        """
        processed_versions = {}
        
        # Convert to grayscale
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image
        
        # 1. Original grayscale
        processed_versions['gray'] = gray
        
        # 2. Resize for better accuracy (2x)
        resized = cv2.resize(gray, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
        processed_versions['resized'] = resized
        
        # 3. Sharpen image
        kernel_sharpen = np.array([[-1,-1,-1],
                                   [-1, 9,-1],
                                   [-1,-1,-1]])
        sharpened = cv2.filter2D(resized, -1, kernel_sharpen)
        processed_versions['sharpened'] = sharpened
        
        # 4. Adaptive thresholding
        adaptive = cv2.adaptiveThreshold(sharpened, 255,
                                        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                        cv2.THRESH_BINARY, 11, 2)
        processed_versions['adaptive'] = adaptive
        
        # 5. Otsu thresholding
        _, otsu = cv2.threshold(sharpened, 0, 255,
                                cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        processed_versions['otsu'] = otsu
        
        # 6. Denoised
        denoised = cv2.fastNlMeansDenoising(sharpened, h=30)
        _, denoised_thresh = cv2.threshold(denoised, 0, 255,
                                          cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        processed_versions['denoised'] = denoised_thresh
        
        return processed_versions
    
    def extract_text_enhanced(self, image_path):
        """
        Extract text using multiple preprocessing methods
        Returns the best result
        """
        # Read image
        img = self.read_image(image_path)
        if img is None:
            return None
        
        # Get multiple processed versions
        versions = self.preprocess_advanced(img)
        
        best_text = ""
        best_length = 0
        
        # Try OCR on each version
        for method_name, processed_img in versions.items():
            try:
                text = pytesseract.image_to_string(processed_img)
                text = text.strip()
                
                # Choose the version with most text
                if len(text) > best_length:
                    best_length = len(text)
                    best_text = text
                    best_method = method_name
            except:
                continue
        
        if best_text:
            print(f"✓ Best result from method: {best_method}")
        
        return best_text
    
    def extract_text_with_confidence(self, image_path):
        """
        Extract text with word-by-word confidence scores
        """
        img = self.read_image(image_path)
        if img is None:
            return None
        
        # Basic preprocessing
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        # Get detailed data
        try:
            data = pytesseract.image_to_data(thresh, output_type=pytesseract.Output.DICT)
            
            words = []
            confidences = []
            
            for i, word in enumerate(data['text']):
                if word.strip():  # Non-empty words only
                    conf = int(data['conf'][i])
                    if conf > 0:  # Valid confidence
                        words.append(word)
                        confidences.append(conf)
            
            return words, confidences
        except Exception as e:
            print(f"❌ Error getting confidence: {e}")
            return None, None
    
    def extract_text_region(self, image_path, x, y, w, h):
        """
        Extract text from a specific region of the image
        """
        img = self.read_image(image_path)
        if img is None:
            return None
        
        # Crop to region
        roi = img[y:y+h, x:x+w]
        
        # Process and extract
        gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
        _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        try:
            text = pytesseract.image_to_string(thresh)
            return text.strip()
        except Exception as e:
            print(f"❌ OCR Error: {e}")
            return None
    
    def save_preprocessed_image(self, image_path, output_path="preprocessed.jpg"):
        """
        Save preprocessed image for debugging
        """
        img = self.read_image(image_path)
        if img is None:
            return False
        
        versions = self.preprocess_advanced(img)
        
        # Save the Otsu version as default
        if 'otsu' in versions:
            cv2.imwrite(output_path, versions['otsu'])
            print(f"✓ Preprocessed image saved to: {output_path}")
            return True
        
        return False


# Test the module
if __name__ == "__main__":
    ocr = OCREnhanced()
    print("\n✓ ocr_enhanced.py loaded successfully")