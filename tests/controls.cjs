'use strict';
const A=require('node:assert/strict'),L=require('../skills/ui-reskin/assets/layout.js');
const checks=[];
function test(id,f){try{f();checks.push(id)}catch(e){console.error(id);throw e}}
const measure=(t,z)=>({width:[...t].length*z*.5,baseline:.8*z,descent:.1*z});
const button=(id,label='OK',opt={})=>({id,label,...opt});
const a=button('a'),b=button('b'),c=button('c'),pair=[a,b];
const solve=(spec,width=480,height=500,bindings={},view={})=>{
 const r=L.create(measure).layout(spec,{width,height,...view},bindings);
 A.deepEqual(r.errors,[]);return r;
};
const tree=(items,options={})=>({id:'group',controls:{items,...options}});
const run=(items,options={},w,h,bind,v)=>solve(tree(items,options),w,h,bind,v).rects;
const hit=r=>L.canvas({save(){},restore(){}},r,()=>{});
const W=(r,id='a')=>r[id].rect[2];
const same=r=>{A.equal(r.a.labelSize,r.b.labelSize);A.equal(r.a.rect[3],r.b.rect[3])};
test('QA01 BTN01 ratio floors',()=>{
 for(const h of [40,80,120])for(const [type,k] of Object.entries({compact:1.8,double:2.2,doubleWide:2.5,primary:2.6,wide:3,fill:0,icon:1})){
 const x=type==='icon'?button('a','',{icon:{}}):a;
 A.equal(W(run([x],{buttonHeight:h,type})),k?h*k:480)}
});
test('QA02 short text',()=>{for(const s of ['OK','GO'])A.equal(W(run([button('a',s)])),208)});
test('QA03 BTN03 edge',()=>{for(const n of [8,9,10])A.equal(W(run([button('a','x'.repeat(n))],{outline:0})),Math.max(208,n*16+64))});
test('QA04 BTN09 hug then wrap',()=>{
 const x=button('a','Claim reward');
 A.ok(W(run([x]))>208);A.equal(run([x],{},210).a.lines,2);
});
test('QA05 BTN02 BTN04 A01 price and icon order',()=>{
 for(const side of ['start','end']){
 const r=run([button('a','Go',{icon:{side}})]);
 A.equal(W(r,'a.icon'),32);A.equal(r['a.icon'].rect[0]<r['a.line0'].rect[0],side==='start')}
 const r=run([button('a','Go',{icon:{},price:'12.500 ₫'})]);
 A.deepEqual(r['a.amount'].text.lines,['12.500 ₫']);A.equal(r['a.amount'].rect[0]-r['a.icon'].rect[0],36);
});
const short=button('a','Go',{icon:{}}),long=button('b','Watch video',{icon:{}});
test('QA06 BTN05 A06 explicit single two auto',()=>{
 A.equal(run([button('a','Watch video')],{lines:'two'}).a.lines,2);
 A.equal(run([button('a','Watch\nvideo')],{lines:'explicit'}).a.lines,2);
 A.equal(run([button('a','Watch video')],{lines:'single'}).a.lines,1);
 A.throws(()=>run([button('a','x\ny\nz')]),/no safe fit/);
});
test('QA07 icon fixed',()=>{
 for(const label of ['Go','Watch video'])A.equal(W(run([short,{...long,label}],{},432),'b.icon'),32)
});
test('QA08 shared across groups',()=>{
 const r=solve({id:'root',mode:'column',children:[{...tree([short],{fontGroup:'buy'}),id:'first',width:240},{...tree([long],{fontGroup:'buy'}),id:'second',width:210}]}).rects;
 same(r);A.equal(r.b.lines,2)
});
test('QA09 BTN08 equal first',()=>{const r=run(pair,{},432);same(r);A.equal(W(r),208);A.equal(r.b.rect[0],224)});
test('QA10 BTN06 mixed same font, face and target',()=>{
 const r=run([short,long],{face:[0,5,0,9]},432);
 same(r);A.equal(r.a.lines,1);A.equal(r.b.lines,2);A.equal(r.a.hit[3],80);
 for(const k of ['a','b']){const t=r[k+'.content'].rect;A.equal(t[1]+t[3]/2,38);A.equal(t[3],50)}
});
test('QA11 double wrap before redistribution',()=>{
 const r=run([{...long,id:'a'},long],{allowRedistribution:true},432);same(r);A.equal(r.a.lines,2);A.equal(W(r),W(r,'b'))
});
test('QA12 BTN07 single row floor in both arrangements',()=>{
 for(const arrangement of ['1+2','2+1']){
 const r=run([a,b,c],{arrangement,bottomInset:24},480);
 A.equal(W(r,arrangement==='1+2'?'a':'c'),208);A.equal(r.c.rect[1],96);A.equal(r.group.rect[3],200)
 }});
