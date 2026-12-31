'use strict';
const A=require('node:assert/strict'),L=require('../skills/ui-reskin/assets/layout.js');
const el=(id,width=20,height=20,p={})=>({id,width,height,...p});
const run=(options={},width=200,height=120,env={},bindings={})=>{
 const r=L.create((text,size)=>({width:[...text].length*size/2,baseline:size*.8}))
  .layout({id:'root',children:[el('a'),el('b'),el('c')],...options},{width,height,...env},bindings);
 return r;
};
const values=(r,a=0)=>['a','b','c'].map(k=>r.rects[k].rect[a]);
const checked=[];
function test(title,fn){fn();checked.push(title)}
test('AL01 directions preserve source order',()=>{
 A.deepEqual(values(run({mode:'row-reverse'})),[180,160,140]);
 A.deepEqual(values(run({mode:'column'}),1),[0,20,40]);
 A.deepEqual(values(run({mode:'column-reverse'}),1),[100,80,60]);
});
test('AL02 distribution and limits',()=>{
 const cases={start:[0,20,40],end:[120,140,160],center:[60,80,100],
 'space-between':[0,80,160],'space-evenly':[30,80,130],'space-around':[20,80,140]};
 for(const [justify,want] of Object.entries(cases))A.deepEqual(values(run({justify},180)),want);
 A.deepEqual(values(run({justify:'space-between',maxGap:10})),[60,90,120]);
 A.deepEqual(values(run({gap:15,minGap:5},72)),[0,26,52]);
});
test('AL03 align, baseline and self',()=>{
 const r=run({align:'baseline',children:[el('a',20,30),el('b'),el('c',20,20,{alignSelf:'end'})]});
 A.deepEqual(values(r,1),[0,10,100]);
 A.equal(run({align:'stretch',children:[{id:'x',width:8}]}).rects.x.rect[3],120);
 A.equal(run({align:'center'}).rects.a.rect[1],50);
});
test('AL04 design scale, face and optical alignment',()=>{
 const s={padding:'p',gap:'g',align:'center',face:[0,4,0,12],children:[el('a',20,40),el('b',40,40)]};
 const bindings={tokens:{p:4,g:8}};
 const r=run(s,200,80,{},bindings);
 A.deepEqual(r.rects.a.rect,[4,16,20,40]);A.equal(r.rects.b.rect[0],32);
 const z=run(s,300,120,{scale:1.5},bindings);A.deepEqual(z.rects.a.rect,[6,24,30,60]);
 A.equal(z.rects.b.rect[0],48);
 A.equal(run(s,340,80,{},bindings).rects.b.rect[0],32);
 A.equal(L.estimate({height:80,face:[0,4,0,12]}).centerY,36);
 A.equal(L.nestedRadius(24,8),16);A.ok(L.opticalHint([1,1,0,1,1,1,1,1,0],3,3)[0]>0);
 A.equal(run({visualPadding:16,inkInsets:[4,0,4,0]}).rects.a.rect[0],12);
 A.equal(run({children:[el('a',20,20,{margin:[9,4,0,0]})]}).rects.a.rect[0],9);
});
test('AL05 measure hug fill percentage aspect grow shrink caps',()=>{
 const t=run({children:[{id:'a',text:'PLAY',fontSize:20,padding:5},{id:'b',width:'fill',height:30},
 {id:'c',width:{mode:'percent',value:.25},aspect:2}]});
 A.deepEqual(t.rects.c.rect,[150,0,50,25]);A.equal(t.rects.a.rect[2],50);A.equal(t.rects.b.rect[2],100);
 let r=run({children:[el('a',{mode:'fixed',value:80,min:70},20,{shrink:1}),el('b',70,20,{shrink:1})]},120);
 A.equal(r.rects.a.rect[2],70);A.equal(r.rects.b.rect[2],50);
 r=run({children:[el('a',{mode:'fixed',value:50,max:60},20,{grow:1}),el('b',50,20,{grow:1})]});
 A.equal(r.rects.b.rect[2],140);
 A.throws(()=>run({children:[el('a',20,20,{slice:[12,4,12,4]})]}),/bounds/);
});
test('AL06 wrap, reverse lines, final centering',()=>{
 const r=run({wrap:true,columnGap:4,rowGap:6,alignContent:'center',justify:'center'},50,100);
 A.deepEqual(values(r,1),[27,27,53]);A.equal(r.rects.c.rect[0],15);
 A.deepEqual(values(run({wrap:'wrap-reverse'},40),1),[100,100,80]);
});
test('AL07 grid fixed auto and reserved empty slots',()=>{
 const children=[el('a','fill',30),el('b','fill',30,{slot:4})];
 const r=run({mode:'grid',columns:3,gap:6,children},162,140);
 A.deepEqual(r.rects.b.rect,[56,36,50,30]);
 A.equal(run({mode:'grid',columns:'auto',minCell:50,gap:6,children},110,180).rects.b.rect[1],72);
 A.throws(()=>run({mode:'grid',children:[el('a'),el('b',20,20,{slot:0})]}),/duplicate/);
});
test('AL08 nested popup measures multiline children',()=>{
 const r=run({mode:'column',children:[{id:'popup',width:100,mode:'column',padding:10,gap:8,
 children:[{id:'title',text:'ABCD EFGH',wrapText:true,fontSize:20,lineHeight:22},el('ok',80,32)]}]});
 A.equal(r.rects.popup.rect[3],104);A.equal(r.rects.ok.rect[1],62);
 A.throws(()=>run({children:[el('root')]}),/duplicate/);
});
test('AL09 overlay absolute and unchanged flow',()=>{
 const r=run({children:[el('a',40,40),el('b',10,10,{position:'overlay',target:'a',anchor:'top-right'}),
 el('c',10,10,{position:'absolute',anchor:'bottom-right'})]});
 A.deepEqual(r.rects.b.rect,[30,0,10,10]);A.deepEqual(r.rects.c.rect,[190,110,10,10]);
});
test('AL10 safe areas breakpoints and exclusions',()=>{
 const r=run({breakpoints:[{maxWidth:220,set:{mode:'column'}}]},200,160,{safe:[4,20,4,6]});
 A.deepEqual(r.rects.b.rect,[4,40,20,20]);
 A.match(run({children:[el('a',30,30,{interactive:true})]},200,120,{protected:[[5,5,80,80]]}).errors[0],/exclusion/);
});
test('AL11 overflow, compact, min font, ellipsis, scroll clip',()=>{
 const label=x=>run({children:[{id:'a',width:42,fontSize:20,...x}]}).rects.a.text;
 A.equal(label({text:1500000,compact:true}).lines[0],'1.5M');
 A.ok(label({text:'HELLO',minFont:14}).size<20);
 A.equal(label({text:'TITLE!',ellipsis:true,secondary:true}).lines[0],'TIT…');
 A.throws(()=>label({text:'PRICE',ellipsis:true}),/secondary/);
 A.ok(run({children:[el('a',300)]}).errors.length);
 const r=run({mode:'column',overflow:'scroll-y'},100,40,{scroll:{root:[0,20]}});
 A.equal(r.rects.c.rect[1],20);A.equal(r.rects.root.scroll[1],20);A.deepEqual(r.errors,[]);
});
test('AL12 data-driven lists preserve IDs and exclude hidden items',()=>{
 for(const count of [0,1,2,3,5,10]){
  const items=Array.from({length:count},(_,id)=>({id}));items.push({id:90,hidden:true});
  const r=run({wrap:true,collection:{key:'items',maxCount:11,template:{width:24,height:20}}},120,120,{}, {data:{items}});
  A.equal(r.order.length,count+1);A.deepEqual(r.errors,[]);
  if(count)A.equal(r.rects['root.0'].dataId,0);
 }
});
test('AL15 incremental reflow of affected siblings only',()=>{
 const engine=L.create(),view={width:300,height:120};
 const tree={id:'root',children:[el('a'),el('b'),el('c')]};
 const a=engine.layout(tree,view);A.equal(engine.layout(tree,view),a);
 tree.children[1].width=40;
 const b=engine.layout(tree,view);A.deepEqual(b.changed,['b','c']);A.ok(b.stats.reused>=2);
 A.equal(b.rects.c.rect[0],60);
});
test('AL17 DOM-free render and hit testing',()=>{
 const r=run({children:[el('a',20,20,{interactive:true,optical:[3,0]})]});
 const hit=L.canvas({save(){},restore(){}},r,()=>{});
 A.equal(hit(1,10),'a');A.equal(hit(21,10),null);A.equal(r.rects.a.paint[0],3);
});
test('Scaled line metrics, fixed content and independent bottom lip',()=>{
 const measure=(s,z)=>({width:s.length*z*.5,baseline:z*.75,descent:z*.15});
 for(const f of [16,32]){
  const n=L.button({id:'play',fontSize:f,label:'PLAY',face:[0,0,0,8]},measure);
  const b=run({children:[n]},400,200);
  A.equal(b.rects.play.rect[3],2.5*f+8);A.equal(b.rects['play.label'].rect[1],f*.625);
  A.equal(n.padding[0],1.25*f);
 }
 const n=L.button({id:'fixed',height:80,padding:[16,8,16,8],label:'PLAY',fontSize:32},measure);
 A.equal(n.height,80);A.equal(n.padding[1],8);
});
test('Popup style independent from outer inset and stroke',()=>{
 for(const [inner,inset,outer] of [[16,8,24],[16,12,28],[6,8,14]]){
  const r=run({padding:inset,outerFrom:'surface',children:[el('surface','fill','fill',{radius:inner})]});
  A.deepEqual(r.rects.root.corners[0],[outer,outer]);A.deepEqual(r.errors,[]);
 }
 A.deepEqual(L.outerCorners(16,[8,12,8,12],200,160)[0],[24,28]);
 A.throws(()=>L.outerCorners(99,[5,5,5,5],70,80),/collision/);
 A.ok(run({padding:8,radius:16,outerFrom:'panel',children:[el('panel','fill','fill',{radius:16})]}).errors.length);
});
test('AL17 canvas updates on change, font or explicit redraw',()=>{
 let paints=0;
 const adapter=L.canvasAdapter({save(){},restore(){}},()=>paints++);
 const tree={id:'root',justify:'end',children:[el('btn',40,30,{interactive:true})]};
 const view={width:200,height:100};
 adapter.update(tree,view);adapter.update(tree,view);A.equal(paints,2);
 A.equal(adapter.hit(170,3),'btn');
 adapter.update(tree,{...view,width:300});A.equal(adapter.hit(170,3),null);A.equal(adapter.hit(280,3),'btn');
 adapter.invalidate();adapter.update(tree,{...view,width:300});A.equal(paints,6);
});
test('AL18 collision of invisible expanded targets',()=>{
 const r=run({padding:10,children:[el('a',40,40,{interactive:true,hitOutsets:[0,0,4,0]}),el('b',40,40,{interactive:true})]});
 A.match(r.errors.join(),/overlapping targets/);
});
console.log(JSON.stringify({passed:checked.length,checks:checked},null,2));
