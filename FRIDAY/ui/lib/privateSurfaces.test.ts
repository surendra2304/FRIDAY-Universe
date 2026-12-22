import assert from "node:assert/strict";
import {fetchMemories,fetchTimeline,fetchLive,fetchAutonomy,openActivitySocket} from "./wire.ts";
import {setControlSessionStorage,storeControlKey,clearStoredControlKey} from "./controlSession.ts";

const storage=new Map<string,string>();
setControlSessionStorage({getItem:k=>storage.get(k)??null,setItem:(k,v)=>{storage.set(k,v)},removeItem:k=>{storage.delete(k)}});
const calls: {url:string;init?:RequestInit}[]=[];
const tokens: {url:string; protocols:string[]}[]=[];
const origFetch=globalThis.fetch;
const props=["window","location","WebSocket"].map(k=>[k,Object.getOwnPropertyDescriptor(globalThis,k)] as const);
const token="fas1.9876543210."+"a".repeat(64);
class Socket {
  onmessage: unknown; onclose: unknown;
  constructor(url:string,protocols:string[]) {tokens.push({url,protocols});}
  close() {}
}
Object.defineProperty(globalThis,"location",{configurable:true,value:{origin:"https://friday.invalid",search:"?api=https://foreign.invalid"}});
Object.defineProperty(globalThis,"window",{configurable:true,value:{location:globalThis.location}});
Object.defineProperty(globalThis,"WebSocket",{configurable:true,value:Socket});
globalThis.fetch=(async (url,init)=>{
  calls.push({url:String(url),init});
  return new Response(JSON.stringify(String(url).endsWith("activity-session") ? {token,expires_at:9876543210} : []));
}) as typeof fetch;
try {
  await assert.rejects(fetchMemories());
  await assert.rejects(fetchTimeline());
  assert.equal(calls.length,0);
  storeControlKey("synthetic-owner-key");
  await fetchMemories();await fetchTimeline();await fetchLive();await fetchAutonomy();
  const socket=openActivitySocket(()=>{});
  await new Promise(r=>setTimeout(r,20));
  assert.deepEqual(calls.map(c=>c.url),["/api/memory/browser","/api/tasks/timeline","/api/agents/live","/api/autonomous/status","/api/private/activity-session"]);
  for(const call of calls){
    const headers =new Headers(call.init?.headers);
    assert.equal(headers.get("X-FRIDAY-API-Key"),"synthetic-owner-key");
    assert.equal(call.init?.mode,"same-origin");
    assert.equal(call.init?.redirect,"error");
    assert.equal(call.init?.cache,"no-store");
  }
  assert.equal(new Headers(calls[4].init?.headers).get("X-FRIDAY-Activity-Origin"),"https://friday.invalid");
  assert.deepEqual(tokens,[{url:"wss://friday.invalid/api/ws/activity",protocols:["friday-private-activity",token]}]);
  socket?.close();
}finally{
  clearStoredControlKey();setControlSessionStorage(null);globalThis.fetch=origFetch;
  for(const [k,v] of props) v?Object.defineProperty(globalThis,k,v):Reflect.deleteProperty(globalThis,k);
}
console.log("privateSurfaces.test.ts passed");
