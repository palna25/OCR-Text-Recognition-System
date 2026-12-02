"""
ocr_gui_modern.py - Modern GUI for OCR System
Features:
- Modern styled interface
- Working save button
- Confidence scores
- Preprocessing preview
- Image preview
- Statistics
"""

import tkinter as tk
from tkinter import filedialog, scrolledtext, messagebox, ttk
from ocr_enhanced import OCREnhanced
import os
from datetime import datetime
from PIL import Image, ImageTk
import cv2
import numpy as np
import pytesseract

class ModernOCRApp:
    def __init__(self, root):
        self.root = root
        self.root.title("✨ Modern OCR System")
        self.root.geometry("1400x800")
        
        # Set modern color scheme
        self.colors = {
            'bg': '#2b2b2b',
            'fg': '#ffffff',
            'accent': '#007acc',
            'success': '#28a745',
            'warning': '#ffc107',
            'error': '#dc3545',
            'surface': '#3c3c3c',
            'border': '#404040'
        }
        
        # Configure root window
        self.root.configure(bg=self.colors['bg'])
        
        # Initialize OCR
        self.ocr = OCREnhanced()
        self.current_image = None
        self.image_cv = None
        self.extracted_text = ""
        self.confidence_data = None
        
        # Setup UI
        self.setup_modern_ui()
        
        # Apply styles
        self.apply_styles()
    
    def setup_modern_ui(self):
        """Create modern UI layout"""
        
        # Title Bar
        title_frame = tk.Frame(self.root, bg=self.colors['surface'], height=50)
        title_frame.pack(fill=tk.X)
        title_frame.pack_propagate(False)
        
        title_label = tk.Label(title_frame, 
                               text="📸 MODERN OCR SYSTEM",
                               font=("Segoe UI", 16, "bold"),
                               bg=self.colors['surface'],
                               fg=self.colors['fg'])
        title_label.pack(side=tk.LEFT, padx=20, pady=10)
        
        # Close button
        close_btn = tk.Button(title_frame,
                              text="✕",
                              font=("Segoe UI", 12),
                              bg=self.colors['surface'],
                              fg=self.colors['fg'],
                              bd=0,
                              command=self.root.quit)
        close_btn.pack(side=tk.RIGHT, padx=20, pady=10)
        
        # Main container
        main_container = tk.Frame(self.root, bg=self.colors['bg'])
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Left panel (Image + Preprocessing)
        left_panel = tk.Frame(main_container, bg=self.colors['surface'], width=500)
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        left_panel.pack_propagate(False)
        
        # Right panel (Text + Controls)
        right_panel = tk.Frame(main_container, bg=self.colors['surface'])
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))
        
        # === LEFT PANEL CONTENT ===
        
        # Image Preview Section
        preview_label = tk.Label(left_panel, 
                                 text="📷 IMAGE PREVIEW",
                                 font=("Segoe UI", 12, "bold"),
                                 bg=self.colors['surface'],
                                 fg=self.colors['fg'])
        preview_label.pack(anchor=tk.W, padx=10, pady=(10, 5))
        
        # Image frame
        self.image_frame = tk.Frame(left_panel, 
                                    bg=self.colors['bg'],
                                    width=480,
                                    height=300)
        self.image_frame.pack(padx=10, pady=5)
        self.image_frame.pack_propagate(False)
        
        self.image_label = tk.Label(self.image_frame,
                                    text="No image loaded\n\nClick 'Open Image' to select",
                                    bg=self.colors['bg'],
                                    fg=self.colors['fg'],
                                    font=("Segoe UI", 10))
        self.image_label.pack(fill=tk.BOTH, expand=True)
        
        # Image info
        self.image_info = tk.Label(left_panel,
                                   text="",
                                   bg=self.colors['surface'],
                                   fg='#888888',
                                   font=("Segoe UI", 9))
        self.image_info.pack(pady=2)
        
        # Preprocessing Preview Section
        prep_label = tk.Label(left_panel,
                              text="⚙️ PREPROCESSING PREVIEW",
                              font=("Segoe UI", 12, "bold"),
                              bg=self.colors['surface'],
                              fg=self.colors['fg'])
        prep_label.pack(anchor=tk.W, padx=10, pady=(10, 5))
        
        # Preprocessing options
        prep_frame = tk.Frame(left_panel, bg=self.colors['surface'])
        prep_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.prep_var = tk.StringVar(value="original")
        prep_options = [
            ("Original", "original"),
            ("Grayscale", "gray"),
            ("Threshold", "threshold"),
            ("Sharpened", "sharpened"),
            ("Denoised", "denoised")
        ]
        
        for i, (text, value) in enumerate(prep_options):
            rb = tk.Radiobutton(prep_frame,
                               text=text,
                               variable=self.prep_var,
                               value=value,
                               bg=self.colors['surface'],
                               fg=self.colors['fg'],
                               selectcolor=self.colors['surface'],
                               activebackground=self.colors['surface'],
                               activeforeground=self.colors['fg'],
                               command=self.update_preprocessing_preview)
            rb.grid(row=0, column=i, padx=5)
        
        # Preview frame
        self.preview_frame = tk.Frame(left_panel,
                                      bg=self.colors['bg'],
                                      width=480,
                                      height=200)
        self.preview_frame.pack(padx=10, pady=5)
        self.preview_frame.pack_propagate(False)
        
        self.preview_label = tk.Label(self.preview_frame,
                                      text="Select preprocessing method",
                                      bg=self.colors['bg'],
                                      fg=self.colors['fg'])
        self.preview_label.pack(fill=tk.BOTH, expand=True)
        
        # === RIGHT PANEL CONTENT ===
        
        # Control Buttons
        control_frame = tk.Frame(right_panel, bg=self.colors['surface'])
        control_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Button style - WITHOUT bg and fg (will be set per button)
        button_style = {
            'font': ("Segoe UI", 10, "bold"),
            'padx': 15,
            'pady': 8,
            'bd': 0,
            'cursor': 'hand2'
        }
        
        self.open_btn = tk.Button(control_frame,
                                  text="📁 Open Image",
                                  bg=self.colors['accent'],
                                  fg='white',
                                  command=self.open_image,
                                  **button_style)
        self.open_btn.pack(side=tk.LEFT, padx=2)
        
        self.extract_btn = tk.Button(control_frame,
                                     text="🔍 Extract Text",
                                     bg=self.colors['accent'],
                                     fg='white',
                                     command=self.extract_text,
                                     state=tk.DISABLED,
                                     **button_style)
        self.extract_btn.pack(side=tk.LEFT, padx=2)
        
        self.save_btn = tk.Button(control_frame,
                                  text="💾 Save Text",
                                  bg=self.colors['success'],
                                  fg='white',
                                  command=self.save_text,
                                  state=tk.DISABLED,
                                  **button_style)
        self.save_btn.pack(side=tk.LEFT, padx=2)
        
        self.clear_btn = tk.Button(control_frame,
                                   text="🗑️ Clear",
                                   bg=self.colors['error'],
                                   fg='white',
                                   command=self.clear_all,
                                   **button_style)
        self.clear_btn.pack(side=tk.LEFT, padx=2)
        
        # Progress bar
        self.progress = ttk.Progressbar(right_panel, mode='indeterminate')
        self.progress.pack(fill=tk.X, padx=10, pady=5)
        
        # Notebook for tabs
        notebook_style = ttk.Style()
        notebook_style.theme_use('clam')
        
        notebook = ttk.Notebook(right_panel)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Text Tab
        text_frame = ttk.Frame(notebook)
        notebook.add(text_frame, text="📝 Extracted Text")
        
        self.text_area = scrolledtext.ScrolledText(text_frame,
                                                   wrap=tk.WORD,
                                                   font=("Consolas", 11),
                                                   bg='#1e1e1e',
                                                   fg='#d4d4d4',
                                                   insertbackground='white')
        self.text_area.pack(fill=tk.BOTH, expand=True)
        
        # Confidence Tab
        confidence_frame = ttk.Frame(notebook)
        notebook.add(confidence_frame, text="📊 Confidence Scores")
        
        # Treeview for confidence scores
        columns = ('Word', 'Confidence', 'Status')
        self.tree = ttk.Treeview(confidence_frame, columns=columns, show='headings', height=15)
        
        self.tree.heading('Word', text='Word')
        self.tree.heading('Confidence', text='Confidence %')
        self.tree.heading('Status', text='Status')
        
        self.tree.column('Word', width=200)
        self.tree.column('Confidence', width=100)
        self.tree.column('Status', width=100)
        
        # Scrollbar for tree
        tree_scroll = ttk.Scrollbar(confidence_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=tree_scroll.set)
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        tree_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Stats Tab
        stats_frame = ttk.Frame(notebook)
        notebook.add(stats_frame, text="📈 Statistics")
        
        self.stats_text = tk.Text(stats_frame,
                                  font=("Segoe UI", 11),
                                  bg='#1e1e1e',
                                  fg='#d4d4d4',
                                  wrap=tk.WORD)
        self.stats_text.pack(fill=tk.BOTH, expand=True)
        
        # Status Bar
        self.status_bar = tk.Label(self.root,
                                   text="Ready",
                                   bg=self.colors['surface'],
                                   fg=self.colors['fg'],
                                   anchor=tk.W,
                                   padx=10)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
    
    def apply_styles(self):
        """Apply modern styling"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure Notebook style
        style.configure('TNotebook', background=self.colors['surface'], borderwidth=0)
        style.configure('TNotebook.Tab', 
                       background=self.colors['bg'],
                       foreground=self.colors['fg'],
                       padding=[10, 5],
                       font=('Segoe UI', 9))
        style.map('TNotebook.Tab',
                 background=[('selected', self.colors['accent'])],
                 foreground=[('selected', 'white')])
        
        # Configure Treeview style
        style.configure('Treeview',
                       background='#1e1e1e',
                       foreground='#d4d4d4',
                       fieldbackground='#1e1e1e',
                       borderwidth=0)
        style.configure('Treeview.Heading',
                       background=self.colors['surface'],
                       foreground=self.colors['fg'],
                       relief='flat')
        style.map('Treeview.Heading',
                 background=[('active', self.colors['accent'])])
        
        # Progress bar style
        style.configure('Horizontal.TProgressbar',
                       background=self.colors['accent'],
                       troughcolor=self.colors['bg'])
    
    def open_image(self):
        """Open image file"""
        file_types = [
            ("Image files", "*.jpg *.jpeg *.png *.bmp *.tiff"),
            ("All files", "*.*")
        ]
        
        filename = filedialog.askopenfilename(
            title="Select an image",
            filetypes=file_types
        )
        
        if filename:
            self.current_image = filename
            self.load_and_display_image()
            self.extract_btn.config(state=tk.NORMAL)
            self.update_status(f"Loaded: {os.path.basename(filename)}")
    
    def load_and_display_image(self):
        """Load and display image"""
        try:
            # Load with OpenCV
            self.image_cv = cv2.imread(self.current_image)
            
            # Convert for PIL
            image_rgb = cv2.cvtColor(self.image_cv, cv2.COLOR_BGR2RGB)
            pil_image = Image.fromarray(image_rgb)
            
            # Resize to fit display
            display_size = (460, 280)
            pil_image.thumbnail(display_size, Image.Resampling.LANCZOS)
            
            # Convert to PhotoImage
            photo = ImageTk.PhotoImage(pil_image)
            
            # Update label
            self.image_label.config(image=photo, text="")
            self.image_label.image = photo
            
            # Update info
            h, w = self.image_cv.shape[:2]
            size_kb = os.path.getsize(self.current_image) / 1024
            self.image_info.config(
                text=f"📏 {w} x {h} | 💾 {size_kb:.1f} KB | 📁 {os.path.splitext(self.current_image)[1]}"
            )
            
            # Update preprocessing preview
            self.update_preprocessing_preview()
            
        except Exception as e:
            messagebox.showerror("Error", f"Could not load image:\n{str(e)}")
    
    def update_preprocessing_preview(self):
        """Update preprocessing preview based on selected method"""
        if self.image_cv is None:
            return
        
        method = self.prep_var.get()
        
        # Apply preprocessing
        if method == "original":
            preview_img = self.image_cv
            # Convert BGR to RGB for display
            if len(preview_img.shape) == 3:
                preview_img = cv2.cvtColor(preview_img, cv2.COLOR_BGR2RGB)
        elif method == "gray":
            preview_img = cv2.cvtColor(self.image_cv, cv2.COLOR_BGR2GRAY)
            preview_img = cv2.cvtColor(preview_img, cv2.COLOR_GRAY2RGB)
        elif method == "threshold":
            gray = cv2.cvtColor(self.image_cv, cv2.COLOR_BGR2GRAY)
            _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            preview_img = cv2.cvtColor(thresh, cv2.COLOR_GRAY2RGB)
        elif method == "sharpened":
            gray = cv2.cvtColor(self.image_cv, cv2.COLOR_BGR2GRAY)
            kernel = np.array([[-1,-1,-1], [-1,9,-1], [-1,-1,-1]])
            sharpened = cv2.filter2D(gray, -1, kernel)
            preview_img = cv2.cvtColor(sharpened, cv2.COLOR_GRAY2RGB)
        elif method == "denoised":
            gray = cv2.cvtColor(self.image_cv, cv2.COLOR_BGR2GRAY)
            denoised = cv2.fastNlMeansDenoising(gray, h=30)
            preview_img = cv2.cvtColor(denoised, cv2.COLOR_GRAY2RGB)
        
        # Convert to PIL format
        pil_preview = Image.fromarray(preview_img)
        pil_preview.thumbnail((460, 180), Image.Resampling.LANCZOS)
        
        # Convert to PhotoImage
        photo = ImageTk.PhotoImage(pil_preview)
        
        # Update preview
        self.preview_label.config(image=photo, text="")
        self.preview_label.image = photo
    
    def extract_text(self):
        """Extract text and show confidence scores"""
        if not self.current_image:
            return
        
        self.progress.start()
        self.update_status("Processing... Please wait")
        self.root.update()
        
        try:
            # Extract text with enhanced method
            text = self.ocr.extract_text_enhanced(self.current_image)
            self.extracted_text = text
            
            # Get confidence scores
            self.get_confidence_scores()
            
            if text:
                # Display text
                self.text_area.delete(1.0, tk.END)
                self.text_area.insert(tk.END, text)
                self.save_btn.config(state=tk.NORMAL)
                
                # Update statistics
                self.update_statistics(text)
                
                words = len(text.split())
                self.update_status(f"✅ Extracted {words} words successfully!")
                
                # Show success message
                messagebox.showinfo("Success", f"Text extracted successfully!\nFound {words} words.")
            else:
                messagebox.showwarning("No Text", "No text could be extracted from this image.")
                self.update_status("❌ No text found")
        
        except Exception as e:
            messagebox.showerror("Error", f"OCR failed:\n{str(e)}")
            self.update_status("❌ Error occurred")
        
        finally:
            self.progress.stop()
    
    def get_confidence_scores(self):
        """Get and display confidence scores"""
        # Clear previous items
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Get detailed OCR data
        img = cv2.imread(self.current_image)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        try:
            data = pytesseract.image_to_data(gray, output_type=pytesseract.Output.DICT)
            
            total_conf = 0
            word_count = 0
            
            for i, word in enumerate(data['text']):
                if word.strip():  # Only show non-empty words
                    try:
                        conf = float(data['conf'][i])
                        total_conf += conf
                        word_count += 1
                        
                        # Determine status based on confidence
                        if conf > 80:
                            status = "✅ Good"
                            tag = 'good'
                        elif conf > 50:
                            status = "⚠️ Medium"
                            tag = 'medium'
                        else:
                            status = "❌ Low"
                            tag = 'low'
                        
                        # Insert into tree
                        item = self.tree.insert('', tk.END, values=(word, f"{conf:.1f}", status))
                        
                        # Color code based on confidence
                        if conf > 80:
                            self.tree.tag_configure('good', foreground='#28a745')
                            self.tree.item(item, tags=('good',))
                        elif conf > 50:
                            self.tree.tag_configure('medium', foreground='#ffc107')
                            self.tree.item(item, tags=('medium',))
                        else:
                            self.tree.tag_configure('low', foreground='#dc3545')
                            self.tree.item(item, tags=('low',))
                    except:
                        continue
            
            # Summary
            if word_count > 0:
                avg_conf = total_conf / word_count
                
                self.tree.insert('', tk.END, values=("---", "---", "---"))
                self.tree.insert('', tk.END, values=(f"Total Words: {word_count}", "", ""))
                self.tree.insert('', tk.END, values=(f"Average Confidence: {avg_conf:.1f}%", "", ""))
            
        except Exception as e:
            print(f"Confidence error: {e}")
    
    def update_statistics(self, text):
        """Update statistics tab"""
        self.stats_text.delete(1.0, tk.END)
        
        # Calculate stats
        words = text.split()
        lines = text.split('\n')
        chars = len(text)
        
        # Word length distribution
        if words:
            word_lengths = [len(w) for w in words]
            avg_word_length = sum(word_lengths) / len(word_lengths)
            longest_word = max(words, key=len)
            shortest_word = min(words, key=len)
        else:
            avg_word_length = 0
            longest_word = "N/A"
            shortest_word = "N/A"
        
        # Character frequency
        char_freq = {}
        for char in text.lower():
            if char.isalpha():
                char_freq[char] = char_freq.get(char, 0) + 1
        
        top_chars = sorted(char_freq.items(), key=lambda x: x[1], reverse=True)[:5]
        
        stats = f"""
