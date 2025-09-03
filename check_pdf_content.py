import fitz  # PyMuPDF
import sys
import os

def extract_pdf_text(pdf_path):
    """Extract text from PDF and return first 1000 characters"""
    try:
        doc = fitz.open(pdf_path)
        text = ""
        for page in doc:
            text += page.get_text()
        doc.close()
        return text[:2000]  # Return first 2000 characters
    except Exception as e:
        return f"Error reading PDF: {e}"

def main():
    pdf_files = ["docs/1.pdf", "docs/2.pdf", "docs/3.pdf"]
    
    for pdf_file in pdf_files:
        print(f"\n{'='*80}")
        print(f"📄 CONTENT OF {pdf_file}")
        print(f"{'='*80}")
        
        if os.path.exists(pdf_file):
            text = extract_pdf_text(pdf_file)
            print(text)
            print(f"\n📏 Total characters: {len(text)}")
        else:
            print(f"❌ File not found: {pdf_file}")

if __name__ == "__main__":
    main() 