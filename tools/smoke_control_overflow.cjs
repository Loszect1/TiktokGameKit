'use strict';
const {chromium}=require('playwright'),path=require('node:path');
(async()=>{
 const browser=await chromium.launch({executablePath:process.argv[2]||process.env.GAMEKIT_CHROME||undefined});
 try{
 const page=await browser.newPage({viewport:{width:980,height:700}});
 const errors=[];page.on('pageerror',e=>errors.push(e.message));
 await page.setContent('<style>*{margin:0;padding:0;border:0;box-sizing:border-box}main{position:relative;height:560px}button span{pointer-events:none}</style><main></main>');
 await page.addScriptTag({path:path.join(__dirname,'../skills/ui-reskin/assets/layout.js')});
 const report=await page.evaluate(()=>{
 const host=document.querySelector('main'),L=window.GameKitLayout;
 const cv=document.createElement('canvas'),ctx=cv.getContext('2d');
 const nodes=new Map(),dom=L.dom(host,(id,node,parent)=>{
   if(!nodes.has(id)){
     const el=document.createElement(node.control?'button':'div');
     (parent||host).append(el);nodes.set(id,el);
   }return nodes.get(id)
 });
 const assert=(x,msg)=>{if(!x)throw Error(msg)};
 const report={widths:[320,360,390,600],counts:[1,2,3,4,5,6,7,8],tabLayouts:0,buttonLayouts:0,labels:0,lastTabs:0,expectedBlocks:[],scrollCases:0};
 const names=['Bảng xếp hạng','Thành tích','Cửa hàng','Задания','Đã hoàn thành','贈り物','Stage','Rewards'];
 let active;
 const clean=s=>s.replace(/\s+/gu,'');
 function check(items,c,width){
   const spec={id:'bar',controls:{font:'Arial',weight:700,items,...c}};
   host.style.width=width+'px';
   const plan=dom.render(spec,{width,height:560});
   active=plan;
   const bar=nodes.get('bar'),fonts=dom.fontSizes();
   const positions=items.map(it=>plan.rects[it.id].rect);
   for(let i=0;i<items.length;i++){
     const it=items[i],id=it.id,slot=nodes.get(id),r=plan.rects[id];
     const [x,y,w,h]=r.rect;
     const R=slot.getBoundingClientRect();
     assert(Math.abs(R.width-w)<.1&&Math.abs(R.height-h)<.1,'slot mismatch '+id);
     let copy='';
     for(let j=0;j<r.lines;j++){
       const key=id+'.line'+j,el=nodes.get(key),v=el.getBoundingClientRect();
       assert(Math.abs(fonts[key]-r.labelSize)<.03,'font '+id);
       assert(v.left>=R.left-.1&&v.right<=R.right+.1&&v.top>=R.top-.1&&v.bottom<=R.bottom+.1,'outside '+key);
       assert(el.scrollWidth<=el.clientWidth+1,'horizontal clipping '+key);
       const css=getComputedStyle(el);
       ctx.font=css.fontWeight+' '+css.fontSize+' '+css.fontFamily;
       const m=ctx.measureText(el.textContent),stroke=parseFloat(css.webkitTextStrokeWidth)||0;
       assert(m.actualBoundingBoxLeft+m.actualBoundingBoxRight+stroke<=v.width+1.1,'ink width '+key);
       assert(m.actualBoundingBoxAscent+m.actualBoundingBoxDescent+stroke<=v.height+1.1,'ink height '+key);
       copy+=el.textContent;
     }
     assert(clean(copy)===clean(it.label),'lost text '+id+' '+it.label+' '+copy);
     if(it.price)assert(nodes.get(id+'.amount').textContent===it.price,'lost price');
     for(let j=0;j<i;j++){
       const [a,b,u,v]=positions[j];assert(x+w<=a+.01||a+u<=x+.01||y+h<=b+.01||b+v<=y+.01,'overlap '+id)
     }
     report.labels++;
   }
   if(c.tab){
     const before=items.map(it=>plan.rects[it.id].labelSize);
     assert(new Set(before).size===1,'tab type sizes');
     if(bar.scrollWidth>bar.clientWidth)report.scrollCases++;
     for(const it of items){
       const el=nodes.get(it.id);
       bar.scrollLeft=el.offsetLeft;
       const r=el.getBoundingClientRect(),p=bar.getBoundingClientRect();
       assert(r.right<=p.right+1&&r.left>=p.left-1,'unreachable tab '+it.id);
       assert(document.elementFromPoint(r.left+r.width/2,r.top+r.height/2)?.closest('button')===el,'wrong hit '+it.id)
     }
     report.lastTabs++;
     bar.scrollLeft=0;
     const next=dom.render({...spec,controls:{...spec.controls,selected:items.at(-1).id}},{width,height:560});
     assert(items.every((a,i)=>next.rects[a.id].labelSize===before[i]),'changing selected tab changed size');
     report.tabLayouts++;
   }else report.buttonLayouts++;
 }
 for(const tab of ['segmented','attached','separated'])for(const w of report.widths)for(const n of report.counts){
   const list=Array.from({length:n},(_,i)=>({id:'t'+i,label:n<=4?'Ải '+(i+1):names[i%names.length]+' '+(i+1)}));
   check(list,{tab,selected:'t0',overflow:'scroll'},w)
 }
 for(const w of report.widths){
  for(const [a,b] of [['OK','Play'],['Go','Xem video'],['Chơi ngay','Nhân đôi'],['Nhận thưởng','Chơi lại'],['Купить','Играть'],['開始','繼續遊戲']]){
   const items=[a,b].map((label,i)=>({id:'b'+i,label,icon:{}}));
   check(items,{allowStack:true},w);
   assert(active.rects.b0.labelSize===active.rects.b1.labelSize,'same action mismatch');
  }
  check([{id:'cost',label:'Mua',icon:{},price:'1.299.000 ₫'}],{fontSize:21},w);
  check([{id:'one',label:'Nhận phần thưởng'}],{},w);
  for(const n of [3,4,6]){
    const items=Array.from({length:n},(_,i)=>({id:'multi'+i,label:'Go'}));
    check(items,{arrangement:n===3?'2+1':Array(n/2).fill(2),allowStack:true},w);
  }
 }
 for(const [name,group] of [
   ['unbroken word',{items:[{id:'long',label:'Z'.repeat(140)}]}],
   ['price too long',{items:[{id:'sale',label:'Mua',price:'9'.repeat(90)+' ₫'}]}],
   ['no tab fallback',{tab:'segmented',items:produced(8)}],
   ['no stack',{items:produced(4)}]
 ]){
   let stopped=false;
   try{dom.render({id:'bar',controls:group},{width:320,height:560})}catch(e){stopped=/no safe fit/.test(e.message)}
   assert(stopped,'expected rejection '+name);report.expectedBlocks.push(name);
 }
 function produced(n){return Array.from({length:n},(_,i)=>({id:'p'+i,label:'Giai đoạn '+i}))}
 dom.destroy();return report;
 });
 if(errors.length)throw errors[0];console.log(JSON.stringify(report,null,2))
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
