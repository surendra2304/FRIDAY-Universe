import assert from "node:assert/strict";
import fs from "node:fs";
import vm from "node:vm";

for (const filename of ["dashboard.html","dashboard_new.html"]) {
  const source=fs.readFileSync(new URL("../../src/friday/api/"+filename,import.meta.url),"utf8");
  const first=source.indexOf(filename==="dashboard.html"?"  function api(path, options)":"  async function api(path, options = {})");
  const last=source.indexOf(filename==="dashboard.html"?"  function setSession(ok)":"  /* ============================================================ WEBSOCKET */",first);
  assert(first>=0&&last>first);
  const calls=[];let key=null;
  const context={
    BASE:"/friday",token:null,tokenExpiry:0,Date,
    localStorage:{getItem:k=>k==="friday_prime_key"?key:null},
    setSession:()=>{},
    fetch:async(url,init)=>{calls.push({url,init});return {ok:true,status:200,
      text:async()=>JSON.stringify({count:1}),json:async()=>({token:"fixture-session",expires_at:0})}},
  };
  vm.runInNewContext(source.slice(first,last)+"\nthis.apiCall=api;this.mint=ensureToken;",context);
  await assert.rejects(()=>Promise.resolve().then(()=>context.apiCall("/api/autonomous/goals/fixture")),/Owner key required/);
  await assert.rejects(()=>Promise.resolve().then(()=>context.mint()),/Owner key required/);
  assert.equal(calls.length,0);
  await context.apiCall("/api/autonomous/daemon");assert.equal(calls.length,1);
  assert.equal(calls[0].init.headers["X-FRIDAY-API-Key"],undefined);
  key="synthetic-owner-key";
  await context.apiCall("/api/autonomous/goals/fixture");
  await context.apiCall("/api/tasks");
  await context.apiCall("/api/autonomous/status");
  await context.mint();
  assert.equal(calls.length,5);
  for(const c of calls.slice(1)){
    assert(c.url.startsWith("/friday/api/"));
    assert.equal(c.init.headers["X-FRIDAY-API-Key"],key);
    assert.equal(c.init.redirect,"error");
    assert.equal(c.init.mode,"same-origin");
    assert.equal(c.init.cache,"no-store");
  }
}
console.log("legacyTaskPrivacy.test.mjs passed");
