"use client";

import { useState } from "react";
import {
  authenticateControlSession,
  isControlAuthError,
} from "@/lib/controlSession";

export function ControlGate({
  reason,
  onConnected,
}: {
  reason: "required" | "rejected";
  onConnected: () => void;
}) {
  const [key, setKey] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(
    reason === "rejected" ? "That key was rejected — it may have rotated on the server. Paste the current one." : null,
  );

  const connect = async () => {
    const trimmed = key.trim();
    if (!trimmed || busy) return;
    setBusy(true);
    setError(null);
    try {
      await authenticateControlSession(trimmed);
      setKey("");
      onConnected();
    } catch (err) {
      setKey("");
      setError(
        isControlAuthError(err) && err.code === "control-key-rejected"
          ? "That key was rejected — check it on the server and try again."
          : "Could not reach FRIDAY to mint a session. Check the connection and try again.",
      );
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="control-gate" role="group" aria-label="Connect to FRIDAY">
      <p className="control-gate-text">
        {reason === "rejected"
          ? "FRIDAY refused owner authorization for this protected request."
          : "FRIDAY needs the owner key for this protected request."}{" "}
        Enter it to verify a short owner session (up to five minutes). It is not saved in browser storage. Private voice requires a separate explicit key entry.
      </p>
      <div className="control-gate-row">
        <input
          className="control-gate-input"
          type="password"
          value={key}
          onChange={(e) => setKey(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter") void connect();
          }}
          placeholder="Paste the owner key…"
          aria-label="Owner key"
          autoComplete="off"
          autoCapitalize="off"
          autoCorrect="off"
          spellCheck={false}
          disabled={busy}
        />
        <button type="button" className="control-gate-button" onClick={() => void connect()} disabled={busy || key.trim().length === 0}>
          {busy ? "Connecting…" : "Connect"}
        </button>
      </div>
      {error && (
        <p className="control-gate-error" role="alert">
          {error}
        </p>
      )}
    </div>
  );
}
