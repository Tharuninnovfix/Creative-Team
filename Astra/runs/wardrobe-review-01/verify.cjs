const {chromium}=require('playwright'),assert=require('node:assert/strict'),fs=require('fs'),path=require('path'),url=require('url');
(async()=>{
const b=await chromium.launch({channel:'chrome',headless:true,args:['--disk-cache-size=1048576','--disable-background-networking']});
try{
let p=await b.newPage({viewport:{width:1280,height:880},acceptDownloads:true}),errors=[];
p.setDefaultTimeout(5000);p.on('pageerror',e=>errors.push(e.message));p.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,140))});
const u=url.pathToFileURL(path.resolve('Wardrobe.html')).href;
await p.goto(u);await p.screenshot({path:'desk.jpg',quality:79});await p.click('#W075 .approve');await p.click('#W064 .shot');await p.locator('#full').evaluate(im=>im.decode());await p.click('#alt');await p.locator('#full').evaluate(im=>im.decode());await p.click('#tags button:first-child');await p.fill('#notes','fit');await p.click('#decision .approve');await p.click('#close');await p.reload();
assert.equal(await p.locator('article.approve').count(),2);
const dl=p.waitForEvent('download');await p.click('#save');let file=await (await dl).path(),x=JSON.parse(fs.readFileSync(file));assert.deepEqual(x.items.map(y=>y.key).sort(),['W064','W075']);assert.equal(x.items.find(y=>y.key==='W064').note,'fit');
await p.evaluate(()=>localStorage.clear());await p.reload();await p.setInputFiles('#file',file);await p.waitForSelector('article.approve');assert.equal(await p.locator('article.approve').count(),2);
await p.goto(u+'#history');await p.waitForFunction(()=>document.querySelector('#scope').value==='history');assert.match(await p.textContent('#count'),/137/);
await p.selectOption('#scope','held');assert.equal(await p.locator('article .approve').count(),0);assert.equal(await p.locator('article').count(),6);
await p.selectOption('#scope','pending');assert.match(await p.textContent('#count'),/587/);await p.selectOption('#family','Dresses');assert.match(await p.textContent('#count'),/197/);
await p.selectOption('#scope','all');let ids=new Set();
for(let i=0;i<27;i++){await p.selectOption('#pages',String(i));let cards=await p.evaluate(async()=>{await Promise.all([...document.querySelectorAll('article img')].map(im=>im.decode()));return [...document.querySelectorAll('article')].map(a=>a.id)});cards.forEach(c=>ids.add(c))}
assert.equal(ids.size,652);await p.setViewportSize({width:390,height:800});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));console.log('PASS',ids.size,'cards, previous selections, holds, export, import, mobile',errors.slice(0,3));assert.equal(errors.length,0)
}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
