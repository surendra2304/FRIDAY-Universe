import assert from "node:assert/strict";
import { freezeFrame, submitVisionFrame, type FrozenFrame } from "./visionFrame.ts";

const data = "data:image/jpeg;base64,QUJD";
let drawn: number[] = [];
const canvas = {
  width: 0, height: 0,
  getContext: () => ({ drawImage: (_: unknown, ...args: number[]) => { drawn = args; } }),
  toDataURL: (mime: string, quality: number) => {
    assert.equal(mime, "image/jpeg"); assert.equal(quality, 0.82); return data;
  },
} as unknown as HTMLCanvasElement;
const video = { readyState: 2, videoWidth: 2560, videoHeight: 1440 } as HTMLVideoElement;
const selected = freezeFrame(video, "screen", () => canvas);
assert.deepEqual(drawn, [0, 0, 1280, 720]);
assert.deepEqual(selected, { dataUrl: data, jpegBase64: "QUJD", source: "screen", width: 1280, height: 720 });
assert.equal(canvas.width,0);
assert.throws(() => freezeFrame({ readyState: 1 } as HTMLVideoElement, "camera", () => canvas), /not produced/);
let requests = 0;
const token = async () => ({ "X-FRIDAY-Control-Token": "fixture-token" });
const resultFetch = (async (url: RequestInfo | URL, init?: RequestInit) => {
  requests++;
  assert.equal(url, "/api/vision/frame");
  assert.equal(init?.credentials, "omit");
  assert.equal(init?.redirect, "error");
  assert.equal(init?.cache, "no-store");
  assert.deepEqual(JSON.parse(String(init?.body)), {
    consent: true, destination: "google-gemini", source:"screen",
    question:"Describe", jpeg_base64:"QUJD",
  });
  assert.deepEqual(init?.headers, {"Content-Type":"application/json","X-FRIDAY-Control-Token":"fixture-token"});
  return new Response(JSON.stringify({answer:"Observed blue.",provider:"Google Gemini",model:"gemini-fixture"}), { status:200 });
}) as typeof fetch;
assert.equal(requests,0); // freezing does not upload
const answer = await submitVisionFrame(selected,"Describe",new AbortController().signal,token,resultFetch);
assert.equal(answer.answer, "Observed blue.");
assert.equal(requests,1);
await assert.rejects(submitVisionFrame(selected, "Describe",new AbortController().signal,async()=>({}),resultFetch),/owner key/);
assert.equal(requests,1);
let permit!: (headers: Record<string,string>)=>void;
const aborted = new AbortController();
const pending = submitVisionFrame(selected,"Describe",aborted.signal,()=>new Promise(resolve=>{permit=resolve;}),resultFetch);
await Promise.resolve();
aborted.abort();
permit({"X-FRIDAY-Control-Token":"fixture-token"});
await assert.rejects(pending,{name:"AbortError"});
assert.equal(requests,1);
const hangingAuth = new AbortController();
const waitingAuth=submitVisionFrame(selected,"Describe",hangingAuth.signal,()=>new Promise(()=>{}),resultFetch);
hangingAuth.abort();
await assert.rejects(waitingAuth,{name:"AbortError"});
assert.equal(requests,1);
await assert.rejects(submitVisionFrame({...selected,dataUrl:"other"} as FrozenFrame,"Describe",new AbortController().signal,token,resultFetch),/invalid/);
assert.equal(requests,1);
const deniedFetch = (async()=> {requests++; return new Response("raw private upstream error",{status:401});}) as typeof fetch;
await assert.rejects(submitVisionFrame(selected,"Describe",new AbortController().signal,token,deniedFetch),/session expired/);
assert.equal(requests,2); // no automatic retry
const invalidFetch = (async()=> new Response(JSON.stringify({answer:"result",provider:"unexpected",model:"gemini-fixture"}),{status:200})) as typeof fetch;
await assert.rejects(submitVisionFrame(selected,"Describe",new AbortController().signal,token,invalidFetch),/verified model response/);
const late = new AbortController();
let complete!: (response: Response)=>void;
const lateFetch = (()=>new Promise<Response>(resolve=>{complete=resolve;})) as typeof fetch;
const lateResult = submitVisionFrame(selected,"Describe",late.signal,token,lateFetch);
await new Promise(resolve=>setTimeout(resolve,0));
late.abort();
complete(new Response(JSON.stringify({answer:"late",provider:"Google Gemini",model:"gemini-fixture"}),{status:200}));
await assert.rejects(lateResult,{name:"AbortError"});
console.log("visionFrame.test: capture, explicit upload, auth, revoke, invalid response and no-retry checks passed");
