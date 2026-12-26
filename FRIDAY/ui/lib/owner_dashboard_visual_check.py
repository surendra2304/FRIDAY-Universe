# Standalone Playwright acceptance harness (run from repo root after UI export).
# Uses synthetic fixtures only; no credentials or live device/provider access.
import json, mimetypes
from datetime import datetime, timezone, timedelta
from urllib.parse import urlsplit, unquote
from pathlib import Path
from playwright.sync_api import sync_playwright

export_dir = Path("FRIDAY/ui/out")
files = {str(n.relative_to(export_dir)): n.read_bytes() for n in export_dir.rglob("*") if n.is_file()}
assert "index.html" in files and any(n.endswith(".js") for n in files)
assert len(files) >= 50
names = ["Inference", "Memora", "Stratex", "VyralX", "IntelX", "Futuris", "Forge", "Sentinel", "Cortex"]
now = datetime.now(timezone.utc).isoformat()
metrics = []
out = Path("ui-screenshots")
out.mkdir()
with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=True, args=["--disable-background-networking","--disable-component-update","--disable-sync","--disable-dev-shm-usage","--host-resolver-rules=MAP * ~NOTFOUND"])
    for label, viewport in [("desktop", {"width":1440,"height":900}), ("mobile", {"width":390,"height":844})]:
        context = browser.new_context(viewport=viewport, device_scale_factor=1, is_mobile=label=="mobile", has_touch=label=="mobile", service_workers="block")
        context.add_init_script("localStorage.setItem('friday_prime_key','TEST-KEY-NOT-SECRET'); localStorage.setItem('friday.wakeWord','off')")
        # Network is fully intercepted; fulfill only the exact verified export and
        # synthetic local fixtures. No live owner credentials or requests.
        pending = []
        requests = []
        unexpected = []
        errors = []
        def respond(route):
            url = urlsplit(route.request.url)
            if url.netloc != "friday.invalid":
                unexpected.append(url.netloc)
                route.abort()
                return
            path = unquote(url.path)
            requests.append((route.request.method, path))
            if path == "/api/agents/status":
                body = {"status":"ok","timestamp":now,"agent_count":9,"agents":[{"id":n.lower(),"name":n,"status":"UNKNOWN" if n=="Stratex" else "ONLINE"} for n in names]}
                route.fulfill(json=body)
            elif path == "/api/control/session":
                route.fulfill(json={"token":"fcs1.synthetic.fixture","expires_at":(datetime.now(timezone.utc)+timedelta(minutes=20)).isoformat()})
            elif path == "/api/voice/diagnostics":
                route.fulfill(json={"worker":{"state":"registered","provider":"synthetic"}})
            elif path == "/api/v1/conversation/history":
                route.fulfill(json={"entries":[]})
            elif path == "/api/chat":
                assert route.request.method == "POST"
                pending.append(route)  # intentionally unresolved until owner stops waiting
            elif path.startswith("/api/"):
                route.fulfill(status=404,json={"detail":"unconfigured synthetic endpoint"})
            else:
                name = path.removeprefix("/friday/") if path.startswith("/friday/") else path.lstrip("/")
                if not name or name.endswith("/"): name += "index.html"
                if name not in files and name+"/index.html" in files: name += "/index.html"
                if name not in files:
                    route.fulfill(status=404,body="missing fixture")
                else:
                    content_type = mimetypes.guess_type(name)[0] or "application/octet-stream"
                    route.fulfill(body=files[name], content_type=content_type)
        context.route("**/*",respond)
        page = context.new_page()
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto("https://friday.invalid/friday/",wait_until="domcontentloaded")
        page.get_by_role("heading",name="CONVERSATION",exact=True).wait_for(timeout=15000)
        page.get_by_text("8/9 HEALTHY · 1 UNKNOWN",exact=True).wait_for(timeout=15000)
        page.get_by_role("button",name="Enable / retry wake word",exact=True).wait_for(timeout=15000)
        print("DIAGNOSTIC",label,"body",page.locator("body").inner_text()[:2500],"errors",errors,"blocked",unexpected)
        fleet_expected = page.get_by_text("8/9 HEALTHY · 1 UNKNOWN",exact=True).count() > 0
        page.screenshot(path=str(out / f"{label}-idle.png"),full_page=True,animations="disabled")
        dims=page.evaluate("({scrollWidth:document.documentElement.scrollWidth, clientWidth:document.documentElement.clientWidth, scrollHeight:document.documentElement.scrollHeight})")
        overflow = dims["scrollWidth"] > dims["clientWidth"] + 1
        def wake_visible():
            return page.evaluate("""() => { const core=document.querySelector(".ultron-center"); const wake=core.querySelector(".ultron-chip"); const note=core.querySelector(".ultron-wake-note:last-child"); const chat=document.querySelector(".ultron-chat-panel"); const wr=wake.getBoundingClientRect(), nr=note.getBoundingClientRect(), cr=core.getBoundingClientRect(), ar=chat.getBoundingClientRect(); return wr.bottom <= cr.bottom+1 && nr.bottom <= cr.bottom+1 && nr.bottom <= ar.top+1 && (window.innerWidth < 821 || nr.bottom <= innerHeight); }""")
        wake_idle = wake_visible()
        mock_clutter = "mock" in page.locator("body").inner_text().lower()
        chat_ok=False
        try:
            composer=page.locator("textarea").first
            composer.fill("Synthetic text response")
            page.get_by_role("button",name="Send message",exact=True).click(timeout=8000)
            page.get_by_role("button",name="Stop waiting for reply",exact=True).wait_for(timeout=15000)
            for _ in range(20):
                if pending: break
                page.wait_for_timeout(50)
            assert len(pending)==1, f"expected one intercepted POST, got {len(pending)}; {requests}"
            assert page.get_by_role("button",name="Start a voice call with FRIDAY").count() >= 1
            assert page.get_by_role("button",name="Voice call in progress",exact=False).count() == 0
            assert wake_visible(), "wake controls must fit during text processing"
            composer.fill("Preserve this unsent draft")
            page.screenshot(path=str(out / f"{label}-pending.png"),full_page=True,animations="disabled")
            page.get_by_role("button",name="Stop waiting for reply",exact=True).click()
            page.wait_for_timeout(500)
            assert composer.input_value() == "Preserve this unsent draft", f"draft changed after cancellation: {composer.input_value()!r}"
            assert len(pending)==1, f"Stop waiting dispatched another request: {requests}"
            assert page.get_by_text("Stopped waiting here.",exact=False).count()==1
            page.get_by_role("button",name="Send message",exact=True).wait_for(timeout=15000)
            assert page.get_by_role("button",name="Send message",exact=True).is_enabled()
            page.screenshot(path=str(out / f"{label}-stopped.png"),full_page=True,animations="disabled")
            chat_ok=True
        except Exception as exc:
            print("CHAT CHECK FAILED",label,type(exc).__name__,str(exc)[:800])
            page.screenshot(path=str(out / f"{label}-diagnostic.png"),full_page=True,animations="disabled")
        metrics.append({"viewport":label,"dimensions":dims,"requests":len(requests),"chat_requests":requests.count(("POST","/api/chat")),"external_hosts_blocked":unexpected,"page_errors":errors,"fleet_expected":fleet_expected,"overflow":overflow,"mock_clutter":mock_clutter,"chat_ok":chat_ok,"wake_idle_visible":wake_idle})
        context.close()
    browser.close()
Path("ui-screenshots/metrics.json").write_text(json.dumps(metrics,indent=2))
print(json.dumps(metrics,indent=2))
assert all(m["chat_ok"] and m["fleet_expected"] and not m["overflow"] and not m["mock_clutter"] and m["wake_idle_visible"] and m["chat_requests"] == 1 and not m["page_errors"] and not m["external_hosts_blocked"] for m in metrics), metrics
