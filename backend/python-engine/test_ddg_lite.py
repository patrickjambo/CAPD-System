import urllib.request, urllib.parse

def test_lite():
    query = urllib.parse.quote('"(20 March 1866 – 14 July 1938) was an Anglo-Irish"')
    url = f"https://lite.duckduckgo.com/lite/"
    data = urllib.parse.urlencode({'q': query}).encode('ascii')
    req = urllib.request.Request(url, data=data, headers={'User-Agent': 'Mozilla/5.0'})
    resp = urllib.request.urlopen(req).read().decode('utf-8')
    print("No more results" not in resp and "result-snippet" in resp)

test_lite()
