// Compile the real voice controls against an offline room. No token or mic access.
const esbuild = require("esbuild");
const path = require("node:path");
const ui = path.resolve(__dirname, "../../../FRIDAY/ui");
esbuild.build({
  stdin: {
    contents: `
      import {createRoot} from "react-dom/client";
      import {VoiceCall} from "./components/VoiceCall";
      window.controls = {current:null};
      window.turns = [];
      window.mount = () => {
        window.root = createRoot(document.querySelector("main"));
        root.render(<VoiceCall linkRef={window.controls} onLiveTurn={t => turns.push(t.text)}
          onPhase={p => window.phase = p} />);
      };
      mount();
    `,
    resolveDir: ui, loader: "tsx",
  },
  bundle: true, platform: "browser", jsx: "automatic",
  outfile: process.argv[2],
  absWorkingDir: ui,
  define: { "process.env.NODE_ENV": '"production"' },
  plugins: [{
    name: "offline",
    setup(build) {
      build.onResolve({filter: /^(@\/lib\/wire|livekit-client)$/}, args =>
        ({path: args.path, namespace: "mock"}));
      build.onLoad({filter: /.*/, namespace: "mock"}, args => ({
        contents: args.path === "livekit-client" ? `
          window.rooms = [];
          window.tracks = [];
          export async function createLocalAudioTrack(options) {
            if (!options.noiseSuppression || !options.echoCancellation || !options.autoGainControl)
              throw Error("Missing capture processing");
            const track = {
              stopped: false,
              stop() { this.stopped = true; },
              async unmute() {
                await this.participant.setMicrophoneEnabled(true);
                // Simulate the SDK finishing a device restart after disconnect.
                this.stopped = false;
              },
            };
            tracks.push(track);
            await window.acquireGate?.();
            return track;
          }
          export class Room {
            constructor() {
              rooms.push(this);
              this.events = {};
              this.mic = [];
              this.localParticipant = {
                setMicrophoneEnabled: async enabled => this.mic.push(enabled),
                publishTrack: async track => {
                  track.participant = this.localParticipant;
                  this.mic.push(true);
                  await window.publishGate?.();
                },
              };
            }
            on(key, cb) { this.events[key] = cb; }
            async connect() {
              this.state = "connected";
              if (window.dropOnConnect) await this.disconnect();
            }
            async startAudio() {}
            async disconnect() {
              await Promise.resolve();
              if (this.state === "disconnected") return;
              this.state = "disconnected";
              // LiveKit emits synchronously without awaiting async handlers.
              this.events.Disconnected?.();
            }
          }
          export const Track = {Kind:{Audio:"audio"}};
          export const RoomEvent = new Proxy({}, {get: (o,k) => k});
          export const ConnectionState = {Connected:"connected"};
        ` : `
          export const requestJson = async () => window.tokenGate ? window.tokenGate() : ({});
          export const fetchWorker = async () => null, apiBase = () => "", durationClock = () => "";
        `,
      }));
    },
  }],
}).catch(() => process.exit(1));
