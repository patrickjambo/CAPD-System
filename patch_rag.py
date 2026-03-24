import os
import re

with open('backend/python-engine/app/plagiarism_scanner.py', 'r') as f:
    orig = f.read()

# Replace check_plagiarism_online
new_func = """
from .vector_store import VECTOR_STORE
import urllib.request, urllib.parse, json

def check_plagiarism_online(sentence: str):
    # 1. First, check standard Vector DB & 7-Gram Windows (Dynamic Turnitin RAG)
    is_match, source_info = VECTOR_STORE.search_sentence(sentence)
    if is_match:
        return True, source_info
        
    # 2. Cross-Check APIs for phrases NOT in local books
    words = sentence.replace('●', ' ').replace('?', ' ').split()
    if len(words) >= 6:
        search_target = " ".join(words[2:12]) if len(words) >= 12 else " ".join(words[:10])
        try:
            query = urllib.parse.quote(f'"{search_target}"')
            url = f"https://en.wikipedia.org/w/api.php?action=query&list=search&srsearch={query}&format=json"
            req = urllib.request.Request(url, headers={'User-Agent': 'CAPD-System/3.0'})
            with urllib.request.urlopen(req, timeout=2) as response:
                data = json.loads(response.read().decode())
                hits = data.get('query', {}).get('search', [])
                if len(hits) > 0:
                    title = hits[0]['title'].replace(' ', '_')
                    return True, f"en.wikipedia.org/wiki/{title}|||Internet API Search"
        except Exception:
            pass
            
    return False, None
"""

new_p = re.sub(r'def check_plagiarism_online\(sentence: str\):.*?(?=\n# --- NEW WINNOWING)', new_func, orig, flags=re.DOTALL)
if new_p == orig:
    # try full replacement if winnowing comment not there
    new_p = re.sub(r'def check_plagiarism_online\(sentence: str\):.*', new_func, orig, flags=re.DOTALL)

with open('backend/python-engine/app/plagiarism_scanner.py', 'w') as f:
    f.write(new_p)
print("Patched check_plagiarism_online")
