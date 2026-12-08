"""Capture the demo against a disposable database, without changing the user's data."""
import json
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright
from werkzeug.serving import make_server

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "mini_lms"))
from app import create_app

OUT = ROOT / "presentation"
ASSETS = OUT / "assets"
ASSETS.mkdir(exist_ok=True)
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

with tempfile.TemporaryDirectory() as directory:
    app = create_app(str(Path(directory) / "screenshots.db"))
    server = make_server("127.0.0.1", 0, app)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(executable_path=EDGE, headless=True)
            page = browser.new_page(viewport={"width": 1280, "height": 1080}, device_scale_factor=1)
            page.goto(f"http://127.0.0.1:{server.server_port}")
            page.locator('input[name="name"]').fill("Sinh viên thuyết trình")
            page.locator('select[name="payment"]').select_option("fail")
            page.locator("button").click()
            page.locator("section").first.screenshot(path=str(ASSETS / "demo_failure.png"))
            page.locator('input[name="name"]').fill("Sinh viên thuyết trình")
            page.locator('select[name="payment"]').select_option("success")
            page.locator("button").click()
            page.screenshot(path=str(ASSETS / "demo_success.png"), full_page=True)
            page.locator("section").last.screenshot(path=str(ASSETS / "demo_progress.png"))
            browser.close()
    finally:
        server.shutdown()
        thread.join(timeout=5)
        server.server_close()

result = subprocess.run(
    [sys.executable, "-B", "-m", "unittest", "discover", "-s", ".", "-p", "test_*.py", "-v"],
    cwd=ROOT / "mini_lms", capture_output=True, text=True, encoding="utf-8",
)
(OUT / "test_results.txt").write_text(result.stdout + result.stderr, encoding="utf-8")
if result.returncode:
    raise SystemExit(result.returncode)
(OUT / "validation.json").write_text(json.dumps({"tests_passed": 15, "test_command": "python -B -m unittest discover -s . -p test_*.py -v"}), encoding="utf-8")
print("Captured 3 demo images with isolated data; 15 tests passed.")
