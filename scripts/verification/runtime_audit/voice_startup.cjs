/* Offline regressions executing the ACTUAL VoiceCall.tsx startCall function.
 * No network, voice provider, owner audio or cloud credentials are used.
 */
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const crypto = require('node:crypto');
const esbuild = require('esbuild');

const sourcePath = process.env.VOICE_CALL_SOURCE || path.resolve(__dirname, '../../../FRIDAY/ui/components/VoiceCall.tsx');
const source = fs.readFileSync(sourcePath, 'utf8');
const start = source.indexOf('  async function startCall(ownerKey?: string) {');
const end = source.indexOf('\n  return (', start);
assert(start >= 0 && end > start, 'Actual source boundary changed; inspect the harness, never substitute a mirror');
const muteStart = source.indexOf('  const toggleMute = useCallback(');
const muteEnd = source.indexOf('  /* Call clock', muteStart);
assert(muteStart >= 0 && muteEnd > muteStart);
const helperStart = source.indexOf('type OwnerOccurrence =');
const helperEnd = source.indexOf('type LineStatus = ', helperStart);
assert(helperStart >= 0 && helperEnd > helperStart);
const js = esbuild.transformSync(source.slice(helperStart, helperEnd) + source.slice(muteStart, muteEnd) + source.slice(start, end), { loader: 'ts', format: 'cjs' }).code;

