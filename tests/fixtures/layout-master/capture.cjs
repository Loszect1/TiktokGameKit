'use strict';
const fs=require('fs'),path=require('path'),{pathToFileURL}=require('url'),{createHash}=require('crypto'),{chromium}=require('playwright');
(async()=>{
const [dir,contractPath]=process.argv.slice(2),contract=JSON.parse(fs.readFileSync(contractPath)),spec=contract.families.inviteList, out={};
fs.mkdirSync(dir,{recursive:true});const put=(file,bytes)=>{fs.writeFileSync(path.join(dir,file),bytes);return {file,sha256:createHash('sha256').update(bytes).digest('hex')}};
const br=await chromium.launch({executablePath:process.env.GAMEKIT_CHROME||undefined,args:['--disable-dev-shm-usage']});
try{for(const [vp,w,h] of [['phone',390,844],['tall',540,1180]]){
for(const mode of ['cream','blue','sparse']){
 const id=vp+'-'+mode, opts={viewport:{width:w,height:h},deviceScaleFactor:1};
 const pg=await br.newPage(opts),errors=[];pg.on('pageerror',e=>errors.push(String(e)));
 await pg.goto(pathToFileURL(path.join(__dirname,'game.html')).href+'?'+mode);await pg.evaluate(()=>document.fonts.ready);
 const fresh=await pg.evaluate(()=>window.obs());for(const [iid,v] of Object.entries(fresh))v.role=spec.roles[iid];
 const nRows=await pg.locator('#list .row').count();if(nRows!==1 && nRows!==6)throw Error('unmapped data state');const state=nRows===1?'inviteSparse':'invite';
 const shot=put(id+'.png',await pg.screenshot());const row={bitmap:[w,h],revision:'fixture-v1',route:'home/invite',game:'layout-test',state,imageSha256:shot.sha256,image:shot.file};
 const ob={game:row.game,revision:row.revision,route:row.route,state:row.state,shot:shot.sha256,nodes:fresh,actions:{}};
 if(state==='invite'){
   await pg.setViewportSize({width:w-22,height:h-42});await pg.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));
   await pg.evaluate(()=>window.begin());await pg.setViewportSize({width:w,height:h});await pg.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));
   await pg.locator('#list').hover();await pg.mouse.wheel(0,850);await pg.waitForFunction(()=>{const n=document.querySelector('#list');return n.scrollHeight-n.scrollTop-n.clientHeight<1});
   await pg.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));
   const pre=put(id+'-pre.png',await pg.screenshot());await pg.locator('.row').last().click();const live=await pg.evaluate(()=>window.probe());const post=put(id+'-post.png',await pg.screenshot());
   ob.actions.lastRow={...live,after:'resize+scroll',gesture:'tap',target:'slot',targetRevision:row.revision,source:'browser-pointer',startRoute:row.route,pre,post};
 }
 if(errors.length)throw Error(errors.join(';'));out[id]={row,ob,rowCount:nRows};await pg.close()
}}fs.writeFileSync(path.join(dir,'observations.json'),JSON.stringify(out));
}finally{await br.close()}
})().catch(e=>{console.error(e);process.exit(1)});
