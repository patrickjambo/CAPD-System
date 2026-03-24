import urllib.request, urllib.parse, json

def test_wiki(target):
    query = urllib.parse.quote(target)
    url = f"https://en.wikipedia.org/w/api.php?action=opensearch&search={query}&limit=1&namespace=0&format=json"
    req = urllib.request.Request(url, headers={'User-Agent': 'CAPD-System/3.0'})
    print("URL:", url)
    resp = urllib.request.urlopen(req).read().decode()
    print("Resp:", resp)

test_wiki("(20 March 1866 – 14 July 1938) was an Anglo-Irish")
test_wiki("most prominently in first-class cricket playing county cricket")
