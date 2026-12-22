import assert from "node:assert/strict";
import { fetchHistory } from "./wire.ts";
import { setControlSessionStorage, storeControlKey, clearStoredControlKey } from "./controlSession.ts";

const storage = new Map<string,string>();
setControlSessionStorage({
  getItem: (key) => storage.get(key) ?? null,
  setItem: (key,value) => {storage.set(key,value);},
  removeItem: key => {storage.delete(key);}
});
const previousFetch = globalThis.fetch;
const previousWindow = Object.getOwnPropertyDescriptor(globalThis,"window");
let calls: { url:string; init?:RequestInit }[] = [];
let status = 200;
Object.defineProperty(globalThis,"window",{ configurable:true,value:{location:{origin:"https://friday.invalid",search:"?api=https://foreign.invalid"}}});
globalThis.fetch = (async (url, init) => {
  calls.push({url:String(url),init});
  return new Response(JSON.stringify({entries:[{id:"synthetic"}]}),{status});
}) as typeof fetch;
try {
  await assert.rejects(fetchHistory(5), (e:any) => e.code === "control-auth-required");
  assert.equal(calls.length,0);
  storeControlKey("synthetic-owner-key");
  const r = await fetchHistory(5);
  assert.equal(r.length,1);
  assert.equal(calls.length,1);
  assert.equal(calls[0].url,"/api/v1/conversation/history?limit=5");
  const headers = new Headers(calls[0].init?.headers);
  assert.equal(headers.get("X-FRIDAY-API-Key"),"synthetic-owner-key");
  assert.equal(headers.get("X-FRIDAY-Control-Token"),null);
  assert.equal(calls[0].init?.redirect,"error");
  assert.equal(calls[0].init?.mode,"same-origin");
  assert.equal(calls[0].init?.cache,"no-store");
  status = 401;
  await assert.rejects(fetchHistory(5),(e:any)=>e.code==="control-key-rejected");
  assert.equal(calls.length,2); // no retry via token or remote override
} finally {
  globalThis.fetch=previousFetch;
  if(previousWindow) Object.defineProperty(globalThis,"window",previousWindow);
  else Reflect.deleteProperty(globalThis,"window");
  clearStoredControlKey();
  setControlSessionStorage(null);
}
console.log("historyPrivacy.test.ts passed");
