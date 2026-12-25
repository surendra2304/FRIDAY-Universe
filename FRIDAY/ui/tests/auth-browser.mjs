import { chromium } from "playwright";
import assert from "node:assert/strict";
const origin="http://127.0.0.1:4173";
const browser=await chromium.launch({headless:true});
try{
 const ctx=await browser.newContext();
 await ctx.addInitScript(()=>{if(location.origin==="http://127.0.0.1:4173"&&!sessionStorage.getItem("fixture-initialized")){localStorage.setItem("friday_prime_key","legacy-synthetic");sessionStorage.setItem("fixture-initialized","1");}});
 const page=await ctx.newPage();
 const calls=[];
 await page.route("**/*",async route=>{
   const req=route.request(),u=new URL(req.url());
   if(u.origin!==origin)return route.abort();
   if(!u.pathname.startsWith("/api/"))return route.continue();
   const h=req.headers();calls.push({path:u.pathname,raw:h["x-friday-api-key"],control:h["x-friday-control-token"],owner:h["x-friday-owner-read-token"]});
   const body=(status,payload)=>route.fulfill({status,contentType:"application/json",body:JSON.stringify(payload)});
   if(u.pathname==="/api/control/session"){
      if(h["x-friday-api-key"]!=="synthetic-explicit")return body(401,{error:"denied"});
      const expires=Math.floor(Date.now()/1000)+300;
      return body(200,{token:"fcs1.synthetic.proof",expires_at:new Date(Date.now()+1200000).toISOString(),owner_read_token:`for1.${expires}.${"1".repeat(32)}.${"a".repeat(64)}`,owner_read_expires_at:new Date(expires*1000).toISOString()});
   }
   if(u.pathname==="/api/v1/conversation/history")return body(h["x-friday-api-key"]==="synthetic-explicit"?200:401,{entries:[]});
   if(u.pathname==="/api/chat")return body(h["x-friday-owner-read-token"]?200:401,{reply:"synthetic reply"});
   return body(200,{status:"ok",agents:[],events:[],memories:[],worker:{state:"registered"}});
 });
 await page.goto(origin);
 const unlock=page.getByRole("button",{name:"Unlock history"});
 await unlock.waitFor({timeout:15000});
 assert.equal(calls.filter(x=>x.path==="/api/control/session").length,0);
 assert.equal(await page.evaluate(()=>localStorage.getItem("friday_prime_key")),"legacy-synthetic");
 await unlock.click();
 await page.getByLabel("Owner key",{exact:true}).fill("wrong-synthetic");
 await page.getByRole("button",{name:"Connect",exact:true}).click();
 await page.getByText("That key was rejected",{exact:false}).waitFor();
 assert.equal(await page.evaluate(()=>localStorage.getItem("friday_prime_key")),"legacy-synthetic");
 await page.getByLabel("Owner key",{exact:true}).fill("synthetic-explicit");
 await page.getByRole("button",{name:"Connect",exact:true}).click();
 await page.waitForFunction(()=>localStorage.getItem("friday_prime_key")===null);
 await page.waitForFunction(()=>!document.querySelector(".control-gate"));
 await page.getByLabel("Write a message to FRIDAY").fill("hello fixture");
 await page.getByRole("button",{name:"Send message"}).click();
 await page.getByText("synthetic reply",{exact:true}).waitFor({timeout:12000});
 const chat=calls.filter(x=>x.path==="/api/chat");
 assert.equal(chat.length,1);assert.ok(chat[0].control);assert.ok(chat[0].owner);assert.equal(chat[0].raw,undefined);
 assert.equal(calls.filter(x=>x.path==="/api/control/session").length,2);
 assert.ok(calls.some(x=>x.path==="/api/v1/conversation/history"&&x.raw==="synthetic-explicit"));
 assert.ok(calls.every(x=>x.raw!=="legacy-synthetic"));
 await page.reload();
 await page.getByRole("button",{name:"Unlock history"}).waitFor({timeout:15000});
 assert.equal(calls.filter(x=>x.path==="/api/control/session").length,2);
 assert.equal(await page.evaluate(()=>localStorage.getItem("friday_prime_key")),null);
 console.log("Actual exported UI explicit migration, rejected key retention, scoped chat, reload logout: PASS");
}finally{await browser.close();}
