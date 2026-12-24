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
const js = esbuild.transformSync(source.slice(muteStart, muteEnd) + source.slice(start, end), { loader: 'ts', format: 'cjs' }).code;

async function scenario(name) {
  const rooms = [];
  let status = 'idle', message = '', diagnosticPosts = 0, muted = false, peerSpeaking = false;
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
  class Room {
    constructor() {
      this.connected = false;
      this.state = ConnectionState.Disconnected;
      this.disconnects = 0;
      this.microphoneEnables = 0;
      this.microphoneStates = [];
      this.events = new Map();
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
    async startAudio() {}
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
    Track: { Kind: { Audio: 'audio' } }, ConnectionState,
    crypto: { randomUUID: () => 'offline-fixture-uuid' },
    roomRef, connectingRoomRef, intentionalEndRef, callEpochRef, mutedIntentRef, muteRequestRef,
    setMuted: value => { muted = value; },
    lastActivityRef: { current: Date.now() }, connectedAtRef: { current: 0 },
    sessionIdRef: { current: '' }, sessionStartRef: { current: Date.now() },
    setStatus: value => { status = value; }, setMessage: value => { message = typeof value === 'function' ? value(message) : value; },
    setPeerSpeaking: value => { peerSpeaking = value; }, setMicSpeaking: noop, setAudioBlocked: noop, setSeconds: noop,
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
  vm.runInContext(js + '\nglobalThis.runActualStartCall = startCall; globalThis.runActualToggleMute = toggleMute;', context);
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
      await original.events.get('Disconnected')?.();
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
  if (name === 'private_disconnect') {
    const original = rooms[0];
    original.connected = false;
    original.state = ConnectionState.Disconnected;
    await original.events.get('Disconnected')?.();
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
  } else if (name === 'private_disconnect') {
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
      for (const event of ['TrackSubscribed', 'TranscriptionReceived', 'DataReceived', 'TrackUnsubscribed', 'ActiveSpeakersChanged', 'ConnectionQualityChanged', 'Disconnected']) {
        assert.equal(current.events.has(event), true, `replacement room must subscribe to ${event}`);
      }
      assert.equal(connectingRoomRef.current, null);
    }
  } else {
    assert.equal(status, 'connected');
    assert.equal(roomRef.current, rooms[0]);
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
  for (const name of ['microphone_denied', 'microphone_missing', 'token_failure', 'connect_failure', 'startup_disconnect', 'startup_disconnect_without_rejection', 'cleanup_failure', 'successful_startup', 'intentional_end', 'reconnect_success', 'reconnect_twice', 'end_during_reconnect', 'muted_reconnect', 'mute_failure', 'stale_diagnostic', 'stale_room_event', 'stale_token', 'private_start', 'private_disconnect', 'private_refused']) {
    const result = await scenario(name);
    tests.push(result);
  }
  console.log(JSON.stringify({ state: 'passed', network_calls: 0, owner_audio_accepted: false, source_sha256: crypto.createHash('sha256').update(source).digest('hex'), tests }, null, 2));
})().catch(error => { console.error(error); process.exitCode = 1; });
