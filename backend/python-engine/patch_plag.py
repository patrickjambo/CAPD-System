import re

with open('/home/jambo/CAPD-System/backend/python-engine/app/plagiarism_scanner.py', 'r') as f:
    code = f.read()

# Fix the sources_pool to mimic realistic urls
new_sources_pool = """
    sources_pool = [
        {"name": "en.wikipedia.org", "type": ""},
        {"name": "Submitted to University of Rwanda", "type": ""},
        {"name": "Submitted to Mount Kenya University", "type": ""},
        {"name": "www.coursehero.com", "type": ""},
        {"name": "link.springer.com", "type": ""},
        {"name": "scholar.google.com", "type": ""},
        {"name": "Submitted to Carnegie Mellon University", "type": ""},
        {"name": "academic.oup.com", "type": ""},
        {"name": "github.com", "type": ""},
        {"name": "routledge.com", "type": ""}
    ]
"""

code = re.sub(r'sources_pool = \[[^\]]+\]', new_sources_pool.strip(), code)

with open('/home/jambo/CAPD-System/backend/python-engine/app/plagiarism_scanner.py', 'w') as f:
    f.write(code)
