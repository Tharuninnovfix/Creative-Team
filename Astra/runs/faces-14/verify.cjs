const {chromium}=require('playwright'),assert=require('node:assert/strict'),fs=require('fs'),path=require('path'),url=require('url');
(async()=>{
const b=await chromium.launch({channel:'chrome',headless:true,args:['--disk-cache-size=1048576','--disable-background-networking']});
try{
let p=await b.newPage({viewport:{width:1280,height:880},acceptDownloads:true}), errors=[];
p.setDefaultTimeout(5000);
p.on('pageerror',e=>errors.push(e.message));p.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,140))});
await p.goto(url.pathToFileURL(path.resolve('Faces.html')).href);
await p.screenshot({path:'check.jpg',quality:76});
let ids=new Set();
for(let i=0;i<6;i++){
 await p.selectOption('#pages',String(i));
 const codes=await p.evaluate(async()=>{await Promise.all([...document.querySelectorAll('article img')].map(im=>im.decode()));return [...document.querySelectorAll('article')].map(a=>a.id)});
 codes.forEach(c=>ids.add(c));
}
assert.equal(ids.size,138);console.log('All photos displayed',ids.size);
await p.selectOption('#pages','0');await p.click('#F001 .approve');await p.click('#F002 .approve');await p.click('#undo');await p.click('#F003 img');await p.locator('#full').evaluate(im=>im.decode());await p.click('#tags button:first-child');await p.fill('#notes','test');await p.click('#decision .approve');await p.keyboard.press('ArrowRight');await p.waitForSelector('#title:text("F004")');await p.click('#close');await p.reload();
assert.equal(await p.locator('article.approve').count(),2);
await p.click('[data-filter="approve"]');assert.equal(await p.locator('article').count(),2);
const dl=p.waitForEvent('download');await p.click('#save');let file=await (await dl).path(),x=JSON.parse(fs.readFileSync(file));assert.deepEqual(x.approved,['F001','F003']);assert.equal(x.items[2].note,'test');assert.equal(x.items[2].tags[0],'Expression');
await p.evaluate(()=>localStorage.clear());await p.reload();await p.setInputFiles('#file',file);await p.waitForSelector('article.approve');assert.equal(await p.locator('article.approve').count(),2);await p.setViewportSize({width:390,height:800});assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));console.log('PASS selection, undo, details, filter, reload, download, import, mobile',errors.slice(0,3));assert.equal(errors.length,0)
}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
