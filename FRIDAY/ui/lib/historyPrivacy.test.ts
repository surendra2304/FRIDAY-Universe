import assert from "node:assert/strict";
import { fetchHistory, sendChat } from "./wire.ts";
import { setControlSessionStorage, authenticateControlSession, clearStoredControlKey } from "./controlSession.ts";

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
  if(String(url)==="/api/control/session"){
    const expiry=Math.floor(Date.now()/1000)+300;
    return new Response(JSON.stringify({token:"fcs1.1.a",expires_at:new Date(Date.now()+1200000).toISOString(),owner_read_token:`for1.${expiry}.${"1".repeat(32)}.${"a".repeat(64)}`,owner_read_expires_at:new Date(expiry*1000).toISOString()}));
  }
  calls.push({url:String(url),init});
  return new Response(JSON.stringify({entries:[{id:"synthetic"}]}),{status});
}) as typeof fetch;
try {
  await assert.rejects(fetchHistory(5), (e:any) => e.code === "control-auth-required");
  assert.equal(calls.length,0);
  await authenticateControlSession("synthetic-owner-key");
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
  const recall = "Quote my immediately preceding message in this chat exactly.";
  status=200;
  await assert.rejects(sendChat(recall),(e:any)=>e.code==="control-history-read-required");
  assert.equal(calls.length,2); // no generic chat request or raw elevation
  window.location.search="";
  await authenticateControlSession("synthetic-owner-key");
  await assert.rejects(sendChat(recall),(e:any)=>e.code==="control-history-read-required");
  assert.equal(calls.length,2);
  const composite = "Quote my last message and delete my tasks.";
  await sendChat(composite);
  assert.equal(calls.length,3);
  assert.equal(calls[2].url,"/api/chat");
  assert.equal(new Headers(calls[2].init?.headers).get("X-FRIDAY-API-Key"),null);
  assert.ok(new Headers(calls[2].init?.headers).get("X-FRIDAY-Owner-Read-Token"));
  assert.equal(calls[2].init?.redirect,"error");
  assert.equal(calls[2].init?.mode,"same-origin");
  assert.equal(calls[2].init?.cache,"no-store");
  status=401;
  await assert.rejects(sendChat(composite),(e:any)=>e.code==="control-key-rejected");
  assert.equal(calls.length,4); // no generic action retry or raw-key fallback
} finally {
  globalThis.fetch=previousFetch;
  if(previousWindow) Object.defineProperty(globalThis,"window",previousWindow);
  else Reflect.deleteProperty(globalThis,"window");
  clearStoredControlKey();
  setControlSessionStorage(null);
}
console.log("historyPrivacy.test.ts passed");
