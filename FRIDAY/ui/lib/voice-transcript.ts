import type { LiveTurn } from "../components/VoiceCall";

const MAX_LIVE_TURNS = 40;

export function updateLiveTurns(current: LiveTurn[], incoming: LiveTurn): LiveTurn[] {
  if (!incoming.text.trim()) return current;
  const index = current.findIndex((turn) => turn.id === incoming.id);
  if (index < 0) return [...current, incoming].slice(-MAX_LIVE_TURNS);
  const previous = current[index];
  // Reconnects and buffered events can deliver an interim turn after its
  // final version. Do not make a completed caption become partial again.
  if (previous.final && !incoming.final) return current;
  if (previous.text === incoming.text && previous.final === incoming.final &&
      previous.role === incoming.role && previous.speakerLabel === incoming.speakerLabel) return current;
  return current.map((turn, at) => at === index ? incoming : turn);
}
