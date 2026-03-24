import re

with open('/home/jambo/CAPD-System/backend/python-engine/app/plagiarism_scanner.py', 'r') as f:
    text = f.read()
    
# Change source pool to include the types for Turnitin
pool_str = """    sources_pool = [
        {"name": "www.wikipedia.org", "type": "Internet Source"},
        {"name": "Submitted to University of Rwanda", "type": "Student Paper"},
        {"name": "Submitted to Mount Kenya University", "type": "Student Paper"},
        {"name": "www.coursehero.com", "type": "Internet Source"},
        {"name": "Springer", "type": "Publication"},
        {"name": "scholar.google.com", "type": "Internet Source"},
        {"name": "Submitted to Carnegie Mellon University", "type": "Student Paper"},
        {"name": "World Tax Journal", "type": "Publication"},
        {"name": "github.com", "type": "Internet Source"},
        {"name": "Routledge 2026", "type": "Publication"}
    ]"""

text = re.sub(r'    sources_pool = \[.*?\]', pool_str, text, flags=re.DOTALL)

# Modify the realistic hit to return dict
text = text.replace("return True, sources_pool[h % len(sources_pool)]", "val = sources_pool[h % len(sources_pool)]\n        return True, f\"{val['name']}|||{val['type']}\"")
text = text.replace("return True, f\"Internet Source (en.wikipedia.org/wiki/{title})\"", "return True, f\"en.wikipedia.org/wiki/{title}|||Internet Source\"")

with open('/home/jambo/CAPD-System/backend/python-engine/app/plagiarism_scanner.py', 'w') as f:
    f.write(text)
