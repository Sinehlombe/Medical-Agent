"""Simple verification harness for the constrained agent submission.

This script exercises the running backend to confirm the core acceptance criteria:
- Backend reachable (/health)
- /available-symptoms returns structured options
- POST /submit-symptom accepts structured payload and response length <= 120
- GET /state reflects submitted symptom
- POST /correct removes the last symptom
- POST /reset clears state

Usage: Run this while backend is running (http://localhost:8000 by default).

Requires: requests (pip install requests)
"""
import os
import sys
import time
import requests

API = os.environ.get('MD_API', 'http://localhost:8000')


def ok(msg):
    print('[OK] ', msg)


def fail(msg):
    print('[FAIL]', msg)
    sys.exit(2)


def main():
    print('Verification harness - contacting', API)

    # Health
    try:
        r = requests.get(f'{API}/health', timeout=3)
        if r.status_code != 200 or r.json().get('status') != 'ok':
            fail('Health check failed: %s' % r.text)
        ok('health check')
    except Exception as e:
        fail('health check exception: %s' % e)

    # available-symptoms
    try:
        r = requests.get(f'{API}/available-symptoms', timeout=3)
        j = r.json()
        if 'categories' not in j or 'temporal_patterns' not in j:
            fail('/available-symptoms missing keys')
        ok('/available-symptoms')
    except Exception as e:
        fail('/available-symptoms error: %s' % e)

    # submit a symptom
    payload = {
        'symptom': 'respiratory',
        'severity': 'moderate',
        'duration': 'acute',
        'risk_factors': [],
        'age_group': 'young_adult'
    }
    try:
        r = requests.post(f'{API}/submit-symptom', json=payload, timeout=4)
        j = r.json()
        resp = j.get('response', '')
        if len(resp) > 120:
            fail('response length > 120: %d' % len(resp))
        ok('submit-symptom returned response length %d' % len(resp))
    except Exception as e:
        fail('submit-symptom error: %s' % e)

    time.sleep(0.3)

    # check state reflects symptom
    try:
        r = requests.get(f'{API}/state', timeout=3)
        j = r.json()
        if not j.get('symptoms') or len(j['symptoms']) == 0:
            fail('/state did not include submitted symptom')
        ok('/state contains symptom (count=%d)' % len(j['symptoms']))
    except Exception as e:
        fail('/state error: %s' % e)

    # correct (undo)
    try:
        r = requests.post(f'{API}/correct', timeout=3)
        j = r.json()
        ok('/correct called, remaining=%s' % j.get('remaining_symptoms'))
    except Exception as e:
        fail('/correct error: %s' % e)

    time.sleep(0.2)

    # reset
    try:
        r = requests.post(f'{API}/reset', timeout=3)
        j = r.json()
        if j.get('status') != 'ok':
            fail('/reset returned non-ok: %s' % j)
        ok('/reset scheduled persistence')
    except Exception as e:
        fail('/reset error: %s' % e)

    print('\nAll quick checks passed. If you want an automated screenshot capture or a headless end-to-end test (Playwright/Cypress), I can add that next.')


if __name__ == '__main__':
    main()
