export type VisionSource = "camera" | "screen";
export type FrozenFrame = { dataUrl: string; jpegBase64: string; source: VisionSource; width: number; height: number };
const MAX_EDGE = 1280;
const MAX_FRAME_BASE64 = 4 * Math.ceil(1_000_000 / 3);
const CAMERA_JPEG_PREFIX = "data:image/jpeg;base64,";

/** Only called by the explicit Capture still button, never an effect/timer. */
export function freezeFrame(
  video: HTMLVideoElement,
  source: VisionSource,
  makeCanvas = () => document.createElement("canvas"),
): FrozenFrame {
  if (video.readyState < 2 || video.videoWidth < 1 || video.videoHeight < 1) throw new Error("The selected source has not produced a frame yet.");
  const scale = Math.min(1, MAX_EDGE / Math.max(video.videoWidth, video.videoHeight));
  const canvas = makeCanvas();
  canvas.width = Math.max(1, Math.round(video.videoWidth * scale));
  canvas.height = Math.max(1, Math.round(video.videoHeight * scale));
  try {
    const context = canvas.getContext("2d");
    if (!context) throw new Error("Browser cannot freeze a still.");
    context.drawImage(video, 0, 0, canvas.width, canvas.height);
    const dataUrl = canvas.toDataURL("image/jpeg", 0.82);
    if (!dataUrl.startsWith(CAMERA_JPEG_PREFIX)) throw new Error("Browser could not encode the still.");
    const jpegBase64 = dataUrl.slice(CAMERA_JPEG_PREFIX.length);
    if (!jpegBase64 || jpegBase64.length > MAX_FRAME_BASE64) throw new Error("The selected frame is too large. Try a smaller source.");
    return { dataUrl, jpegBase64, source, width: canvas.width, height: canvas.height };
  } finally {
    // Drop canvas pixel storage after the exact preview was encoded.
    canvas.width = 0; canvas.height = 0;
  }
}

export type VisionAnswer = { answer: string; provider: "Google Gemini"; model: string };
type AuthHeaders = () => Promise<Record<string, string>>;

function cancellableAuth(getAuth: AuthHeaders, signal: AbortSignal): Promise<Record<string, string>> {
  return new Promise((resolve, reject) => {
    const cancel = () => { signal.removeEventListener("abort", cancel); reject(new DOMException("Cancelled", "AbortError")); };
    if (signal.aborted) { cancel(); return; }
    signal.addEventListener("abort", cancel, { once: true });
    Promise.resolve().then(getAuth).then(
      value => { signal.removeEventListener("abort", cancel); resolve(value); },
      error => { signal.removeEventListener("abort", cancel); reject(error); },
    );
  });
}

/** Called once per explicit Analyze still click. Same-origin only: no query
 * override, redirect, automatic retry or cookie. A revoked selection's abort
 * signal is checked after the potentially asynchronous token lookup as well. */
export async function submitVisionFrame(
  frame: FrozenFrame,
  question: string,
  signal: AbortSignal,
  getAuth: AuthHeaders,
  fetchImpl: typeof fetch = fetch,
): Promise<VisionAnswer> {
  if (signal.aborted) throw new DOMException("Cancelled", "AbortError");
  if (!frame.jpegBase64 || frame.jpegBase64.length > MAX_FRAME_BASE64 || frame.dataUrl !== CAMERA_JPEG_PREFIX + frame.jpegBase64) {
    throw new Error("Still is invalid. Capture a new still.");
  }
  if (question.length > 400) throw new Error("Keep the question under 400 characters.");
  let headers: Record<string, string>;
  try { headers = await cancellableAuth(getAuth, signal); }
  catch {
    if (signal.aborted) throw new DOMException("Cancelled", "AbortError");
    throw new Error("Connect your owner key in FRIDAY chat before analyzing.");
  }
  if (signal.aborted) throw new DOMException("Cancelled", "AbortError");
  const token = headers["X-FRIDAY-Control-Token"];
  if (!token) throw new Error("Connect your owner key in FRIDAY chat before analyzing.");
  const response = await fetchImpl("/api/vision/frame", {
    method: "POST",
    cache: "no-store",
    credentials: "omit",
    redirect: "error",
    referrerPolicy: "no-referrer",
    signal,
    headers: { "Content-Type": "application/json", "X-FRIDAY-Control-Token": token },
    body: JSON.stringify({
      consent: true, destination: "google-gemini", source: frame.source, question,
      jpeg_base64: frame.jpegBase64,
    }),
  });
  if (!response.ok) {
    // Do not render arbitrary response bodies/credentials as errors.
    if (response.status === 401 || response.status === 403) throw new Error("Owner session expired or denied. Reconnect in FRIDAY chat and select the still again.");
    if (response.status === 429) throw new Error("Vision is busy. Try again when the previous analysis has ended.");
    if (response.status === 404 || response.status === 503) throw new Error("Vision analysis is not available right now.");
    if (response.status === 504 || response.status === 408) throw new Error("Vision timed out; no analysis was returned.");
    if (response.status === 400 || response.status === 413 || response.status === 415) throw new Error("Still was rejected. Capture another still.");
    throw new Error("Vision analysis failed without a result.");
  }
  let result: Partial<VisionAnswer>;
  try { result = await response.json() as Partial<VisionAnswer>; }
  catch { throw new Error("Vision did not return a usable response."); }
  if (!result || typeof result !== "object") throw new Error("Vision did not return a usable response.");
  if (signal.aborted) throw new DOMException("Cancelled", "AbortError");
  if (typeof result.answer !== "string" || result.answer.length > 8000 || !result.answer.trim() || result.provider !== "Google Gemini" || typeof result.model !== "string" || !/^gemini-[A-Za-z0-9._-]{1,100}$/.test(result.model)) {
    throw new Error("Vision did not return a verified model response.");
  }
  return { answer: result.answer, provider: result.provider, model: result.model };
}
