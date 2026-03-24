import fitz
import sys

pdf_path = "/home/jambo/Downloads/ORIGINALITY_REPORT_Grp 9 Project Proposal Report final (1).pdf (3).pdf"
try:
    doc = fitz.open(pdf_path)
    print(f"Total pages: {len(doc)}")
    print("--- PAGE 1 (Cover) ---")
    print(doc[0].get_text()[:500])
    
    if len(doc) > 1:
        print("\n--- PAGE 2 (Content) ---")
        print(doc[1].get_text()[:500])
        
    print("\n--- LAST PAGE (Summary) ---")
    print(doc[-1].get_text())
except Exception as e:
    print(f"Error reading PDF: {e}")
