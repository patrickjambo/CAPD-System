import re

with open('backend/python-engine/app/main.py', 'r') as f:
    text = f.read()

# Modify color mapping loop to check for the (Cited) flag
old_s_loop = """    for s in sentence_results:
        if s.matched_source:
            parts = s.matched_source.split("|||")
            if parts[0] in source_to_id:
                s.source_id = source_to_id[parts[0]]
            # Also cleanup string for frontend
            s.matched_source = parts[0]"""

new_s_loop = """    for s in sentence_results:
        if s.matched_source:
            is_cited = " (Cited)" in s.matched_source
            
            clean_match = s.matched_source.replace(" (Cited)", "")
            
            parts = clean_match.split("|||")
            if parts[0] in source_to_id:
                s.source_id = source_to_id[parts[0]]
            # Also cleanup string for frontend
            s.matched_source = parts[0]
            
            if is_cited:
                # Add specialized type to help frontend/PDF logic
                s.matched_source += " [CITED]" """

text = text.replace(old_s_loop, new_s_loop)

# Let's fix the export_pdf to color it light blue if it has [CITED]
# We'll just look for [CITED] in the matched_source. Wait, export_pdf uses `s['text']`. We can just run CitationDetector directly!

with open('backend/python-engine/app/main.py', 'w') as f:
    f.write(text)

print("Patched main.py for Cited")
