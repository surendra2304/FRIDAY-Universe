"""Offline privacy check. Requires npm ci here and in FRIDAY/ui, Playwright and Chromium."""
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import expect, sync_playwright


def exercise(page, bundle, case):
    page.set_default_timeout(7000)
    page.set_content("<main></main>")
    page.evaluate("window.fetch = async () => ({})")
    page.add_script_tag(path=bundle)
    start = page.get_by_label("Start a voice call with FRIDAY")
    if case == "late_token":
        page.evaluate("""() => {
            window.tokenGate = () => new Promise(resolve => window.release = resolve);
        }""")
    if case in ("pending_acquire", "pending_publish"):
        page.evaluate("""gate => {
            window[gate] = () => new Promise(resolve => window.release = resolve);
        }""", "acquireGate" if case == "pending_acquire" else "publishGate")
    start.click()
    mute = page.get_by_label("Mute the microphone", exact=True)
    unmute = page.get_by_label("Unmute the microphone", exact=True)
    if case in ("pending_acquire", "pending_publish", "pending_unmute", "pending_reconnect"):
        if case == "pending_reconnect":
            expect(mute).to_be_enabled()
            page.evaluate("""() => {
                window.acquireGate = () => new Promise(resolve => window.release = resolve);
                return rooms[0].disconnect();
            }""")
        if case == "pending_unmute":
            mute.click()
            expect(unmute).to_be_enabled()
            page.evaluate("rooms[0].disconnect()")
            page.wait_for_function("rooms[1]?.state === 'connected'")
            page.evaluate("""() => {
                window.acquireGate = () => new Promise(resolve => window.release = resolve);
            }""")
            unmute.click()
        page.wait_for_function("!!window.release")
        page.evaluate("""() => {
            window.acquireGate = window.publishGate = null;
            controls.current.end();
        }""")
        if case == "pending_publish":
            assert page.evaluate("tracks[0].stopped")
        start.click()
        mute.click()
        expect(unmute).to_be_enabled()
        page.evaluate("release()")
        page.wait_for_function("tracks.slice(0, -1).every(t => t.stopped)")
        assert page.evaluate("rooms.at(-2).mic") == ([True] if case == "pending_publish" else [])
        assert page.evaluate("rooms.at(-1).mic") == [True, False]
        assert page.evaluate("!tracks.at(-1).stopped")
        expect(unmute).to_be_enabled()
        return
    if case in ("failed_replacement", "drop_on_connect"):
        expect(mute).to_be_enabled()
        page.evaluate("""drop => {
            window.fetch = () => new Promise(resolve => window.release = resolve);
            window.dropOnConnect = drop;
            window.publishGate = async () => { throw Error("publish failed") };
            return rooms[0].disconnect();
        }""", case == "drop_on_connect")
        page.wait_for_function("!!window.release && rooms[1]?.state === 'disconnected'")
        expect(start).to_be_enabled()
        # Cross the second retry deadline with diagnostics still outstanding.
        page.clock.fast_forward(2500)
        assert page.evaluate("rooms.length") == 2
        assert page.evaluate("tracks.length") == (1 if case == "drop_on_connect" else 2)
        assert page.evaluate("tracks.every(t => t.stopped)")
        page.evaluate("() => { window.dropOnConnect = false; window.publishGate = null }")
        start.click()
        mute.click()
        page.evaluate("release({})")
        expect(unmute).to_be_enabled()
        assert page.evaluate("rooms.filter(r => r.state === 'connected').length") == 1
        return
    if case in ("stale_events", "remount"):
        expect(mute).to_be_enabled()
        page.evaluate("""() => {
            window.fetch = () => new Promise(resolve => window.release = resolve);
            window.fakeTrack = id => ({
                kind: "audio", attachedElements: [],
                attach() {
                    const el = document.createElement("audio");
                    el.id = id;
                    el.play = async () => {};
                    return el;
                },
                detach(el) { el.dataset.detached = "yes"; return el; }
            });
            rooms[0].events.TrackSubscribed(fakeTrack("old"));
            window.oldElement = document.querySelector("#old");
            controls.current.end();
        }""")
        page.wait_for_function("!!window.release")
        assert page.evaluate("!oldElement.isConnected && oldElement.dataset.detached === 'yes'")
        if case == "remount":
            page.evaluate("() => { root.unmount(); mount() }")
        start.click()
        expect(mute).to_be_enabled()
        page.evaluate("""async () => {
            const agent = {identity:"agent-1", isAgent:true};
            const old = rooms[0].events, current = rooms[1].events;
            current.TrackSubscribed(fakeTrack("new"));
            current.TranscriptionReceived([{id:"1", text:"current", final:true}], agent);
            old.TrackSubscribed(fakeTrack("stale"));
            old.TranscriptionReceived([{id:"2", text:"old", final:true}], agent);
            old.DataReceived(new TextEncoder().encode(JSON.stringify({id:"3",text:"old-user",final:true})),
                agent, null, "friday.user_transcript");
            old.ActiveSpeakersChanged([agent]);
            release({});
            await new Promise(requestAnimationFrame);
        }""")
        assert page.evaluate("turns") == ["current"]
        assert page.evaluate("phase") == "listening"
        assert page.evaluate("[...document.querySelectorAll('audio')].map(e => e.id)") == ["new"]
        return
    if case in ("late_token", "late_diagnostics", "late_drop"):
        if case == "late_token":
            page.wait_for_function("!!window.release")
            page.evaluate("window.tokenGate = null")
        else:
            expect(mute).to_be_enabled()
            if case == "late_diagnostics":
                page.evaluate("""() => {
                    window.fetch = () => new Promise(resolve => window.release = resolve);
                }""")
            else:
                page.evaluate("""() => {
                    rooms[0].disconnect = async () => { window.release = rooms[0].events.Disconnected };
                }""")
        page.evaluate("controls.current.end()")
        expect(start).to_be_enabled()
        start.click()
        expect(mute).to_be_enabled()
        page.evaluate("async () => { await release({}); await new Promise(requestAnimationFrame) }")
        assert page.evaluate("rooms[0].mic.length") == (0 if case == "late_token" else 1)
        assert page.evaluate("rooms.length") == 2
        expect(mute).to_be_enabled(timeout=1500)
        mute.click()
        expect(unmute).to_be_enabled(timeout=1500)
        assert page.evaluate("rooms[1].mic") == [True, False]
        return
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
    page.wait_for_function("rooms[1]?.state === 'connected'")
    if case == "two_drops":
        expect(unmute).to_be_enabled()
        page.evaluate("rooms[1].disconnect()")
        page.wait_for_function("rooms[2]?.state === 'connected'")
    expect(unmute).to_be_enabled()
    assert page.evaluate("rooms.length") == (3 if case == "two_drops" else 2)
    assert page.evaluate("rooms.slice(1).every(r => r.mic.length === 0)")
    assert page.evaluate("tracks.length === 1 && tracks[0].stopped")
    unmute.click()
    expect(mute).to_be_enabled()
    assert page.evaluate("rooms.at(-1).mic") == [True]


if __name__ == "__main__":
    with TemporaryDirectory() as tmp, sync_playwright() as pw:
        bundle = Path(tmp) / "call.js"
        subprocess.run(["node", Path(__file__).with_name("mic_fixture.cjs"), bundle], check=True)
        browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
        for case in (
            "pending_acquire", "pending_publish", "pending_unmute", "pending_reconnect", "failed_replacement",
            "drop_on_connect", "stale_events", "remount", "late_token", "late_diagnostics",
            "late_drop", "muted", "mute_in_flight", "unmute_in_flight", "failure", "two_drops",
        ):
            tab = browser.new_page(service_workers="block", offline=True)
            if case in ("failed_replacement", "drop_on_connect"):
                tab.clock.install()
            exercise(tab, bundle, case)
            tab.close()
            print(case, "passed")
        browser.close()
