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
      createRoot(document.querySelector("main")).render(<VoiceCall linkRef={window.controls} />);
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
          export class Room {
            constructor() {
              rooms.push(this);
              this.events = {};
              this.mic = [];
              this.localParticipant = {setMicrophoneEnabled: async enabled => this.mic.push(enabled)};
            }
            on(key, cb) { this.events[key] = cb; }
            async connect() { this.state = "connected"; }
            async startAudio() {}
            async disconnect() {
              this.state = "disconnected";
              await this.events.Disconnected?.();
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
