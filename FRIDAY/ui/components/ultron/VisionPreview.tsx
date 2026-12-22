"use client";

import { useEffect, useRef, useState } from "react";
import { createPreviewController, idlePreview, type PreviewState } from "@/lib/mediaPreview";
import { controlAuthHeaders } from "@/lib/controlSession";
import { freezeFrame, submitVisionFrame, type FrozenFrame, type VisionAnswer } from "@/lib/visionFrame";

export function VisionPreview() {
  const [state, setState] = useState<PreviewState>(idlePreview);
  const [still, setStill] = useState<FrozenFrame | null>(null);
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState<VisionAnswer | null>(null);
  const [analysisNote, setAnalysisNote] = useState<string | null>(null);
  const [analyzing, setAnalyzing] = useState(false);
  const controller = useRef<ReturnType<typeof createPreviewController> | null>(null);
  const video = useRef<HTMLVideoElement | null>(null);
  const selection = useRef<FrozenFrame | null>(null);
  const request = useRef<AbortController | null>(null);

  function discardSelection() {
    request.current?.abort();
    request.current = null;
    selection.current = null;
    setStill(null);
    setQuestion("");
    setAnswer(null);
    setAnalysisNote(null);
    setAnalyzing(false);
  }

  useEffect(() => {
    const instance = createPreviewController(
      typeof navigator !== "undefined" ? navigator.mediaDevices : undefined,
      next => {
        if (next.phase !== "active") discardSelection();
        setState(next);
      },
    );
    controller.current = instance;
    const onPageHide = () => instance.stop();
    window.addEventListener("pagehide", onPageHide);
    return () => {
      window.removeEventListener("pagehide", onPageHide);
      request.current?.abort();
      request.current = null;
      selection.current = null;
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
        if (element.srcObject === state.stream && state.stream?.getVideoTracks().some(track => track.readyState === "live")) {
          controller.current?.stop();
          setState({ phase: "error", source: null, stream: null, message: "The browser could not play the preview. Retry the source." });
        }
      });
    }
    return () => { if (element.srcObject === state.stream) element.srcObject = null; };
  }, [state.stream]);

  function captureStill() {
    if (request.current || state.phase !== "active" || !state.source || !video.current || !state.stream?.getVideoTracks().some(track => track.readyState === "live")) return;
    discardSelection();
    try {
      const current = freezeFrame(video.current, state.source);
      selection.current = current;
      setStill(current);
    } catch (error) {
      setAnalysisNote(error instanceof Error ? error.message : "Could not capture the still.");
    }
  }

  async function analyzeStill() {
    const current = selection.current;
    if (!current || request.current || state.phase !== "active" || !state.stream?.getVideoTracks().some(track => track.readyState === "live")) return;
    const activeRequest = new AbortController();
    request.current = activeRequest;
    setAnalyzing(true);
    setAnalysisNote(null);
    setAnswer(null);
    const timer = window.setTimeout(() => activeRequest.abort("timeout"), 35_000);
    try {
      // Explicit click is the only upload entry point. Do not use wire.apiBase:
      // it permits a query-string override, unsuitable for private images.
      const result = await submitVisionFrame(current, question, activeRequest.signal, () => controlAuthHeaders({ base: window.location.origin }));
      if (selection.current === current && request.current === activeRequest && !activeRequest.signal.aborted) setAnswer(result);
    } catch (error) {
      if (selection.current !== current || request.current !== activeRequest) return;
      setAnalysisNote(activeRequest.signal.aborted
        ? "Vision timed out or was cancelled. No analysis is available."
        : error instanceof Error ? error.message : "Vision is unavailable.");
    } finally {
      window.clearTimeout(timer);
      if (request.current === activeRequest) {
        request.current = null;
        setAnalyzing(false);
      }
    }
  }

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
      {state.phase !== "active" && <p className="ultron-nodata">Preview stays in your browser until you select and send one still.</p>}
      {state.phase === "active" && (
        <button type="button" className="ultron-chip ultron-still-button on" disabled={analyzing} onClick={captureStill}>Capture still</button>
      )}
      {still && (
        <div className="ultron-still">
          <p className="ultron-nodata">Frozen still — review the exact image before sending.</p>
          {/* A data URL generated here, not an external image; it is held only in memory. */}
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img src={still.dataUrl} alt="Frozen still selected for analysis" className="ultron-still-image" />
          <label className="ultron-still-label">Question (optional)
            <textarea value={question} onChange={e => setQuestion(e.target.value)} maxLength={400} disabled={analyzing} rows={2} className="ultron-still-question" />
          </label>
          <p className="ultron-nodata">Send this one still and your question to FRIDAY, which sends it to Google Gemini for analysis. FRIDAY does not save it to conversation or memory. Google may process or retain data under its own policies. Avoid sensitive images. Already sent data cannot be recalled.</p>
          <button type="button" className="ultron-chip on" disabled={analyzing} onClick={() => void analyzeStill()}>{analyzing ? "Analyzing…" : "Send this still for analysis"}</button>
          <button type="button" className="ultron-chip" onClick={discardSelection}>{analyzing ? "Cancel analysis & discard" : "Discard still"}</button>
          {answer && <div className="ultron-vision-answer" role="status"><p>{answer.answer}</p><p className="ultron-nodata">{answer.provider} · {answer.model}</p></div>}
        </div>
      )}
      {analysisNote && <p className="ultron-nodata" role="alert">{analysisNote}</p>}
    </section>
  );
}
