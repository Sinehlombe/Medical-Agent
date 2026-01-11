import json, urllib.request, sys

url = 'http://localhost:8000/reset'
req = urllib.request.Request(url, data=b'{}', headers={'Content-Type': 'application/json'})
try:
    res = urllib.request.urlopen(req, timeout=5)
    print(res.read().decode())
except Exception as e:
    print('ERROR', repr(e))
    sys.exit(1)
