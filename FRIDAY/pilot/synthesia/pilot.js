"use strict";
const $ = id => document.getElementById(id);
let room = null, generation = 0, cutoff = null;
const media = $("media");
async function stop(message = "Disconnected") {
  ++generation;
  clearTimeout(cutoff);
  const current = room;
  room = null;
  $("stop").disabled = true;
  $("start").disabled = false;
  $("file").value = "";
  $("consent").checked = false;
  for (const el of media.querySelectorAll("video,audio")) {
    el.pause(); el.srcObject = null; el.remove();
  }
  $("status").textContent = message;
  if (current) {
    try { await current.localParticipant.setMicrophoneEnabled(false); } catch {}
    try { await current.disconnect(); } catch {}
  }
}
$("stop").onclick = () => stop();
$("start").onclick = async () => {
  if (room || !$("consent").checked || !$("file").files.length) {
    $("status").textContent = "Consent and an unexpired local join file are required.";
    return;
  }
  const g = ++generation;
  $("start").disabled = true;
  $("stop").disabled = false;
  try {
    const join = JSON.parse(await $("file").files[0].text());
    $("file").value = "";
    if (g !== generation) return;
    if (!join || !/^wss:\/\//.test(join.url) || typeof join.token !== "string" ||
        join.avatar_identity !== "friday-pilot-avatar" ||
        !Number.isFinite(join.expires_at) || Date.now()/1000 >= join.expires_at) throw Error();
    const LK = window.LivekitClient;
    const current = new LK.Room({adaptiveStream: false});
    room = current;
    const subscribe = (pub, participant) => {
      if (participant.identity === join.avatar_identity &&
          ["audio","video"].includes(pub.kind)) pub.setSubscribed(true);
    };
    current.on(LK.RoomEvent.TrackPublished, subscribe);
    current.on(LK.RoomEvent.TrackSubscribed, (track, pub, participant) => {
      if (g !== generation || participant.identity !== join.avatar_identity ||
           !["audio","video"].includes(track.kind)) return;
      const element = track.attach();
      element.autoplay = true; element.playsInline = true;
      media.appendChild(element);
    });
    current.on(LK.RoomEvent.TrackUnsubscribed, track => {
      for (const element of track.detach()) element.remove();
    });
    current.on(LK.RoomEvent.Disconnected, () => {
      if (g === generation) stop("Room disconnected");
    });
    current.on(LK.RoomEvent.Reconnecting, () => {
      if (g === generation) stop("Connection interrupted; start a new pilot");
    });
    await current.connect(join.url, join.token, {autoSubscribe:false});
    join.token = null;
    if (g !== generation) { await current.disconnect(); return; }
    for (const participant of current.remoteParticipants.values())
      for (const pub of participant.trackPublications.values()) subscribe(pub, participant);
    await current.startAudio();
    if (g !== generation) { await current.disconnect(); return; }
    await current.localParticipant.setMicrophoneEnabled(true);
    if (g !== generation) { await current.disconnect(); return; }
    $("status").textContent = "Connected. Speak to FRIDAY. Stop ends this pilot.";
    cutoff = setTimeout(() => stop("Pilot time limit reached"), 100000);
  } catch {
    if (g === generation) await stop("Pilot unavailable; no automatic retry");
  }
};
window.addEventListener("pagehide", () => { if (room) room.disconnect(); });
