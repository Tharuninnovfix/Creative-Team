'use strict';
// Read-only smoke test of the default private collection.
const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const url=new URL(process.argv[2] || 'http://127.0.0.1:8764/');
assert.equal(url.hostname,'127.0.0.1');
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true});
 try {
  const page=await browser.newPage({viewport:{width:1440,height:1000}});
  const errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  page.on('request',r=>{if(r.method()!=='GET') errors.push(r.method())});
  await page.goto(url.href,{waitUntil:'domcontentloaded'});
  await page.waitForSelector('.card');
  const cards=page.locator('.card');
  assert.match(await page.title(),/HIMA Reel Studio/);
  assert.equal(await cards.count(),35);
  await page.waitForFunction(()=>document.querySelector('.card img').naturalWidth>0);
  if(process.argv[3]) {
   await page.waitForTimeout(600);
   await page.screenshot({path:process.argv[3]});
  }
  await page.locator('#languages button').last().click();
  const filtered=await page.locator('.card:visible').count();
  assert.ok(filtered>0 && filtered<35);
  await page.locator('#languages button').first().click();
  await page.locator('.play').first().click();
  await page.waitForFunction(()=>document.querySelector('video')?.currentTime>0);
  await page.locator('#past').click();
  await page.waitForSelector('.metric');
  const metrics=await page.locator('.metric strong').allTextContents();
  assert.equal(metrics[0],'50');
  assert.equal(metrics[3],'105');
  await page.locator('#now').click();
  await page.locator('#finish').click();
  await page.waitForSelector('#folder');
  await page.locator('#cancel').click();
  await page.setViewportSize({width:390,height:844});
  await page.waitForTimeout(300);
  assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth-innerWidth),0);
  const streams=await page.evaluate(async()=>{
   const doc=await (await fetch('/board')).json();
   let count=0;
   for(const f of doc.items){
    const cover=await fetch('/poster/'+f.id);
    const r=await fetch('/media/'+f.id,{headers:{Range:'bytes=0-99'}});
    if(cover.ok && r.status===206 && (await r.arrayBuffer()).byteLength===100) count++;
   }
   return count;
  });
  assert.equal(streams,35);
  assert.deepEqual(errors,[]);
  console.log('OK: playback, posters, filters, history, Drive prompt, mobile layout and read-only requests',metrics);
 } finally {
  await browser.close();
 }
})().catch(e=>{console.error(e);process.exitCode=1});
