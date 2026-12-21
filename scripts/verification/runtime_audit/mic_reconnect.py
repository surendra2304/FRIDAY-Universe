"""Offline privacy check. Requires npm ci here and in FRIDAY/ui, Playwright and Chromium."""
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import expect, sync_playwright


def exercise(page, bundle, case):
    page.set_default_timeout(7000)
    page.route("**/*", lambda r: r.fulfill(content_type="text/html", body="<main></main>"))
    page.goto("http://localhost/")
    page.add_script_tag(path=bundle)
    page.get_by_label("Start a voice call with FRIDAY").click()
    mute = page.get_by_label("Mute the microphone", exact=True)
    unmute = page.get_by_label("Unmute the microphone", exact=True)
    expect(mute).to_be_enabled()
    if case == "unmute_in_flight":
        mute.click()
        expect(unmute).to_be_enabled()
    if case == "failure":
        page.evaluate("""() => {
            rooms[0].localParticipant.setMicrophoneEnabled = async () => { throw Error("mic failed") };
        }""")
        mute.click()
        expect(page.get_by_label("Start a voice call with FRIDAY")).to_be_enabled()
        assert page.evaluate("rooms[0].state") == "disconnected"
        return
    if case.endswith("flight"):
        page.evaluate("""() => {
            rooms[0].localParticipant.setMicrophoneEnabled = () => new Promise(r => window.release = r);
        }""")
        (unmute if case.startswith("unmute") else mute).click()
        expect(page.locator(".voice-mute")).to_be_disabled()
    else:
        mute.click()
        expect(unmute).to_be_enabled()
    page.evaluate("rooms[0].disconnect()")
    if case.endswith("flight"):
        page.evaluate("release()")
    if case == "two_drops":
        page.evaluate("rooms[1].disconnect()")
    expect(unmute).to_be_enabled()
    assert page.evaluate("rooms.length") == (3 if case == "two_drops" else 2)
    assert page.evaluate("rooms.slice(1).every(r => r.mic.length === 0)")
    unmute.click()
    expect(mute).to_be_enabled()
    assert page.evaluate("rooms.at(-1).mic") == [True]


if __name__ == "__main__":
    with TemporaryDirectory() as tmp, sync_playwright() as pw:
        bundle = Path(tmp) / "call.js"
        subprocess.run(["node", Path(__file__).with_name("mic_fixture.cjs"), bundle], check=True)
        browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
        for case in ("muted", "mute_in_flight", "unmute_in_flight", "failure", "two_drops"):
            tab = browser.new_page(service_workers="block")
            exercise(tab, bundle, case)
            tab.close()
            print(case, "passed")
        browser.close()
