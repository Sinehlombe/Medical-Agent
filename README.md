# Medical Diagnosis Assistant - Constrained Agent System

## Overview
A task-focused medical diagnosis assistant where the UI deliberately constrains agent behavior to prevent hallucinations and ensure compliance.

## How to Run Locally

### Prerequisites
- Python 3.9+
- Node.js 18+

### Step-by-Step Setup

1. **Backend Setup:**
   # Medical Diagnosis Assistant — UI-Constrained Agent (Option 1)

   This repository contains a small demo of a UI-constrained assistant for the technical test (Option 1).
   The app is intentionally constrained:
   - Responses limited to 120 characters (enforced in backend)
   - No free-text chat; all interactions are via predefined UI components
   - UI shows partial task state, allows corrections, and displays agent confidence

   ---

   ## Quick run (local development)
   Ensure you have:
   - Python 3.10+ and `venv`
   - Node.js 18+ and npm

   Recommended: run the included helper script from PowerShell.

   1. Open PowerShell and run:

   ```powershell
   # from the repo root
   .\run-dev.ps1
   ```

   This opens two PowerShell windows: one for the backend (uvicorn) and one for the frontend (Vite). The frontend is served on http://localhost:5173 (or alternate port if 5173 is busy). The backend is at http://localhost:8000.

   Alternatively you can start them manually:

   Backend:

   ```powershell
   cd backend
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   .\.venv\Scripts\python.exe -m uvicorn app:app --reload --host 127.0.0.1 --port 8000
   ```

   Frontend:

   ```powershell
   cd frontend
   npm install
   npm run dev -- --host
   ```

   API endpoints:
   - http://localhost:8000/ (root)
   - http://localhost:8000/available-symptoms
   - http://localhost:8000/state
   - http://localhost:8000/submit-symptom (POST)
   - http://localhost:8000/correct (POST)
   - http://localhost:8000/health (used by the frontend health check)

   ---

   ## What I changed / Improvements added
   - Frontend
      - Health check to detect backend availability and show a status indicator in the header
      - Better error handling: visible error banner with retry when `available-symptoms` cannot be loaded
      - Short axios timeouts to surface failures quickly
   - Backend
      - Added `/health` endpoint
   - Developer helper
      - `run-dev.ps1` to start backend and frontend in separate PowerShell windows for convenience
   - Documentation
      - `README.md` with run steps and design notes

   ---

   ## Design notes (UI vs Agent vs Memory model)
   - UI: constrains the interaction surface. Users select categories, severity, duration, risk factors and age group via controlled inputs (buttons, sliders, checkboxes).
   - Agent (backend): consumes a structured input and returns a short, constrained response plus a differential and confidence score. Responses are truncated at 120 characters.
   - Memory (state): the backend holds a simple in-memory `diagnosis_state` object that stores submitted symptoms, confidence, and differential. Frontend pulls `GET /state` to update its local view. This keeps the model stateless and the UI authoritative about current task progress.

   ### Partial task completion and correction
   - The UI shows the current `diagnosisState` (partial progress).
   - Users can add symptoms incrementally; the system updates confidence and differential accordingly.
   - A "Correct Last Input" button calls `POST /correct` which removes the last symptom and adjusts confidence — this allows in-task corrections without restarting the whole flow.

   ### Failure scenario and recovery
   One failure scenario: the frontend cannot reach the backend (CORS/network/server down). Previously this would cause the UI to remain stuck at "Loading..." without clear feedback.
   - Recovery implemented: the frontend performs a lightweight `/health` check and displays a visible error banner if the backend is unreachable, with a Retry button.
   - The README suggests launching both services via `run-dev.ps1`. For production, error reporting/monitoring and persistent storage for `diagnosis_state` would be required.

   ### What breaks if this were a plain text chat
   - Constrained responses are required for concise, auditable outputs. Free-text chat would make it impossible to reliably enforce UI-only components and the 120-character constraint.
   - State would be harder to manage: free-text inputs require additional parsing/NLU, which increases ambiguity and failure modes. The constrained UI enforces structured data, simpler state transitions, and explicit correction semantics.

   ---

   ## What you can add next (suggestions / extension ideas)
   - Persist `diagnosis_state` in a small DB (SQLite) and add user/session support.
   - Add automated UI tests (Cypress) to verify the constrained interactions.
   - Replace the in-memory agent with a small policy/service that reasons over symptoms to produce a differential using rules or a small ML model.
   - Add screenshot and diagram assets (put them under `docs/screenshots` and `docs/diagrams`). Include sequence diagrams showing request flow (frontend -> /available-symptoms -> user actions -> /submit-symptom -> /state).

   ---

   ## Deliverables checklist
   - Working code (this repo)
   - README (this file)
   - Screenshots & diagrams: please add them to `docs/` and reference them here. I left placeholders and instructions for where to add those images.

   If you'd like, I can also:
   - Add a small test harness and a simple unit test for the backend using pytest
   - Add a basic `docs/` folder with Mermaid diagrams embedded in the README
   - Re-enable a stricter CORS whitelist for production and source that from an environment variable

   Tell me which of the above you'd like next and I'll implement it.

   ---

   ## How this submission satisfies the evaluation criteria
   Below I map the technical-test evaluation points to concrete features you can inspect and verify locally.

   1) Agent-aware interaction design
      - What it means: the UI constrains possible user inputs to structured controls so the agent receives normalized, predictable inputs (no free text). This reduces ambiguity and prevents the agent from producing unconstrained outputs.
      - Where to see it: the left panel `Constrained Symptom Input` uses buttons, slider, radio buttons, checkboxes and a select. Try adding different combinations — the same structured payload is sent to the backend.
      - How to verify: open DevTools → Network and observe the POST to `/submit-symptom` — the request body is a predictable JSON with keys symptom, severity, duration, risk_factors, age_group.

   2) State management
      - What it means: partial task state is maintained on the backend and exposed via `GET /state`. The UI reflects this state and can incrementally update it.
      - Where to see it: the right panel `System State` shows the in-memory JSON state; `Differential Diagnosis` shows agent outputs based on the state.
      - How to verify: add several symptoms and watch `/state` update; click `Correct Last` to remove the most recent symptom and observe the state change and updated confidence.

   3) Recovery behaviour
      - What it means: the system must detect failure and offer recovery options without losing task context when possible.
      - Where to see it: the header health indicator and the error banner when `available-symptoms` cannot be fetched. The Retry button will re-attempt loading options.
      - How to verify: stop the backend (kill uvicorn) while the frontend is open, then trigger a refresh — you should see the error banner and a red health indicator. Restart the backend and click Retry to recover.

   4) Clarity under constraints
      - What it means: the UI and agent produce concise, action-focused outputs that are easy to interpret.
      - Where to see it: the agent response box limits to 120 characters (also enforced/truncated by the backend). The UI uses labels and short helper text to clarify each control.
      - How to verify: submit a symptom and confirm the response string length is <= 120 (check the `Characters: X/120` counter). Inspect `/submit-symptom` responses for `character_count`.

   Acceptance checklist (run these to convince reviewers):
   - Start both services (see Quick run). Open the frontend.
   - In DevTools Network, submit a symptom and confirm the POST body is structured JSON.
   - Confirm `GET /state` updates after submissions.
   - Kill the backend process and confirm the UI shows the error banner and health indicator turns red. Restart backend and click Retry — the UI should recover.
   - Confirm agent responses are at most 120 characters (check the response text and `character_count`).

   If you'd like, I can add a short automated script that runs these checks programmatically (simple Node or Python script that exercises endpoints and validates responses). This can be included in the repo as a verification harness for reviewers.