import urllib.request, urllib.error, json, sys

BASE='http://127.0.0.1:8000'

def get(path):
    try:
        with urllib.request.urlopen(BASE+path, timeout=5) as r:
            data=r.read().decode('utf-8')
            return json.loads(data)
    except Exception as e:
        return {'_error': str(e)}

def post(path, payload):
    try:
        data=json.dumps(payload).encode('utf-8')
        req=urllib.request.Request(BASE+path, data=data, headers={'Content-Type':'application/json'})
        with urllib.request.urlopen(req, timeout=5) as r:
            return json.loads(r.read().decode('utf-8'))
    except Exception as e:
        return {'_error': str(e)}

if __name__=='__main__':
    out={}
    out['health']=get('/health')
    out['available']=get('/available-symptoms')
    payload={'symptom':'respiratory','severity':'moderate','duration':'acute','risk_factors':['smoking'],'age_group':'young_adult'}
    out['submit']=post('/submit-symptom', payload)
    out['state_after_submit']=get('/state')
    out['correct']=post('/correct', {})
    out['state_after_correct']=get('/state')
    print(json.dumps(out, indent=2))
    sys.exit(0)
