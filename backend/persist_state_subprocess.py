import json
import sys
import traceback
import os
from datetime import datetime

def _log(msg):
    try:
        log_path = os.path.join(os.path.dirname(__file__), "reset_error.log")
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(f"[{datetime.utcnow().isoformat()}] {msg}\n")
    except Exception:
        pass


def main():
    if len(sys.argv) < 2:
        _log("persist_state_subprocess.py: missing state file arg")
        return 2
    state_file = sys.argv[1]
    try:
        with open(state_file, "r", encoding="utf-8") as f:
            state = json.load(f)
    except Exception as e:
        _log(f"Failed to read state file {state_file}: {e}")
        return 3

    try:
        # Persist directly to the SQLite database used by the main app to avoid importing the package
        import sqlite3
        from pathlib import Path
        db_path = Path(__file__).parent / "diagnosis.db"
        conn = sqlite3.connect(db_path)
        c = conn.cursor()
        c.execute('UPDATE state SET data=? WHERE id=1', (json.dumps(state),))
        conn.commit()
        conn.close()
        _log(f"Persisted state from {state_file} to {db_path}")
        # remove the temporary state file now that persistence succeeded
        try:
            os.remove(state_file)
            _log(f"Removed temporary state file {state_file}")
        except Exception:
            _log(f"Failed to remove temporary state file {state_file}")
        return 0
    except Exception:
        _log("Exception while persisting state:")
        _log(traceback.format_exc())
        return 4


if __name__ == '__main__':
    raise SystemExit(main())
