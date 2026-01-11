from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List
import json
import os
import traceback
from datetime import datetime
import tempfile
import subprocess
import sys

# Import db module using an absolute or relative import depending on how the app is started.
try:
    # When running as package (uvicorn from repo root: backend.app:app)
    from backend import db
except Exception:
    # When running from the backend directory (python -m uvicorn app:app)
    try:
        from . import db
    except Exception:
        # Last-resort fallback: plain import
        import db


app = FastAPI(title="Medical Diagnosis Assistant API")

# Initialize persistent store (SQLite) and load state
db.init_db()
diagnosis_state = db.get_state()


def _log_exception(exc: Exception, context: str = ""):
    try:
        log_path = os.path.join(os.path.dirname(__file__), "reset_error.log")
        with open(log_path, "a", encoding="utf-8") as f:
            f.write("--- %s ERROR [%s] ---\n" % (context, datetime.utcnow().isoformat()))
            traceback.print_exc(file=f)
            f.write("\n")
    except Exception:
        # best-effort logging only
        pass

# Allow frontend to connect (development convenience).
# NOTE: In production replace this with a specific origin whitelist.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
    allow_credentials=True,
)

# State management
# Note: diagnosis_state is persisted in backend/diagnosis.db; changes are saved on each update.

@app.get("/")
def read_root():
    return {"message": "Medical Diagnosis Assistant API is running!"}


@app.get("/health")
def health_check():
    """Simple health endpoint used by the frontend to detect backend availability."""
    from datetime import datetime
    return {"status": "ok", "time": datetime.utcnow().isoformat() + "Z"}

@app.get("/available-symptoms")
def get_symptoms():
    return {
        "categories": [
            "respiratory",
            "cardiovascular",
            "neurological",
            "gastrointestinal",
            "musculoskeletal",
            "dermatological",
            "endocrine",
            "psychiatric",
            "ear_nose_throat",
            "genitourinary",
        ],
        "severity_levels": ["mild", "moderate", "severe"],
        "temporal_patterns": ["acute", "subacute", "chronic"],
        "risk_factors": ["smoking", "diabetes", "hypertension", "obesity", "family_history"]
    }

class SymptomInput(BaseModel):
    symptom: str
    severity: str
    duration: str
    risk_factors: List[str]
    age_group: str

@app.post("/submit-symptom")
def submit_symptom(input: SymptomInput):
    # Constrain response to 120 characters
    response_text = f"Added {input.symptom}. Considering possible conditions based on {input.severity} severity."
    
    # Truncate to 120 characters if needed
    if len(response_text) > 120:
        response_text = response_text[:117] + "..."
    
    # Update state
    diagnosis_state["symptoms"].append(input.dict())
    
    # Simple differential diagnosis logic
    if input.symptom == "respiratory":
        diagnosis_state["differential"] = ["Bronchitis", "Pneumonia", "COVID-19"]
    elif input.symptom == "cardiovascular":
        diagnosis_state["differential"] = ["Angina", "Arrhythmia", "Heart Failure"]
    else:
        diagnosis_state["differential"] = ["Further evaluation needed"]
    
    # Adjust confidence
    if len(diagnosis_state["symptoms"]) > 3:
        diagnosis_state["confidence"] = max(0.3, 0.7 - (len(diagnosis_state["symptoms"]) - 3) * 0.1)
    
    # Persist updated state
    try:
        db.save_state(diagnosis_state)
    except Exception as e:
        _log_exception(e, context="submit_symptom")

    return {
        "response": response_text,
        "confidence": diagnosis_state["confidence"],
        "differential": diagnosis_state["differential"],
        "character_count": len(response_text)
    }


@app.get("/debug/submit")
def debug_submit(symptom: str, severity: str = "moderate", duration: str = "acute", age_group: str = "adult"):
    """Development-only helper: simulate submitting a symptom via GET query parameters.
    This calls the same logic as POST /submit-symptom and is intended for local testing only.
    """
    # Create a SymptomInput and delegate to the existing submit endpoint logic
    input = SymptomInput(symptom=symptom, severity=severity, duration=duration, risk_factors=[], age_group=age_group)
    return submit_symptom(input)