test('QA13 A04 stacked and width policies',()=>{
 A.throws(()=>run(pair,{},300),/safe fit/);
 A.equal(run(pair,{allowStack:true},300).b.rect[1],96);
 const two=[a,button('b','0123456789')];
 for(const distribution of ['equal','independent','widest','fill']){
 const r=run(two,{distribution,arrangement:'column'});A.equal(W(r)===W(r,'b'),distribution!=='independent')}
 A.equal(W(run([{...a,fixedWidth:230},{...b,fixedWidth:220}],{distribution:'custom'})),230);
});
test('QA14 face stroke and optical',()=>{
 const r=run([{...a,optical:[0,-2]}],{face:[0,5,0,9],outline:2});A.equal(r['a.content'].paint[1]-r['a.content'].rect[1],-2);
 A.equal(W(r,'a.line0'),36);A.equal(L.outerCorners(16,[12,12,12,12],120,80)[0][0],28)
});
test('QA15 glyph boundaries',()=>{
 for(const t of ['Nhận quà','Играть ещё','確認領取獎品']){const r=run([button('a',t)],{lines:'two'});A.equal(r.a.lines,2)}
});
test('QA16 font cache invalidation',()=>{
 let f=.5;const e=L.create((t,z)=>({...measure(t,z),width:t.length*z*f}));
 const spec=tree([button('a','1234567890')]),v={width:600,height:300};
 const w=W(e.layout(spec,v).rects);f=.7;e.invalidate();A.ok(W(e.layout(spec,v).rects)>w)
});
test('QA17 BTN10 insets slice and hit',()=>{
 const r=run([{...a,slice:[20,6,20,6],hitOutsets:[2,0,2,0]}]);A.equal(r.a.hit[2],212);
 A.throws(()=>run([{...a,slice:[110,5,110,5]}]),/outside bounds/)
});
test('QA18 BTN11 per property scopes and art isolation',()=>{
 const n={id:'a',role:'buy',group:'row',popup:'modal',component:'master',font:'A'};
 const layout={reference:{a:{ratio:4,gap:8}},design:{buy:{ratio:3}},artist:{}};
 const get=()=>L.layoutValues(n,{layout});
 A.equal(get().gap,undefined);layout.useReference={a:['gap','ratio']};
 A.equal(get().gap,8);A.equal(get().ratio,3);
 for(const [i,k] of ['*','buy','master','modal','row','a'].entries()){
 layout.artist[k]={ratio:i+2,font:'B',asset:'other'};A.equal(get().ratio,i+2);A.equal(get().font,'A');A.equal(get().asset,undefined)}
 A.equal(W(run([a],{},800,300,{layout})),560)
});
test('QA19 safe area scaled',()=>{
 const r=run(pair,{},904,400,{}, {safe:[20,10,20,0],scale:2});A.deepEqual(r.a.rect,[20,10,416,160]);
});
test('QA20 A03 A07 locked slot hit',()=>{
 for(const state of ['normal','locked','completed']){
 const r=solve(tree([{...a,state,pin:{size:26}}]));A.equal(hit(r)(240,40),state==='normal'?'a':null);
 A.equal(r.rects['a.label'].rect[0]+r.rects['a.label'].rect[2]/2,240)}
});
test('QA21 reject impossible geometry',()=>{
 A.throws(()=>run([button('a','X'.repeat(100))],{},240),/safe fit/);
 A.throws(()=>run([a],{face:[0,45,0,40]}),/safe fit/);
});
test('A02 shared price column',()=>{
 const r=solve({id:'list',mode:'column',children:[a,b].map((x,i)=>({id:'g'+i,controls:{items:[{...x,label:i?'129.000 ₫':'£1',widthGroup:'store'}]}}))}).rects;
 A.equal(W(r),W(r,'b'));A.ok(W(r)>208)
});
test('A08 A09 subtitle progress and anchored badge',()=>{
 const r=run([{...a,subtitle:'Hard',subtitleSize:14,badge:{size:16}}]);A.ok(r['a.sub'].rect[1]<r['a.line0'].rect[1]);
 const q=run([button('a','Task',{progress:{width:110,value:.25,text:'2/8',height:16,fontSize:10},icon:{side:'end'}})],{type:'wide',fontSize:20});
 A.equal(W(q,'a.fill'),27.5);A.equal(q['a.count'].text.lines[0],'2/8')
});
test('A05 TAB01 TAB02 TAB03 TAB04 geometry',()=>{
 for(const tab of ['segmented','attached','separated']){
 const r=run(pair,{tab});A.ok(Math.abs(r.b.rect[0]-W(r)-(tab==='segmented'?0:tab==='attached'?7.68:9.6))<.001)
 }
 for(const distribution of ['equal','weighted','fixed','content']){
 const r=run([{...a,weightShare:2},button('b','World')],{tab:'segmented',distribution,fixedWidth:160});
 A.equal(W(r)===W(r,'b'),['equal','fixed'].includes(distribution));if(distribution==='weighted')A.equal(W(r),320)}
});
test('TAB05 TAB06 TAB08 stable selection, scroll, hidden',()=>{
 let width;
 for(const selected of ['a','b','a']){
 const r=run([a,button('b','Long text'),{...c,state:'hidden'}],{tab:'segmented',selected,overflow:'scroll'},120);
 same(r);A.ok(!r.c);A.ok(r.group.scroll[0]>0);width??=W(r);A.equal(W(r),width);A.ok(r[selected].selected)
 }});
