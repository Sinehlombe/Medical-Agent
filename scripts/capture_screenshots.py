"""Headless screenshot capture using Playwright.

This script opens the running frontend (http://localhost:5173 by default),
performs interactions, and writes screenshots to docs/screenshots/.

Prerequisites (run once):
  python -m pip install playwright
  python -m playwright install chromium

Run this script while the backend and frontend are running.

Usage:
  python scripts\capture_screenshots.py
"""
import os
import time
from pathlib import Path

try:
    from playwright.sync_api import sync_playwright
except Exception as e:
    print('Playwright not installed. Install with: python -m pip install playwright')
    print('Then install browsers: python -m playwright install chromium')
    raise

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs' / 'screenshots'
OUT.mkdir(parents=True, exist_ok=True)
URL = os.environ.get('MD_FRONTEND', 'http://localhost:5173')


def save(page, name):
    path = OUT / name
    page.screenshot(path=str(path), full_page=True)
    print('Saved', path)


def run():
    with sync_playwright() as p:
        # Try to use the Playwright-managed browser first; if launching the downloaded
        # binary fails (platform/permission issues), fall back to an installed system
        # Chrome/Chromium executable if available.
        chrome_paths = [
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files\Chromium\Application\chrome.exe",
        ]
        exec_path = None
        for pth in chrome_paths:
            if Path(pth).exists():
                exec_path = str(pth)
                break

        try:
            if exec_path:
                browser = p.chromium.launch(executable_path=exec_path, headless=True)
            else:
                browser = p.chromium.launch(headless=True)
        except Exception as e:
            print('Playwright chromium.launch failed with:', e)
            if exec_path:
                print('Tried system chrome at', exec_path)
            raise
        context = browser.new_context(viewport={'width': 1200, 'height': 900})
        page = context.new_page()
        print('Opening', URL)
        page.goto(URL, timeout=60000)
        # wait for app to load
        page.wait_for_selector('text=MediAssist', timeout=15000)
        time.sleep(0.6)
        save(page, '1-home.png')

        # Add a symptom: click the first symptom button then Add Symptom
        try:
            # click first symptom button in the button-grid
            page.click('.button-grid button', timeout=3000)
            time.sleep(0.2)
            page.click('text=Add Symptom', timeout=3000)
            # wait for response to appear
            page.wait_for_selector('.response-text', timeout=5000)
            time.sleep(0.5)
            save(page, '2-after-add-symptom.png')
        except Exception as e:
            print('Could not add symptom interactively:', e)

        # Correct last
        try:
            page.click('text=↶ Correct Last', timeout=3000)
            time.sleep(0.4)
            save(page, '3-correct-last.png')
        except Exception as e:
            print('Correct Last action failed:', e)

        # Reset All (click Reset All button)
        try:
            # click Reset All footer button
            page.click('text=Reset All', timeout=3000)
            # confirm dialog
            # Playwright handles native confirm via dialog handler
            def on_dialog(dialog):
                print('Dialog message:', dialog.message)
                dialog.accept()

            page.on('dialog', on_dialog)
            time.sleep(1.0)
            save(page, '4-reset-confirm.png')
        except Exception as e:
            print('Reset All action failed (UI may differ):', e)

        browser.close()


if __name__ == '__main__':
    run()
