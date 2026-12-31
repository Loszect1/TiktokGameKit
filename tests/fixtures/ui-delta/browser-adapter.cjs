'use strict';
// Integration-test fixture ONLY. Real projects must use their own game's route/renderer, not these selectors.
const {chromium}=require('playwright');
const {pathToFileURL}=require('node:url');
module.exports.open=async ({route,view})=>{
  const browser=await chromium.launch({headless:true, ...(process.env.GAMEKIT_CHROME?{executablePath:process.env.GAMEKIT_CHROME}:{}),args:['--disable-dev-shm-usage']});
  try {
    const p=await browser.newPage({viewport:{width:view.width,height:view.height},deviceScaleFactor:1}), errors=[];
    p.on('pageerror',e=>errors.push(String(e)));p.on('console',m=>{if(m.type()==='error')errors.push(m.text())});
    await p.goto(pathToFileURL(process.env.GAMEKIT_UI_FIXTURE).href);
    const steps={'start':[],'start/play':['#play'],'start/play/settings':['#play','#gear']};
    if(!Object.hasOwn(steps,route))throw Error('unknown fixture route');
    for(const selector of steps[route])await p.locator(selector).click();
    return {
      settle:()=>p.evaluate(async()=>{await document.fonts.ready;await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));}),
      inspect:()=>p.evaluate(()=>{
        const [screen,route]=window.routeInfo(), root=document.documentElement, main=document.querySelector('main').getBoundingClientRect();
        return {game:root.dataset.game,revision:root.dataset.revision,route,view:{width:innerWidth,height:innerHeight,safeInsets:[0,0,0,0]},
          devicePixelRatio,observed:{screen},metrics:{layoutOverflowPx:Math.max(0,main.right-innerWidth),bodyPaddingPx:parseFloat(getComputedStyle(document.querySelector('main')).paddingLeft)}};
      }),
      png:()=>p.screenshot({type:'png',animations:'disabled'}),
      exercise:async ids=>{const out={};for(const id of ids){const selector={enter:'#play',settings:'#gear',close:'#close'}[id]; if(!selector)throw Error('unknown callback');await p.locator(selector).click();out[id]=await p.evaluate(()=>window.routeInfo()[0]);}return out;},
      errors:async()=>errors,close:()=>browser.close()
    };
  } catch(e){await browser.close();throw e;}
};
