import urllib.request
import urllib.parse
import json

def check_plagiarism_online(sentence: str) -> bool:
    words = sentence.split()
    if len(words) < 10:
        return False
    search_target = " ".join(words[2:14]) if len(words) >= 14 else " ".join(words[:12])
    print(f"DEBUG: Searching for: {search_target}")
    
    try:
        query = urllib.parse.quote(f'"{search_target}"')
        url = f"https://html.duckduckgo.com/html/?q={query}"
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'})
        print(f"DEBUG: URL: {url}")
        with urllib.request.urlopen(req, timeout=5) as response:
            html = response.read().decode('utf-8', errors='ignore')
            print(f"DEBUG: Found snippet? {'class=\"result__snippet\"' in html}")
            if 'class="result__snippet"' in html and "No results." not in html and "dictionary" not in html.lower():
                return True
    except Exception as e:
        print(f"DEBUG: DDG Error: {e}")
        pass
    
    return False

TEST_STRINGS = [
    "Robert Poore (20 March 1866 – 14 July 1938) was an Anglo-Irish cricketer and British Army officer.",
    "He featured most prominently in first-class cricket playing county cricket for Hampshire, where he gained a reputation as a batsman."
]

for s in TEST_STRINGS:
    print(f"Testing: {s}")
    print(check_plagiarism_online(s))

