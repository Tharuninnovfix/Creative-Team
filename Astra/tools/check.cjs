const {chromium}=require(process.env.HOME+'/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright'), assert=require('node:assert/strict');
(async()=>{const browser=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true});
try{
const page=await browser.newPage({viewport:{width:1280,height:870},offline:true});let errors=[];page.on('pageerror',e=>errors.push(e.message));
await page.goto(require('url').pathToFileURL(require('path').resolve(__dirname,'../Studio.html')).href);
assert.equal(await page.locator('.line').count(),3);await page.getByRole('button',{name:'Wardrobe'}).click();await page.waitForSelector('#scope');assert.equal(await page.locator('article').count(),20);
await page.screenshot({path:'/private/tmp/astra-board.jpg'});
await page.selectOption('#scope','');assert.equal(await page.locator('article').count(),85);
assert(await page.evaluate(async()=>{const imgs=[...document.images];await Promise.all(imgs.map(i=>{i.loading='eager';return i.decode()}));return imgs.every(i=>i.naturalWidth>0)}))
await page.selectOption('#scope','suggested');await page.fill('#search','S031');assert.equal(await page.locator('article').count(),1);
await page.selectOption('article select','include');await page.fill('#reviewer','Test');const event=page.waitForEvent('download');await page.click('#save');const file=await event;assert.equal(JSON.parse(require('fs').readFileSync(await file.path())).choices[0].id,'S031');
for(let size of [390,1280]){
await page.setViewportSize({width:size,height:844})
for(let i of [1,2,3,4,0]){
await page.getByRole('button',{name:['Wardrobe','Casting','30 looks','Script room','Master brain'][i]}).click();await page.waitForFunction(k=>document.querySelector('nav button.on').textContent===k,['Wardrobe','Casting','30 looks','Script room','Master brain'][i])
assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'Overflow in tab '+i)
if(i===2)assert.equal(await page.locator('article').count(),30)
if(i===3)assert.equal(await page.locator('.line').count(),3)
}}
await page.goto(require('url').pathToFileURL(require('path').resolve(__dirname,'../References.html')).href);
assert.equal(await page.locator('article').count(),40);
await page.screenshot({path:'/private/tmp/astra-studies.jpg'});
await page.click('#noted');assert.match(await page.locator('#count').innerText(),/of 90$/);
await page.fill('#find','C0224');assert.equal(await page.locator('article').count(),1);
await page.click('#all');await page.click('#next');assert.match(await page.locator('#count').innerText(),/41–80 of 1000/);
await page.selectOption('#theme','Expression');assert(await page.locator('article').count()>0);
await page.setViewportSize({width:390,height:844});
assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
await page.click('#all');assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
console.log('Reference search, notes, counts, paging, theme and mobile width passed')
assert.deepEqual(errors,[]);console.log('85 local images, filters, download, 30 slots, 3 Tamil drafts and both viewport sizes passed')
}finally{await browser.close()}})()
