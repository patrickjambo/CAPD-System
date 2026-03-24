from .vector_store import VECTOR_STORE
import urllib.request, urllib.parse, json, html, re, uuid

GENERIC_BOILERPLATE = [
    "artificial intelligence", "is one of the most", "has become increasingly",
    "in recent years", "it is important to note", "this paper will explore",
    "the purpose of this", "as a result of", "due to the fact that"
]

class CitationDetector:
    @staticmethod
    def is_cited(text: str) -> bool:
        text = text.strip()
        if not text: return False
        
        # 1. Direct quotes
        if (text.startswith('"') and text.endswith('"')) or (text.startswith('“') and text.endswith('”')): 
            return True
            
        # 2. APA/Harvard style: e.g., (Smith, 2026), (Author et al., 2024), (Dept of Ed., 2020)
        if re.search(r'\([A-Z][a-zA-Z\s\.\,\&]+(?:et\s+al\.?)?,?\s*\d{4}[a-z]?(?:\s*:\s*\d+)?\)', text):
            return True
            
        # 3. Numeric bracket footnotes: [1], [15], [3-5], [1, 2]
        if re.search(r'\[\s*\d+(?:\s*(?:,\s*|-)\s*\d+)*\s*\]', text): 
            return True
            
        # 4. Standard superscript-like numbers at the end of a sentence
        if re.search(r'\w+[\.\,\"]\s*\d{1,3}$', text):
            return True
            
        return False

# Volatile Web Cache to prevent spamming web APIs and to save time
WEB_CACHE = {}


def get_domain_category(url: str) -> str:
    lower_url = url.lower()
    
    # Advanced Publications
    publications = [
        'ieee.org', 'springer.com', 'nature.com', 'wiley.com', 
        'sciencedirect.com', 'academic.oup.com', 'jstor.org', 
        'tandfonline.com', 'pubmed', 'researchgate.net', 
        'arxiv.org', 'ncbi.nlm.nih.gov', 'mdpi.com', 
        'frontiersin.org', 'plos.org', 'pnas.org', 'acm.org',
        'scholar.google.com', 'scielo.org', 'hindawi.com',
        'sagepub.com', 'biomedcentral.com', 'cambridge.org',
        'bmj.com', 'iop.org', 'thelancet.com', 'ama-assn.org'
    ]
    
    for pub in publications:
        if pub in lower_url:
            return "Publication"
            
    # Student Papers (Universities & Repositories)
    student_repos = [
        'coursehero.com', 'studocu.com', 'academia.edu', 'core.ac.uk', 
        'chegg.com', 'scribd.com', '.edu', '.ac.uk', '.ac.rw', '.ac.ke',
        'thesis', 'dissertation', 'repository', 'handle.net', '.ac.za',
        'student', 'etd.', 'dspace.', 'eprints.'
    ]
    
    for repo in student_repos:
        if repo in lower_url:
            return "Student Paper"
            
    return "Internet Source"

def strip_tags(html_content):

    text = re.sub('<[^<]+>', ' ', html_content)
    return html.unescape(text)

def check_plagiarism_online(sentence: str):
    lower_s = sentence.lower()
    for boilerplate in GENERIC_BOILERPLATE:
        if lower_s.startswith(boilerplate):
            return False, None
            
    is_cited = CitationDetector.is_cited(sentence)
    
    # 1. First, check standard Vector DB & 7-Gram Windows (Dynamic Turnitin RAG)
    is_match, source_info = VECTOR_STORE.search_sentence(sentence)
    if is_match:
        if is_cited:
            source_info += " (Cited)"
        return True, source_info
        
    # 2. Extract most unique 10-15 words
    cl_words = sentence.replace('●', ' ').replace('?', ' ').split()
    if len(cl_words) < 7:
        return False, None
        
    sorted_words = sorted(cl_words, key=len, reverse=True)
    unique_words = sorted_words[:10]
    search_target = " ".join(cl_words[:12]) if len(cl_words) < 12 else " ".join(cl_words[2:12]) 
    
    if search_target in WEB_CACHE:
        cache_hit = WEB_CACHE[search_target]
        if cache_hit[0] and is_cited:
            return (True, cache_hit[1] + " (Cited)")
        return cache_hit

    # 3. Global Search (Search-as-Service)
    import os
    from bs4 import BeautifulSoup
    SEARCH_API_KEY = os.getenv("SEARCH_API_KEY", "")

    try:
        if SEARCH_API_KEY:
            pass
            
        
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
                            
                        # Use title instead of URL for publications
                        pub_title = first.get('display_name') or first.get('title')
                        if pub_title:
                            clean_url = f'"{pub_title}"'
                        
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
                        
                    pub_title = first_cr.get('title', [])
                    if pub_title and len(pub_title) > 0:
                        clean_url = f'"{pub_title[0]}"'
                        
                    match_val = f"{clean_url}|||Publication"
                    res = (True, match_val)
                    WEB_CACHE[search_target] = res
                    if is_cited: match_val += " (Cited)"
                    return (True, match_val)
        except Exception:
            pass

        # 1st Fallback: DuckDuckGo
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
                clean_url = url_source.replace('https://', '').replace('http://', '').split('/')[0]
                category = get_domain_category(url_source)
                
                if category in ["Publication", "Student Paper"] and title:
                    clean_url = f'"{title}"'
                    
                match_val = f"{clean_url}|||{category}"
                
                VECTOR_STORE.add_document(
                    doc_id=doc_id,
                    text=snippet,
                    metadata={"title": title, "author": category, "filename": url_source, "type": category}
                )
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
                url_source = f"Wikipedia - {title}"
                
                res = (True, f"{url_source}|||Internet Source") # Wikipedia is internet
                WEB_CACHE[search_target] = res
                return res
                
    except Exception as e:
        print("Web Search Error:", e)
        pass
        
    res = (False, None)
    WEB_CACHE[search_target] = res
    return res

# --- NEW WINNOWING ALGORITHM & FINGERPRINTING ---
def clean_text_for_fingerprint(text: str) -> str:
    """Removes spaces, punctuation, and normalizes homoglyphs for hashing."""
    homoglyphs = {
        'ο': 'o', 'о': 'o', 'е': 'e', 'а': 'a', 'р': 'p', 'с': 'c',
        'у': 'y', 'х': 'x', 'і': 'i', 'κ': 'k', 'ν': 'v', 'υ': 'u'
    }
    
    cleaned = ""
    for char in text.lower():
        char = homoglyphs.get(char, char)
        if char.isalnum():
            cleaned += char
    return cleaned

def get_kgram_hashes(text: str, k: int = 5) -> list:
    cleaned = clean_text_for_fingerprint(text)
    return [hash(cleaned[i:i+k]) for i in range(len(cleaned) - k + 1)]

def winnow(hashes: list, window_size: int = 4) -> set:
    fingerprints = set()
    if len(hashes) < window_size:
        for h in hashes:
             fingerprints.add(h)
        return fingerprints
        
    for i in range(len(hashes) - window_size + 1):
        window = hashes[i:i+window_size]
        min_val = min(window)
        for j in range(window_size - 1, -1, -1):
            if window[j] == min_val:
                fingerprints.add(min_val)
                break
    return fingerprints

def calculate_jaccard_similarity(fingerprint_a: set, fingerprint_b: set) -> float:
    intersection = fingerprint_a.intersection(fingerprint_b)
    union = fingerprint_a.union(fingerprint_b)
    if not union:
        return 0.0
    return len(intersection) / len(union)
