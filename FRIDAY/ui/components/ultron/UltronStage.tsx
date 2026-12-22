"use client";

import dynamic from "next/dynamic";
import { useCallback, useEffect, useRef, useState, useSyncExternalStore } from "react";
import type { LiveTurn, VoiceLinkControls, VoicePhase } from "../VoiceCall";
import { Conversation } from "../stage/Conversation";
import { UltronOrb } from "./UltronOrb";
import { VisionPreview } from "./VisionPreview";
import { clockTimeOrBlank, requestJson, toneFor, type FleetSnapshot } from "@/lib/wire";
import { getWakeArmedSnapshot, setWakeArmedPref, subscribeWakeArmed } from "@/lib/wakeWord";
import { voicePresentation } from "@/lib/voicePresentation";
import { wakeBlockMessage } from "@/lib/wakeRecognition";

const VoiceCall = dynamic(() => import("../VoiceCall").then((m) => m.VoiceCall), { ssr: false });
const WakeListener = dynamic(() => import("../stage/WakeListener").then((m) => m.WakeListener), { ssr: false });

const STATUS_TEXT: Record<VoicePhase, string> = {
  resting: "STANDING BY",
  opening: "CONNECTING",
  listening: "LISTENING",
  thinking: "THINKING",
  speaking: "SPEAKING",
  down: "VOICE LINE DOWN",
};

