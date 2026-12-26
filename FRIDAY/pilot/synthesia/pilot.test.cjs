const {test} = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const path = require("node:path");

function fixture({consent=true, failure=false, url="wss://example.invalid", delayMic=false, blockDisable=false}={}) {
  const events = [], elements = {}, timers = [];
  for (const id of ["start","stop","status","file","consent","media"])
    elements[id] = {value:"", checked: false, disabled:false, textContent:""};
  const attach = { pause(){}, remove(){}, srcObject:null };
  const roomHandlers = {}, pubs = [], instances = [], pageHandlers = {};
  let resolveMic;
  const micGate = new Promise(resolve => { resolveMic = resolve; });
  elements.media.querySelectorAll = () => [attach];
  elements.media.appendChild = el => events.push(["attached",el]);
  elements.file.files = [{text:async()=>JSON.stringify({
    url, token:"fake-ephemeral",
    avatar_identity:"friday-pilot-avatar", expires_at:Date.now()/1000+60
  })}];
  elements.consent.checked = consent;
  class Room {
    constructor(){
      instances.push(this);
      this.remoteParticipants = new Map();
      this.localParticipant = {setMicrophoneEnabled:async value=>{events.push(["mic",value]);
        if(value && delayMic) {await micGate;events.push(["mic-completed",true]);}
        if(!value && blockDisable) await micGate;
      }};
    }
    on(name, fn){roomHandlers[name]=fn;}
    async connect(url,token,opts){
      events.push(["connect",url,opts.autoSubscribe]);
      assert.equal(token,"fake-ephemeral");
      if(failure) throw Error("synthetic network failure");
      const pub = {kind:"video",setSubscribed:v=>pubs.push(v)};
      this.remoteParticipants.set("avatar",{identity:"friday-pilot-avatar",
        trackPublications:new Map([["p",pub]])});
      this.remoteParticipants.set("other",{identity:"another",trackPublications:new Map([["p",pub]])});
    }
    async startAudio(){events.push(["audio"]);}
    async disconnect(){events.push(["disconnect"]);}
  }
  const sandbox={
    URL, document:{getElementById:id=>elements[id]},window:{LivekitClient:{Room,
      RoomEvent:Object.fromEntries(["TrackPublished","TrackSubscribed","TrackUnsubscribed","Disconnected","Reconnecting"].map(x=>[x,x]))},
      addEventListener(name,fn){pageHandlers[name]=fn;}},clearTimeout(){},setTimeout(fn){timers.push(fn);return 1;}
  };
  vm.runInNewContext(fs.readFileSync(path.join(__dirname,"pilot.js"),"utf8"),sandbox);
  return {elements,events,pubs,timers,roomHandlers,instances,attach,resolveMic,pageHandlers};
}

test("no consent, no connection or microphone",async()=>{
 const f=fixture({consent:false});
 await f.elements.start.onclick();
 assert.equal(f.instances.length,0);
});
test("audio/video only from avatar; consented microphone; Stop disconnects",async()=>{
 const f=fixture();
 await f.elements.start.onclick();
 assert.deepEqual(f.events,[["connect","wss://example.invalid",false],["audio"],["mic",true]]);
 assert.deepEqual(f.pubs,[true]);
 const track={kind:"video",attach:()=>f.attach};
 f.roomHandlers.TrackSubscribed(track,{}, {identity:"other"});
 f.roomHandlers.TrackSubscribed(track,{}, {identity:"friday-pilot-avatar"});
 assert.equal(f.events.filter(e=>e[0]==="attached").length,1);
 await f.elements.stop.onclick();
 assert.deepEqual(f.events.slice(-2),[["mic",false],["disconnect"]]);
 assert.equal(f.elements.consent.checked,false);
 assert.equal(f.elements.start.disabled,false);
});
test("connection failure suppresses mic and automatic retry",async()=>{
 const f=fixture({failure:true});
 await f.elements.start.onclick();
 assert.equal(f.instances.length,1);
 assert(!f.events.some(e=>e[0]==="mic" && e[1]===true));
 assert.equal(f.elements.status.textContent,"Pilot unavailable; no automatic retry");
});

for(const url of ["wss://user:secret@example.invalid","wss://example.invalid?token=x","ws://example.invalid"]) {
 test("unsafe room URL denied before connecting: "+url,async()=>{
   const f=fixture({url});
   await f.elements.start.onclick();
   assert.equal(f.instances.length,0);
 });
}
test("Stop during pending microphone enable disables again after late completion",async()=>{
 const f=fixture({delayMic:true});
 const starting=f.elements.start.onclick();
 while(!f.events.some(e=>e[0]==="mic"&&e[1]===true)) await new Promise(setImmediate);
 await f.elements.stop.onclick();
 assert.equal(f.elements.status.textContent,"Disconnected");
 f.resolveMic();
 await starting;
 assert.deepEqual(f.events.slice(-3),[["mic-completed",true],["mic",false],["disconnect"]]);
 assert.equal(f.timers.length,0);
 assert.equal(f.elements.consent.checked,false);
});
test("pagehide disconnects even while disable waits and late microphone startup is fenced",async()=>{
 const f=fixture({delayMic:true,blockDisable:true});
 const starting=f.elements.start.onclick();
 while(!f.events.some(e=>e[0]==="mic"&&e[1]===true)) await new Promise(setImmediate);
 f.pageHandlers.pagehide();
 await new Promise(setImmediate);
 assert(f.events.some(e=>e[0]==="disconnect"));
 assert.equal(f.elements.start.disabled,true);
 assert.equal(f.elements.status.textContent,"Page closed");
 f.resolveMic();
 await starting;
 assert.equal(f.timers.length,0);
 assert.deepEqual(f.events.slice(-2),[["mic",false],["disconnect"]]);
});

test("pagehide while join file is pending does not connect",async()=>{
 const f=fixture();
 let resolveFile;
 f.elements.file.files[0].text=()=>new Promise(resolve=>{resolveFile=resolve});
 const starting=f.elements.start.onclick();
 f.pageHandlers.pagehide();
 resolveFile(JSON.stringify({url:"wss://example.invalid",token:"fake-ephemeral",
    avatar_identity:"friday-pilot-avatar",expires_at:Date.now()/1000+60}));
 await starting;
 assert.equal(f.instances.length,0);
 assert.equal(f.elements.status.textContent,"Page closed");
});
