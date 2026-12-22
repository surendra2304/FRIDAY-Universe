export type PreviewSource = "camera" | "screen";
export type PreviewState = { phase: "idle" | "requesting" | "active" | "error"; source: PreviewSource | null; stream: MediaStream | null; message: string };

export const idlePreview: PreviewState = { phase: "idle", source: null, stream: null, message: "Choose a camera or screen to preview." };

function stopTracks(stream: MediaStream | null) {
  for (const track of stream?.getTracks() ?? []) track.stop();
}

export function mediaFailure(error: unknown, source: PreviewSource | "microphone"): string {
  const name = typeof error === "object" && error !== null && "name" in error ? String(error.name) : "";
  const detail = error instanceof Error ? error.message.toLowerCase() : "";
  if (name === "NotAllowedError" || name === "PermissionDeniedError" || name === "SecurityError" || detail.includes("permission") || detail.includes("denied")) {
    return source === "screen" ? "Screen sharing was declined or blocked. Click Share screen to try again." : `${source === "camera" ? "Camera" : "Microphone"} access denied. Open the browser's site permissions, allow access, then retry.`;
  }
  if (name === "NotFoundError" || name === "DevicesNotFoundError") return source === "microphone" ? "No microphone detected. Connect or select a microphone, then retry." : "No camera or screen source was detected.";
  if (name === "NotReadableError" || name === "TrackStartError") return "The selected device is busy or unavailable. Close other apps using it and retry.";
  if (name === "InvalidStateError") return "Select the source again while this tab is active.";
  if (name === "AbortError") return "The source stopped before it opened. Try again.";
  return source === "microphone" ? "The microphone could not start. Check the device and browser access, then retry." : "The preview could not start. Try another source.";
}

/** Owns only local video tracks. Each explicit click starts a new generation;
 * a late grant after Stop or unmount is immediately released. No capture
 * starts automatically, no audio is requested, and nothing is uploaded. */
export function createPreviewController(
  devices: Pick<MediaDevices, "getUserMedia"> & Partial<Pick<MediaDevices, "getDisplayMedia">> | undefined,
  publish: (state: PreviewState) => void,
) {
  let generation = 0;
  let disposed = false;
  let active: MediaStream | null = null;
  let pending = false;
  const emit = (state: PreviewState) => { if (!disposed) publish(state); };
  function stop() {
    ++generation;
    pending = false;
    const previous = active;
    active = null;
    stopTracks(previous);
    emit(idlePreview);
  }
  async function start(source: PreviewSource) {
    if (disposed || pending || active) return;
    const current = ++generation;
    pending = true;
    emit({ phase: "requesting", source, stream: null, message: "Approve the browser's permission prompt." });
    try {
      if (!devices || source === "camera" && typeof devices.getUserMedia !== "function" || source === "screen" && typeof devices.getDisplayMedia !== "function") {
        pending = false;
        emit({ phase: "error", source, stream: null, message: "This browser does not support the selected source. Use a supported browser over HTTPS." });
        return;
      }
      // Keep the getDisplayMedia call in the click's call stack.
      const stream = await (source === "camera"
        ? devices.getUserMedia({ video: true, audio: false })
        : devices.getDisplayMedia!({ video: true, audio: false }));
      if (disposed || current !== generation) { stopTracks(stream); return; }
      pending = false;
      // Never attach an audio track even if a platform returned one.
      for (const track of stream.getAudioTracks()) { track.stop(); stream.removeTrack(track); }
      const video = stream.getVideoTracks();
      if (!video.length || video.every(track => track.readyState === "ended")) {
        stopTracks(stream);
        emit({ phase: "error", source, stream: null, message: "The selected source has no live video. Try again." });
        return;
      }
      active = stream;
      const ended = () => {
        if (generation !== current || active !== stream) return;
        if (stream.getVideoTracks().some(track => track.readyState === "live")) return;
        stop();
        emit({ phase: "idle", source: null, stream: null, message: "Sharing stopped. No preview is active." });
      };
      for (const track of video) track.addEventListener("ended", ended, { once: true });
      emit({ phase: "active", source, stream, message: "Live preview stays local. Select one still if you want analysis." });
      ended();
    } catch (error) {
      if (current !== generation || disposed) return;
      pending = false;
      emit({ phase: "error", source, stream: null, message: mediaFailure(error, source) });
    }
  }
  function dispose() { disposed = true; stop(); }
  return { start, stop, dispose };
}
