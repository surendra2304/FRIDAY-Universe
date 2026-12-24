/** One-use private voice issuance. No storage, generic control token or API override. */
export type OwnerVoiceRoom = {
  server_url: string;
  token: string;
  room: string;
  identity: string;
  owner_binding_status: "issued";
  owner_session_id: string;
  owner_session_expires_at: string;
};

type Ticket = {
  token: string;
  voice_control_session: string;
  expires_at: number;
  audience: string;
};

function exactOrigin(origin: string): string {
  const url = new URL(origin);
  if (url.origin !== origin || url.username || url.password ||
      (url.protocol !== "https:" &&
       !(url.protocol === "http:" && ["127.0.0.1", "localhost", "[::1]"].includes(url.hostname)))) {
    throw new Error("Private voice requires a trusted HTTPS or local origin.");
  }
  return url.origin;
}

export async function issuePrivateVoiceRoom(
  ownerKey: string,
  isCurrent: () => boolean,
  opts: { origin?: string; fetcher?: typeof fetch; now?: () => number } = {},
): Promise<OwnerVoiceRoom> {
  const origin = exactOrigin(opts.origin ?? window.location.origin);
  const fetcher = opts.fetcher ?? fetch;
  const now = opts.now ?? Date.now;
  if (!ownerKey || !isCurrent()) throw new Error("Private voice authorization cancelled.");
  // The raw key is confined to this one exact same-origin exchange; it is
  // never put in storage, URL, session cache, logs, or room credentials.
  let exchange: Response;
  try {
    exchange = await fetcher(origin + "/api/livekit/owner-issuance", {
      method: "POST", cache: "no-store", credentials: "omit", redirect: "error",
      headers: { "X-FRIDAY-API-Key": ownerKey },
    });
  } finally {
    ownerKey = "";
  }
  if (!exchange.ok) throw new Error("Private voice authorization was refused.");
  const ticket = await exchange.json() as Ticket;
  if (ticket.audience !== "/api/livekit/owner-token" ||
      typeof ticket.expires_at !== "number" || !Number.isFinite(ticket.expires_at) ||
      typeof ticket.token !== "string" || !ticket.token.startsWith("fvi1.") ||
      typeof ticket.voice_control_session !== "string" || !ticket.voice_control_session.startsWith("fvc1.")) {
    throw new Error("Private voice issuance was invalid.");
  }
  const headers = {
    "X-FRIDAY-Voice-Issuance": ticket.token,
    "X-FRIDAY-Voice-Control-Session": ticket.voice_control_session,
  };
  if (!isCurrent() || ticket.expires_at * 1000 <= now()) {
    // Best-effort cancellation of an unused capability. Never retry the mint.
    await fetcher(origin + "/api/livekit/owner-issuance", {
      method: "DELETE", cache: "no-store", credentials: "omit", redirect: "error", headers,
    }).catch(() => {});
    throw new Error("Private voice authorization expired or was cancelled.");
  }
  const result = await fetcher(origin + "/api/livekit/owner-token", {
    method: "POST", cache: "no-store", credentials: "omit", redirect: "error", headers,
  });
  if (!result.ok) throw new Error("Private voice room was not authorized.");
  const room = await result.json() as OwnerVoiceRoom;
  if (!isCurrent() || room.owner_binding_status !== "issued" ||
      typeof room.server_url !== "string" || typeof room.token !== "string" ||
      typeof room.owner_session_id !== "string" ||
      typeof room.room !== "string" || !room.room.startsWith("friday-owner-") ||
      typeof room.identity !== "string" || room.identity !== "owner-" + room.room.slice("friday-".length)) {
    throw new Error("Private voice room was not confirmed.");
  }
  return room;
}
