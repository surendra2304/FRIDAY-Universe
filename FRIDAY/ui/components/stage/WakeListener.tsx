"use client";

import { useEffect, useRef } from "react";
import { matchWakePhrase } from "@/lib/wakeWord";
import { listenForWake, type RecognitionCtor, type WakeBlockReason } from "@/lib/wakeRecognition";

function recognitionCtor(): RecognitionCtor | null {
  if (typeof window === "undefined") return null;
  const w = window as unknown as { SpeechRecognition?: RecognitionCtor; webkitSpeechRecognition?: RecognitionCtor };
  return w.SpeechRecognition ?? w.webkitSpeechRecognition ?? null;
}

export function WakeListener({ enabled, onWake, onBlocked, onReady }: {
  enabled: boolean;
  onWake: () => void;
  onBlocked?: (reason: WakeBlockReason) => void;
  onReady?: () => void;
}) {
  const callbacks = useRef({ onWake, onBlocked, onReady });
  useEffect(() => { callbacks.current = { onWake, onBlocked, onReady }; }, [onWake, onBlocked, onReady]);
  useEffect(() => {
    if (!enabled) return;
    const Ctor = recognitionCtor();
    if (!Ctor) { callbacks.current.onBlocked?.("unsupported"); return; }
    let recognition;
    try { recognition = new Ctor(); } catch { callbacks.current.onBlocked?.("unavailable"); return; }
    return listenForWake(recognition, (text) => matchWakePhrase(text) !== null, {
      wake: () => callbacks.current.onWake(),
      blocked: (reason) => callbacks.current.onBlocked?.(reason),
      ready: () => callbacks.current.onReady?.(),
    });
  }, [enabled]);
  return null;
}
