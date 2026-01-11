import urllib.request, json, sys
url='http://localhost:8000/openapi.json'
try:
    data = urllib.request.urlopen(url, timeout=5).read().decode()
except Exception as e:
    print('ERROR', repr(e))
    sys.exit(1)
try:
    o=json.loads(data)
    print('paths:', list(o.get('paths',{}).keys()))
except Exception as e:
    print('PARSE ERROR', repr(e))
    print(data[:1000])
    sys.exit(2)
