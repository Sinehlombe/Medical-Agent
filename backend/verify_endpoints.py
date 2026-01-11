from starlette.testclient import TestClient
import importlib.util
from pathlib import Path

# Load the backend.app module by file path to avoid package import issues
app_path = Path(__file__).parent / "app.py"
spec = importlib.util.spec_from_file_location("backend_app", str(app_path))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
app = getattr(mod, "app")

def main():
    # Call the endpoint functions directly from the imported module to avoid needing a running ASGI server.
    print('Calling get_state() initially...')
    try:
        s0 = mod.get_state()
        print('initial state:', s0)
    except Exception as e:
        print('get_state() error:', e)

    print('\nCalling debug_submit(...)')
    try:
        resp = mod.debug_submit(symptom='respiratory', severity='moderate', duration='acute', age_group='adult')
        print('debug_submit response:', resp)
    except Exception as e:
        print('debug_submit error:', e)

    print('\nCalling reset_state()')
    try:
        r = mod.reset_state()
        print('reset_state response:', r)
    except Exception as e:
        print('reset_state error:', e)

    print('\nCalling get_state() after reset...')
    try:
        s1 = mod.get_state()
        print('state after reset:', s1)
    except Exception as e:
        print('get_state() error:', e)


if __name__ == '__main__':
    main()
