"""
ocr_engine.py - Core OCR Engine
Basic functionality for text extraction from images
"""

import cv2
import pytesseract
import numpy as np
import os
import sys

class OCREngine:
    """
    Base class for OCR operations
    Provides basic text extraction with minimal preprocessing
    """
    
    def __init__(self):
        """Initialize OCR Engine and set Tesseract path"""
        self.tesseract_available = self.set_tesseract_path()
        if self.tesseract_available:
            print("✓ OCR Engine initialized successfully")
        else:
            print("⚠️ Tesseract not found. Please install Tesseract OCR")
    
    def set_tesseract_path(self):
        """Find and set Tesseract executable path for Windows"""
        possible_paths = [
            r'C:\Program Files\Tesseract-OCR\tesseract.exe',
            r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe'
        ]
        
        for path in possible_paths:
            if os.path.exists(path):
                pytesseract.pytesseract.tesseract_cmd = path
                return True
        
        # Try to find Tesseract in PATH
        try:
            pytesseract.get_tesseract_version()
            return True
        except:
            return False
    
    def read_image(self, image_path):
        """
        Read image from file path
        Returns: image array or None if failed
        """
        if not os.path.exists(image_path):
            print(f"❌ File not found: {image_path}")
            return None
        
        img = cv2.imread(image_path)
        if img is None:
            print(f"❌ Could not read image: {image_path}")
            return None
        
        print(f"✓ Image loaded: {image_path} ({img.shape[1]}x{img.shape[0]})")
        return img
    
    def preprocess_basic(self, image):
        """
        Basic preprocessing - grayscale + threshold
        """
        # Convert to grayscale
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image
        
        # Apply Otsu's thresholding
        _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        return thresh
    
    def extract_text(self, image_path, preprocess=True):
        """
        Extract text from image
        Args:
            image_path: path to image file
            preprocess: whether to apply preprocessing
        Returns:
            extracted text or None if failed
        """
        # Read image
        img = self.read_image(image_path)
        if img is None:
            return None
        
        # Preprocess if requested
        if preprocess:
            processed_img = self.preprocess_basic(img)
        else:
            processed_img = img
        
        # Extract text
        try:
            text = pytesseract.image_to_string(processed_img)
            return text.strip()
        except Exception as e:
            print(f"❌ OCR Error: {e}")
            return None
    
    def extract_text_with_config(self, image_path, config='--oem 3 --psm 6'):
        """
        Extract text with custom Tesseract configuration
        """
        img = self.read_image(image_path)
        if img is None:
            return None
        
        processed = self.preprocess_basic(img)
        
        try:
            text = pytesseract.image_to_string(processed, config=config)
            return text.strip()
        except Exception as e:
            print(f"❌ OCR Error: {e}")
            return None
    
    def get_supported_languages(self):
        """Get list of installed Tesseract languages"""
        try:
            languages = pytesseract.get_languages(config='')
            return languages
        except:
            return ['eng']  # Default to English
    
    def get_version_info(self):
        """Get version information"""
        info = {
            'opencv': cv2.__version__,
            'numpy': np.__version__,
            'tesseract': 'Not available'
        }
        
        try:
            info['tesseract'] = str(pytesseract.get_tesseract_version())
        except:
            pass
        
        return info


# Test the module
if __name__ == "__main__":
    # Create instance
    ocr = OCREngine()
    
    # Print version info
    print("\n📊 Version Information:")
    for key, value in ocr.get_version_info().items():
        print(f"  {key}: {value}")
    
    print("\n✓ ocr_engine.py loaded successfully")