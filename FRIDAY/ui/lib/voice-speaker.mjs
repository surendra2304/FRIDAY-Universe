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

/**
 * Use LiveKit's participant flags instead of inferring privileges from a
 * caller-chosen name. These are display labels, never authentication.
 * @param {{identity:string, name?:string, isAgent?:boolean, isLocal?:boolean}|undefined} participant
 * @returns {{role: TranscriptSpeakerRole, label:string}}
 */
export function participantSpeaker(participant) {
  if (!participant?.identity) return { role: "speaker", label: "Speaker" };
  if (participant.isAgent === true) return { role: "friday", label: "FRIDAY" };
  if (participant.isLocal === true) return { role: "speaker", label: "You" };
  const guest = resolveTranscriptSpeaker("guest", participant.name);
  return { role: "guest", label: guest.label === "Guest" ? "Guest" : "Guest · " + guest.label };
}

/**
 * The worker reports an utterance, not a voiceprint. Never use the relay's
 * identity or untrusted payload fields as the human speaker's name.
 * @param {Uint8Array} payload
 * @param {boolean|undefined} agent
 * @param {string} room
 * @returns {{id:string, role:TranscriptSpeakerRole, speakerLabel:string, text:string, final:boolean}|null}
 */
export function forwardedCaller(payload, agent, room) {
  if (agent !== true || !room) return null;
  try {
    const turn = JSON.parse(new TextDecoder("utf-8", { fatal: true }).decode(payload));
    const prefix = "u-" + room + "-";
    if (typeof turn?.id !== "string" || !turn.id.startsWith(prefix) ||
        !/^[0-9]+$/.test(turn.id.slice(prefix.length)) ||
        typeof turn.text !== "string" || !turn.text.trim() || typeof turn.final !== "boolean") return null;
    return { id: turn.id, text: turn.text, final: turn.final, role: "speaker", speakerLabel: "Caller" };
  } catch {
    return null;
  }
}

/**
 * @template {{ id:string, final:boolean }} T
 * @param {T[]} current
 * @param {T} turn
 * @returns {T[]}
 */
export function upsertTurn(current, turn) {
  const at = current.findIndex((item) => item.id === turn.id);
  if (at < 0) return [...current, turn].slice(-40);
  if (current[at].final && !turn.final) return current;
  return current.map((item, index) => index === at ? turn : item);
}
