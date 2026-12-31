'use strict';
const L=require('../skills/ui-reskin/assets/layout.js'), A=require('node:assert/strict');
const m=(t,z)=>({width:[...t].length*z*.5,baseline:.8*z,descent:.1*z});
const checks=[],test=(name,f)=>{try{f();checks.push(name)}catch(e){console.error(name);throw e}};
const t=(items,c={},id='g')=>({id,controls:{items,...c}});
const a={id:'a',label:'Go'},b={id:'b',label:'Play'},pair=[a,b],v={width:480,height:600};
function solve(spec,width=480,bindings={},view={}){
 const p=L.create(m).layout(spec,{...v,width,...view},bindings);A.deepEqual(p.errors,[]);return p.rects;
}
const raw=spec=>L.create(m).layout(spec,v).errors.join(' ');
const w=r=>r.rect[2];
test('AL12 BTN12 QA21 collection survives reorder, hidden and data changes',()=>{
 const spec={id:'r',mode:'column',collection:{key:'rows',template:{controls:{items:[{id:'go',labelKey:'copy'}]}}}};
 for(const rows of [[{id:'1',copy:'Go'},{id:'2',copy:'Play'}],[{id:'2',copy:'OK'},{id:'1',hidden:true}]]){
 const r=solve(spec,480,{data:{rows}});
 for(const row of rows){
 const id='r.'+row.id+'.go';if(row.hidden)A.ok(!r[id]);else{
 A.equal(r[id].dataId,row.id);A.equal(r[id+'.line0'].text.lines[0],row.copy)}
 }}
 A.throws(()=>solve(spec,480,{data:{rows:[{id:'a'},{id:'a'}]}}),/duplicate/);
});
test('AL08 QA19 V3 allocation row, grid, safe insets and scale',()=>{
 for(const k of [1,1.25,2]){
 const r=solve({id:'root',children:[{id:'title',width:160,height:40},t([a])]},480*k+20,{}, {scale:k,safe:[10,0,10,0]});
 A.deepEqual(r.g.rect,[10+160*k,0,320*k,80*k]);
 }
 const q=solve({id:'root',mode:'grid',columns:2,padding:10,gap:20,children:[t([a]),t([b],{},'g2')]});
 A.equal(w(q.g),220);A.equal(q.g2.rect[0],250);
});
test('AL13 BTN12 QA19 QA21 overlapping targets across groups',()=>{
 const s={id:'root',children:[t([a]),t([b],{},'g2')].map(n=>({...n,position:'absolute'}))};
 A.match(raw(s),/overlapping targets/);
});
test('A03 A09 QA21 badge against pin and neighbor',()=>{
 A.match(raw(t([{...a,pin:{anchor:'top-right',offset:[0,0]},badge:{}}])),/badge overlaps a.pin/);
 A.match(raw(t([{...a,badge:{size:16,offset:[24,0]}},b])),/badge overlaps b/);
});
test('BTN05 QA08 explicit cross-screen batch, shared widths and replay',()=>{
 const entries=[a,{...b,label:'Watch video',icon:{}}].map(x=>({spec:t([{...x,role:'buy'}]),view:{...v,width:210}}));
 const e=L.create(m),batch=e.layoutBatch(entries);
 const [r,s]=batch.results.map(x=>x.rects);
 A.equal(r.a.labelSize,s.b.labelSize);A.equal(s.b.lines,2);A.equal(r.a.lines,1);
 A.equal(e.layout(entries[0].spec,entries[0].view,{controlLimits:JSON.parse(JSON.stringify(batch.controlLimits))}).rects.a.labelSize,s.b.labelSize);
 A.equal(e.layout(entries[0].spec,entries[0].view).rects.a.labelSize,32);
 const [x,y]=e.layoutBatch([a,{...b,label:'123456789012'}].map(x=>({spec:t([{...x,widthGroup:'price'}]),view:v}))).results;
 A.equal(w(x.rects.a),w(y.rects.b));
});
test('BTN11 QA18 Artist against Master, minFont and reference gate',()=>{
 const spec=t([{...a,component:'buy'}]),components={buy:{geo:{width:208,height:80}}};
 const layout={reference:{a:{ratio:4}},artist:{a:{ratio:3,font:'Other',asset:'bad'}}};
 A.equal(w(solve(spec,480,{components,layout}).a),240);A.equal(components.buy.geo.width,208);
 A.throws(()=>solve(t([a,{...b,label:'Watch video',icon:{}}]),432,{layout:{artist:{g:{minFont:31}}}}),/minFont=31/);
 A.equal(w(solve(t([a]),480,{layout:{reference:layout.reference}}).a),208);
 A.equal(w(solve(t([a]),480,{layout:{reference:layout.reference,useReference:{a:['ratio']}}}).a),320);
});
test('BTN07 BTN09 automatic footer and parent expansion permission',()=>{
 const s={id:'modal',height:400,width:360,children:[t([...pair,{id:'c',label:'Go'}],{popupFooter:true})]};
 A.throws(()=>solve(s),/no safe fit/);
 s.children[0].controls.popupExpandTo=460;
 const r=solve(s);A.equal(w(r.modal),460);A.equal(r.g.rect[1],200);A.equal(r.c.rect[1],296);A.equal(r.c.rect[0],126);
 A.equal(s.width,360);A.throws(()=>solve(s,390),/no safe fit/);
});
test('A04 A07 independent row, stable state slot and completion asset',()=>{
 const r=solve(t([a,{...b,label:'12345678901'}],{distribution:'independent'}),600);
 A.ok(w(r.b)>w(r.a));
 for(const state of ['normal','locked','completed']){
 const x=solve(t([{...a,type:'slot',state,label:state==='normal'?'Go':'Claim reward'}]));
 A.equal(w(x.a),208);A.equal(x.a.interactive,state==='normal');
 if(state==='completed')A.ok(x['a.icon']&&!x['a.line0']);
 }
 A.throws(()=>solve({id:'r',mode:'column',children:[t([{...a,width:220,widthGroup:'x'}]),t([{...b,width:260,widthGroup:'x'}],{},'k')]}),/safe fit|conflicting/);
});
test('QA06 QA11 balanced split with spaces, unequal long pair before redistribution',()=>{
 const q=solve(t([{...a,label:'A bb  ccc d',lines:'two'}]));
 const lines=[0,1].map(i=>q['a.line'+i].text.lines[0]);
 A.equal(lines.join(' '),'A bb  ccc d');A.equal(Math.abs(lines[0].length-lines[1].length),0);
 const r=solve(t([{...a,label:'Receive prize',icon:{}},{...b,label:'Watch video',icon:{}}],{allowRedistribution:true}),432);
 A.equal(r.a.lines,2);A.equal(r.b.lines,2);A.equal(w(r.a),w(r.b));
});
test('QA10 QA14 state, locale, resize, face-centered lock and Master hit',()=>{
 for(const [state,label,width] of [['normal','Watch video',432],['locked','Nhận phần',442]]){
 const r=solve(t([{...a,icon:{},component:'m'},{...b,state,label,icon:{},lines:'two',component:'m'}],{face:[0,5,0,9]}),width,
 {components:{m:{geo:{height:80,hitOutsets:[0,0,0,2]}}},locale:state==='normal'?'en':'vi'});
 A.equal(r.a.labelSize,r.b.labelSize);A.equal(w(r['a.icon']),w(r['b.icon']));
 for(const x of ['a','b']){
 A.equal(r[x].hit[3],82);A.equal(r[x].rect[3],80);
 const c=r[x+'.content'].rect;A.equal(c[1]+c[3]/2,38);
 }}
 for(const tab of [undefined,'segmented','separated','attached'])for(const lip of [0,4,12,22]){
 const r=solve(t([{...a,pin:{size:24,inset:14}}],{tab,buttonHeight:80,face:[5,5,5,5+lip]}));
 A.equal(r['a.pin'].rect[1]+12,40-lip/2);A.equal(r['a.pin'].rect[0]+24,r.a.rect[0]+w(r.a)-14);
 }
});
test('TAB05 TAB06 A05 QA08 page typography, reduced padding before scale, disabled selection',()=>{
 const items=[...pair,{id:'c',label:'1234567890'},{id:'d',label:'OK'}];
 const spec=t(items,{tab:'segmented',pageSize:2,selected:'a'});
 const sizes=['a','c','a'].map(id=>solve(L.selectTab(spec,'g',id),210)[id].labelSize);
 A.equal(new Set(sizes).size,1);A.ok(sizes[0]<20.99);
 A.ok(Math.abs(solve(t([a,{...b,label:'123456789'}],{tab:'segmented'}),210).a.labelSize-21)<1e-6);
 for(const state of ['disabled','locked','hidden']){
 const s=t([a,{...b,state}],{tab:'segmented',selected:'b'});
 A.throws(()=>solve(s),/unavailable/);A.throws(()=>L.selectTab(s,'g','b'),/unavailable/);
 }
});
test('TAB02 TAB07 linked tiers reset or retain and attach to panel',()=>{
 const s={id:'root',mode:'column',padding:[0,50,0,0],children:[{id:'panel',width:480,height:100},
 t(pair,{tab:'attached',panelTarget:'panel',panelOverlap:4,activeOffset:[0,-2]}),
 t([{id:'x',label:'World'},{id:'y',label:'Local'}],{tab:'segmented',selected:'y',parentGroup:'g'},'sub')]};
 for(const onParentChange of ['reset','retain']){
 s.children[2].controls.onParentChange=onParentChange;
 const r=solve(L.selectTab(s,'g','b'));A.equal(r.g.rect[1],6);A.equal(r.b.artRect[1],4);
 A.ok(r.b.selected&&r[onParentChange==='reset'?'x':'y'].selected);
 }
});
console.log(JSON.stringify({passed:checks.length,checks},null,2));
