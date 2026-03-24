with open('backend/python-engine/app/plagiarism_scanner.py', 'r') as f:
    text = f.read()

target = """from .vector_store import VECTOR_STORE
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

new_code = """from .vector_store import VECTOR_STORE
import urllib.request, urllib.parse, json, html, re, uuid

class CitationDetector:
    @staticmethod
    def is_cited(text: str) -> bool:
        text = text.strip()
        # Check for surrounding quotes (simplistic)
        if text.startswith('"') and text.endswith('"'): return True
        # Check for standard citation patterns like (Smith, 2026) or [12]
        if re.search(r'\([A-Za-z]+.*?,?\s*\d{4}\)', text): return True
        if re.search(r'\[\d+\]', text): return True
        return False

# Volatile Web Cache to prevent spamming web APIs
WEB_CACHE = {}

def strip_tags(html_content):
    text = re.sub('<[^<]+>', ' ', html_content)
    return html.unescape(text)

def check_plagiarism_online(sentence: str):
    # 0. Check Quotes/Citations Filter
    is_cited = CitationDetector.is_cited(sentence)
    
    # 1. First, check standard Vector DB & 7-Gram Windows (Dynamic Turnitin RAG)
    is_match, source_info = VECTOR_STORE.search_sentence(sentence)
    if is_match:
        if is_cited:
            source_info += " (Cited)"
        return True, source_info
        
    # 2. Extract most unique 10-15 words
    cl_words = sentence.replace('●', ' ').replace('?', ' ').split()
    if len(cl_words) < 6:
        return False, None
        
    sorted_words = sorted(cl_words, key=len, reverse=True)
    unique_words = sorted_words[:10]
    search_target = " ".join(cl_words[:12]) if len(cl_words) < 12 else " ".join(cl_words[2:12]) 
    
    # Check Web Cache
    if search_target in WEB_CACHE:
        cache_hit = WEB_CACHE[search_target]
        if cache_hit[0] and is_cited:
            return (True, cache_hit[1] + " (Cited)")
        return cache_hit

    # 3. Global Search (Wikipedia as a reliable proxy for the open web without rate limit bans)
    try:
        query = urllib.parse.quote(f'"{search_target}"')
        url = f"https://en.wikipedia.org/w/api.php?action=query&list=search&srsearch={query}&format=json&utf8="
        req = urllib.request.Request(url, headers={'User-Agent': 'CAPD-System/3.0'})
        with urllib.request.urlopen(req, timeout=3) as response:
            data = json.loads(response.read().decode())
            hits = data.get('query', {}).get('search', [])
            
            if len(hits) > 0:
                top_hit = hits[0]
                title = top_hit['title']
                page_id = top_hit['pageid']
                snippet = strip_tags(top_hit['snippet'])
                
                url_source = f"en.wikipedia.org/wiki/{title.replace(' ', '_')}"
                
                # 4. VOLATILE INDEXING: Temporarily ingest the snippet into our LocalVectorStore!
                doc_id = f"web_{page_id}_{uuid.uuid4().hex[:4]}"
                VECTOR_STORE.add_document(
                    doc_id=doc_id,
                    text=snippet,
                    metadata={"title": title, "author": "Web Source", "filename": url_source, "type": "Internet Source"}
                )
                
                match_val = f"{url_source}|||Internet Source"
                res = (True, match_val)
                WEB_CACHE[search_target] = res # Cache it
                
                if is_cited:
                    match_val += " (Cited)"
                return (True, match_val)
    except Exception as e:
        pass
        
    res = (False, None)
    WEB_CACHE[search_target] = res
    return res
"""

f_content = text.replace(target, new_code)
if f_content == text:
    print("WARNING: Replacement failed, string not found.")
else:
    with open('backend/python-engine/app/plagiarism_scanner.py', 'w') as f:
        f.write(f_content)
    print("SUCCESS: Plagiarism scanner patched!")
