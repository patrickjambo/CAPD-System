import re

with open('backend/python-engine/app/plagiarism_scanner.py', 'r') as f:
    text = f.read()

new_search = """
    # 3. Global Search (Search-as-Service)
    # Uses SEARCH_API_KEY if available, else falls back to DuckDuckGo HTML parsing
    import os
    from bs4 import BeautifulSoup
    SEARCH_API_KEY = os.getenv("SEARCH_API_KEY", "")

    try:
        if SEARCH_API_KEY:
            # Placeholder for Serper/Google scale
            pass
            
        # Fallback to DuckDuckGo HTML Search
        query = urllib.parse.quote(f'"{search_target}"')
        url = f"https://html.duckduckgo.com/html/?q={query}"
        req = urllib.request.Request(
            url, 
            headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
        )
        with urllib.request.urlopen(req, timeout=4) as response:
            html_content = response.read().decode('utf-8', errors='ignore')
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Find first result
            result = soup.find('a', class_='result__url')
            if result:
                url_source = result.get('href', '')
                snippet_div = soup.find('a', class_='result__snippet')
                snippet = snippet_div.text if snippet_div else search_target
                title = result.text.strip() if result.text else url_source
                
                # Try fetching the actual url text for REAL indexing (Volatile Indexing)
                try:
                    page_req = urllib.request.Request(url_source, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
                    with urllib.request.urlopen(page_req, timeout=2) as page_obj:
                        page_html = page_obj.read().decode('utf-8', errors='ignore')
                        page_soup = BeautifulSoup(page_html, 'html.parser')
                        # Scrape raw text
                        snippet = ' '.join(page_soup.stripped_strings[:500]) # First 500 words
                except:
                    pass
                
                doc_id = f"web_{uuid.uuid4().hex[:8]}"
                VECTOR_STORE.add_document(
                    doc_id=doc_id,
                    text=snippet,
                    metadata={"title": title, "author": "Web Source", "filename": url_source, "type": "Internet Source"}
                )
                
                match_val = f"{url_source}|||Internet Source"
                res = (True, match_val)
                WEB_CACHE[search_target] = res 
                if is_cited: match_val += " (Cited)"
                return (True, match_val)
    except Exception as e:
        pass
"""

# replace the wikipedia try-except
pattern = r"# 3. Global Search\s+try:.*?(?=\n\s+res = \(False, None\))"
text = re.sub(pattern, new_search.strip(), text, flags=re.DOTALL)

with open('backend/python-engine/app/plagiarism_scanner.py', 'w') as f:
    f.write(text)
