# Screenshots for submission

Place UI screenshots for review in this folder. Recommended files (PNG):

- `1-home.png` — main application screen showing input controls and response box.
- `2-after-add-symptom.png` — after adding one or more symptoms (shows differential + confidence meter).
- `3-correct-last.png` — UI after pressing "Correct Last" and state changes.
- `4-reset-confirm.png` — UI showing cleared state after reset.

How to capture (Windows PowerShell + Chromium/Edge):

1. Start backend and frontend (see repo README).
2. Open the app at http://localhost:5173.
3. Use the built-in devtools or OS-level screen capture. Example PowerShell command (Chromium must be open and focused):

```powershell
# Use Snipping Tool or PrintScreen and paste into Paint. This repo intentionally avoids automated screenshot tooling for visual fidelity.
```

Or use a headless capture tool if you prefer (puppeteer/playwright) and save to these filenames.

After placing images here, update `docs/diagrams.md` and `README.md` to reference them.
