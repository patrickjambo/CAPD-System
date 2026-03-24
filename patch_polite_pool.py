import re

with open('backend/python-engine/app/plagiarism_scanner.py', 'r') as f:
    text = f.read()

academic_block = """
        # --- FREE ACADEMIC & STUDENT PAPER APIS (OpenAlex & Crossref) ---
        url_query = urllib.parse.quote(search_target)
        polite_email = "capd-admin@example.com" # Polite Pool Identifier
        
        # 1. OpenAlex (Millions of open-access student papers and publications)
        try:
            oa_url = f"https://api.openalex.org/works?search={url_query}&per-page=1&mailto={polite_email}"
            oa_req = urllib.request.Request(oa_url, headers={'User-Agent': f'CAPD-System/3.0 (mailto:{polite_email})'})
            with urllib.request.urlopen(oa_req, timeout=3) as oa_res:
                oa_data = json.loads(oa_res.read().decode('utf-8'))
                oa_results = oa_data.get('results', [])
                if oa_results:
                    first = oa_results[0]
                    if first.get('relevance_score', 0) > 0.5:
                        # 2. DOI Auto-Linker for OpenAlex
                        doi = first.get('doi')
                        if doi:
                            oa_link = doi.replace('https://', '').replace('http://', '')
                        else:
                            oa_link = first.get('primary_location', {}).get('pdf_url') or first.get('id')
                            
                        clean_url = oa_link.replace('https://', '').replace('http://', '').split('/')[0] if oa_link else "openalex.org"
                        if "doi.org" in clean_url and doi:
                            # Preserve the full DOI rather than stripping to just domain
                            clean_url = doi.replace('https://', '')
                            
                        category = get_domain_category(clean_url)
                        if category == "Internet Source":
                            category = "Publication" # Default OpenAlex to Pub if unknown
                            
                        match_val = f"{clean_url}|||{category}"
                        res = (True, match_val)
                        WEB_CACHE[search_target] = res 
                        if is_cited: match_val += " (Cited)"
                        return (True, match_val)
        except Exception:
            pass

        # 2. Crossref API (Global Academic Journals: IEEE, Springer, Nature, Wiley)
        try:
            cr_url = f"https://api.crossref.org/works?query={url_query}&select=URL,title,DOI&rows=1&mailto={polite_email}"
            cr_req = urllib.request.Request(cr_url, headers={'User-Agent': f'CAPD-System/3.0 (mailto:{polite_email})'})
            with urllib.request.urlopen(cr_req, timeout=3) as cr_res:
                cr_data = json.loads(cr_res.read().decode('utf-8'))
                cr_items = cr_data.get('message', {}).get('items', [])
                if cr_items:
                    first_cr = cr_items[0]
                    # 2. DOI Auto-Linker for Crossref
                    doi = first_cr.get('DOI', '')
                    if doi:
                        clean_url = f"doi.org/{doi}"
                    else:
                        cr_link = first_cr.get('URL', '')
                        clean_url = cr_link.replace('https://', '').replace('http://', '').split('/')[0] if cr_link else "crossref.org"
                        
                    match_val = f"{clean_url}|||Publication"
                    res = (True, match_val)
                    WEB_CACHE[search_target] = res
                    if is_cited: match_val += " (Cited)"
                    return (True, match_val)
        except Exception:
            pass

        # 1st Fallback: DuckDuckGo
"""

text = re.sub(
    r"# --- FREE ACADEMIC & STUDENT PAPER APIS \(OpenAlex & Crossref\) ---.*?(?=# 1st Fallback: DuckDuckGo)",
    academic_block,
    text,
    flags=re.DOTALL
)

with open('backend/python-engine/app/plagiarism_scanner.py', 'w') as f:
    f.write(text)

