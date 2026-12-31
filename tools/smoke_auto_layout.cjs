'use strict';
const path=require('node:path'),{chromium}=require('playwright');
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.argv[2]||process.env.GAMEKIT_CHROME||undefined});
 try{
  const page=await browser.newPage({viewport:{width:820,height:1280}});
  const errors=[];page.on('pageerror',e=>errors.push(e.message));
  await page.setContent('<style>*{margin:0;border:0;padding:0}#root{position:relative}#root div{background:#8bc4d330;color:#223;font:16px Arial}</style><section id="root"></section><canvas width="360" height="260"></canvas>');
  for(const file of ['layout.js','sprite9/runtime.js'])await page.addScriptTag({path:path.resolve(__dirname,'../skills/ui-reskin/assets',file)});
  const result=await page.evaluate(async()=>{
    const L=window.GameKitLayout,host=document.querySelector('#root'),cv=document.querySelector('canvas'),ctx=cv.getContext('2d');
    const stats={comparisons:0,boxes:0,worstError:0,views:[],fontTests:0};
    const ok=(x,msg)=>{if(!x)throw Error(msg)};
    const box=(id,width=42,height=30,rest={})=>({id,width,height,...rest});
    const children=['a','b','c'].map(id=>box(id));
    function test(tree,w=360,h=240,safe=[0,0,0,0],bindings={},scale=1){
      host.replaceChildren();Object.assign(host.style,{width:w+'px',height:h+'px'});
      const nodes=new Map();
      function make(n,parent){
        const e=document.createElement('div');parent.appendChild(e);nodes.set(n.id,e);
        for(const c of n.children||[])if(!c.hidden)make(c,e);
        if(n.collection)for(const item of bindings.data[n.collection.key])make({id:n.id+'.'+item.id},e);
      }
      make(tree,host);
      const dom=L.dom(host,id=>nodes.get(id));
      const view={width:w,height:h,safe,scale};
      const r=dom.render(tree,view,bindings);
      const other=L.create(L.canvasMeasure(ctx)).layout(tree,view,bindings);
      ok(!r.errors.length,JSON.stringify([tree.id,r.errors]));
      const observed=dom.measure();stats.comparisons++;
      for(const id of r.order){
        const b=observed[id],goal=other.rects[id].rect;
        const delta=Math.max(...b.map((x,i)=>Math.abs(x-goal[i])));
        ok(delta<=1.01,JSON.stringify({tree,id,b,goal,delta}));
        stats.boxes++;stats.worstError=Math.max(stats.worstError,delta);
      }
      dom.destroy();
    }
    for(const mode of ['row','column','row-reverse','column-reverse']){
      for(const justify of ['start','end','center','space-between','space-around','space-evenly'])
        test({id:'bar',mode,justify,align:'center',padding:[12,8,15,9],gap:5,children});
    }
    for(const wh of [[360,640],[390,845],[360,840],[600,800]]){
      test({id:'hud',justify:'space-between',align:'end',padding:12,children},...wh,[9,22,9,14]);stats.views.push(wh);
    }
    for(const count of [0,1,2,3,5,10]){
      test({id:'cards',gap:6,alignContent:'center',wrap:true,justify:'center',
        collection:{key:'coins',template:{width:60,height:40}}},240,320,[0,0,0,0],
        {data:{coins:Array.from({length:count},(_,id)=>({id}))}});
    }
    for(const width of [210,390]){
      test({id:'grid',mode:'grid',columns:'auto',minCell:80,gap:8,children:[box('a','fill'),box('b','fill',30,{slot:3})]},width);
    }
    for(const label of ['PLAY','Chơi ngay','受け取る','Lấy phần thưởng dài hơn','9,999,999']){
      test({id:'popup',mode:'column',align:'center',justify:'center',gap:12,children:[
        {id:'button',mode:'row',width:'hug',height:80,face:[0,4,0,12],padding:[14,6,14,6],align:'center',gap:8,
         children:[box('star',24,24),{id:'label',text:label,font:'Arial',fontSize:18,wrapText:true}]},
        box('close',26,26,{position:'overlay',anchor:'top-right'})]});
      stats.fontTests++;
    }
    test({id:'reverseDefault',wrap:'wrap-reverse',children},40+44,120);
    test({id:'reverseWrap',wrap:'wrap-reverse',gap:8,alignContent:'center',children},110,200);
    test({id:'scaled',align:'center',gap:8,padding:16,children},390,180,[3,9,3,12],{},1.5);
    test({id:'stack',mode:'column',gap:10,children:[box('a','fill',40),box('b','fill','fill'),box('c','fill',40)]});
    // A real generated test texture is used to check corner preservation, no image assets needed.
    const sprite=document.createElement('canvas');sprite.width=32;sprite.height=32;
    const pen=sprite.getContext('2d');pen.fillStyle='lime';pen.fillRect(0,0,32,32);
    pen.fillStyle='red';pen.fillRect(0,0,8,8);
    const map={frames:{btn:{rect:[0,0,32,32],insets:[8,8,8,8],density:1}},filter:'nearest'};
    const engine=L.create();
    for(const w of [120,300]){
      const tree={id:'bar',justify:'center',align:'center',children:[box('play',w,80,{interactive:true,slice:[8,8,8,8]})]};
      const r=engine.layout(tree,{width:360,height:200});
      ctx.clearRect(0,0,360,260);
      const hit=L.canvas(ctx,r,(g,n,e)=>{if(n.id==='play')GKS9.draw9(g,sprite,map,'btn',e.rect)});
      const x=r.rects.play.rect[0];
      ok(ctx.getImageData(x+7,67,1,1).data[0]===255&&ctx.getImageData(x+8,67,1,1).data[1]===255,'changed corner');
      ok(hit(x+1,90)==='play'&&hit(x-1,90)===null,'stale hitbox');
    }
    stats.slices=2;
    for(const f of [16,32]){
      const button=L.button({id:'action',fontSize:f,label:'PLAY',weight:700,face:[0,0,0,8]},L.canvasMeasure(ctx));
      test({id:'box',align:'center',justify:'center',children:[button]});
      const r=L.create(L.canvasMeasure(ctx)).layout({id:'box',children:[button]},{width:360,height:200});
      ok(r.rects.action.rect[3]===f*2.5+8,'font size does not fit');
      L.canvas(ctx,r,(g,n,e,s)=>L.drawLabel(g,n,e,s));
    }
    for(const gap of [8,12]){
      test({id:'frame',padding:gap,outerFrom:'surface',children:[box('surface','fill','fill',{radius:16})]});
    }
    stats.styleTests=4;
    const list={id:'list',mode:'column',overflow:'scroll-y',children:[box('a',80,60,{interactive:true}),box('b',80,60,{interactive:true})]};
    const scroll=engine.layout(list,{width:100,height:60,scroll:{list:[0,60]}});
    const hit=L.canvas(ctx,scroll,()=>{});
    ok(hit(20,20)==='b'&&hit(20,65)===null,'scroll clipping');
    host.innerHTML='<div id="line"><div id="one"></div><div id="two"></div></div>';
    host.style.width='360px';host.style.height='140px';
    const adapter=L.dom(host,id=>document.getElementById(id));
    const line={id:'line',justify:'space-between',children:[box('one',50),box('two',50)]};
    adapter.render(line,{width:360,height:140});
    const second=document.getElementById('two');
    window.clicks=0;second.onclick=()=>window.clicks++;
    host.style.width='240px';
    await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>requestAnimationFrame(resolve))));
    ok(Math.abs(adapter.measure().two[0]-190)<1,'ResizeObserver');
    return stats;
  });
  await page.mouse.click(215,15);
  if(await page.evaluate(()=>window.clicks)!==1||errors.length)throw Error('post-resize click failed '+errors);
  console.log(JSON.stringify({...result,postResizeClick:true,canvasScrollClip:true},null,2));
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
