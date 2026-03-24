import urllib.request, urllib.parse, json

search_target = "optimization of deep learning architectures in embedded robotics"
query = urllib.parse.quote(search_target)
url = f"https://api.crossref.org/works?query={query}&select=URL,title,author&rows=1"
req = urllib.request.Request(url, headers={'User-Agent': 'mailto:test@example.com'})
try:
    with urllib.request.urlopen(req, timeout=5) as response:
        data = json.loads(response.read().decode('utf-8'))
        items = data.get('message', {}).get('items', [])
        if items:
            first = items[0]
            print("Title:", first.get('title'))
            print("URL:", first.get('URL'))
        else:
            print("No hits")
except Exception as e:
    print("Error:", e)
