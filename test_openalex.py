import urllib.request, urllib.parse, json

search_target = "optimization of deep learning architectures in embedded robotics"
query = urllib.parse.quote(search_target)
url = f"https://api.openalex.org/works?search={query}&per-page=1"
req = urllib.request.Request(url, headers={'User-Agent': 'mailto:test@example.com'})
try:
    with urllib.request.urlopen(req, timeout=5) as response:
        data = json.loads(response.read().decode('utf-8'))
        results = data.get('results', [])
        if results:
            first = results[0]
            print("Title:", first.get('title'))
            print("DOI:", first.get('doi'))
            print("Open Access:", first.get('open_access', {}).get('is_oa'))
            print("URL:", first.get('primary_location', {}).get('pdf_url') or first.get('id'))
        else:
            print("No hits")
except Exception as e:
    print("Error:", e)
