const {chromium}=require(process.env.HOME+'/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright'),assert=require('node:assert/strict');
(async()=>{const b=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true});try{
const page=await b.newPage({offline:true});let errors=[];page.on('pageerror',e=>errors.push(e.message));page.setDefaultTimeout(6000)
const open=async name=>page.goto(require('url').pathToFileURL(require('path').resolve(__dirname,'../'+name)).href);
await open('study/Library.html')
assert.equal(await page.locator('#out article').count(),15)
await page.selectOption('#week','49')
await page.selectOption('#lang','ml')
await page.fill('#q','HL_ML_013_W49')
assert.equal(await page.locator('#out article').count(),1)
assert.match(await page.locator('#out p').first().innerText(),/Solo date/i)
await page.setViewportSize({width:390,height:844})
assert.equal(await page.evaluate(()=>document.body.scrollWidth<=innerWidth),true)
await open('runs/omni-five-01/Continuous.html')
await page.waitForFunction(()=>[...document.querySelectorAll('video')].every(v=>v.readyState>=2))
assert.equal(await page.locator('video').count(),5)
assert.equal(await page.evaluate(()=>[...document.querySelectorAll('video')].every(v=>v.videoWidth===720&&v.duration<7&&v.duration>4.8&&v.src.includes('recuts/'))),true)
assert.deepEqual(errors,[]);console.log('PASS offline search, mobile, five local captioned videos decode')
}finally{await b.close()}})()
