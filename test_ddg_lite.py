import urllib.request, urllib.parse

search_target = "artificial intelligence is the future of technology advances in deep learning"

try:
    url = "https://lite.duckduckgo.com/lite/"
    query_str = f'"{search_target}"'
    data = urllib.parse.urlencode({'q': query_str}).encode('ascii')
    req = urllib.request.Request(
        url, 
        data=data, 
        headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; rv:111.0) Gecko/20100101 Firefox/111.0'}
    )
    with urllib.request.urlopen(req, timeout=5) as response:
        html = response.read().decode('utf-8', errors='ignore')
        print("Lite length:", len(html))
        print("Blocked?" , "403" in html or "forbidden" in html.lower())
except Exception as e:
    print("DDG Lite Error:", e)

