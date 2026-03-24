import urllib.request, urllib.parse

search_target = "The quick brown fox jumps over the lazy dog"
url = "https://lite.duckduckgo.com/lite/"
data = urllib.parse.urlencode({'q': search_target}).encode('ascii')
req = urllib.request.Request(
    url, 
    data=data, 
    headers={'User-Agent': 'Mozilla/5.0'}
)
with urllib.request.urlopen(req, timeout=5) as response:
    html = response.read().decode('utf-8', errors='ignore')
    with open('test.html', 'w') as f:
        f.write(html)
print("Saved to test.html")