async function scenario(name) {
  const rooms = [];
  let status = 'idle', message = '', diagnosticPosts = 0, muted = false, peerSpeaking = false, audioBlocked = false, transportReconnecting = false;
  let releaseAudio;
  const delayedAudio = new Promise(resolve => { releaseAudio = resolve; });
  const diagnosticBodies = [];
  let releaseDiagnostic;
  const deferredDiagnostic = new Promise(resolve => { releaseDiagnostic = resolve; });
  let releaseToken;
  const delayedToken = new Promise(resolve => { releaseToken = resolve; });
  let tokenCalls = 0, privateCalls = 0;
  const noop = () => {};
  const roomRef = { current: null };
  const connectingRoomRef = { current: null };
  const intentionalEndRef = { current: false };
  const callEpochRef = { current: 0 };
  const mutedIntentRef = { current: false };
  const muteRequestRef = { current: null };
  const ConnectionState = { Connected: 'connected', Disconnected: 'disconnected' };
  const DisconnectReason = { ROOM_DELETED: 5 };
  class Room {
    constructor() {
      this.connected = false;
      this.state = ConnectionState.Disconnected;
      this.disconnects = 0;
      this.microphoneEnables = 0;
      this.microphoneStates = [];
      this.events = new Map();
      this.canPlaybackAudio = true;
      this.audioAttempts = 0;
      this.localParticipant = { setMicrophoneEnabled: async (enabled) => {
        this.microphoneStates.push(enabled);
        if (enabled) this.microphoneEnables++;
        if (!enabled && name === 'mute_failure') throw Error('Mute failed');
        if (['microphone_denied', 'cleanup_failure'].includes(name)) throw Error('Permission denied');
        if (name === 'microphone_missing') throw Error('Requested device not found');
        if (name === 'startup_disconnect_without_rejection') {
          this.connected = false;
          await this.events.get('Disconnected')?.();
        }
      } };
      rooms.push(this);
    }
    async startAudio() {
      this.audioAttempts++;
      if (this.audioAttempts === 1) return; // initial gesture warmup
      if (name === 'playback_cannot_unlock') throw Error('Playback denied');
      if (name === 'stale_playback') await delayedAudio;
      if (name !== 'playback_still_blocked') this.canPlaybackAudio = true;
    }
    on(event, handler) { this.events.set(event, handler); return this; }
    async connect(url, token) {
      assert.equal(url, 'wss://fixture.invalid');
      assert.equal(token, 'offline-fixture-token');
      if (name === 'connect_failure') throw Error('Connection failed');
      if (name === 'startup_disconnect') {
        await this.events.get('Disconnected')?.();
        throw Error('Connection failed during startup');
      }
      if (name === 'end_during_reconnect' && rooms.length === 2) {
        intentionalEndRef.current = true;
        status = 'idle';
        const pending = connectingRoomRef.current;
        connectingRoomRef.current = null;
        await pending?.disconnect();
      }
      this.connected = true;
      this.state = ConnectionState.Connected;
    }
    async disconnect() {
      this.disconnects++;
      this.connected = false;
      this.state = ConnectionState.Disconnected;
      await this.events.get('Disconnected')?.();
      if (name === 'cleanup_failure') throw Error('Cleanup failed');
    }
  }
  const context = vm.createContext({
    Error, Room, status,
    useCallback: fn => fn,
    endCall: note => {
      intentionalEndRef.current = true;
      callEpochRef.current++;
      const room = roomRef.current;
      roomRef.current = null;
      connectingRoomRef.current = null;
      void room?.disconnect();
      status = 'idle'; message = note;
    },
    RoomEvent: new Proxy({}, { get: (_, key) => String(key) }),
    Track: { Kind: { Audio: 'audio' } }, ConnectionState, DisconnectReason,
    onLiveTurn: noop, setTimeout: fn => { fn(); return 0; },
    crypto: { randomUUID: () => 'offline-fixture-uuid' },
    roomRef, connectingRoomRef, intentionalEndRef, callEpochRef, mutedIntentRef, muteRequestRef,
    setMuted: value => { muted = value; },
    lastActivityRef: { current: Date.now() }, connectedAtRef: { current: 0 }, lastVoiceRef: { current: 0 },
    sessionIdRef: { current: '' }, sessionStartRef: { current: Date.now() },
    setStatus: value => { status = value; }, setMessage: value => { message = typeof value === 'function' ? value(message) : value; },
    setTransportReconnecting: value => { transportReconnecting = value; }, setPeerSpeaking: value => { peerSpeaking = value; }, setMicSpeaking: noop, setAudioBlocked: value => { audioBlocked = value; }, setSeconds: noop,
    issuePrivateVoiceRoom: async (key, ownsCall) => {
      privateCalls++;
      assert.equal(key, "fixture-one-time-key");
      assert.equal(ownsCall(), true);
      if (name === "private_refused") throw Error("Private voice refused");
      return {server_url: "wss://fixture.invalid", token: "offline-fixture-token"};
    },
    requestJson: async () => {
      if (++tokenCalls === 1 && name === 'stale_token') await delayedToken;
      if (name === 'token_failure') throw Error('Token endpoint unavailable');
      return { server_url: 'wss://fixture.invalid', token: 'offline-fixture-token' };
    },
    clearAudioElements: noop, IDLE_TIMEOUT_MS: 180000, HARD_CAP_MS: 1800000,
    window: { setTimeout: fn => { fn(); return 0; } },
    document: { querySelectorAll: () => [] }, apiBase: () => '',
    fetch: async (_url, opts) => {
      diagnosticPosts++;
      diagnosticBodies.push(JSON.parse(opts.body));
      if (name === 'stale_diagnostic') await deferredDiagnostic;
      return { ok: true };
    },
    console, Date, Math,
  });
  vm.runInContext(js + '\nglobalThis.runActualStartCall = startCall; globalThis.runActualToggleMute = toggleMute; globalThis.runActualRetryAudio = retryAudio;', context);
  const firstStart = context.runActualStartCall(name.startsWith('private_') ? 'fixture-one-time-key' : undefined);
  if (name === 'stale_token') {
    intentionalEndRef.current = true;
    callEpochRef.current++;
    connectingRoomRef.current = null;
    status = 'idle';
    await rooms[0].disconnect();
    await context.runActualStartCall();
    releaseToken();
  }
  await firstStart;
  await Promise.resolve();
  if (name === 'muted_reconnect' || name === 'mute_failure') {
    context.status = 'connected';
    await context.runActualToggleMute();
    if (name === 'muted_reconnect') assert.equal(muted, true);
  }
  if (['reconnect_success', 'reconnect_twice', 'end_during_reconnect', 'muted_reconnect', 'stale_room_event'].includes(name)) {
    const original = rooms[0];
    original.connected = false;
    original.state = ConnectionState.Disconnected;
    await original.events.get('Disconnected')?.();
    if (name === 'stale_room_event') {
      const current = roomRef.current;
      await original.events.get('Disconnected')?.(DisconnectReason.ROOM_DELETED);
      await original.events.get('ActiveSpeakersChanged')?.([{identity:"old-peer"}]);
      assert.equal(peerSpeaking, false, 'stale media event cannot set the new room speaking');
      assert.equal(roomRef.current, current, 'a stale room event cannot replace or clear the current room');
      assert.equal(rooms.length, 2);
    }
    if (name === 'reconnect_twice') {
      const replacement = roomRef.current;
      replacement.connected = false;
      replacement.state = ConnectionState.Disconnected;
      await replacement.events.get('Disconnected')?.();
    }
  }
  if (['playback_recovers', 'playback_cannot_unlock', 'playback_still_blocked', 'stale_playback'].includes(name)) {
    const original = rooms[0];
    original.canPlaybackAudio = false;
    await original.events.get('AudioPlaybackStatusChanged')?.();
    assert.equal(audioBlocked, true, 'SDK playback denial must show Enable sound');
    context.status = 'connected';
    const retry = context.runActualRetryAudio();
    if (name === 'stale_playback') {
      original.state = ConnectionState.Disconnected;
      await original.events.get('Disconnected')?.();
      const replacement = roomRef.current;
      replacement.canPlaybackAudio = false;
      await replacement.events.get('AudioPlaybackStatusChanged')?.();
      releaseAudio();
      await retry;
      assert.equal(audioBlocked, true, 'old success cannot clear a replacement room denial');
      original.canPlaybackAudio = true;
      await original.events.get('AudioPlaybackStatusChanged')?.();
      assert.equal(audioBlocked, true, 'stale status cannot clear replacement denial');
    } else {
      await retry;
      assert.equal(audioBlocked, name !== 'playback_recovers');
      assert.equal(rooms.length, 1, 'sound recovery never opens a new room');
      assert.equal(tokenCalls, 1, 'sound recovery never fetches another token');
      assert.equal(original.microphoneEnables, 1, 'sound recovery never republishes the mic');
    }
  }
  if (name === 'sdk_reconnect') {
    const room = rooms[0];
    await room.events.get('ActiveSpeakersChanged')?.([{identity:'agent-fixture'}]);
    assert.equal(peerSpeaking, true);
    room.state = 'reconnecting';
    await room.events.get('Reconnecting')?.();
    assert.equal(transportReconnecting, true);
    assert.equal(peerSpeaking, false);
    assert.match(message, /interrupted/);
    assert.equal(status, 'connected');
    await room.events.get('ActiveSpeakersChanged')?.([{identity:'agent-fixture'}]);
    assert.equal(peerSpeaking, false);
    await room.events.get('Reconnected')?.();
    assert.equal(transportReconnecting, true, 'contradictory SDK state cannot restore');
    room.state = ConnectionState.Connected;
    room.canPlaybackAudio = false;
    await room.events.get('Reconnected')?.();
    assert.equal(transportReconnecting, false);
    assert.equal(audioBlocked, true);
    assert.match(message, /restored.*task history/);
    assert.equal(rooms.length, 1);
    assert.equal(tokenCalls, 1);
    assert.equal(room.microphoneEnables, 1);
    await room.events.get('ActiveSpeakersChanged')?.([{identity:'agent-fixture'}]);
    assert.equal(peerSpeaking, true);
  }
  if (name === 'private_disconnect') {
    const original = rooms[0];
    original.connected = false;
    original.state = ConnectionState.Disconnected;
    await original.events.get('Disconnected')?.();
  }
  if (name === 'private_sdk_reconnect') {
    const original = rooms[0];
    original.state = "reconnecting";
    await original.events.get('Reconnecting')?.();
    await Promise.resolve();
    assert.equal(original.microphoneEnables, 1);
  }
  if (name === 'stale_diagnostic') {
    const first = rooms[0];
    const originalIdentifier = context.sessionIdRef.current;
    intentionalEndRef.current = true;
    callEpochRef.current++;
    roomRef.current = null;
    status = 'idle';
    const oldClose = first.disconnect();
    context.status = 'idle';
    await context.runActualStartCall();
    const newer = roomRef.current;
    assert.equal(newer, rooms[1]);
    releaseDiagnostic();
    await oldClose;
    await Promise.resolve();
    assert.equal(roomRef.current, newer, 'old diagnostics cannot clear a newer call');
    assert.equal(status, 'connected');
    assert.equal(diagnosticBodies[0].session_id, originalIdentifier);
  }
  const failures = ['microphone_denied', 'microphone_missing', 'token_failure', 'connect_failure', 'startup_disconnect', 'startup_disconnect_without_rejection', 'cleanup_failure', 'private_refused'];
  if (failures.includes(name)) {
    assert.equal(status, 'error', name + ': preserve the real setup error');
    assert.equal(rooms.length, 1, name + ': never resurrect a failed startup');
    assert.equal(rooms[0].disconnects, 1, name + ': disconnect the locally allocated room');
    assert.equal(rooms[0].connected, false, name + ': no connected room after successful cleanup');
    assert.equal(roomRef.current, null, name + ': no dangling component ref');
    assert.equal(diagnosticPosts, 0, name + ': not a completed voice session');
    if (name === 'cleanup_failure') assert.match(message, /Mic permission denied/, 'Cleanup must not mask the original error');
  } else if (name === 'private_disconnect' || name === 'private_sdk_reconnect') {
    assert.equal(status, 'idle');
    assert.equal(rooms.length, 1, 'private room must never reconnect with stale token');
    assert.equal(roomRef.current, null);
    assert.match(message, /authenticate again/);
  } else if (name === 'mute_failure') {
    assert.equal(status, 'idle');
    assert.equal(roomRef.current, null);
    assert.match(message, /mute failed/i);
  } else if (name === 'stale_token') {
    assert.equal(rooms.length, 2);
    assert.equal(rooms[0].microphoneEnables, 0, 'stale token must not activate old mic');
    assert.equal(roomRef.current, rooms[1]);
    assert.equal(status, 'connected');
  } else if (name === 'stale_playback') {
    assert.equal(rooms.length, 2);
    assert.equal(roomRef.current, rooms[1]);
  } else if (name === 'stale_diagnostic') {
    assert.equal(rooms.length, 2);
    assert.equal(roomRef.current, rooms[1]);
    assert.equal(status, 'connected');
  } else if (['reconnect_success', 'reconnect_twice', 'end_during_reconnect', 'muted_reconnect', 'stale_room_event'].includes(name)) {
    assert.equal(status, name === 'end_during_reconnect' ? 'idle' : 'connected');
    assert.equal(rooms.length, name === 'reconnect_twice' ? 3 : 2);
    if (name === 'end_during_reconnect') {
      assert.equal(rooms[1].microphoneEnables, 0, 'End during connect must prevent microphone publication');
      assert.equal(roomRef.current, null);
    } else {
      const current = rooms.at(-1);
      assert.equal(roomRef.current, current);
      assert.equal(current.microphoneEnables, name === 'muted_reconnect' ? 0 : 1);
      if (name === 'muted_reconnect') {
        assert.equal(mutedIntentRef.current, true);
        assert.match(message, /microphone remains muted/i);
        context.status = 'connected';
        await context.runActualToggleMute();
        assert.equal(current.microphoneEnables, 1, 'only explicit owner unmute publishes a replacement microphone');
      }
      for (const event of ['AudioPlaybackStatusChanged', 'TrackSubscribed', 'TranscriptionReceived', 'DataReceived', 'TrackUnsubscribed', 'ActiveSpeakersChanged', 'ConnectionQualityChanged', 'Disconnected']) {
        assert.equal(current.events.has(event), true, `replacement room must subscribe to ${event}`);
      }
      assert.equal(connectingRoomRef.current, null);
    }
  } else {
    assert.equal(status, 'connected');
    assert.equal(roomRef.current, rooms[0]);
    if (name === 'server_room_deleted') {
      await rooms[0].events.get('Disconnected')?.(DisconnectReason.ROOM_DELETED);
      assert.equal(status, 'idle');
      assert.equal(rooms.length, 1, 'deleted current room must never redial');
      assert.equal(tokenCalls, 1);
      assert.equal(roomRef.current, null);
      assert.equal(diagnosticPosts, 1);
    }
    if (name === 'intentional_end') {
      intentionalEndRef.current = true;
      await rooms[0].disconnect();
      assert.equal(status, 'idle');
      assert.equal(rooms.length, 1, 'Intentional End must not reconnect');
      assert.equal(diagnosticPosts, 1, 'A real established session still posts diagnostics');
    }
  }
  if (name.startsWith('private_')) {
    assert.equal(privateCalls, 1);
    assert.equal(tokenCalls, 0, 'private refusal must never silently fall back to anonymous');
  }
  return { name, state: 'passed', rooms_created: rooms.length, disconnect_calls: rooms[0].disconnects, diagnostic_posts: diagnosticPosts };
}

(async () => {
  const tests = [];
  for (const name of ['microphone_denied', 'microphone_missing', 'token_failure', 'connect_failure', 'startup_disconnect', 'startup_disconnect_without_rejection', 'cleanup_failure', 'successful_startup', 'intentional_end', 'reconnect_success', 'reconnect_twice', 'end_during_reconnect', 'muted_reconnect', 'mute_failure', 'stale_diagnostic', 'stale_room_event', 'stale_token', 'playback_recovers', 'playback_cannot_unlock', 'playback_still_blocked', 'stale_playback', 'sdk_reconnect', 'server_room_deleted', 'private_start', 'private_disconnect', 'private_sdk_reconnect', 'private_refused']) {
    const result = await scenario(name);
    tests.push(result);
  }
  console.log(JSON.stringify({ state: 'passed', network_calls: 0, owner_audio_accepted: false, source_sha256: crypto.createHash('sha256').update(source).digest('hex'), tests }, null, 2));
})().catch(error => { console.error(error); process.exitCode = 1; });
