/** @typedef {"owner" | "friday" | "guest" | "speaker"} TranscriptSpeakerRole */

/**
 * Resolve the visible speaker for a LiveKit transcription.
 * Caller identity and agent identity are explicit; all other identified
 * participants are guests. Missing identity stays unknown instead of being
 * mislabeled as FRIDAY.
 *
 * @param {unknown} identity
 * @param {unknown} displayName
 * @returns {{ role: TranscriptSpeakerRole, label: string }}
 */
export function resolveTranscriptSpeaker(identity, displayName) {
  const normalized = typeof identity === "string" ? identity.trim().toLowerCase() : "";
  if (normalized === "owner" || normalized.startsWith("owner-")) {
    return { role: "owner", label: "Surendra" };
  }
  if (normalized === "friday" || normalized.startsWith("friday-") || normalized.startsWith("agent-")) {
    return { role: "friday", label: "FRIDAY" };
  }
  if (!normalized) return { role: "speaker", label: "Speaker" };

  const name = typeof displayName === "string"
    ? displayName.replace(/[\u0000-\u001f\u007f]/g, "").trim().slice(0, 48)
    : "";
  return { role: "guest", label: name || "Guest" };
}
