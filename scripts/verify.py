#!/usr/bin/env python3
"""Simple verification harness for the technical-test acceptance checklist.

Usage: python scripts/verify.py
Runs a few checks against http://localhost:8000 to validate behavior.
"""
import json
import sys
import time
from urllib import request, error

BASE = 'http://localhost:8000'

def get(path):
    try:
        with request.urlopen(BASE + path, timeout=5) as r:
            return json.load(r)
    except error.URLError as e:
        print('ERROR: request failed', e)
        return None

def post(path, payload):
    data = json.dumps(payload).encode('utf-8')
    req = request.Request(BASE + path, data=data, headers={'Content-Type': 'application/json'})
    try:
        with request.urlopen(req, timeout=5) as r:
            return json.load(r)
    except error.URLError as e:
        print('ERROR: post failed', e)
        return None

def fail(msg):
    print('FAIL:', msg)
    sys.exit(2)

def main():
    print('1) Checking /health')
    h = get('/health')
    if not h or h.get('status') != 'ok':
        fail('health check failed')
    print('  OK:', h)

    print('2) Checking /available-symptoms length')
    s = get('/available-symptoms')
    if not s or not s.get('categories') or len(s.get('categories')) < 10:
        fail('available-symptoms missing or less than 10 categories')
    print('  OK: categories=', len(s.get('categories')))

    print('3) Submit symptom and verify response length <= 120')
    payload = {
        'symptom': s.get('categories')[0],
        'severity': 'moderate',
        'duration': 'acute',
        'risk_factors': [],
        'age_group': 'young_adult'
    }
    r = post('/submit-symptom', payload)
    if not r:
        fail('submit-symptom POST failed')
    if r.get('character_count', 9999) > 120:
        fail('response exceeded 120 chars')
    print('  OK: character_count=', r.get('character_count'))

    print('4) Verify /state updated')
    st = get('/state')
    if not st or not st.get('symptoms'):
        fail('state did not update with submitted symptom')
    before = len(st.get('symptoms'))
    print('  OK: symptoms in state=', before)

    print('5) Correct last input and verify state decreased')
    c = post('/correct', {})
    time.sleep(0.5)
    st2 = get('/state')
    after = len(st2.get('symptoms')) if st2 else -1
    if after != before - 1:
        fail('correct did not remove last symptom')
    print('  OK: symptoms after correction=', after)

    print('\nAll checks passed.')

if __name__ == '__main__':
    main()