test('TAB07 two independent tiers',()=>{
 const r=solve({id:'root',mode:'column',children:[{...tree(pair,{tab:'attached',selected:'b'}),id:'primary'},
 {...tree([button('x'),button('y')],{tab:'segmented',selected:'x'}),id:'secondary'}]}).rects;
 A.ok(r.b.selected&&r.x.selected);A.equal(r.x.rect[1],48)
});
test('TAB08 cap seven or eight, never drop a tab',()=>{
 const items=Array.from({length:9},(_,i)=>button('s'+i));
 const options={tab:'segmented',overflow:'scroll'};
 A.throws(()=>run(items,options),/tab limit 8/);
 A.throws(()=>run(items.slice(0,8),{...options,maxTabs:7}),/tab limit 7/);
 A.throws(()=>run(items,{...options,pageSize:9}),/bad tab page/);
 const first=run(items,{...options,pageSize:8}),last=run(items,{...options,pageSize:8,page:1});
 A.ok(first.s7&&!first.s8&&last.s8&&!last.s7);
 A.throws(()=>run([button('a','Z'.repeat(100))],options),/no safe fit/);
});
test('BTN09 expanded room and redistributing only by permission',()=>{
 const items=[a,button('b','123456789012',{lines:'single'})];
 A.throws(()=>run(items,{},384),/safe fit/);
 const moved=run(items,{allowRedistribution:true},430);
 A.ok(W(moved,'b')>W(moved));
 const q=solve({...tree(pair,{expandTo:400}),width:320},480);
 A.equal(q.rects.group.rect[2],400);
});
console.log(JSON.stringify({passed:checks.length,checks},null,2));
