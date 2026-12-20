"""Offline browser check. Run with Python Playwright, Pillow and Chromium on PATH."""
import ast
import hashlib
import io
import shutil
from pathlib import Path
from urllib.parse import urlsplit

from PIL import Image
from playwright.sync_api import expect, sync_playwright


def verify(width, height):
    tree = ast.parse((Path(__file__).resolve().parents[1] / "app/main.py").read_text())
    html, = [node.value for node in ast.walk(tree) if isinstance(node, ast.Constant)
             and isinstance(node.value, str) and "<script>" in node.value]
    video = b"offline dummy render"
    buf = io.BytesIO()
    Image.new("RGB", (36, 64), "gold").save(buf, format="PNG")
    cover = buf.getvalue()
    requests, unexpected = [], []
    job = dict(id=11, render_job_id=7, status="pending_approval", title="Offline fixture",
               tags=[], review_revision="a"*64, production_qa={"status": "review"})

    def intercept(route):
        req = route.request
        url = urlsplit(req.url)
        if url.netloc == "localhost":
            if url.path == "/":
                return route.fulfill(content_type="text/html", body=html)
            if url.path == "/ready":
                return route.fulfill(json={"status": "fixture"})
            if url.path == "/api/render":
                return route.fulfill(json=[])
            if url.path == "/api/publish":
                return route.fulfill(json=[job])
            if url.path == "/api/render/7/download":
                return route.fulfill(content_type="video/mp4", body=video)
            if url.path == "/api/publish/11/cover" and job["has_cover"]:
                if mode == "missing":
                    return route.fulfill(status=404, body="missing")
                return route.fulfill(content_type="image/png", body=b"invalid" if mode == "corrupt" else cover)
            if url.path == "/api/publish/11/execute" and req.method == "POST":
                requests.append(req.post_data_json)
                return route.fulfill(status=202, json={"status": "fixture"})
        unexpected.append(req.url)
        route.abort()

    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
        context = browser.new_context(viewport={"width": width, "height": height}, service_workers="block", accept_downloads=True)
        context.route("**/*", intercept)
        page = context.new_page()
        page.on("dialog", lambda d: d.accept("fixture") if d.type == "prompt" else d.accept())
        page.on("pageerror", lambda error: unexpected.append(str(error)))
        page.goto("http://localhost/")
        card = page.locator("#jobTables .card")
        check = card.get_by_role("checkbox")
        submit = card.get_by_role("button", name="Approve upload job 11")
        download = card.get_by_text("Download MP4 for review", exact=False)
        for mode in ("missing", "corrupt", "valid", "none"):
            before = len(requests)
            job["has_cover"] = mode != "none"
            page.evaluate("refreshJobs()")
            expect(check).to_be_disabled()
            expect(submit).to_be_disabled()
            card.locator("summary").first.click()
            with page.expect_download():
                download.click()
            expect(download).to_be_enabled()
            expect(check).to_be_disabled()
            card.locator("summary").last.click()
            if mode in ("missing", "corrupt"):
                expect(card.locator("img")).to_be_hidden()
                expect(check).to_be_disabled()
                expect(submit).to_be_disabled()
                assert len(requests) == before
                continue
            if mode == "valid":
                expect(card.locator("img")).to_be_visible()
                assert card.locator("img").evaluate("img => img.naturalWidth") == 36
            check.check()
            expect(submit).to_be_enabled()
            # A new download must reset the prior acknowledgement.
            with page.expect_download():
                download.click()
            expect(download).to_be_enabled()
            expect(check).not_to_be_checked()
            expect(submit).to_be_disabled()
            check.check()
            with page.expect_response("**/execute"):
                submit.click()
            expect(check).to_be_disabled()
            assert len(requests) == before + 1
            assert requests[-1] == dict(
                confirm_review=True, review_sha256=hashlib.sha256(video).hexdigest(),
                cover_sha256=hashlib.sha256(cover).hexdigest() if job["has_cover"] else "",
                review_revision=job["review_revision"],
            )
        assert not unexpected, unexpected
        print(browser.version, width, height, "4 cases passed, 2 simulated requests, no external transport")
        context.close()
        browser.close()


if __name__ == "__main__":
    verify(1280, 800)
    verify(390, 844)
