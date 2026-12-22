"use client";

import { useEffect, useRef, useState } from "react";
import { createPreviewController, idlePreview, type PreviewState } from "@/lib/mediaPreview";

export function VisionPreview() {
  const [state, setState] = useState<PreviewState>(idlePreview);
  const controller = useRef<ReturnType<typeof createPreviewController> | null>(null);
  const video = useRef<HTMLVideoElement | null>(null);

  useEffect(() => {
    const instance = createPreviewController(
      typeof navigator !== "undefined" ? navigator.mediaDevices : undefined,
      setState,
    );
    controller.current = instance;
    // A tab leaving the page must not hold camera or screen media.
    const onPageHide = () => instance.stop();
    window.addEventListener("pagehide", onPageHide);
    return () => {
      window.removeEventListener("pagehide", onPageHide);
      instance.dispose();
      controller.current = null;
    };
  }, []);

  useEffect(() => {
    const element = video.current;
    if (!element) return;
    element.srcObject = state.stream;
    if (state.stream) {
      void element.play().catch(() => {
        // A stopped/superseded stream must not cancel a later capture.
        if (element.srcObject === state.stream && state.stream?.getVideoTracks().some(track => track.readyState === "live")) {
          controller.current?.stop();
          setState({ phase: "error", source: null, stream: null, message: "The browser could not play the preview. Retry the source." });
        }
      });
    }
    return () => { if (element.srcObject === state.stream) element.srcObject = null; };
  }, [state.stream]);

  const busy = state.phase === "requesting" || state.phase === "active";
  return (
    <section className="ultron-panel ultron-vision-panel" aria-label="Vision">
      <div className="ultron-p-head">
        <span className="ultron-sq" />
        <h2>VISION</h2>
        <span className="ultron-tag">{state.phase === "active" ? "LOCAL PREVIEW" : "OFF"}</span>
      </div>
      <div className="ultron-vision">
        <video ref={video} className="ultron-preview-video" hidden={state.phase !== "active"} autoPlay muted playsInline aria-label={state.source === "screen" ? "Local screen preview" : "Local camera preview"} />
        {state.phase !== "active" && <p className="ultron-preview-placeholder">No preview active</p>}
      </div>
      <div className="ultron-vision-actions">
        <button type="button" className="ultron-chip" disabled={busy} onClick={() => void controller.current?.start("camera")}>Camera</button>
        <button type="button" className="ultron-chip" disabled={busy} onClick={() => void controller.current?.start("screen")}>Share screen</button>
        {busy && <button type="button" className="ultron-chip on" onClick={() => controller.current?.stop()}>{state.phase === "requesting" ? "Cancel" : "Stop preview"}</button>}
      </div>
      <p className="ultron-nodata" role={state.phase === "error" ? "alert" : "status"}>{state.message}</p>
      {state.phase !== "active" && <p className="ultron-nodata">Preview stays in your browser. It is never recorded or sent to FRIDAY.</p>}
    </section>
  );
}
