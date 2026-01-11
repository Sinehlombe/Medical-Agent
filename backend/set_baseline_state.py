import sqlite3, json, sys
from pathlib import Path
DB = Path(__file__).parent / 'diagnosis.db'
try:
    conn = sqlite3.connect(str(DB))
    cur = conn.cursor()
    cur.execute('SELECT data FROM state WHERE id=1')
    row = cur.fetchone()
    if not row:
        print('no state row found')
        sys.exit(1)
    state = json.loads(row[0])
    state['confidence'] = 0.7
    # optional: clear differential on reset
    state['differential'] = []
    cur.execute('UPDATE state SET data=? WHERE id=1', (json.dumps(state),))
    conn.commit()
    conn.close()
    print('wrote baseline state')
except Exception as e:
    print('ERROR', e)
    sys.exit(2)
