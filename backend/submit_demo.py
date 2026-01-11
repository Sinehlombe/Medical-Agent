import json, urllib.request, sys
url='http://localhost:8000/submit-symptom'
payload={
  'symptom':'respiratory','severity':'moderate','duration':'acute','risk_factors':[],'age_group':'young_adult'
}
req=urllib.request.Request(url, data=json.dumps(payload).encode(), headers={'Content-Type': 'application/json'})
try:
    res=urllib.request.urlopen(req, timeout=5)
    print(res.read().decode())
except Exception as e:
    print('ERROR', repr(e))
    sys.exit(1)
