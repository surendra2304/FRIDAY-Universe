const fs=require('node:fs'), vm=require('node:vm'), {stripTypeScriptTypes}=require('node:module'), assert=require('node:assert/strict');
const src=fs.readFileSync(process.argv[2],'utf8');
function callback(anchor) {
  const s=src.indexOf(anchor)+anchor.length;
  assert(s>anchor.length);
  const e=src.indexOf("\n        });",s)+10;
  return stripTypeScriptTypes("("+src.slice(s,e)+")",{mode:'strip'});
}
function scenario() {
  let time=1000,current=true; const timers=[],ups=new Map(),emitted=[];
  let ctx=vm.createContext({Date:{now:()=>time},setTimeout:(fn,delay)=>timers.push({fn,at:time+delay}),TextDecoder,currentMediaRoom:()=>current,USER_TRANSCRIPT_TOPIC:'friday.user_transcript',onLiveTurn:t=>{emitted.push(t);ups.set(t.id,t);},resolveTranscriptSpeaker:(id,name)=>({role:id.startsWith('owner-')?'owner':id.startsWith('agent-')?'friday':'guest',label:name})});
  const begin=src.indexOf('type OwnerOccurrence =');
  if(begin>=0) {
    const end=src.indexOf('type LineStatus = ',begin);
    vm.runInContext(stripTypeScriptTypes(src.slice(begin,end),{mode:'strip'})+'\nconst ownerTranscript=createOwnerTranscriptReconciler(onLiveTurn,currentMediaRoom);',ctx);
  }
  const native=vm.runInContext(callback('targetRoom.on(RoomEvent.TranscriptionReceived, '),ctx);
  const worker=vm.runInContext(callback('targetRoom.on(RoomEvent.DataReceived, '),ctx);
  return { native:(id,text,final=true,identity='owner-1')=>native([{id,text,final}],{identity,name:identity}), worker:(id,text,final=true)=>worker(new TextEncoder().encode(JSON.stringify({id,text,final})),{isAgent:true},0,'friday.user_transcript'), advance:(ms)=>{time+=ms;for(let i=0;i<timers.length;){if(timers[i].at<=time){const [t]=timers.splice(i,1);t.fn();}else i++;}}, close:()=>current=false, ups,emitted };
}
const tests=[
 ['SDK then worker same Telugu', s=>{s.native('n1','నమస్కారం');s.worker('u1','నమస్కారం');s.advance(2000);assert.equal(s.ups.size,1)}],
 ['worker then SDK same English',s=>{s.worker('u1','Hello');s.native('n1','Hello');s.advance(1600);assert.equal(s.ups.size,1)}],
 ['partial settles final with one ID',s=>{s.native('n1','Hello',false);s.worker('u1','Hello',false);s.native('n1','Hello Friday');s.worker('u1','Hello Friday');s.advance(2000);assert.equal(s.ups.size,1);assert.equal([...s.ups.values()][0].final,true)}],
 ['SDK-only fallback preserves final',s=>{s.native('n1','No custom channel');s.advance(1600);assert.equal(s.ups.size,1);assert.equal([...s.ups.values()][0].text,'No custom channel')}],
 ['worker-only fallback',s=>{s.worker('u1','Hello');s.advance(1600);assert.equal(s.ups.size,1)}],
 ['same source repeats stay separate',s=>{s.worker('u1','Hello');s.worker('u2','Hello');s.advance(1600);assert.equal(s.ups.size,2)}],
 ['two channel repeated utterances stay two',s=>{s.native('n1','Hello');s.worker('u1','Hello');s.native('n2','Hello');s.worker('u2','Hello');s.advance(1600);assert.equal(s.ups.size,2)}],
 ['native-only repeats stay separate',s=>{s.native('n1','Hello');s.native('n2','Hello');s.advance(1600);assert.equal(s.ups.size,2)}],
 ['batched repeated finals native-first',s=>{s.native('n1','Hello');s.native('n2','Hello');s.worker('u1','Hello');s.worker('u2','Hello');s.advance(1600);assert.equal(s.ups.size,2)}],
 ['late custom final settles fallback',s=>{s.native('n1','Hello');s.advance(1600);s.worker('u1','Hello');s.advance(1600);assert.equal(s.ups.size,1)}],
 ['late custom partial cannot revert final',s=>{s.native('n1','Hello Friday');s.advance(1600);s.worker('u1','Hello',false);assert.equal(s.ups.size,1);assert.equal([...s.ups.values()][0].final,true);s.worker('u1','Hello Friday');assert.equal(s.ups.size,1)}],
 ['different final after late partial stays distinct',s=>{s.native('n1','Hello Friday');s.advance(1600);s.worker('u1','Hello',false);s.worker('u1','Hello there');s.advance(1600);assert.equal(s.ups.size,2)}],
 ['different texts remain distinct',s=>{s.native('n1','Hello');s.worker('u1','Goodbye');s.advance(1600);assert.equal(s.ups.size,2)}],
 ['expired match does not collapse repeat',s=>{s.native('n1','Hello');s.advance(9000);s.worker('u1','Hello');s.advance(1600);assert.equal(s.ups.size,2)}],
 ['nonowner unaffected',s=>{s.native('a1','Hello',true,'agent-1');assert.equal(s.ups.size,1);assert.equal([...s.ups.values()][0].role,'friday')}],
 ['stale room prevents delayed final',s=>{s.native('n1','Hello');s.close();s.advance(1600);assert.equal(s.ups.size,0)}]
];let count=0;
for(const [name,fn] of tests){try{fn(scenario());console.log('PASS',name);count++}catch(e){console.log('FAIL',name,e.message)}}
console.log(count+'/'+tests.length+' passing');process.exitCode=count===tests.length?0:1;
