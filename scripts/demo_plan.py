import urllib.request, urllib.error, json, sys
from datetime import datetime

BASE='http://127.0.0.1:8000'

def post(path, payload):
    try:
        data=json.dumps(payload).encode('utf-8')
        req=urllib.request.Request(BASE+path, data=data, headers={'Content-Type':'application/json'})
        with urllib.request.urlopen(req, timeout=5) as r:
            return json.loads(r.read().decode('utf-8'))
    except Exception as e:
        return {'_error': str(e)}

def get(path):
    try:
        with urllib.request.urlopen(BASE+path, timeout=5) as r:
            return json.loads(r.read().decode('utf-8'))
    except Exception as e:
        return {'_error': str(e)}

if __name__=='__main__':
    payload={'symptom':'respiratory','severity':'moderate','duration':'acute','risk_factors':['smoking'],'age_group':'young_adult'}
    submit = post('/submit-symptom', payload)
    state = get('/state')
    # build plan text similar to frontend
    symptoms_summary = 'None'
    if state.get('symptoms'):
        symptoms_summary = '; '.join([f"{s.get('symptom')} ({s.get('severity')}, {s.get('duration')})" for s in state['symptoms']])
    differential = ', '.join(state.get('differential') or []) or 'None'
    conf = int(round((state.get('confidence') or submit.get('confidence') or 0.7) * 100))
    risk_list = []
    if state.get('symptoms'):
        for s in state['symptoms']:
            rf = s.get('risk_factors') or []
            risk_list.extend(rf)
    risk_text = ', '.join([r for r in risk_list if r]) or 'None'
    agent_resp = submit.get('response') or ''

    plan = f"Symptom(s): {symptoms_summary}\nStarted: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\nSeverity/Duration: see above\nRisk factors: {risk_text}\n\nAssistant suggestions: {differential} (confidence: {conf}%)\n\nImmediate actions taken: {agent_resp or 'None'}\n\nRed flags to watch for: severe chest pain, sudden severe shortness of breath, fainting, sudden weakness or speech trouble, severe allergic reaction, uncontrolled bleeding. If present, seek emergency care immediately.\n\nNext step: { 'Consider urgent clinical assessment' if conf >=75 else 'Schedule primary care evaluation' if conf>=40 else 'Monitor and seek care if symptoms persist or worsen'}"

    output = {
        'submit_response': submit,
        'state': state,
        'care_plan': plan
    }
    print(json.dumps(output, indent=2))
