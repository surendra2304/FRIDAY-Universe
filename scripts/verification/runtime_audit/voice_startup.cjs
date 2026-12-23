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
const muteStart = source.indexOf('  const toggleMute = useCallback(');
const muteEnd = source.indexOf('  /* Keep one elapsed clock', muteStart);
assert(muteStart >= 0 && muteEnd > muteStart);
const js = esbuild.transformSync(source.slice(muteStart, muteEnd) + source.slice(start, end), { loader: 'ts', format: 'cjs' }).code;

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
  let tokenCalls = 0;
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
    Track: { Kind: { Audio: 'audio' } }, ConnectionState,
    crypto: { randomUUID: () => 'offline-fixture-uuid' },
    roomRef, connectingRoomRef, intentionalEndRef, callEpochRef, mutedIntentRef, muteRequestRef,
    setMuted: value => { muted = value; },
    lastActivityRef: { current: Date.now() }, connectedAtRef: { current: 0 }, lastVoiceRef: { current: Date.now() },
    sessionIdRef: { current: '' }, sessionStartRef: { current: Date.now() },
    setStatus: value => { status = value; }, setMessage: value => { message = typeof value === 'function' ? value(message) : value; },
    setTransportReconnecting: value => { transportReconnecting = value; }, setPeerSpeaking: value => { peerSpeaking = value; }, setMicSpeaking: noop, setAudioBlocked: value => { audioBlocked = value; }, setSeconds: noop,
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
  const firstStart = context.runActualStartCall();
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
  const failures = ['microphone_denied', 'microphone_missing', 'token_failure', 'connect_failure', 'startup_disconnect', 'startup_disconnect_without_rejection', 'cleanup_failure'];
  if (failures.includes(name)) {
    assert.equal(status, 'error', name + ': preserve the real setup error');
    assert.equal(rooms.length, 1, name + ': never resurrect a failed startup');
    assert.equal(rooms[0].disconnects, 1, name + ': disconnect the locally allocated room');
    assert.equal(rooms[0].connected, false, name + ': no connected room after successful cleanup');
    assert.equal(roomRef.current, null, name + ': no dangling component ref');
    assert.equal(diagnosticPosts, 0, name + ': not a completed voice session');
    if (name === 'cleanup_failure') assert.match(message, /Mic permission denied/, 'Cleanup must not mask the original error');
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
    if (name === 'intentional_end') {
      intentionalEndRef.current = true;
      await rooms[0].disconnect();
      assert.equal(status, 'idle');
      assert.equal(rooms.length, 1, 'Intentional End must not reconnect');
      assert.equal(diagnosticPosts, 1, 'A real established session still posts diagnostics');
    }
  }
  return { name, state: 'passed', rooms_created: rooms.length, disconnect_calls: rooms[0].disconnects, diagnostic_posts: diagnosticPosts };
}

