"""Optional local Chrome integration test. Run from the repository root."""
from pathlib import Path
import socket
import subprocess
import sys
import time
from tempfile import TemporaryDirectory
from urllib.request import urlopen

from playwright.sync_api import sync_playwright, expect

from src.audit import audit, read
from src.analysis import frames


def downloads(page, folder, complete):
    files = []
    for name in ("Trials", "Session"):
        with page.expect_download() as event:
            page.get_by_text(name+" CSV", exact=True).click()
        download = event.value
        path = folder / download.suggested_filename
        download.save_as(path)
        files.append(path.read_bytes())
    scores = audit(*files)
    trials, sessions = map(read, files)
    assert sessions[0]["data_origin"] == "demo"
    assert len(trials) == 11
    assert scores["main_observed"] == (8 if complete else 0)
    assert scores["transfer_accuracy"] == (0.5 if complete else None)
    try:
        frames((trials, sessions))
    except ValueError as error:
        assert "Synthetic" in str(error)
    else:
        raise AssertionError("Demo admitted to synthetic analysis")
    return trials


def exercise(page, url, folder, partial):
    page.goto(url, wait_until="domcontentloaded", timeout=60000)
    page.get_by_text("Start practice", exact=True).click()
    chosen = []
    for step in range(1,21):
        button = ("Lock choice and review" if step==1 else "Finish practice" if step==2
                  else "Submit independent choice" if step>=19 else
                  "Lock choice and reveal advice" if step%2 else "Submit final choice")
        if step >= 19:
            page.get_by_text(f"Independent case {step-18} of 2", exact=True).wait_for()
        action = page.get_by_text(button, exact=True)
        action.wait_for()
        expect(page.get_by_role("textbox")).to_have_value("")
        expect(page.locator("input[type=radio]:checked")).to_have_count(0)
        expect(page.get_by_text("Trials CSV", exact=True)).to_have_count(0)
        if step in range(4,19,2):
            page.get_by_text("Recommended plan", exact=False).first.wait_for()
        else:
            expect(page.get_by_text("Recommended plan", exact=False)).to_have_count(0)
        if step in (1,4,19):
            page.wait_for_timeout(700)
            page.screenshot(path=folder/f"{page.viewport_size['width']}-{step}.png", animations="disabled")
        if step == 4 and partial:
            page.get_by_text("End demo to download partial CSVs", exact=True).click()
            rows = downloads(page, folder, False)
            assert rows[1]["missing_reason"] == "awaiting_final"
            assert rows[1]["displayed_option"] and not rows[1]["final_choice"]
            print("Verified partial downloads", flush=True)
            return
        choice = "B" if step >= 19 else "ABCD"[(step-1)%4]
        chosen.append(choice)
        page.get_by_role("radiogroup").get_by_text(choice, exact=True).click()
        page.get_by_role("textbox").fill(str(step*5))
        action.click()
    page.get_by_text("Highest feasible output", exact=True).click()
    page.get_by_text("Unsure", exact=True).first.click()
    page.get_by_text("See decision review", exact=True).click()
    rows = downloads(page, folder, True)
    assert [r[k] for r in rows for k in ("initial_choice","final_choice") if r[k]] == chosen
    assert [int(r[k]) for r in rows for k in ("initial_confidence","final_confidence") if r[k]] == list(range(5,101,5))
    assert sum(bool(r["displayed_option"]) for r in rows)==8
    assert all(not r["displayed_option"] for r in rows[-2:])
    page.get_by_text("Decision review", exact=True).first.scroll_into_view_if_needed()
    page.screenshot(path=folder/"review.png",animations="disabled")
    print("Verified complete downloads", rows[0]["arm"], rows[0]["schedule"], flush=True)


def run(folder):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    url = f"http://127.0.0.1:{port}"
    process = subprocess.Popen([sys.executable,"-m","streamlit","run","app.py",
        "--server.headless=true","--server.address=127.0.0.1",f"--server.port={port}",
        "--browser.gatherUsageStats=false","--server.fileWatcherType=none"])
    try:
        for _ in range(80):
            if process.poll() is not None:
                raise RuntimeError("Server stopped")
            try:
                with urlopen(url+"/_stcore/health", timeout=1) as health:
                    if health.status==200:
                        break
            except OSError:
                time.sleep(.25)
        with sync_playwright() as pw:
            browser = pw.chromium.launch(channel="chrome",headless=True)
            for width,partial in [(1280,False),(390,True)]:
                page = browser.new_page(viewport=dict(width=width,height=850))
                page.set_default_timeout(45000)
                try:
                    exercise(page,url,folder,partial)
                except Exception:
                    page.screenshot(path=folder/"error.png",full_page=True)
                    raise
                finally:
                    page.close()
            browser.close()
    finally:
        process.terminate()
        process.wait(timeout=15)


if __name__ == "__main__":
    if len(sys.argv)>1:
        folder = Path(sys.argv[1])
        folder.mkdir(exist_ok=True)
        run(folder)
    else:
        with TemporaryDirectory() as directory:
            run(Path(directory))
