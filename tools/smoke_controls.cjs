'use strict';
const {chromium}=require('playwright'),path=require('node:path');
(async()=>{
 const browser=await chromium.launch({executablePath:process.argv[2]||process.env.GAMEKIT_CHROME||undefined});
 try{
 const page=await browser.newPage({viewport:{width:1000,height:1100}});
 const errors=[];page.on('pageerror',e=>errors.push(e.message));
 await page.setContent('<style>*{box-sizing:border-box;padding:0;border:0;margin:0}#host{position:relative;width:432px;height:300px}button{background:#167967;color:white}button span{pointer-events:none}canvas{display:block}</style><div id="host"></div><canvas width="860" height="520"></canvas>');
 await page.addScriptTag({path:path.join(__dirname,'../skills/ui-reskin/assets/layout.js')});
 const report=await page.evaluate(async()=>{
 const L=window.GameKitLayout,host=document.querySelector('#host'),cv=document.querySelector('canvas'),ctx=cv.getContext('2d');
 const metrics=Object.create(null),nodes=new Map(),checks=[],clicked=[];
 let layouts=0,comparisons=0,maxError=0;
 const assert=(v,msg)=>{if(!v)throw Error(msg)};
 const pause=()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r())));
 function resolve(id,n,parent){
   if(!n)return nodes.get(id);
   if(!nodes.has(id)){
     const el=document.createElement(n.control?'button':'span');el.id=id;
     if(n.control)el.addEventListener('click',()=>clicked.push(id));
     (parent||host).append(el);nodes.set(id,el);
   }
   return nodes.get(id);
 }
 const dom=L.dom(host,resolve,{metrics,onLayout(){layouts++}}),engine=L.create(L.canvasMeasure(ctx));
 let spec,view;
 function render(items,extra={},width=432,scale=1){
   host.style.width=width+'px';
   spec={id:'root',controls:{font:'Arial',weight:900,items,...extra}};
   view={width,height:300,scale};
   const result=dom.render(spec,view),rects=dom.measure(),plan=engine.layout(spec,view);
   assert(!result.errors.length&&JSON.stringify(result.rects)===JSON.stringify(plan.rects),'canvas/DOM mismatch');
   ctx.clearRect(0,0,860,520);
   const hit=L.canvas(ctx,plan,(c,n,v,s)=>{if(n.controlText)L.drawLabel(c,n,v,s)});
   for(const [id,v] of Object.entries(result.rects)){
     const delta=Math.max(...rects[id].map((x,i)=>Math.abs(x-v.rect[i])));maxError=Math.max(delta,maxError);comparisons++;
     assert(delta<.15,'geometry '+id+' '+JSON.stringify([rects[id],v.rect]));
     if(v.role){
       const [x,y,w,h]=v.rect;
       assert(hit(x+w/2,y+h/2)===(v.interactive?id:null),'wrong hit '+id);
       const first=nodes.get(id+'.line0');
       if(first&&v.lines)assert(Math.abs(parseFloat(getComputedStyle(first).fontSize)-v.labelSize*scale)<.01,'font differs from canvas')
     }
   }
   return result.rects;
 }
 const short={id:'play',label:'Play',icon:{}},long={id:'more',label:'Xem video',icon:{}};
 let r=render([short,long],{face:[0,5,0,9]});
 assert(r.play.lines===1&&r.more.lines===2&&r.play.labelSize===r.more.labelSize,'mixed lines must share font '+JSON.stringify(r.more));
 assert(r.play.rect[3]===80&&r.more.rect[3]===80&&r['more.icon'].rect[2]===32,'height or icon drift');
 const pixels=ctx.getImageData(0,0,432,80).data;
 for(let y=0;y<80;y++)for(let x=0;x<432;x++)if(pixels[(y*432+x)*4+3]>8)assert(y>=12&&y<=63,'unsafe ink '+y);
 checks.push('QA07 QA08 QA10 QA14 measured ink, same size and height');
 for(const label of ['Nhận quà','Играть','確認領取','Play']){
   const t=render([{...long,label}],{font:'Arial'},490);
   assert(t.more.lines>0&&t['more.line0'].text.lines[0]===label,'missing label');
 }
 checks.push('QA15 locale and font metrics');
 for(const width of [360,390,600])render([short,long],{allowStack:true},width);
 render([short,long],{face:[0,5,0,9]},864,2);
 checks.push('QA19 resize and scale');
 const tabs=[{id:'first',label:'World'},{id:'second',label:'Local'},{id:'last',label:'News',state:'disabled'}];
 let toggles=0;
 for(const tab of ['segmented','attached','separated']){
  let before=null;
  for(const selected of ['first','second','first']){
    const t=render(tabs,{tab,selected},480);
    const sizes=tabs.map(x=>getComputedStyle(nodes.get(x.id+'.line0')).fontSize);
    const snapshot=JSON.stringify([sizes,...tabs.map(x=>t[x.id].rect)]);
    assert(new Set(sizes).size===1&&(!before||snapshot===before),'tab drift');
    before=snapshot;
    assert(nodes.get(selected).getAttribute('aria-selected')==='true','selected');
    nodes.get(selected).click();nodes.get('last').click();toggles++;
  }
 }
 assert(clicked.length===9,'disabled tab activated');checks.push('TAB01 TAB02 TAB03 TAB05 TAB06 TAB08 A-B-A');
 const font=new FontFace('TestLate','local("Courier New")');document.fonts.add(font);
 const pair=[short,{...long,label:'Play'}];render(pair,{font:'TestLate, Arial'},480);
 const prev=layouts;await font.load();await document.fonts.ready;await pause();await pause();
 assert(layouts>prev,'no font refresh');
 const changed=render(pair,{font:'TestLate, Arial'},480);
 assert(changed.play.labelSize===changed.more.labelSize&&changed.play.rect[3]===changed.more.rect[3],'font drift after font loading');
 checks.push('QA16 FontFace loadingdone and reflow');
 render([short,{...long,state:'locked'}]);nodes.get('more').click();assert(clicked.length===9,'locked clicked');
 render([short,long],{face:[0,5,0,9]});
 await pause();window.qa={clicked,nodes,dom};
 return {checks,toggles,comparisons,maxError,layouts};
 });
 await page.locator('#play').click({timeout:3000});
 const pressed=await page.evaluate(()=>{const id=qa.clicked.at(-1);qa.dom.destroy();return id});
 if(pressed!=='play'||errors.length)throw Error(JSON.stringify({pressed,errors}));
 report.checks.push('QA20 retained real click after resize, lock and font load');
 console.log(JSON.stringify(report,null,2));
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
