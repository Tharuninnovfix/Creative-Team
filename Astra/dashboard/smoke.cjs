const { chromium }=require('playwright')
;(async()=>{
  const browser=await chromium.launch({channel:'chrome',headless:true})
  try{
    const page=await browser.newPage({viewport:{width:1400,height:940}})
    const errors=[]
    page.on('pageerror',e=>errors.push(e.message))
    await page.goto('http://127.0.0.1:8764/',{waitUntil:'domcontentloaded'})
    await page.waitForSelector('.row',{timeout:8000})
    await page.locator('#list').getByText('Kannada',{exact:true}).first().click()
    await page.waitForFunction(()=>document.querySelector('video').readyState>=2,null,{timeout:8000})
    console.log(await page.evaluate(()=>[document.querySelectorAll('.row').length,document.querySelector('video').videoWidth,document.querySelector('video').duration,document.querySelector('#approve').disabled]))
    await page.locator("video").evaluate(async v => {v.muted=true;await v.play();await new Promise(done=>v.requestVideoFrameCallback(done));v.pause()})
  await page.screenshot({path:'dashboard-preview.png',fullPage:true})
    await page.locator('#list').getByText('Hindi',{exact:true}).first().click()
    if(!await page.locator('#approve').isDisabled())throw Error('Hold selectable')
    await page.setViewportSize({width:390,height:844})
    console.log('mobile overflow',await page.evaluate(()=>document.documentElement.scrollWidth-innerWidth),'errors',errors)
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