@app.get("/state")
def get_state():
    # Return a safe copy of the in-memory state.
    # If there are no symptoms, do not expose any differential suggestions.
    safe = {
        "symptoms": list(diagnosis_state.get("symptoms", [])),
        "confidence": diagnosis_state.get("confidence", 0.7),
        "differential": list(diagnosis_state.get("differential", []))
    }
    if not safe["symptoms"]:
        safe["differential"] = []
    return safe

@app.post("/correct")
def correct_input():
    """Handle user corrections"""
    if diagnosis_state["symptoms"]:
        diagnosis_state["symptoms"].pop()  # Remove last symptom
        diagnosis_state["confidence"] = min(1.0, diagnosis_state["confidence"] + 0.1)
        try:
            db.save_state(diagnosis_state)
        except Exception as e:
            _log_exception(e, context="correct_input")
    # If we've removed the last symptom, clear differential suggestions.
    if not diagnosis_state.get("symptoms"):
        diagnosis_state["differential"] = []
        # persist this cleared differential so subsequent GETs (and restarts) reflect no suggestions
        try:
            db.save_state(diagnosis_state)
        except Exception:
            pass
    response_text = "Last symptom corrected. Confidence increased."
    if len(response_text) > 120:
        response_text = response_text[:117] + "..."
    
    return {
        "response": response_text,
        "confidence": diagnosis_state["confidence"],
        "remaining_symptoms": len(diagnosis_state["symptoms"])
    }


@app.get("/self-check")
def self_check():
    """Run an internal self-check that simulates a submit and a correction without changing persistent state.
    Returns a small report so the frontend or tests can verify behavior without external POSTs.
    """
    import copy

    report = {}
    # health
    from datetime import datetime
    report['health'] = {'status': 'ok', 'time': datetime.utcnow().isoformat() + 'Z'}

    # available symptoms
    report['available'] = get_symptoms()

    # snapshot state
    snapshot = copy.deepcopy(diagnosis_state)

    # simulate submit
    try:
        sample = SymptomInput(symptom='respiratory', severity='moderate', duration='acute', risk_factors=[], age_group='young_adult')
        # call submit logic but avoid persisting permanently
        resp = submit_symptom(sample)
        report['submit_sim'] = resp
    except Exception as e:
        report['submit_sim'] = {'_error': str(e)}

    # simulate correct
    try:
        corr = correct_input()
        report['correct_sim'] = corr
    except Exception as e:
        report['correct_sim'] = {'_error': str(e)}

    # restore original state (in-memory and persisted)
    try:
        diagnosis_state.clear()
        diagnosis_state.update(snapshot)
        try:
            db.save_state(diagnosis_state)
        except Exception:
            pass
    except Exception:
        pass

    return report


@app.post("/reset")
def reset_state():
    """Reset the persistent diagnosis state to the default empty state.
    Development helper to allow starting over from scratch.
    """
    default = {"symptoms": [], "confidence": 0.7, "differential": []}
    # Update in-memory state
    diagnosis_state.clear()
    diagnosis_state.update(default)
    # Wrap entire reset in broad try/except to catch any unexpected fatal errors
    try:
        # Persist asynchronously in a child process to avoid crashing the server if persistence fails
        try:
            # write state to a temp file
            fd, path = tempfile.mkstemp(prefix="reset_state_", suffix=".json", dir=os.path.dirname(__file__))
            os.close(fd)
            with open(path, "w", encoding="utf-8") as f:
                json.dump(diagnosis_state, f)

            # spawn a child python process to persist the state using the same interpreter
            child_script = os.path.join(os.path.dirname(__file__), "persist_state_subprocess.py")
            python_exe = sys.executable or "python"
            # Start the process detached so we don't block; errors will be logged by the child
            subprocess.Popen([python_exe, child_script, path], close_fds=True)
        except Exception as e:
            # If the child couldn't be started, log and return an error
            _log_exception(e, context="reset_state_spawn")
            return {"status": "error", "message": "state reset failed to start persistence", "error": str(e)}

        return {"status": "ok", "message": "state reset (persist scheduled)", "state": diagnosis_state}
    except BaseException as e:
        # Catch BaseException to record even SystemExit/KeyboardInterrupt-like fatal errors
        try:
            _log_exception(e, context="reset_state_unhandled")
        except Exception:
            pass
        return {"status": "error", "message": "internal error during reset", "error": str(e)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)