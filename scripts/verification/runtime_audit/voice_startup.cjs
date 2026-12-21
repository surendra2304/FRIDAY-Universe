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
const start = source.indexOf('  async function startCall() {');
const end = source.indexOf('\n  return (', start);
assert(start >= 0 && end > start, 'Actual source boundary changed; inspect the harness, never substitute a mirror');
const mic = source.indexOf('  const micRef =');
const toggle = source.indexOf('  const toggleMute =');
assert(mic >= 0 && toggle > mic && start > toggle, 'Missing microphone and teardown helpers');
const js = esbuild.transformSync(source.slice(mic, toggle) + source.slice(start, end), { loader: 'ts', format: 'cjs' }).code;

async function scenario(name) {
  const rooms = [];
  const {forwardedCaller, participantSpeaker, upsertTurn} = await import(
    '../../../FRIDAY/ui/lib/voice-speaker.mjs'
  );
  const USER_TRANSCRIPT_TOPIC = "friday.user_transcript";
  let transcript = [];
  let status = 'idle', message = '', diagnosticPosts = 0;
  const noop = () => {};
  const roomRef = { current: null };
  const connectingRoomRef = { current: null };
  const intentionalEndRef = { current: false };
  const mutedIntentRef = { current: false };
  const ConnectionState = { Connected: 'connected', Disconnected: 'disconnected' };
  class Room {
    constructor() {
      this.connected = false;
      this.state = ConnectionState.Disconnected;
      this.disconnects = 0;
      this.microphoneEnables = 0;
      this.events = new Map();
      this.localParticipant = { publishTrack: async () => {
        this.microphoneEnables++;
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
    Error, Room, status, forwardedCaller, participantSpeaker, USER_TRANSCRIPT_TOPIC,
    onLiveTurn: turn => { transcript = upsertTurn(transcript, turn); },
    useRef: current => ({ current }), useCallback: fn => fn,
    pendingMicRoom: { current: null }, lastVoiceRef: { current: 0 },
    createLocalAudioTrack: async options => {
      assert.equal(options.noiseSuppression && options.echoCancellation && options.autoGainControl, true);
      if (['microphone_denied', 'cleanup_failure'].includes(name)) throw Error('Permission denied');
      if (name === 'microphone_missing') throw Error('Requested device not found');
      return { stop: noop };
    },
    RoomEvent: new Proxy({}, { get: (_, key) => String(key) }),
    Track: { Kind: { Audio: 'audio' } }, ConnectionState,
    crypto: { randomUUID: () => 'offline-fixture-uuid' },
    callGenerationRef: {current: 0},
    roomRef, connectingRoomRef, intentionalEndRef, mutedIntentRef, setMuted: noop, setMicPending: noop,
    lastActivityRef: { current: Date.now() }, connectedAtRef: { current: 0 },
    sessionIdRef: { current: '' }, sessionStartRef: { current: Date.now() },
    setStatus: value => { status = value; }, setMessage: value => { message = value; },
    setPeerSpeaking: noop, setMicSpeaking: noop, setAudioBlocked: noop, setSeconds: noop,
    requestJson: async () => {
      if (name === 'token_failure') throw Error('Token endpoint unavailable');
      return { server_url: 'wss://fixture.invalid', token: 'offline-fixture-token' };
    },
    clearAudioElements: noop, IDLE_TIMEOUT_MS: 180000, HARD_CAP_MS: 1800000,
    window: { setTimeout: fn => { fn(); return 0; } },
    document: { querySelectorAll: () => [] }, apiBase: () => '',
    fetch: async () => { diagnosticPosts++; return { ok: true }; },
    console, Date, Math,
  });
  vm.runInContext(js + '\nglobalThis.runActualStartCall = startCall;', context);
  await context.runActualStartCall();
  await Promise.resolve();
  if (['reconnect_success', 'reconnect_muted', 'reconnect_twice', 'end_during_reconnect'].includes(name)) {
    mutedIntentRef.current = name === 'reconnect_muted';
    const original = rooms[0];
    original.connected = false;
    original.state = ConnectionState.Disconnected;
    await original.events.get('Disconnected')?.();
    if (name === 'reconnect_twice') {
      const replacement = roomRef.current;
      replacement.connected = false;
      replacement.state = ConnectionState.Disconnected;
      await replacement.events.get('Disconnected')?.();
    }
  }
  const failures = ['microphone_denied', 'microphone_missing', 'token_failure', 'connect_failure', 'startup_disconnect', 'startup_disconnect_without_rejection', 'cleanup_failure'];
  if (failures.includes(name)) {
    assert.equal(status, 'error', name + ': preserve the real setup error');
    assert.equal(rooms.length, 1, name + ': never resurrect a failed startup');
    assert.equal(rooms[0].disconnects, 1, name + ': disconnect the locally allocated room');
    assert.equal(rooms[0].connected, false, name + ': no connected room after successful cleanup');
    assert.equal(roomRef.current, null, name + ': no dangling component ref');
    assert.equal(diagnosticPosts, 0, name + ': not a completed voice session');
    if (name === 'cleanup_failure') assert.match(message, /Mic permission denied/, 'Cleanup must not mask the original error');
  } else if (['reconnect_success', 'reconnect_muted', 'reconnect_twice', 'end_during_reconnect'].includes(name)) {
    assert.equal(status, name === 'end_during_reconnect' ? 'idle' : 'connected');
    assert.equal(rooms.length, name === 'reconnect_twice' ? 3 : 2);
    if (name === 'end_during_reconnect') {
      assert.equal(rooms[1].microphoneEnables, 0, 'End during connect must prevent microphone publication');
      assert.equal(roomRef.current, null);
    } else {
      const current = rooms.at(-1);
      assert.equal(roomRef.current, current);
      assert.equal(current.microphoneEnables, name === 'reconnect_muted' ? 0 : 1);
      for (const event of ['TrackSubscribed', 'TranscriptionReceived', 'DataReceived', 'TrackUnsubscribed', 'ActiveSpeakersChanged', 'ConnectionQualityChanged', 'Disconnected']) {
        assert.equal(current.events.has(event), true, `replacement room must subscribe to ${event}`);
      }
      const deliver = (room, isAgent, text, final) => room.events.get('DataReceived')(
        Buffer.from(JSON.stringify({id:"u-friday-offline--0", text, final})),
        {isAgent}, null, USER_TRANSCRIPT_TOPIC
      );
      deliver(rooms[0], true, 'stale', true);
      deliver(current, false, 'not the relay', true);
      rooms[0].events.get('TranscriptionReceived')([{id:'old',text:'stale',final:true}],{isAgent:true});
      assert.equal(transcript.length, 0);
      deliver(current, true, 'రేపు', false);
      deliver(current, true, 'రేపు check Stratex', true);
      deliver(current, true, 'late partial', false);
      current.events.get('TranscriptionReceived')(
        [{id:'0',text:'సరే',final:true}],{identity:'voice-worker',isAgent:true}
      );
      assert.equal(transcript.length, 2);
      assert.equal(transcript[0].text, 'రేపు check Stratex');
      assert.equal(transcript[0].speakerLabel, 'Caller');
      assert.equal(transcript[1].speakerLabel, 'FRIDAY');
      assert.equal(connectingRoomRef.current, null);
    }
  } else {
    assert.equal(status, 'connected');
    assert.equal(roomRef.current, rooms[0]);
    if (name === 'intentional_end') {
      vm.runInContext('endCall()', context);
      await Promise.resolve();
      assert.equal(status, 'idle');
      assert.equal(rooms.length, 1, 'Intentional End must not reconnect');
      assert.equal(diagnosticPosts, 1, 'A real established session still posts diagnostics');
    }
  }
  return { name, state: 'passed', rooms_created: rooms.length, disconnect_calls: rooms[0].disconnects, diagnostic_posts: diagnosticPosts };
}

(async () => {
  const tests = [];
  for (const name of ['microphone_denied', 'microphone_missing', 'token_failure', 'connect_failure', 'startup_disconnect', 'startup_disconnect_without_rejection', 'cleanup_failure', 'successful_startup', 'intentional_end', 'reconnect_success', 'reconnect_muted', 'reconnect_twice', 'end_during_reconnect']) {
    const result = await scenario(name);
    tests.push(result);
  }
  console.log(JSON.stringify({ state: 'passed', network_calls: 0, owner_audio_accepted: false, source_sha256: crypto.createHash('sha256').update(source).digest('hex'), tests }, null, 2));
})().catch(error => { console.error(error); process.exitCode = 1; });
