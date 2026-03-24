import re

with open('backend/python-engine/app/main.py', 'r') as f:
    text = f.read()

# Add CitationDetector import
if "from app.plagiarism_scanner import check_plagiarism_online" in text and "CitationDetector" not in text:
    text = text.replace(
        "from app.plagiarism_scanner import check_plagiarism_online",
        "from app.plagiarism_scanner import check_plagiarism_online, CitationDetector"
    )

old_pdf_color = """                for page_num in range(len(doc)):
                    page = doc[page_num]"""

new_pdf_color = """                # Check if this sentence is cited/quotes
                if CitationDetector.is_cited(sentence_text):
                    color_tuple = (0.68, 0.85, 0.90) # Light Blue
                    
                for page_num in range(len(doc)):
                    page = doc[page_num]"""

text = text.replace(old_pdf_color, new_pdf_color)

with open('backend/python-engine/app/main.py', 'w') as f:
    f.write(text)

print("Patched export_pdf for Light Blue cited color")