╔════════════════════════════════════╗
║        TEXT STATISTICS             ║
╚════════════════════════════════════╝

📊 BASIC STATISTICS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
• Total Words:      {len(words):,}
• Total Characters: {chars:,}
• Total Lines:      {len([l for l in lines if l.strip()]):,}
• Unique Words:     {len(set(words)):,}

📏 TEXT METRICS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
• Average Word Length: {avg_word_length:.1f} chars
• Longest Word:        '{longest_word}'
• Shortest Word:       '{shortest_word}'

📈 TOP 5 MOST FREQUENT LETTERS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
        
        for char, count in top_chars:
            percentage = (count / chars) * 100 if chars > 0 else 0
            stats += f"• '{char}': {count} times ({percentage:.1f}%)\n"
        
        stats += f"""
⏱️ PROCESSING INFO
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
• Image: {os.path.basename(self.current_image) if self.current_image else 'None'}
• OCR Engine: Tesseract + OpenCV
"""
        
        self.stats_text.insert(tk.END, stats)
    
    def save_text(self):
        """Save extracted text to file - WORKING NOW!"""
        if not self.extracted_text:
            messagebox.showwarning("No Text", "No text to save. Please extract text first.")
            return
        
        # Generate default filename
        if self.current_image:
            base_name = os.path.splitext(os.path.basename(self.current_image))[0]
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            default_name = f"{base_name}_text_{timestamp}.txt"
        else:
            default_name = f"extracted_text_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        
        # Ask for save location - FIXED: use initialfile instead of initialvalue
        file_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[
                ("Text files", "*.txt"),
                ("All files", "*.*")
            ],
            initialfile=default_name,  # Changed from initialvalue to initialfile
            title="Save extracted text as"
        )
        
        if file_path:
            try:
                # Save the text
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(self.extracted_text)
                
                # Create confidence reports directory
                save_dir = os.path.dirname(file_path)
                conf_dir = os.path.join(save_dir, "confidence_reports")
                if not os.path.exists(conf_dir):
                    os.makedirs(conf_dir)
                
                # Save confidence report
                base_filename = os.path.splitext(os.path.basename(file_path))[0]
                conf_file = os.path.join(conf_dir, f"confidence_{base_filename}.txt")
                
                with open(conf_file, 'w', encoding='utf-8') as f:
                    f.write("CONFIDENCE SCORE REPORT\n")
                    f.write("=" * 60 + "\n\n")
                    f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                    f.write(f"Source Image: {os.path.basename(self.current_image) if self.current_image else 'Unknown'}\n\n")
                    f.write("Word-by-Word Confidence:\n")
                    f.write("-" * 40 + "\n")
                    f.write(f"{'Word':<20} {'Confidence':>10} {'Status':>10}\n")
                    f.write("-" * 40 + "\n")
                    
                    for item in self.tree.get_children():
                        values = self.tree.item(item)['values']
                        if values and len(values) == 3:
                            f.write(f"{values[0]:<20} {values[1]:>10} {values[2]:>10}\n")
                
                self.update_status(f"✅ Saved to: {os.path.basename(file_path)}")
                
                # Show success message with details
                file_size = os.path.getsize(file_path)
                word_count = len(self.extracted_text.split())
                
                msg = f"""
✅ Text saved successfully!

File: {os.path.basename(file_path)}
Location: {save_dir}
Size: {file_size} bytes
Words: {word_count}

Confidence report saved to:
{conf_file}
                """
                messagebox.showinfo("Save Successful", msg)
                
            except Exception as e:
                messagebox.showerror("Save Error", f"Could not save file:\n{str(e)}")
                self.update_status("❌ Save failed")
    
    def clear_all(self):
        """Clear all data"""
        self.current_image = None
        self.image_cv = None
        self.extracted_text = ""
        
        # Clear image display
        self.image_label.config(image='', text="No image loaded\n\nClick 'Open Image' to select")
        self.image_label.image = None
        
        # Clear preview
        self.preview_label.config(image='', text="Select preprocessing method")
        self.preview_label.image = None
        
        # Clear text area
        self.text_area.delete(1.0, tk.END)
        
        # Clear confidence tree
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Clear stats
        self.stats_text.delete(1.0, tk.END)
        
        # Clear image info
        self.image_info.config(text="")
        
        # Disable buttons
        self.extract_btn.config(state=tk.DISABLED)
        self.save_btn.config(state=tk.DISABLED)
        
        self.update_status("Cleared all data")
    
    def update_status(self, message):
        """Update status bar"""
        self.status_bar.config(text=f"  {message}")

# Run the app
if __name__ == "__main__":
    root = tk.Tk()
    app = ModernOCRApp(root)
    root.mainloop()