import sqlite3, json, sys
try:
    conn = sqlite3.connect('diagnosis.db')
    cur = conn.cursor()
    cur.execute('SELECT value FROM state WHERE id=1')
    r = cur.fetchone()
    if not r:
        print('BEGIN\nno-row\nEND')
    else:
        print('BEGIN')
        print(r[0])
        print('END')
    conn.close()
except Exception as e:
    print('ERROR', e)
    sys.exit(2)
