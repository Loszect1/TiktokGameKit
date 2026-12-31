'use strict';
// Browser-only target fixture. Baseline/candidate configurations are read by the same
// small renderer the screenshot shows. No traffic, user game, network, or external URL.
const fs=require('node:fs'),path=require('node:path'),{createHash}=require('node:crypto'),{pathToFileURL}=require('node:url');
const {chromium}=require('playwright');
const [config,dir,fault='']=process.argv.slice(2);if(!config||!dir)throw Error('config.json output-dir [fault]');
const cfg=JSON.parse(fs.readFileSync(config));fs.mkdirSync(dir,{recursive:true});
const put=(name,bytes)=>{fs.writeFileSync(path.join(dir,name),bytes);return{file:name,sha256:createHash('sha256').update(bytes).digest('hex')}};
const png=(name,uri)=>put(name,Buffer.from(uri.split(',')[1],'base64'));
(async()=>{const b=await chromium.launch({headless:true,executablePath:process.env.GAMEKIT_CHROME||undefined,args:['--disable-dev-shm-usage']});
try{const cases={};for(const [name,[width,height]] of Object.entries({portrait:[540,960],tall:[540,1200]})){
const page=await b.newPage({viewport:{width,height},deviceScaleFactor:1});const errs=[];
page.on('pageerror',e=>errs.push(e.message));page.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
if(cfg.layout)await page.addInitScript({path:path.resolve(__dirname,"../../../skills/ui-reskin/assets/layout.js")});
await page.addInitScript(x=>{window.FIXTURE=x},cfg);
await page.goto(pathToFileURL(path.join(__dirname,'game.html')).href+'?fault='+encodeURIComponent(fault));
await page.locator('#play').click();await page.evaluate(async()=>{await document.fonts.ready;await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))});
const shot=put(name+'.png',await page.screenshot({type:'png'}));const live=await page.evaluate(()=>window.readPaint());
if(live.screen!=='gameplay'||live.route!=='home/play'||live.revision!==cfg.revision)throw Error('not in requested actual state');
for(const [id,rec] of Object.entries(live.records)){rec.shot=shot.sha256;
for(const [key,uri] of Object.entries(rec.masks))rec.masks[key]=png(name+'-'+id+'-'+key+'.png',uri);
for(const [frac,probe] of Object.entries(rec.progress||{})){probe.parentShot=shot.sha256;for(const key of ['clip','fillAndTicks'])probe[key]=png(name+'-'+id+'-'+frac+'-'+key+'.png',probe[key])}}
cases[name]={...live,shot,errs};await page.close();
}fs.writeFileSync(path.join(dir,'runtime.json'),JSON.stringify(cases));}finally{await b.close()}})().catch(e=>{console.error(e);process.exitCode=1});
