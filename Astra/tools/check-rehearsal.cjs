const {chromium}=require(process.env.HOME+'/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright'),assert=require('node:assert/strict');
(async()=>{const b=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true});try{
const p=await b.newPage({viewport:{width:1280,height:950},offline:true});let problems=[];p.on('pageerror',e=>problems.push(e.message));p.setDefaultTimeout(5000);
await p.goto(require('url').pathToFileURL(require('path').resolve(__dirname,'../Rehearsal.html')).href);
await p.screenshot({path:'/private/tmp/astra-rehearsal.jpg'});
for(let w of [1280,390]){
 await p.setViewportSize({width:w,height:860});
 for(let i of [0,1,2,3,4]){
  await p.locator('nav button').nth(i).click()
  assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'Overflow')
  assert(await p.evaluate(async()=>{await Promise.all([...document.images].map(im=>im.decode()));return document.images.length===2}))
  assert.equal(await p.locator('.beat').count(),3);
  if(i===3)assert.equal(await p.locator('audio[src]').count(),0)
  else await p.waitForFunction(()=>document.querySelector('audio[src]').duration>1)
 }
}
await p.locator('nav button').first().click();await p.click('#timer');await p.waitForTimeout(150);await p.click('#timer');assert(Number(await p.inputValue('#manual'))>0)
await p.fill('#language_editor','TEST');await p.fill('#note','Test only');await p.selectOption('#decision','pass');await p.fill('#manual','11');await p.click('#save');assert.match(await p.innerText('#msg'),/needs a timed human read/);
await p.selectOption('#decision','revise');await p.fill('#phrase','FAKE');await p.click('#save');assert.match(await p.innerText('#msg'),/exact phrase/);
await p.fill('#phrase','சிரிச்சிடுவேனாம்.');await p.locator('nav button').last().click();await p.locator('nav button').first().click();
const event=p.waitForEvent('download');await p.click('#save');const download=await event;
const r=JSON.parse(require('fs').readFileSync(await download.path()));assert.equal(r.reviews.length,1);assert.equal(r.reviews[0].decision,'revise');assert.equal(r.reviews[0].phrase,'சிரிச்சிடுவேனாம்.');assert.deepEqual(problems,[]);console.log('PASS 5 languages, 4 audio decodes, 10 images, mobile and desktop, stopwatch, pass blocks, phrase validation and correction export')
}finally{await b.close()}})()
