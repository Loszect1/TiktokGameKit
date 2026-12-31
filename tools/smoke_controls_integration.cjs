'use strict';
const {chromium}=require('playwright'),path=require('node:path'),A=require('node:assert/strict');
(async()=>{
 const browser=await chromium.launch({executablePath:process.argv[2]||process.env.GAMEKIT_CHROME||undefined});
 try{
 const page=await browser.newPage(),errors=[];
 page.on('pageerror',e=>errors.push(e.message));
 await page.setContent('<style>*{padding:0;margin:0;border:0}#host{width:600px;height:430px;position:relative}button{background:#176152}</style><div id="host"></div><canvas width="600" height="400"></canvas>');
 for(const file of ['layout.js','sprite9/runtime.js'])await page.addScriptTag({path:path.join(__dirname,'../skills/ui-reskin/assets',file)});
 const report=await page.evaluate(async()=>{
 const L=GameKitLayout,host=document.querySelector('#host'),ctx=document.querySelector('canvas').getContext('2d');
 const assert=(v,msg)=>{if(!v)throw Error(msg)};
 const view={width:600,height:430},checks=[],nodes=new Map(),clicks=[];
 const dom=L.dom(host,(id,n,parent)=>{
   if(nodes.has(id))return nodes.get(id);
   const el=document.createElement(n.control?'button':'div');
   if(n.control)el.onclick=e=>clicks.push([e.isTrusted,id]);
   el.id=id;nodes.set(id,el);(parent||host).append(el);return el;
 },{verifyGlyphs:true});
 const group=(items,opts={},id='g')=>({id,controls:{items,outline:0,buttonHeight:80,font:'Arial',...opts}});
 let glyphs=0;
 for(const label of ['Nhận  quà ỵ','Играть ещё','確認領取獎品','gjpqy']){
   const spec=group([{id:'a',label,icon:{},price:'12.500 ₫'}],{fontSize:23});
   const p=dom.render(spec,view),r=p.rects;
   for(const [id,text] of [['a.line0',label],['a.amount','12.500 ₫']]){
     const el=nodes.get(id),box=el.getBoundingClientRect(),btn=nodes.get('a').getBoundingClientRect();
     const range=document.createRange();range.selectNodeContents(el.querySelector('span'));
     assert(el.textContent===text&&box.left>=btn.left&&box.right<=btn.right&&box.bottom<=btn.bottom&&box.top>=btn.top&&range.getBoundingClientRect().width<=box.width+1,'clipped '+text);
     assert(document.elementFromPoint(box.x+box.width/2,box.y+box.height/2)?.closest('button')?.id==='a','obscured '+text);
     glyphs+=[...text].length;
   }
   assert(r['a.line0'].rect[0]+r['a.line0'].rect[2]<r['a.icon'].rect[0],'price collision');
 }
 assert(L.missingGlyphs(ctx,String.fromCodePoint(0x10ffff),'48px Arial').length===1,'negative glyph control');
 checks.push('QA15 BTN12 real glyph mask and visible price, preserved internal spaces');
 const canvas=L.canvasAdapter(ctx,()=>{},{verifyGlyphs:true});
 const late=group([{id:'a',label:'WWWWWWWWW'}],{font:'LateTest, Arial',fontSize:25,weight:400});
 const widths=()=>[nodes.get('a').getBoundingClientRect().width,canvas.update(late,view).rects.a.rect[2]];
 dom.render(late,view);const before=widths();
 const f=new FontFace('LateTest','local("Courier New")');document.fonts.add(f);
 await f.load();await document.fonts.ready;
 await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>requestAnimationFrame(r))));
 const after=widths();
 assert(before[0]!==after[0]&&before[0]===before[1]&&after[0]===after[1],'late metrics '+[before,after]);
 canvas.destroy();checks.push('QA16 DOM and Canvas remeasure on late font');
 const art=document.createElement('canvas');art.width=art.height=13;
 const a=art.getContext('2d'),frame={rect:[0,0,13,13],insets:[4,4,4,4],density:1};
 for(let x=0;x<13;x++)for(let y=0;y<13;y++){
   a.fillStyle='rgb('+x*17+','+y*17+',55)';a.fillRect(x,y,1,1);
 }
 let pixels=0;
 for(const width of [208,320,448]){
   const spec=group([{id:'a',label:'OK',width,slice:frame.insets}]);
   const plan=dom.render(spec,view);
   L.canvas(ctx,plan,(c,n,item)=>{if(n.control)GKS9.draw9(c,art,{filter:'nearest',frames:{btn:frame}},'btn',item.rect)});
   const [x,y,w,h]=plan.rects.a.rect,bytes=ctx.getImageData(x,y,w,h).data;
   for(let i=0;i<w;i++)for(let j=0;j<h;j++){
     if(i>=4&&i<w-4&&j>=4&&j<h-4)continue;
     const k=4*(j*w+i);
     if(i<4||i>=w-4)assert(bytes[k]===(i<4?i:i-w+13)*17,'distorted vertical edge');
     if(j<4||j>=h-4)assert(bytes[k+1]===(j<4?j:j-h+13)*17,'distorted horizontal edge');
     assert(bytes[k+3]===255,'slice gap');pixels++;
   }
 }
 checks.push('QA17 BTN10 controls plus real sprite9 corners and edge pixels');
 const items=['a','b','c','d'].map(id=>({id,label:id.toUpperCase()}));
 window.show=mode=>{
   let spec=group(items.slice(0,2),{arrangement:mode==='column'?'column':'row'});
   if(mode==='locked')spec.controls.items[1]={...items[1],state:'locked'};
   if(mode==='page')spec=L.selectTab(group(items,{pageSize:2,tab:'segmented'}),'g','c');
   dom.render(spec,view);
 };
 window.clicks=clicks;window.show('row');
 return {checks,before,after,pixels,glyphs};
 });
 for(const [state,ids] of [['row','ab'],['column','ba'],['page','cd'],['locked','a']]){
 await page.evaluate(s=>window.show(s),state);
 for(const id of ids)await page.locator('#'+id).click({timeout:3000});
 }
 await page.locator('#b').click({force:true});
 report.clicks=await page.evaluate(()=>window.clicks);
 A.deepEqual(report.clicks,[...'abbacda'].map(id=>[true,id]));
 report.checks.push('QA20 trusted event order after reflow, page switch and lock');
 A.deepEqual(errors,[]);console.log(JSON.stringify(report,null,2));
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
