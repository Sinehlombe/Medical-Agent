import json
try:
    from backend import app
except Exception:
    import app
    app = app

try:
    if hasattr(app, 'self_check'):
        out = app.self_check()
        print(json.dumps(out, indent=2))
    else:
        print(json.dumps({'error':'self_check not found in app module'}))
except Exception as e:
    import traceback
    print(json.dumps({'error': str(e), 'trace': traceback.format_exc()}))
