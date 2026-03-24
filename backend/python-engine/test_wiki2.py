import urllib.request, urllib.parse, json

def test_wiki2(target):
    query = urllib.parse.quote(f'"{target}"')
    url = f"https://en.wikipedia.org/w/api.php?action=query&list=search&srsearch={query}&format=json"
    req = urllib.request.Request(url, headers={'User-Agent': 'CAPD-System/3.0'})
    print("URL:", url)
    resp = urllib.request.urlopen(req).read().decode()
    data = json.loads(resp)
    print("Hits:", data.get('query', {}).get('search', []))

test_wiki2("Anglo-Irish cricketer and British Army officer.")
