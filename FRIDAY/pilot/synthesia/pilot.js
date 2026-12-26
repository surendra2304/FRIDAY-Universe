"use strict";
const $ = id => document.getElementById(id);
let room = null, generation = 0, cutoff = null;
const media = $("media");
async function closeRoom(current) {
  if (!current) return;
  // Disconnect immediately even if microphone disable is blocked by a pending permission prompt.
  await Promise.allSettled([
    Promise.resolve().then(() => current.localParticipant.setMicrophoneEnabled(false)),
    Promise.resolve().then(() => current.disconnect())
  ]);
}
async function stop(message = "Disconnected") {
  ++generation;
  clearTimeout(cutoff);
  const current = room;
  room = null;
  $("stop").disabled = true;
  $("start").disabled = true;
  $("file").value = "";
  $("consent").checked = false;
  for (const el of media.querySelectorAll("video,audio")) {
    el.pause(); el.srcObject = null; el.remove();
  }
  $("status").textContent = message;
  const stopped = generation;
  await closeRoom(current);
  if (stopped === generation) $("start").disabled = false;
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
  let attemptRoom = null;
  try {
    const join = JSON.parse(await $("file").files[0].text());
    if (g !== generation) return;
    $("file").value = "";
    if (!join || typeof join.url !== "string" || typeof join.token !== "string" ||
        join.avatar_identity !== "friday-pilot-avatar" ||
        !Number.isFinite(join.expires_at) || Date.now()/1000 >= join.expires_at) throw Error();
    const endpoint = new URL(join.url);
    if (endpoint.protocol !== "wss:" || !endpoint.hostname || endpoint.username ||
        endpoint.password || endpoint.search || endpoint.hash) throw Error();
    const LK = window.LivekitClient;
    const current = new LK.Room({adaptiveStream: false});
    room = attemptRoom = current;
    const subscribe = (pub, participant) => {
      if (g === generation && participant.identity === join.avatar_identity &&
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
    if (g !== generation) { await closeRoom(current); return; }
    for (const participant of current.remoteParticipants.values())
      for (const pub of participant.trackPublications.values()) subscribe(pub, participant);
    await current.startAudio();
    if (g !== generation) { await closeRoom(current); return; }
    await current.localParticipant.setMicrophoneEnabled(true);
    if (g !== generation) { await closeRoom(current); return; }
    $("status").textContent = "Connected. Speak to FRIDAY. Stop ends this pilot.";
    cutoff = setTimeout(() => stop("Pilot time limit reached"), 100000);
  } catch {
    if (g === generation) await stop("Pilot unavailable; no automatic retry");
    else if (attemptRoom) await closeRoom(attemptRoom);
  }
};
window.addEventListener("pagehide", () => { void stop("Page closed"); });