async function hardCapScenario(name) {
  const clockStart = source.indexOf('  /* Keep one elapsed clock') >= 0
    ? source.indexOf('  /* Keep one elapsed clock') : source.indexOf('  /* Call clock');
  const clockEnd = source.indexOf('  /* Teardown', clockStart);
  assert(clockStart >= 0 && clockEnd > clockStart);
  const startJs = esbuild.transformSync(source.slice(start, end), {loader:'ts', format:'cjs'}).code;
  const clockJs = esbuild.transformSync(source.slice(clockStart, clockEnd), {loader:'ts', format:'cjs'}).code;
  let now = 100000, rooms = [], message = '', ends = [], callbacks = [], seconds = 0;
  let delay = 0, advanceConnect = 0, advanceMic = 0, ctx;
  const refs = Object.fromEntries(['roomRef','connectingRoomRef','intentionalEndRef','callEpochRef','mutedIntentRef','muteRequestRef','lastActivityRef','connectedAtRef','sessionIdRef','sessionStartRef','lastVoiceRef'].map(k => [k,{current:0}]));
  refs.roomRef.current = refs.connectingRoomRef.current = null;
  class FakeDate extends Date { static now() { return now; } }
  class Room {
    constructor() {
      this.events = new Map(); this.state = 'disconnected'; this.canPlaybackAudio = true;
      this.mic = []; this.disconnects = 0; rooms.push(this);
      this.localParticipant = {setMicrophoneEnabled: async v => { this.mic.push(v); if (rooms.length === 2) now += advanceMic; }};
    }
    on(k,f) { this.events.set(k,f); return this; }
    async startAudio() {}
    async connect() { if (rooms.length === 2) now += advanceConnect; this.state = 'connected'; }
    async disconnect() { this.disconnects++; this.state = 'disconnected'; await this.events.get('Disconnected')?.(); }
  }
  const noop = () => {};
  ctx = vm.createContext({ ...refs, Date:FakeDate, Room,
    RoomEvent:new Proxy({}, {get:(_,k)=>String(k)}), Track:{Kind:{Audio:'audio'}}, ConnectionState:{Connected:'connected'},
    crypto:{randomUUID:()=> 'synthetic-uuid'}, status:'idle', setStatus:x=>ctx.status=x,
    setMessage:x=>message=typeof x==='function'?x(message):x, setMuted:noop,
    setTransportReconnecting:noop, setPeerSpeaking:noop, setMicSpeaking:noop, setAudioBlocked:noop, setSeconds:x=>seconds=x,
    requestJson:async()=>({server_url:'fixture',token:'fixture'}), clearAudioElements:noop,
    apiBase:()=>'', fetch:async()=>({ok:true}),
    window:{setTimeout:fn=>{now+=delay;fn();return 1;}, setInterval:fn=>{callbacks.push(fn);return callbacks.length;}, clearInterval:noop},
    document:{querySelectorAll:()=>[]}, IDLE_TIMEOUT_MS:180000, HARD_CAP_MS:1800000,
    useEffect:fn=>fn(), endCall:note=>{
      ends.push(note); refs.callEpochRef.current++; refs.intentionalEndRef.current=true;
      const active=refs.roomRef.current,pending=refs.connectingRoomRef.current;
      refs.roomRef.current=refs.connectingRoomRef.current=null; refs.connectedAtRef.current=0; ctx.status='idle';
      void active?.disconnect(); if(pending!==active)void pending?.disconnect();
    }, console });
  vm.runInContext(startJs+'\nglobalThis.runStart=startCall;',ctx);
  const armClock=()=>{vm.runInContext(clockJs,ctx);return callbacks.at(-1);};
  await ctx.runStart(); const initial=refs.connectedAtRef.current;
  const drop=async()=>{const r=refs.roomRef.current;r.state='disconnected';await r.events.get('Disconnected')?.();};
  let ok=false;
  if(name==='preserve_anchor'){now+=60000;await drop();armClock()?.();ok=refs.connectedAtRef.current===initial&&seconds===60&&ctx.status==='connected';}
  if(name==='cap_timer_connected'){const tick=armClock();now=initial+1800000;refs.lastActivityRef.current=now;tick?.();ok=ends.length===1&&ctx.status==='idle';}
  if(name==='cap_timer_connecting'){ctx.status='connecting';const tick=armClock();now=initial+1800000;tick?.();ok=ends.length===1&&ctx.status==='idle';}
  if(name==='stale_timer'){const tick=armClock();ctx.endCall('fixture');await ctx.runStart();now+=1800001;refs.lastActivityRef.current=now;tick?.();ok=ends.length===1&&ctx.status==='connected';}
  if(name==='cap_before_backoff'){now=initial+1800000;refs.lastActivityRef.current=now;await drop();ok=ends.length===1&&rooms.length===1;}
  if(name==='cap_during_backoff'){now=initial+1799900;refs.lastActivityRef.current=now;delay=200;await drop();ok=ends.length===1&&rooms.length===1;}
  if(name==='cap_during_connect'){now=initial+1799900;refs.lastActivityRef.current=now;advanceConnect=200;await drop();ok=ends.length===1&&rooms.length===2&&rooms[1].mic.length===0&&rooms[1].disconnects>0;}
  if(name==='cap_during_mic'){now=initial+1799900;refs.lastActivityRef.current=now;advanceMic=200;await drop();ok=ends.length===1&&ctx.status==='idle'&&rooms[1].disconnects>0;}
  if(name==='normal_quiet_timeout'){const tick=armClock();now=initial+180001;tick?.();ok=ends.length===1&&ends[0].includes('quiet');}
  if(name==='initial_opening_ignored'){ctx.endCall('fixture');ctx.status='connecting';const tick=armClock();now+=1800001;tick?.();ok=ends.length===1;}
  assert.equal(ok,true,`hard cap regression: ${name}`);
  return {name,state:'passed',rooms_created:rooms.length,disconnect_calls:rooms[0].disconnects};
}

(async () => {
  const tests = [];
  for (const name of ['microphone_denied', 'microphone_missing', 'token_failure', 'connect_failure', 'startup_disconnect', 'startup_disconnect_without_rejection', 'cleanup_failure', 'successful_startup', 'intentional_end', 'reconnect_success', 'reconnect_twice', 'end_during_reconnect', 'muted_reconnect', 'mute_failure', 'stale_diagnostic', 'stale_room_event', 'stale_token', 'playback_recovers', 'playback_cannot_unlock', 'playback_still_blocked', 'stale_playback', 'sdk_reconnect']) {
    const result = await scenario(name);
    tests.push(result);
  }
  for (const name of ['preserve_anchor','cap_timer_connected','cap_timer_connecting','stale_timer','cap_before_backoff','cap_during_backoff','cap_during_connect','cap_during_mic','normal_quiet_timeout','initial_opening_ignored']) {
    tests.push(await hardCapScenario(name));
  }
  console.log(JSON.stringify({ state: 'passed', network_calls: 0, owner_audio_accepted: false, source_sha256: crypto.createHash('sha256').update(source).digest('hex'), tests }, null, 2));
})().catch(error => { console.error(error); process.exitCode = 1; });
