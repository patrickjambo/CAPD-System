import re

with open('backend/python-engine/app/plagiarism_scanner.py', 'r') as f:
    text = f.read()

new_search = """
    # 3. Global Search (Search-as-Service)
    import os
    from bs4 import BeautifulSoup
    SEARCH_API_KEY = os.getenv("SEARCH_API_KEY", "")

    try:
        if SEARCH_API_KEY:
            pass
            
        # 1st Fallback: DuckDuckGo Lite (No 403 blocks)
        url = "https://lite.duckduckgo.com/lite/"
        # Don't use exact quotes, it breaks search if even a single word varies. Use plain string.
        data = urllib.parse.urlencode({'q': search_target}).encode('ascii')
        req = urllib.request.Request(
            url, 
            data=data,
            headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; rv:111.0) Gecko/20100101 Firefox/111.0'}
        )
        with urllib.request.urlopen(req, timeout=4) as response:
            html_content = response.read().decode('utf-8', errors='ignore')
            
            # Find the first real result link using BeautifulSoup
            soup = BeautifulSoup(html_content, 'html.parser')
            result_link = None
            for a in soup.find_all('a'):
                href = a.get('href', '')
                # Skip internal DDG links
                if href.startswith('http') and 'duckduckgo.com' not in href:
                    result_link = a
                    break
                    
            if result_link:
                url_source = result_link.get('href')
                title = result_link.text.strip() or url_source
                
                # Fetch snippet from the target site if possible
                snippet = search_target
                try:
                    page_req = urllib.request.Request(url_source, headers={'User-Agent': 'Mozilla/5.0'})
                    with urllib.request.urlopen(page_req, timeout=2) as page_obj:
                        page_html = page_obj.read().decode('utf-8', errors='ignore')
                        # Scrape raw text
                        page_soup = BeautifulSoup(page_html, 'html.parser')
                        snippet = ' '.join(page_soup.stripped_strings[:300])
                except:
                    pass
                
                doc_id = f"web_{uuid.uuid4().hex[:8]}"
                VECTOR_STORE.add_document(
                    doc_id=doc_id,
                    text=snippet,
                    metadata={"title": title, "author": "Web Source", "filename": url_source, "type": "Internet Source"}
                )
                
                # Format to remove http:// for cleaner display
                clean_url = url_source.replace('https://', '').replace('http://', '').split('/')[0]
                match_val = f"{clean_url}|||Internet Source"
                res = (True, match_val)
                WEB_CACHE[search_target] = res 
                if is_cited: match_val += " (Cited)"
                return (True, match_val)
                
        # 2nd Fallback: Wikipedia search (without strict quotes for leniency)
        query = urllib.parse.quote(search_target)
        wiki_url = f"https://en.wikipedia.org/w/api.php?action=query&list=search&srsearch={query}&format=json&utf8="
        wiki_req = urllib.request.Request(wiki_url, headers={'User-Agent': 'CAPD-System/3.0'})
        with urllib.request.urlopen(wiki_req, timeout=3) as wiki_res:
            data = json.loads(wiki_res.read().decode())
            hits = data.get('query', {}).get('search', [])
            if hits:
                top_hit = hits[0]
                title = top_hit['title']
                snippet = strip_tags(top_hit.get('snippet', ''))
                url_source = f"en.wikipedia.org"
                
                res = (True, f"{url_source}|||Internet Source")
                WEB_CACHE[search_target] = res
                return res
                
    except Exception as e:
        print("Web Search Error:", e)
        pass
"""

pattern = r"# 3\. Global Search.*?(?=\s+res = \(False, None\))"
new_t = re.sub(pattern, new_search.strip(), text, flags=re.DOTALL)

with open('backend/python-engine/app/plagiarism_scanner.py', 'w') as f:
    f.write(new_t)

print("Patched!")
