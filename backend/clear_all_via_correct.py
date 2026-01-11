import urllib.request, urllib.error, json, time

BASE='http://localhost:8000'

def get_state():
    try:
        data = urllib.request.urlopen(BASE + '/state', timeout=5).read().decode()
        return json.loads(data)
    except Exception as e:
        print('get_state error', e)
        return None

def correct():
    try:
        req = urllib.request.Request(BASE + '/correct', data=b'{}', method='POST')
        res = urllib.request.urlopen(req, timeout=5)
        return json.loads(res.read().decode())
    except urllib.error.HTTPError as e:
        print('HTTPError', e.read().decode())
        return None
    except Exception as e:
        print('correct error', e)
        return None

if __name__=='__main__':
    st = get_state()
    if st is None:
        print('Unable to fetch state; aborting')
        raise SystemExit(1)
    n = len(st.get('symptoms', []))
    print('Current symptom count:', n)
    attempts = 0
    while n > 0 and attempts < 200:
        print('Calling /correct...')
        r = correct()
        print('->', r)
        time.sleep(0.2)
        st = get_state()
        if st is None:
            print('state fetch failed; aborting')
            break
        n = len(st.get('symptoms', []))
        print('Remaining:', n)
        attempts += 1
    if n == 0:
        print('Cleared all symptoms')
    else:
        print('Failed to clear all after', attempts, 'attempts')
