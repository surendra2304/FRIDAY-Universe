import type { VoicePhase } from "../components/VoiceCall";

export function voicePresentation(voicePhase: VoicePhase, chatBusy: boolean) {
  const callActive = voicePhase !== "resting" && voicePhase !== "down";
  // Animation can respond to text without changing what the call control means.
  const visualPhase: VoicePhase = chatBusy && !callActive && voicePhase !== "down" ? "thinking" : voicePhase;
  return {
    callActive,
    visualPhase,
    canStart: !callActive,
    label: !callActive ? "Start a voice call with FRIDAY" :
      voicePhase === "opening" ? "Voice call is connecting" : "Voice call in progress — use End the line to close it",
    hint: voicePhase === "resting" ? "tap to talk" : voicePhase === "down" ? "tap to retry" : "",
    textPending: chatBusy,
  };
}
