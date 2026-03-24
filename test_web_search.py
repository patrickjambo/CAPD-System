import urllib.request, urllib.parse
from bs4 import BeautifulSoup
import json

search_target = "artificial intelligence is the future of technology"

# duckduckgo test
try:
    query = urllib.parse.quote(f'"{search_target}"')
    url = f"https://html.duckduckgo.com/html/?q={query}"
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
    with urllib.request.urlopen(req, timeout=4) as response:
        html_content = response.read().decode('utf-8', errors='ignore')
        print("DDG HTML Response length:", len(html_content))
        soup = BeautifulSoup(html_content, 'html.parser')
        result = soup.find('a', class_='result__url')
        print("DDG result:", result)
except Exception as e:
    print("DDG Error:", e)

# wikipedia test
try:
    url = f"https://en.wikipedia.org/w/api.php?action=query&list=search&srsearch={query}&format=json&utf8="
    req = urllib.request.Request(url, headers={'User-Agent': 'CAPD-System/3.0'})
    with urllib.request.urlopen(req, timeout=3) as response:
        data = json.loads(response.read().decode())
        hits = data.get('query', {}).get('search', [])
        print("Wiki hits:", len(hits))
except Exception as e:
    print("Wiki Error:", e)
