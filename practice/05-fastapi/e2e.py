from pathlib import Path
from tempfile import TemporaryDirectory
import os, socket, threading, time
from playwright.sync_api import sync_playwright, expect
import uvicorn
from main import create_app

with TemporaryDirectory() as tmp, socket.socket() as sock:
    sock.bind(("127.0.0.1", 0))
    url = "http://127.0.0.1:" + str(sock.getsockname()[1])
    app = create_app(Path(tmp) / "isolated.db")
    server = uvicorn.Server(uvicorn.Config(app, log_level="warning"))
    thread = threading.Thread(target=server.run, kwargs={"sockets":[sock]}, daemon=True)
    thread.start()
    try:
        for _ in range(120):
            if server.started:
                break
            time.sleep(.05)
        if not server.started:
            raise RuntimeError("server did not start")
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=os.getenv("CHROME_BIN") or None)
            page = browser.new_page()
            page.goto(url)
            expect(page.locator("#stock")).to_have_text("可借 2 本")
            for n in (1, 0):
                page.get_by_role("button", name="借一本").click()
                expect(page.locator("#stock")).to_have_text(f"可借 {n} 本")
            page.reload()
            expect(page.locator("#stock")).to_have_text("可借 0 本")
            page.get_by_role("button").click()
            expect(page.locator("output")).to_have_text("库存不足")
            browser.close()
            print("2 -> 1 -> 0 -> reload -> 409 UI OK")
    finally:
        server.should_exit = True
        thread.join(timeout=8)
