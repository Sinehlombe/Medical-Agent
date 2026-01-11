## Interaction diagrams (Mermaid)

Below are lightweight Mermaid sequence diagrams that describe the main interactions in the constrained UI flow.

```mermaid
sequenceDiagram
    participant UI as Frontend (Vite React)
    participant API as Backend (FastAPI)
    participant DB as Persistence (SQLite)

    UI->>API: GET /available-symptoms
    API-->>UI: JSON (categories, risk_factors, temporal_patterns)

    UI->>UI: User selects inputs (buttons, slider, checkboxes)
    UI->>API: POST /submit-symptom {symptom,severity,duration,risk_factors,age_group}
    API->>API: Validate + build constrained response (<=120 chars)
    API->>DB: save_state(state)
    API-->>UI: {response, confidence, differential, character_count}

    UI->>API: POST /correct
    API->>DB: save_state(state without last symptom)
    API-->>UI: {response, confidence, remaining_symptoms}

    UI->>API: POST /reset
    API-->>UI: {status: ok, message: 'persist scheduled'}
    API->>DB: (child subprocess persists cleared state)

    %% Notes
    Note over UI,API: Agent outputs are constrained server-side and only shown via UI components.
```

Add screenshots as PNGs under `docs/screenshots/` and reference them here. Example placements:

- `docs/screenshots/1-home.png` — main app view showing input panel and agent response
- `docs/screenshots/2-after-add-symptom.png` — UI after adding 1–2 symptoms and confidence meter
- `docs/screenshots/3-reset-confirm.png` — reset confirmation and cleared state

If you want, I can produce sample screenshots from a running instance and add them here.
