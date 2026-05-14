import fitz  # PyMuPDF
import sys

pdf_path = r"c:\Users\lecoc\OneDrive\Documents\pawnut\Pawnut_SNC_v2_Reference (1).pdf"

try:
    doc = fitz.open(pdf_path)
    text = ""
    for page_num, page in enumerate(doc):
        text += f"\n--- Page {page_num + 1} ---\n"
        text += page.get_text()
    
    # Save to file
    with open(r"c:\Users\lecoc\OneDrive\Documents\pawnut\pdf_content.txt", "w", encoding="utf-8") as f:
        f.write(text)
    
    print("PDF extracted successfully!")
    print(f"Total pages: {len(doc)}")
    print(f"Content saved to: pdf_content.txt")
    print("\n--- CONTENT PREVIEW ---")
    print(text[:3000])  # Print first 3000 chars
    
except Exception as e:
    print(f"Error: {e}")
    sys.exit(1)