export function UltronStage() {
  const [voicePhase, setVoicePhase] = useState<VoicePhase>("resting");
  const [chatBusy, setChatBusy] = useState(false);
  const [liveTurns, setLiveTurns] = useState<LiveTurn[]>([]);
  const upsertLiveTurn = useCallback((turn: LiveTurn) => {
    setLiveTurns((current) => {
      const at = current.findIndex((t) => t.id === turn.id);
      const next = at >= 0 ? current.map((t, i) => (i === at ? turn : t)) : [...current, turn];
      return next.slice(-40);
    });
  }, []);
  const [fleet, setFleet] = useState<FleetSnapshot | null>(null);
  const [fleetState, setFleetState] = useState<"checking" | "fresh" | "unavailable">("checking");
  const [wakeNote, setWakeNote] = useState<string | null>(null);
  const [wakeListening, setWakeListening] = useState(false);
  const wakeArmed = useSyncExternalStore(subscribeWakeArmed, getWakeArmedSnapshot, () => false);
  const linkRef = useRef<VoiceLinkControls | null>(null);
  const composerRef = useRef<HTMLTextAreaElement | null>(null);

  const presentation = voicePresentation(voicePhase, chatBusy);
  const stagePhase = presentation.visualPhase;
  const callLive = presentation.callActive;

  /* One in-flight check; a failed or timed-out poll explicitly means the
     previous snapshot is stale, not that the whole fleet is healthy. */
  useEffect(() => {
    let cancelled = false;
    let pollTimer: number | undefined;
    let pending: AbortController | null = null;
    async function check() {
      const controller = new AbortController();
      pending = controller;
      const timeout = window.setTimeout(() => controller.abort(), 25_000);
      try {
        const snapshot = await requestJson<FleetSnapshot>("/api/agents/status", { signal: controller.signal });
        if (!Array.isArray(snapshot.agents)) throw new Error("Invalid fleet snapshot");
        if (!cancelled) { setFleet(snapshot); setFleetState("fresh"); }
      } catch {
        if (!cancelled) setFleetState("unavailable");
      } finally {
        window.clearTimeout(timeout);
        if (pending === controller) pending = null;
        if (!cancelled) pollTimer = window.setTimeout(check, 20_000);
      }
    }
    void check();
    return () => { cancelled = true; pending?.abort(); window.clearTimeout(pollTimer); };
  }, []);

  const toggleWake = () => {
    setWakeNote(null);
    setWakeListening(false);
    setWakeArmedPref(!wakeArmed);
  };
  const startVoice = () => {
    setWakeListening(false);
    if (presentation.canStart) linkRef.current?.start();
  };
  const agents = fleet?.agents ?? [];
  const onlineCount = agents.filter((a) => toneFor(a.status) === "good").length;
  const unknownCount = agents.filter((a) => toneFor(a.status) === "muted").length;
  const lastCheck = clockTimeOrBlank(fleet?.timestamp);
  const wakeStatus = wakeNote ?? (!wakeArmed ? "Wake word is off." : callLive ? "Wake word paused during the voice call." : wakeListening ? "Listening for “Hey FRIDAY” in this tab." : "Starting wake-word recognition…");

  return (
    <main className="ultron-stage" data-phase={stagePhase}>
      <div className="ultron-app ultron-focused">
        <header className="ultron-header">
          <div className="ultron-brand"><h1>FRI<b>D</b>AY</h1></div>
          <div className="ultron-head-right">
            <button type="button" className="ultron-pill" onClick={() => composerRef.current?.focus()}>Text chat</button>
          </div>
        </header>

        <section className="ultron-center" aria-label="FRIDAY core">
          <UltronOrb phase={stagePhase} voicePhase={voicePhase} onTap={startVoice} />
          <div className="ultron-status-line" role="status">
            <span className="ultron-sd" aria-hidden="true" />
            <span>{STATUS_TEXT[voicePhase]}</span>
          </div>
          {presentation.textPending && <p className="ultron-wake-note" role="status">FRIDAY is processing your written message.</p>}
          <VoiceCall onPhase={setVoicePhase} linkRef={linkRef} onLiveTurn={upsertLiveTurn} />
          {wakeArmed && !callLive && (
            <WakeListener
              enabled
              onWake={startVoice}
              onReady={() => setWakeListening(true)}
              onBlocked={(reason) => {
                setWakeListening(false);
                setWakeArmedPref(false);
                setWakeNote(wakeBlockMessage(reason));
              }}
            />
          )}
          <button type="button" className={`ultron-chip${wakeArmed ? " on" : ""}`} aria-pressed={wakeArmed} onClick={toggleWake}>
            {wakeArmed ? "Disable wake word" : "Enable / retry wake word"}
          </button>
          <p className="ultron-wake-note" role={wakeNote ? "alert" : "status"}>{wakeStatus}</p>
        </section>

        <section className="ultron-panel ultron-chat-panel" aria-label="Conversation">
          <div className="ultron-p-head">
            <span className="ultron-sq" />
            <h2>CONVERSATION</h2>
          </div>
          <Conversation onBusyChange={setChatBusy} composerRef={composerRef} liveTurns={liveTurns} />
        </section>

        <section className="ultron-panel ultron-fleet-panel" aria-label="Agent status">
          <div className="ultron-p-head">
            <span className="ultron-sq" />
            <h2>AGENT STATUS</h2>
            <span className="ultron-tag">{fleetState === "fresh" && agents.length > 0 ? unknownCount === agents.length ? "UNKNOWN" : `${onlineCount}/${agents.length} HEALTHY${unknownCount ? ` · ${unknownCount} UNKNOWN` : ""}` : fleetState === "checking" ? "CHECKING" : "UNKNOWN"}</span>
          </div>
          {fleetState === "unavailable" && <p className="ultron-nodata" role="alert">Fleet check failed. {agents.length ? "Last reported statuses below; current state is unknown." : "Current agent states are unknown."}</p>}
          {fleetState === "fresh" && !agents.length && <p className="ultron-nodata">No agent statuses returned.</p>}
          <div className="ultron-mod-scroll">
            {agents.map((agent) => {
              const tone = toneFor(agent.status);
              return (
                <div className="ultron-kv" key={agent.id}>
                  <span className="k">{agent.name}</span>
                  <span className={`ultron-st ${fleetState !== "fresh" ? "" : tone === "good" ? "ok" : tone === "warn" ? "warn" : tone === "bad" ? "bad" : ""}`}>
                    <i aria-hidden="true" />
                    {String(agent.status || "unknown").toUpperCase()}
                  </span>
                </div>
              );
            })}
          </div>
          {lastCheck && <p className="ultron-nodata">Last report: {lastCheck}</p>}
        </section>

        <VisionPreview />
      </div>
    </main>
  );
}
