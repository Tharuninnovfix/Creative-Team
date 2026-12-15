const {chromium}=require(process.env.HOME+'/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright'),assert=require('node:assert/strict');
(async()=>{const browser=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true});
try{const page=await browser.newPage({viewport:{width:1330,height:920},offline:true});let errors=[];page.on('pageerror',e=>errors.push(e.message));page.setDefaultTimeout(4000);
const local=f=>require('url').pathToFileURL(require('path').resolve(__dirname,'../'+f)).href
await page.goto(local('Studio.html'));assert.equal(await page.locator('.line').count(),3);
await page.goto(local('Rehearsal.html'));await page.waitForURL(local('Writing.html'));
await page.screenshot({path:'/private/tmp/astra-writer.jpg'});
for(let size of [1330,390]){
 await page.setViewportSize({width:size,height:870})
 for(let i of [0,1,2,3,4]){
  await page.locator('nav button').nth(i).click();
  assert.equal(await page.locator('.line').first().getAttribute('lang'),['ta','te','kn','ml','hi'][i]);assert.equal(await page.locator('article').count(),3);assert.equal(await page.locator('.invite').count(),3);
  assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
 }}
await page.fill('#who','TEST');await page.selectOption('#sHI1','revise');await page.click('#save');assert.match(await page.innerText('#msg'),/correction/);
await page.fill('#nHI1','TEST ONLY');await page.locator('nav button').first().click();await page.selectOption('#sTA2','keep')
const event=page.waitForEvent('download');await page.click('#save');const file=await event;assert.equal(JSON.parse(require('fs').readFileSync(await file.path())).choices.length,2)
await page.goto(local('Production.html'));
assert.equal(await page.locator('#flow article').count(),10)
assert.equal(await page.locator('#items option').count(),15)
let total=0
for(let lang of ['ta','te','kn','ml','hi']){
 await page.selectOption('#region',lang);total+=await page.locator('#notes article').count()
}
assert.equal(total,79)
assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
await page.click('#go');await page.click('#go');assert.notEqual(await page.innerText('#timer'),'0.00 s')
await page.fill('#language_editor','TEST');await page.fill('#note','TEST');await page.selectOption('#decision','pass');await page.click('#export')
assert.match(await page.innerText('#error'),/kept/)
await page.selectOption('#decision','revise');let review=page.waitForEvent('download');await page.click('#export')
assert.equal(JSON.parse(require('fs').readFileSync(await (await review).path())).reviews[0].decision,'revise')
console.log('PASS · production, stopwatch, mobile view, 79 notes, unkept pass blocked and regional export')
assert.deepEqual(errors,[]);console.log('PASS · Studio and retired page routing, 5 languages, 15 scripts, mobile, corrective notes and export')
}finally{await browser.close()}})()
