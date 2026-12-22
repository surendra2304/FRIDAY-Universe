import assert from "node:assert/strict";
import fs from "node:fs";
import vm from "node:vm";

const source = fs.readFileSync(new URL("../../src/friday/api/conversation_history.js", import.meta.url),"utf8");
const calls = [];
let credential = null;
let status = 200;
const context = {
  module: {exports:{}}, URLSearchParams,
  localStorage: {getItem: (key)=>key==="friday_prime_key"?credential:"legacy-token"},
  console: {error:()=>{}},
  fetch: async (url,init) => {
    calls.push({url,init});
    return {ok:status===200,status,json:async()=>({entries:[{id:"fixture"}],has_more:false}),
      text:async()=>"synthetic markdown"};
  },
};
vm.runInNewContext(source,context);
const Panel = context.module.exports;
const panel=Object.create(Panel.prototype);
Object.assign(panel,{isLoading:false,pageSize:5,entries:[],hasMore:false,currentPage:0,
  _buildFilterParams:()=>({}),applyFilters:()=>{},renderEntries:()=>{},
  _showError:()=>{},_updateLoadMoreButton:()=>{}});
await panel.loadHistory();
assert.equal(calls.length,0);
await assert.rejects(panel.exportHistory("json"),/Owner key required/);
assert.equal(calls.length,0);
credential="synthetic-owner-key";
await panel.loadHistory();
await panel.exportHistory("json");
await panel.exportHistory("markdown");
assert.equal(calls.length,3);
assert.equal(panel.entries.length,1);
for(const call of calls){
  assert.match(call.url,/^\/api\/v1\/conversation\/(history|export)\?/);
  assert.equal(call.init.headers["X-FRIDAY-API-Key"],credential);
  assert.equal(call.init.headers["X-FRIDAY-Control-Token"],undefined);
  assert.equal(call.init.redirect,"error");
  assert.equal(call.init.mode,"same-origin");
  assert.equal(call.init.cache,"no-store");
}
status=401;
await panel.loadHistory();
assert.equal(panel.entries.length,0);
await assert.rejects(panel.exportHistory("json"),/HTTP 401/);
assert.equal(calls.length,5);
console.log("legacyHistoryPrivacy.test.mjs passed");
