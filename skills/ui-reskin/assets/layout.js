/* GameKit Auto Layout. Units are design pixels, insets are L,T,R,B.
 * Pure, DOM-free layout. CSS and Canvas adapters share order and measurements. */
(function (global) {
'use strict';
const ok=(v,msg)=>{if(!v)throw Error(msg)}, finite=Number.isFinite;
const clamp=(x,a,b)=>Math.max(a,Math.min(x,b)), sum=a=>a.reduce((p,v)=>p+v,0);
const max=a=>Math.max(0,...a), sides=x=>Array.isArray(x)?x:[x,x,x,x];
const overlap=(a,b)=>a[0]<b[0]+b[2]&&a[0]+a[2]>b[0]&&a[1]<b[1]+b[3]&&a[1]+a[3]>b[1];
const modes=['start','end','center','space-between','space-around','space-evenly'];
function distribute(mode,n,free,gap,cap=Infinity) {
  ok(modes.includes(mode)&&gap>=0&&gap<=cap,'invalid distribution or gap');
  free=Math.max(0,free);
  const div={'space-between':n-1,'space-around':n,'space-evenly':n+1}[mode];
  if(div>0) {
    const d=Math.min(free/div,cap-gap);
    return [(free-d*(n-1))/2,gap+d];
  }
  return [mode==='center'?free/2:mode==='end'?free:0,gap];
}
function estimate({height,face=[0,0,0,0],padding,gap,contentHeight=0}) {
  ok(height>0&&face.length===4&&face.every(v=>finite(v)&&v>=0),'face geometry');
  const h=height-face[1]-face[3];ok(h>0,'face height');
  const p=padding??[.20*h,.15*h,.20*h,.15*h];
  return {proposal:padding==null||gap==null,padding:p,gap:gap??h*.10,
    centerY:face[1]+h/2,offsetY:(face[1]-face[3])/2,minHeight:height-h+p[1]+p[3]+contentHeight};
}
function flex(items,axis,room) {
  let delta=room-sum(items.map(i=>i.size[axis]));
  for(let pass=0;pass<=items.length&&Math.abs(delta)>1e-7;pass++){
    const up=delta>0;
    const weights=items.map(i=>{
      const p=i.policy[axis], v=i.size[axis];
      if(up?v>=p.max:v<=p.min)return 0;
      return up?(i.node.grow??(p.mode==='fill'?1:0)):(i.node.shrink??(p.mode==='fill'?1:0))*v;
    });
    const total=sum(weights);if(!total)break;
    const free=delta;
    items.forEach((i,k)=>{
      const p=i.policy[axis],old=i.size[axis];
      i.size[axis]=clamp(old+free*weights[k]/total,p.min,p.max);
      delta-=i.size[axis]-old;
    });
  }
}
function fitText(n,width,measure) {
  ok(measure,'text needs a font measurement adapter: '+n.id);
  let text=String(n.text),size=n.fontSize??16;
  const metrics=t=>measure(t,size,n), length=t=>metrics(t).width;
  if(length(text)>width&&n.compact&&finite(n.text)){
    const unit=[[1e12,'T'],[1e9,'B'],[1e6,'M'],[1e3,'K']].find(([v])=>Math.abs(n.text)>=v);
    if(unit)text=Number((n.text/unit[0]).toFixed(1))+unit[1];
  }
  function linesFor(t){
    const lines=[];
    for(const paragraph of t.split('\n')){
      let line='';
      for(const word of paragraph.split(/(\s+)/u)){
        if(n.wrapText&&line&&length(line+word)>width){lines.push(line.trimEnd());line=''}
        if(n.wrapText&&length(word)>width){
          for(const char of word){
            if(line&&length(line+char)>width){lines.push(line);line=''}
            line+=char;
          }
        }else line+=line?word:word.trimStart();
      }
      lines.push(line);
    }
    return lines;
  }
  let lines=n.controlText?[text]:linesFor(text);
  while(size>(n.minFont??size)&&(max(lines.map(length))>width||lines.length>(n.maxLines??Infinity))){
    size=Math.max(n.minFont,size-1);lines=linesFor(text);
  }
  if(n.ellipsis){
    ok(n.secondary,'ellipsis only for secondary text');
    const count=n.maxLines??lines.length;
    lines=lines.slice(0,count).map((line,i)=>{
      if(length(line)<=width&&!(i===count-1&&lines.length>count))return line;
      let a=Array.from(line);while(a.length&&length(a.join('')+'…')>width)a.pop();
      return a.join('')+'…';
    });
  }
  const lineHeight=n.lineHeight??size*1.2;
  return {lines,size,lineHeight,width:max(lines.map(length)),height:lines.length*lineHeight,
    baseline:metrics('Mg').baseline??size,overflow:lines.length>(n.maxLines??Infinity)};
}
// Controls are expanded to ordinary V3 nodes before measurement and guard replay.
// Only layout keys may cross the Artist / Master / reference boundary.
const layoutFields=new Set(('width height gap rowGap columnGap padding margin face slice hitOutsets optical offset radius '+
 'align justify alignSelf minGap maxGap grow shrink wrap aspect minCell maxCell columns anchor pivot lineHeight fontSize '+
 'buttonHeight ratio minWidth maxWidth sideInset bottomInset capRatio iconSize iconGap safeY sidePadding compactPadding '+
 'minScale multilineScale arrangement distribution fixedWidth weightShare panelOverlap activeOffset maxTabs tabPadding minTabPadding minFont lineGap priceGap subtitleSize slotWidth expandTo popupExpandTo faceRatio').split(' '));
function layoutValues(n,b={},inherited={}){
  const source=b.layout||{},geo=b.components?.[n.component]?.geo||{};
  const scopes=['*',n.role,n.component,n.popup,n.group,n.id].filter(Boolean);
  function read(layer){
    const result={};
    for(const name of scopes)if(Object.hasOwn(layer||{},name)){
      for(const [k,v] of Object.entries(layer[name]))if(layoutFields.has(k)&&v!=null)result[k]=v;
    }
    return result;
  }
  const ref=read(source.reference),artist=read(source.artist);
  const chosen={};
  for(const name of scopes)for(const k of source.useReference?.[name]||[]){
    if(layoutFields.has(k)&&Object.hasOwn(ref,k))chosen[k]=ref[k];
  }
  const master={};
  for(const k of [...layoutFields])if(geo[k]!=null)master[k]=geo[k];
  if(geo.renderMode==='sliced')master.slice=geo.insets;
  if(typeof geo.sizePolicy==='object')for(const k of ['width','height'])if(geo.sizePolicy[k]!=null)master[k]=geo.sizePolicy[k];
  const result={...inherited,...chosen,...n,...read(source.design),...master,...artist};
  if(artist.ratio!=null&&artist.width==null&&n.group!=null)delete result.width;
  if(artist.height!=null&&artist.buttonHeight==null)delete result.buttonHeight;
  return result;
}
function enabled(x){
  return !x.hidden&&x.interactive!==false&&!['hidden','disabled','locked','completed'].includes(x.state);
}
// Selection is explicit. No event handlers or gameplay mutations are installed.
function selectTab(root,group,id,bindings={}){
  let found=false;
  function visit(n){
    let c=n.controls;
    if(c?.tab&&(n.id===group||c.parentGroup===group&&c.onParentChange==='reset')){
      const list=(c.dataKey?bindings.data?.[c.dataKey]:c.items).filter(x=>!x.hidden&&x.state!=='hidden');
      const main=n.id===group;
      const selected=main?id:c.initial??list.find(enabled)?.id;
      const index=list.findIndex(x=>x.id===selected&&enabled(x));
      ok(index>=0,'unavailable tab '+selected);
      if(main)found=true;
      c={...c,selected,...(c.pageSize?{page:Math.floor(index/c.pageSize)}:{})};
    }
    return {...n,...(c?{controls:c}:{}),...(n.children?{children:n.children.map(x=>visit(x))}:{})};
  }
  const next=visit(root);ok(found,'unknown tab group '+group);return next;
}
function controlGroups(root,room,bindings,measure,allocate,limits,expanded,viewHeight,breakWidth){
  const jobs=[],shared=new Map(limits.widths),fonts=new Map(limits.fonts),heights=new Map(limits.heights);
  const names=new Set(),parents=new Map(),slots=new Map(),controlIds=new Set();
  function expand(raw,depth=0,parent){
    ok(depth<64,'controls depth');
    const n=bindings.layout?layoutValues(raw,bindings):{...raw};
    for(const bp of n.breakpoints||[])if((n.controls?room:breakWidth)<=(bp.maxWidth??Infinity)&&(n.controls?room:breakWidth)>=(bp.minWidth??0))Object.assign(n,bp.set);
    delete n.breakpoints;
    if(expanded.has(n.id))n.width=expanded.get(n.id);
    if(parent)parents.set(n.id,parent);
    ok(!n.controls||!n.collection,'controls own children '+n.id);
    if(n.collection){
      const c=n.collection,items=bindings.data?.[c.key];
      ok(Array.isArray(items)&&items.length>=(c.minCount??0)&&items.length<=(c.maxCount??Infinity),'collection count '+n.id);
      n.children=items.map(item=>{
        ok(item.id!=null,'missing data ID');
        const prefix=n.id+'.'+item.id;
        function instantiate(t,root){
          const o={...t,id:root?prefix:prefix+'.'+t.id};
          if(t.controls){
            const c=t.controls,rows=c.dataKey?item[c.dataKey]??bindings.data?.[c.dataKey]:c.items;
            ok(Array.isArray(rows),'missing collection controls '+prefix);
            o.controls={...c,dataKey:undefined,selected:c.selected==null?undefined:prefix+'.'+c.selected,
              items:rows.map(v=>{
                ok(v.id!=null,'missing control id '+prefix);
                const a={...v,id:prefix+'.'+v.id,dataId:v.dataId??item.id};
                for(const k of ['label','price','state','selected','hidden','subtitle','progress'])
                  if(v[k+'Key'])a[k]=item[v[k+'Key']];
                return a;
              })};
          }
          if(t.target)o.target=prefix+'.'+t.target;
          if(t.textKey)o.text=item[t.textKey];
          if(t.children)o.children=t.children.map(x=>instantiate(x,false));
          return o;
        }
        return {...instantiate(c.template,true),dataId:item.id,slot:item.slot,hidden:item.hidden};
      });
    }
    delete n.collection;
    if(n.controls)ok(!n.children,'controls own children '+n.id);
    if(n.children)n.children=n.children.filter(x=>!x.hidden).map(x=>expand(x,depth+1,n));
    if(n.controls?.popupFooter&&parent&&!n.position)Object.assign(n,{position:'absolute',anchor:[.5,1]});
    if(n.controls?.panelTarget)Object.assign(n,{position:'overlay',target:n.controls.panelTarget,anchor:[.5,0],pivot:[.5,1]});
    return n;
  }
  // Use the V3 solver itself to allocate nested rows, grids and flex siblings.
  function skeleton(n){
    if(n.controls)return {...n,controls:undefined,face:undefined,padding:0,width:n.width??'fill',height:n.height??n.controls.buttonHeight??1};
    if(!n.children)return n;
    const children=n.children.map(skeleton);
    return {...n,children,width:n.width??(children.some(x=>x.width==='fill')?'fill':undefined)};
  }
  root=expand(root);
  if([...new Set(parents.values())].some(n=>n.children.some(x=>x.controls))){
    allocate(skeleton(root),slots);
  }
  const numeric=v=>typeof v==='string'&&Object.hasOwn(bindings.tokens||{},v)?bindings.tokens[v]:v;
  function collect(raw,available,depth){
    ok(depth<64,'controls depth');
    const n={...raw};
    const allocated=slots.get(n.id);
    if(n.controls&&allocated!=null&&n.width==null)available=allocated;
    const width=n.width?.mode==='percent'?n.width.value*available:n.width?.mode==='fixed'?n.width.value:numeric(n.width);
    const space=allocated??(finite(width)?width:available);
    if(!n.controls){
      if(n.children){
        const p=sides(n.padding??0).map(numeric),f=sides(n.face??0).map(numeric);
        n.children=n.children.map(c=>collect(c,space-p[0]-p[2]-f[0]-f[2],depth+1));
      }
      return n;
    }
    ok(!n.children&&!n.collection,'controls own children '+n.id);
    delete n.breakpoints;
    const c=layoutValues({...n.controls,id:n.id},bindings),tab=c.tab;
    if(c.popupFooter){
      c.sideInset??=.30*(numeric(c.buttonHeight)??80);
      c.bottomInset??=.30*(numeric(c.buttonHeight)??80);
    }
    const source=c.dataKey?bindings.data?.[c.dataKey]:c.items;
    ok(Array.isArray(source),'missing control group '+n.id);
    let list=source.filter(x=>!x.hidden&&x.state!=='hidden');
    const maxTabs=c.maxTabs??8;
    if(tab){
      ok([7,8].includes(maxTabs),'maxTabs must be 7 or 8');
      ok(list.length<=maxTabs||c.pageSize!=null,'tab limit '+maxTabs+' exceeded in '+n.id+'; explicitly paginate');
    }
    if(tab&&c.pageSize!=null){
      const page=c.page??0;
      ok(Number.isInteger(c.pageSize)&&c.pageSize>0&&c.pageSize<=maxTabs&&Number.isInteger(page)&&page>=0&&(!list.length||page*c.pageSize<list.length),'bad tab page');
      // All pages share the same measurement pass before slicing.
    }
    const lookup=(value,fallback)=>numeric(value??fallback);
    const first=list[0];
    const initial=first?layoutValues({...first,group:n.id,popup:c.popup},bindings):{};
    const fixed=v=>v?.mode==='fixed'?v.value:finite(v)?v:undefined;
    const h=lookup(initial.buttonHeight??fixed(initial.height)??c.buttonHeight,tab?48:80);
    ok(finite(h)&&h>0,'buttonHeight '+n.id);
    if(tab){
      const selected=list.filter(it=>c.selected!=null?it.id===c.selected:it.selected);
      ok(selected.length<=1&&(!c.selected||selected.length===1)&&selected.every(enabled),'unavailable tab '+n.id);
      ok(new Set(list.map(x=>x.id)).size===list.length,'duplicate tab '+n.id);
    }
    const items=list.map((it,index)=>{
      ok(typeof it.id==='string'&&it.id.length,'missing control id');
      ok(!controlIds.has(it.id),'duplicate control id '+it.id);
      controlIds.add(it.id);
      const x=layoutValues({...it,group:n.id,popup:c.popup},bindings);
      const role=x.fontGroup??c.fontGroup??x.role??c.role;
      const key=tab?'tab:'+(c.fontGroup??n.id):'action:'+(role??n.id);
      if(tab?c.fontGroup:role)names.add(key);
      if((x.type??c.type)==='slot'&&x.state==='completed'){
        Object.assign(x,{label:'',price:null,pin:null,subtitle:null,progress:null,icon:{asset:x.completedAsset??c.completedAsset??'completed'}});
      }
      const groupHeight=lookup(x.buttonHeight??fixed(x.height),h);
      ok(groupHeight===h&&(!heights.has(key)||heights.get(key)===h),'inconsistent group height '+key);
      heights.set(key,h);
      const outline=x.outline??c.outline??(tab?0:.02*h);
      const face=sides(x.face??c.face??0).map(numeric);
      const reference=lookup(x.faceRatio??c.faceRatio,.825);
      ok(reference>0&&reference<=1&&face[1]+face[3]<h,'no safe fit '+x.id+' face height');
      const unit=Math.min(h,(h-face[1]-face[3])/reference);
      const pad=sides(x.padding??c.contentPadding??[0,.1*unit,0,.1*unit]).map(numeric);
      const safe=lookup(x.safeY??c.safeY,null);
      if(finite(safe))pad[1]=pad[3]=safe;
      const style={id:x.id,font:x.font??c.font??'sans-serif',weight:x.weight??c.weight??700};
      const label=String(x.label??'');
      const offset=x.optical??[0,0];
      const cap=lookup(x.capRatio??c.capRatio,tab?.35:.32);
      const explicit=lookup(x.fontSize??c.fontSize,null);
      const size=explicit??(unit*cap*100/Math.max(1,measure('H',100,style).baseline??75));
      ok(finite(size)&&size>0&&label.length<=2048&&outline>=0,'font or label '+x.id);
      const icon=x.icon?lookup(x.iconSize??x.icon.size??c.iconSize,.4*unit):0;
      const gap=lookup(x.iconGap??c.iconGap,.1*unit);
      const type=x.type??c.type??(tab?'tab':'primary');
      const ratio=lookup(x.ratio??c.ratio,({icon:1,compact:1.8,double:2.2,doubleWide:2.5,primary:2.6,wide:3,fill:0,tab:0,slot:0})[type]);
      ok(finite(ratio)&&ratio>=0&&icon>=0&&gap>=0,'invalid control '+x.id);
      const floor=Math.max(lookup(x.minWidth??c.minWidth,0),ratio*h);
      const lockedWidth=fixed(x.width)??(type==='slot'?numeric(x.slotWidth??c.slotWidth??x.fixedWidth??c.fixedWidth??Math.max(floor,2.6*h)):undefined);
      if(x.widthGroup&&lockedWidth!=null){
        const prev=shared.get(x.widthGroup);
        ok(prev==null||prev<=lockedWidth,'conflicting widthGroup '+x.widthGroup);
      }
      const autoFloor=!tab&&!x.type&&!c.type&&x.ratio==null&&c.ratio==null;
      const pairFloor=autoFloor?Math.max(lookup(x.minWidth??c.minWidth,0),2.2*h):floor;
      const limit=lookup(x.maxWidth??c.maxWidth,Infinity);
      const badge=x.badge, pin=x.pin;
      const sign=x.price!=null?String(x.price):null;
      ok(sign===null||(!/[\r\n]/.test(sign)&&sign.trim().length>0),'invalid atomic price '+x.id);
      const disabled=!enabled(x);
      const lineMode=x.lines??c.lines??(tab&&!c.allowWrap?'single':'auto');
      ok(['single','two','explicit','auto'].includes(lineMode),'text mode '+x.id);
      const row={x,key,h,unit,style,outline,face,pad,label,offset,size,icon,gap,type,
        floor:lockedWidth??floor,pairFloor:lockedWidth??pairFloor,limit:lockedWidth??limit,
        lockedWidth,badge,pin,sign,disabled,lineMode,index};
      ok([icon,gap,outline,...face,...pad].every(k=>finite(k)&&k>=0)&&face.length===4&&pad.length===4,'invalid insets '+x.id);
      if(tab)ok(!x.subtitle&&!x.progress,'tab content must use the group font');
      return row;
    });
    const group={node:n,c,tab,items,h,space,available};
    if(tab&&c.pageSize&&items.length){
      for(let i=0;i<items.length;i+=c.pageSize)jobs.push({...group,items:items.slice(i,i+c.pageSize),ghost:i!==c.pageSize*(c.page??0)});
    }else jobs.push(group);
    return n;
  }
  const tree=collect(root,room,0);
  if(!jobs.length)return tree;
  const memo=new Map();
  function ink(a,t,size,suffix){
    const id=a.x.id+suffix, key=JSON.stringify([id,t,size]);
    if(memo.has(key))return memo.get(key);
    const style={...a.style,id},m=measure(t,size,style),o=a.outline;
    const l=m.left??0,r=m.right??m.width,u=m.baseline??.8*size,d=m.descent??.2*size;
    const left=Math.max(0,l),advance=Math.max(r,m.width);
    const w=Math.ceil(left+advance+2*o),h=Math.ceil(u+d+2*o);
    const line={...style,text:t,fontSize:size,outline:o,lineHeight:h,width:w,height:h,
      inkX:(w+left-advance)/2,inkY:(h+u-d)/2,controlText:true};
    memo.set(key,line);return line;
  }
  function metrics(a,size,compact){
    const {x,h,face,pad,offset,icon,sign,gap,pin,label}=a;
    const side=a.type==='icon'?0:compact?a.compact:a.side;
    const p=pad.map((v,i)=>v+face[i]+Math.abs(offset[i%2]));
    p[0]=Math.max(p[0],face[0]+side+Math.abs(offset[0]));
    p[2]=Math.max(p[2],face[2]+side+Math.abs(offset[0]));
    if(pin){
      const reserve=(pin.width??pin.size??.4*a.unit)+Math.max(pinInset(pin,a),Math.abs(pin.offset?.[0]??0))+gap;
      p[0]=Math.max(p[0],reserve);p[2]=Math.max(p[2],reserve);
    }
    const amount=sign===null?null:ink(a,sign,size,'.amount');
    const sub=x.subtitle?ink(a,x.subtitle,x.subtitleSize??size*.62,'.sub'):null;
    const bar=x.progress, barH=bar?.height??h*.18;
    const count=bar?ink(a,String(bar.text??''),bar.fontSize??barH*.65,'.count'):null;
    const innerH=h-p[1]-p[3],extra=(sub?sub.height+3:0)+(bar?barH+3:0);
    const fixed=(icon?icon:0)+(amount?amount.width:0)+(icon&&amount?(x.priceGap??gap*.5):0);
    const content=fixed+(fixed&&label?gap:0);
    const minLabel=Math.max(sub?.width??0,bar?.width??0,count?.width??0);
    const natural=label?max(label.split('\n').map(t=>ink(a,t,size,'.line0').width)):0;
    return {p,innerH,extra,amount,sub,bar,count,barH,content,minLabel,
      need:p[0]+p[2]+content+Math.max(natural,minLabel),size};
  }
  function pinInset(obj,a){return obj.inset??(.1*a.unit+a.face[2])}
  function fit(a,w,m,wrap){
    const {x,label,h,icon,gap,lineMode,sign,offset,disabled}=a;
    const {p,innerH,extra,amount,sub,bar,count,barH,content,minLabel,size}=m;
    const free=w-p[0]-p[2]-content;
    if(a.pin&&!a.pin.anchor&&!a.pin.offset&&(a.pin.height??a.pin.size??.4*a.unit)>h-a.face[1]-a.face[3])return null;
    if(free<minLabel||innerH<Math.max(icon,amount?.height??0)||count&&count.height>barH)return null;
    let choices=[];
    if(!label)choices=[[]];
    else if(label.includes('\n')){if(lineMode!=='single')choices=[label.split('\n')]}
    else if(lineMode!=='explicit'){
      if(lineMode!=='two'&&(!wrap||lineMode==='single'||ink(a,label,a.size,'.line0').width<=free))choices.push([label]);
      if(wrap&&lineMode!=='single'){
        const parts=x.breaks??Array.from(label.matchAll(/[ \t]|(?<=[\p{Script=Han}\p{Script=Hiragana}\p{Script=Katakana}])(?=\S)/gu),s=>s.index);
        for(const j of parts)choices.push([label.slice(0,j),label.slice(j).replace(/^[ \t]/u,'')]);
      }
    }
    let best,score=Infinity;
    if(!choices.length&&lineMode==='auto'&&size>=a.size*a.minimum-.0001)choices.push([label]);
    const lineGap=x.lineGap??.025*h;
    for(const choice of choices){
      if(choice.length>2||choice.some(s=>!s.length)||choice.length===2&&!wrap)continue;
      const lines=choice.map((s,i)=>ink(a,s,size,'.line'+i));
      const width=Math.max(minLabel,max(lines.map(l=>l.width)));
      const height=sum(lines.map(l=>l.height))+(lines.length===2?lineGap:0);
      if(width>free+.001||height+extra>innerH+.001)continue;
      const distance=lines.length===2?Math.abs(lines[0].width-lines[1].width):0;
      if(distance<score){best={lines,width,height};score=distance}
      if(!score)break;
    }
    if(!best)return null;
    const id=x.id,child=[],column=[];
    if(sub)column.push(sub);
    if(best.lines.length)column.push({id:id+'.label',mode:'column',align:'center',width:best.width,height:best.height,gap:lineGap,children:best.lines});
    if(bar){
      ok(finite(bar.value)&&bar.value>=0&&bar.value<=1,'progress '+id);
      column.push({id:id+'.progress',width:best.width,height:barH,children:[
        {id:id+'.fill',width:best.width*bar.value,height:barH},
        {...count,position:'overlay',anchor:'center'}]});
    }
    if(column.length)child.push({id:id+'.copy',mode:'column',width:best.width,height:best.height+extra,gap:3,align:'center',children:column});
    const symbol=icon?{id:id+'.icon',width:icon,height:icon,asset:x.icon.asset}:null;
    if(amount)child.push({id:id+'.price',width:amount.width+(icon?icon+(x.priceGap??gap*.5):0),height:Math.max(amount.height,icon),
      align:'center',gap:x.priceGap??gap*.5,children:symbol?[symbol,amount]:[amount]});
    else if(symbol)child[x.icon.side==='end'?'push':'unshift'](symbol);
    const children=[{id:id+'.content',width:best.width+content,height:innerH,align:'center',gap,optical:offset,children:child}];
    for(const [name,obj] of [['pin',a.pin],['badge',a.badge]])if(obj){
      const d=obj.size??.4*a.unit;
      children.push({id:id+'.'+name,position:'overlay',anchor:obj.anchor??(name==='pin'?[1,.5]:'top-right'),
        width:obj.width??d,height:obj.height??d,offset:obj.offset??(name==='pin'?[-pinInset(obj,a),(a.face[1]-a.face[3])/2]:[0,0]),asset:obj.asset});
    }
    return {id,width:w,height:h,component:x.component,control:true,allowHitOverlap:x.allowHitOverlap,controlRole:a.key,state:x.state,selected:x.selected,
      dataId:x.dataId??id,interactive:!disabled&&x.interactive!==false,hitOutsets:x.hitOutsets,slice:x.slice,
      padding:p,align:'center',justify:'center',children,lines:best.lines.length,labelSize:size};
  }

  for(const job of jobs){
    const {items,c,tab,h}=job;
    for(const a of items){
      const {x,key}=a;
      a.side=numeric(x.sidePadding??c.sidePadding??(tab?c.tabPadding??.15*a.unit:.4*a.unit));
      a.compact=numeric(x.compactPadding??c.compactPadding??(tab?Math.min(a.side,c.minTabPadding??.08*a.unit):.25*a.unit));
      a.minimum=numeric(x.minScale??c.minScale??.9);
      a.multi=numeric(x.multilineScale??c.multilineScale??.78);
      ok(a.minimum>0&&a.minimum<=1&&a.multi>0&&a.multi<=1,'invalid typography limits');
      const start=fonts.get(key)??a.size;
      fonts.set(key,Math.min(start,a.size));
      if(x.widthGroup){
        const need=a.lockedWidth??Math.max(a.floor,metrics(a,a.size,false).need);
        shared.set(x.widthGroup,Math.max(shared.get(x.widthGroup)||0,need));
      }
    }
  }
  function plan(job,commit){
    const {node,c,tab,items,h,space,available}=job;
    const id=node.id,N=items.length;
    const gap=numeric(c.columnGap??c.gap??(tab==='segmented'?0:tab==='attached'?.16*h:.2*h));
    const side=numeric(c.sideInset??0),bottom=numeric(c.bottomInset??0),rowGap=numeric(c.rowGap??.2*h);
    const distribution=c.distribution??(tab?'equal':'independent');
    const declared=c.arrangement??(!tab&&N===3?'2+1':'row');
    const rows=Array.isArray(declared)?declared:declared==='column'?items.map(()=>1):
      declared==='row'||declared==='single'?[N]:declared.split('+').map(Number);
    ok(!N||rows.every(k=>Number.isInteger(k)&&k>0)&&sum(rows)===N,'arrangement '+id);
    ok(!tab||rows.length===1,'tabs need one row');
    ok(declared!=='single'||N<=1,'single group with multiple items');
    ok([side,gap,bottom,rowGap].every(k=>finite(k)&&k>=0),'spacing '+id);
    ok(['equal','fill','content','fixed','custom','weighted','independent','widest'].includes(distribution),'invalid distribution '+id);
    if(tab)ok(['segmented','attached','separated'].includes(tab),'invalid tab layout '+id);
    const minScale=Math.ceil(100*Math.max(0,...items.map(a=>a.minimum)));
    const multi=Math.min(1,...items.map(a=>a.multi));
    const range=(hi,lo)=>Array.from({length:Math.max(0,hi-lo+1)},(_,i)=>(hi-i)/100);
    const regular=range(100,minScale),wrapped=range(Math.round(100*multi),Math.ceil(multi*minScale-1e-7));
    const sizes=tab?regular.map(k=>[k,false]).concat(c.allowWrap?regular.map(k=>[k,true]):[]):
      [[1,false],...wrapped.map(k=>[k,true]),...regular.slice(1).map(k=>[k,false])];
    function attempt(width,counts,adjust,scroll,policy=distribution){
      const room=width-2*side;
      for(const [k,wrap] of sizes)for(const tight of tab&&!scroll&&c.allowCompact!==false?[false,true]:[false]){
        const out=[];let start=0,valid=true;
        for(const count of counts){
          const row=items.slice(start,start+count).map(a=>count>1?{...a,floor:a.pairFloor}:a);start+=count;
          const budget=room-gap*(count-1);
          const compact=tight||!tab&&count>1&&c.allowCompact!==false;
          const m=row.map(a=>metrics(a,Math.min(fonts.get(a.key),a.size*k),compact));
          const need=row.map((a,i)=>Math.max(m[i].need,a.floor,shared.get(a.x.widthGroup)??0));
          let widths;
          if(scroll)widths=need.map((v,i)=>Math.max(policy==='equal'?max(need):v,row[i].x.fixedWidth??c.fixedWidth??0));
          else if(policy==='fixed'||policy==='custom')widths=row.map(a=>a.x.fixedWidth??a.x.width??c.fixedWidth);
          else if(policy==='weighted'){
            const weights=row.map(a=>a.x.weightShare??1);
            widths=weights.map(v=>v*budget/sum(weights));
          }else if(policy==='independent'&&c.distribution==='independent'&&count>1&&!adjust){
            const floors=row.map(a=>Math.max(a.floor,shared.get(a.x.widthGroup)??0));
            const ideal=need.map((v,i)=>Math.min(v,row[i].limit));
            const factor=clamp((budget-sum(floors))/(sum(ideal)-sum(floors)||1),0,1);
            widths=ideal.map((v,i)=>floors[i]+factor*(v-floors[i]));
          }else if(policy==='content'||adjust){
            const floor=row.map(a=>Math.max(a.floor,shared.get(a.x.widthGroup)??0));
            const spare=budget-sum(floor),diff=need.map((q,i)=>q-floor[i]);
            widths=need.map((v,i)=>sum(need)<=budget?v+(budget-sum(need))/count:floor[i]+spare*diff[i]/(sum(diff)||1));
          }else if(policy==='widest'){
            const widest=max(items.map(b=>Math.max(count>1?b.pairFloor:b.floor,metrics(b,Math.min(fonts.get(b.key),b.size*k),compact).need)));
            widths=row.map(()=>Math.min(budget/count,widest));
          }else if(tab||count>1||policy==='fill'||policy==='equal')widths=row.map(()=>budget/count);
          else widths=row.map((a,i)=>a.type==='fill'?budget:Math.min(budget,a.limit,need[i]));
          widths=widths.map((w,i)=>row[i].lockedWidth??shared.get(row[i].x.widthGroup)??w);
          if(widths.some((w,i)=>!finite(w)||w>room+.001||w<Math.max(row[i].floor,shared.get(row[i].x.widthGroup)??0)-.001||w>row[i].limit+.001)||(!scroll&&sum(widths)>budget+.001)){valid=false;break}
          const [lead,spread]=distribute(c.justify??'center',count,budget-sum(widths),0);
          let left=side+lead;const current=[];
          for(let j=0;j<count;j++){
            const a=row[j],b=fit(a,widths[j],m[j],wrap);
            if(!b||b.labelSize<(numeric(a.x.minFont??c.minFont??0))){valid=false;break}
            if(tab){
              const selected=c.selected!=null?c.selected===b.id:!!a.x.selected;
              Object.assign(b,{tab,selected,edge:N===1?'single':!j?'first':j===N-1?'last':'middle',
                zIndex:selected?2:0,artOffset:selected?c.activeOffset??[0,0]:[0,0]});
            }else Object.assign(b,{position:'absolute',offset:[left,out.length*(h+rowGap)]});
            left+=widths[j]+gap+spread;
            current.push(b);
          }
          if(!valid)break;
          out.push(current);
        }
        if(valid){
          const children=out.flat();
          if(!tab&&k<minScale/100&&!children.some(b=>b.lines===2))continue;
          return {children,width,height:counts.length*h+(counts.length-1)*rowGap+bottom,scroll};
        }
      }
    }
    let res=N?attempt(space,rows,false,false):{children:[],width:space,height:0};
    if(!res&&c.allowRedistribution)res=attempt(space,rows,true,false,'content');
    if(!res&&c.expandTo&&numeric(c.expandTo)>space)res=attempt(Math.min(available,numeric(c.expandTo)),rows,false,false);
    if(!res&&tab&&c.overflow==='scroll')res=attempt(space,rows,false,true);
    const parent=parents.get(id);
    const ceiling=parent&&c.popupExpandTo?Math.min(numeric(c.popupExpandTo),room,slots.get(parents.get(parent.id)?.id)??room):0;
    const canGrow=parent&&ceiling>slots.get(parent.id)&&!expanded.has(parent.id);
    if(!res&&!tab&&c.allowStack&&!canGrow)
      res=attempt(space,items.map(()=>1),false,false);
    if(!res){
      const reason=items.map(a=>{
        const m=metrics(a,a.size,false);
        return a.x.id+' need='+m.need.toFixed(1)+' innerH='+m.innerH.toFixed(1)+' minFont='+(a.x.minFont??c.minFont??0)+' fixed='+(a.lockedWidth??'auto');
      });
      const err=Error('no safe fit '+id+' width='+space+' gap='+gap+' ('+reason.join(', ')+')');
      if(canGrow)err.retry=[parent.id,ceiling];
      throw err;
    }
    let changed=false;
    for(const b of res.children)if(b.labelSize<fonts.get(b.controlRole)-.00001){
      fonts.set(b.controlRole,b.labelSize);changed=true;
    }
    if(commit&&!job.ghost){
      delete node.controls;
      delete node.face;
      if(c.popupFooter&&!parents.has(id)){
        const outer=node.height?.mode==='fixed'?node.height.value:finite(node.height)?node.height:viewHeight;
        ok(outer>=res.height,'no safe fit '+id+' footer height '+res.height);
        for(const b of res.children)b.offset[1]+=outer-res.height;
        res.height=outer;
      }
      Object.assign(node,{width:res.width,height:res.height,children:res.children,mode:'row',gap,managed:true,
        padding:[side,0,side,bottom],overflow:res.scroll?'scroll-x':undefined});
      if(tab==='attached'&&c.panelOverlap){
        ok(c.panelOverlap>=0&&c.panelOverlap<h,'invalid panelOverlap');
        node.offset=[0,c.panelOverlap];node.zIndex=1;
      }
    }
    return changed;
  }
  // Reconcile repeated roles across cards, then materialize exactly once at the shared size.
  for(let round=0;;round++){
    let changed=false;
    for(const job of jobs)changed=plan(job,false)||changed;
    if(!changed)break;
    ok(round<jobs.length+3,'incompatible role constraints');
  }
  jobs.forEach(j=>plan(j,true));
  for(const key of names){
    limits.fonts.set(key,fonts.get(key));limits.heights.set(key,heights.get(key));
  }
  limits.widths=shared;
  return tree;
}
function recordMetrics(measure,metrics){
  return (s,z,n)=>{
    const m=measure(s,z,n);
    const bySize=Object.hasOwn(metrics,n.id)?metrics[n.id]:Object.defineProperty(metrics,n.id,{value:Object.create(null),enumerable:true})[n.id];
    (bySize[z]??=Object.create(null))[s]=m;
    return m;
  };
}

function create(measure){
  let cache=new Map(), previous, last, generation=0;
  function layout(spec,view,bindings={},batch){
    const limits=batch??Object.fromEntries(['fonts','widths','heights'].map(k=>[k,new Map(bindings.controlLimits?.[k])]));
    const {width,height,safe=[0,0,0,0],scale=1}=view;
    ok([width,height,scale].every(x=>finite(x)&&x>0)&&safe.length===4&&safe.every(x=>finite(x)&&x>=0),'viewport');
    const key=JSON.stringify([spec,view,bindings,generation]);
    if(!batch&&key===previous)return last;
    const tokens=bindings.tokens||{}, stats={computed:0,reused:0}, ids=new Set(), keys=new Map(), next=new Map();
    function val(v){
      const x=typeof v==='string'?tokens[v]:v;
      ok(finite(x),'unknown numeric token '+v);return x;
    }
    function quad(q){
      const a=sides(q??0).map(val);ok(a.length===4&&a.every(x=>x>=0),'bad insets');return a;
    }
    function prepare(raw,depth=0){
      ok(depth<64&&raw&&/^[A-Za-z0-9_.:-]+$/.test(raw.id||'')&&!ids.has(raw.id),'cycle, missing or duplicate id '+raw?.id);
      ids.add(raw.id);
      const n={...raw};
      if(n.wrap==='nowrap')n.wrap=false;
      if(n.justify==='flex-start')n.justify='start';
      if(n.justify==='flex-end')n.justify='end';
      const geo=n.component?bindings.components?.[n.component]?.geo:null;
      if(n.component)ok(geo,'missing Master '+n.component);
      for(const rule of raw.breakpoints||[])if(width/scale<=(rule.maxWidth??Infinity)&&width/scale>=(rule.minWidth??0))
        Object.assign(n,rule.set);
      if(geo&&!n.control&&!bindings.layout){
        for(const k of ['width','height','gap','padding'])n[k]??=geo[k];
        if(typeof geo.sizePolicy==='object')for(const k of ['width','height'])n[k]=geo.sizePolicy[k]??n[k];
        if(geo.renderMode==='sliced')n.slice=geo.insets;
      }
      if(n.visualPadding){
        const a=quad(n.visualPadding),ink=quad(n.inkInsets);
        n.padding=a.map((v,i)=>Math.max(0,v-ink[i]));
      }
      if(n.radius!=null)n.radius=sides(n.radius).map(val);
      const face=quad(n.face),p=quad(n.padding);
      n.pad=p.map((x,i)=>x+face[i]);n.margin=quad(n.margin);
      n.offset=(n.offset??[0,0]).map(val);
      n.optical=(n.optical??[0,0]).map(val);
      n.mode=n.mode??'row';n.justify=n.justify??'start';n.align=n.align??'start';
      ok([true,false,undefined,'wrap','wrap-reverse'].includes(n.wrap),'wrap');
      ok(!n.alignSelf||['start','center','end','stretch','baseline'].includes(n.alignSelf),'alignSelf');
      ok(['row','column','row-reverse','column-reverse','grid'].includes(n.mode),'mode');
      ok(['start','center','end','stretch','baseline'].includes(n.align),'align');
      for(const k of ['gap','rowGap','columnGap','minGap','maxGap','fontSize','minFont','lineHeight','grow','shrink','minCell','maxCell'])
        if(n[k]!=null){n[k]=val(n[k]);ok(n[k]>=0,k)}
      const slice=quad(n.slice);
      n.policy=['width','height'].map((k,a)=>{
        const x=n[k]??(depth?'hug':'fill');
        const d=typeof x==='object'?{...x}:typeof x==='number'?{mode:'fixed',value:x}:{mode:x};
        ok(['fixed','percent','hug','fill'].includes(d.mode),'size policy '+k);
        d.min=Math.max(val(d.min??0),n.slice?slice[a]+slice[a+2]+1:0);d.max=val(d.max??Number.MAX_SAFE_INTEGER);
        ok(d.max>=d.min,'minimum exceeds max');
        if(['fixed','percent'].includes(d.mode)){
          d.value=val(d.value);ok(d.value>=0,'negative size');
          if(d.mode==='fixed')ok(d.value>=d.min&&d.value<=d.max,'fixed size outside bounds '+n.id);
        }
        return d;
      });
      let list=n.children||[];
      n.kids=list.filter(x=>!x.hidden).map(x=>prepare(x,depth+1));
      delete n.children;
      keys.set(n,JSON.stringify([n,generation,bindings.locale,bindings.fontRevision]));
      return n;
    }
    function solve(n,avail,forced=[null,null],depth=0){
      ok(depth<65,'layout recursion');
      const signature=JSON.stringify([avail,forced]),bucket=next.get(n.id)||new Map();next.set(n.id,bucket);
      const old=bucket.get(signature)||cache.get(n.id)?.get(signature);
      if(old&&old.key===keys.get(n)){stats.reused++;bucket.set(signature,old);return old.box}
      stats.computed++;
      const row=n.mode.startsWith('row'), grid=n.mode==='grid',axis=row?0:1,cross=1-axis;
      const reverse=n.mode.endsWith('reverse'),pad=n.pad,ext=[pad[0]+pad[2],pad[1]+pad[3]];
      const size=n.policy.map((p,a)=>{
        const x=forced[a]??(p.mode==='fixed'?p.value:p.mode==='percent'?avail[a]*p.value:p.mode==='fill'?avail[a]:null);
        return x==null?null:clamp(x,p.min,p.max);
      });
      if(n.aspect){
        ok(finite(n.aspect)&&n.aspect>0,'aspect ratio');
        if(size[0]!=null&&size[1]==null)size[1]=size[0]/n.aspect;
        else if(size[1]!=null&&size[0]==null)size[0]=size[1]*n.aspect;
      }
      const inner=a=>Math.max(0,(size[a]??Math.min(avail[a],n.policy[a].max))-ext[a]);
      const finish=(a,x)=>{
        if(size[a]==null)size[a]=clamp(x+ext[a],n.policy[a].min,Math.min(n.policy[a].max,Math.max(n.policy[a].min,avail[a])));
      };
      const children=[], errors=[], gaps=[n.columnGap??n.gap??0,n.rowGap??n.gap??0];
      let text,base,gridInfo,groups=[];
      const flow=n.kids.filter(k=>!k.position||k.position==='flow');
      const margin=(i,a)=>i.node.margin[a]+i.node.margin[a+2];
      function child(k,f=[null,null]){
        const av=[0,1].map(a=>Math.max(0,inner(a)-k.margin[a]-k.margin[a+2]));
        return solve(k,av,f,depth+1);
      }
      function add(box,x,y){
        const o=box.node.offset;
        children.push({box,x:x+o[0],y:y+o[1]});
      }
      if(n.text!=null){
        ok(!flow.length,'text leaf only');text=fitText(n,inner(0),measure);
        finish(0,text.width);finish(1,text.height);
        base=pad[1]+text.baseline;
        if(text.overflow||text.width>inner(0)+.01||text.height>inner(1)+.01)errors.push('text overflow');
      }else if(grid){
        const min=n.minCell??1, limit=n.maxCell??Infinity;
        ok(min>0&&limit>=min,'invalid cell limits');
        const cols=n.columns==null||n.columns==='auto'?Math.max(1,Math.floor((inner(0)+gaps[0])/(min+gaps[0]))):n.columns;
        ok(Number.isInteger(cols)&&cols>0&&cols<=10000,'columns');
        const cell=clamp((inner(0)-(cols-1)*gaps[0])/cols,min,limit);
        const slots=new Set(),tiles=flow.map((k,i)=>{
          const slot=k.slot??i;ok(Number.isSafeInteger(slot)&&slot>=0&&!slots.has(slot),'duplicate grid slot');slots.add(slot);
          const w=cell-k.margin[0]-k.margin[2];
          ok(w>0&&(!n.cellAspect||n.cellAspect>0),'invalid grid cell');
          const box=child(k,[w,n.cellAspect?cell/n.cellAspect-k.margin[1]-k.margin[3]:null]);
          if(box.size[0]>w+.01)errors.push('grid cell overflow');
          return {slot,box};
        });
        const h=n.cellAspect?cell/n.cellAspect:max(tiles.map(t=>t.box.size[1]+t.box.node.margin[1]+t.box.node.margin[3]));
        const rows=tiles.length?Math.ceil((max([...slots])+1)/cols):0;
        finish(0,cols*cell+(cols-1)*gaps[0]);finish(1,rows*h+Math.max(0,rows-1)*gaps[1]);
        const [dx,gx]=distribute(n.justify,cols,inner(0)-cols*cell-(cols-1)*gaps[0],gaps[0],n.maxGap);
        gridInfo={cols,cell,h,gx,gy:gaps[1],dx};
        tiles.forEach(({slot,box})=>add(box,pad[0]+dx+(slot%cols)*(cell+gx)+box.node.margin[0],
          pad[1]+Math.floor(slot/cols)*(h+gaps[1])+box.node.margin[1]));
      }else{
        let line=[],used=0;
        const wrap=n.wrap===true||n.wrap==='wrap'||n.wrap==='wrap-reverse';
        const main=i=>i.size[axis]+margin(i,axis);
        const gap=gaps[axis],minGap=n.minGap??gap;
        ok(minGap<=gap&&gap<=(n.maxGap??Infinity),'gap bounds');
        for(const k of flow){
          const f=[null,null];
          if(k.policy[axis].mode==='fill')f[axis]=k.policy[axis].min;
          const box=child(k,f),i={node:k,policy:k.policy,size:box.size.slice(),box};
          if(wrap&&line.length&&used+minGap+main(i)>inner(axis)+.001){groups.push({items:line});line=[];used=0}
          used+=main(i)+(line.length?gap:0);line.push(i);
        }
        if(line.length)groups.push({items:line});
        finish(axis,max(groups.map(g=>sum(g.items.map(main))+gap*(g.items.length-1))));
        for(const g of groups){
          const items=g.items,count=items.length,room=inner(axis);
          const margins=sum(items.map(i=>margin(i,axis)));
          g.gap=count>1?clamp((room-sum(items.map(main)))/(count-1),minGap,gap):gap;
          flex(items,axis,room-margins-g.gap*(count-1));
          for(const i of items){
            const f=[null,null];f[axis]=i.size[axis];
            i.box=child(i.node,f);i.size=i.box.size;
          }
          const isBase=i=>row&&(i.node.alignSelf??n.align)==='baseline';
          g.ascent=max(items.filter(isBase).map(i=>i.box.base+i.node.margin[1]));
          const descent=max(items.filter(isBase).map(i=>i.size[1]-i.box.base+i.node.margin[3]));
          g.extent=Math.max(g.ascent+descent,max(items.map(i=>i.size[cross]+margin(i,cross))));
          const free=room-sum(items.map(main))-g.gap*(count-1);
          [g.start,g.gap]=distribute(n.justify,count,free,g.gap,n.maxGap);
        }
        const total=sum(groups.map(g=>g.extent))+Math.max(0,groups.length-1)*gaps[cross];
        finish(cross,total);
        const extra=Math.max(0,inner(cross)-total);
        if(!wrap&&groups.length)groups[0].extent+=extra;
        else if(n.alignContent==='stretch')groups.forEach(g=>g.extent+=extra/groups.length);
        let [off,lineGap]=distribute(!wrap||n.alignContent==='stretch'?'start':n.alignContent??'start',groups.length,extra,gaps[cross]);
        if(n.wrap==='wrap-reverse'){
          groups.reverse();
          if(!n.alignContent||n.alignContent==='start')off=extra;
          if(n.alignContent==='end')off=0;
        }
        for(const g of groups){
          g.off=off;
          let pos=g.start;
          for(const i of g.items){
            const k=i.node,chosen=k.alignSelf??n.align;
            const al=n.wrap==='wrap-reverse'?({start:'end',end:'start'}[chosen]??chosen):chosen;
            const target=g.extent-margin(i,cross);
            if(al==='stretch'&&k.policy[cross].mode==='hug'&&!k.aspect){
              const f=i.size.slice();f[cross]=target;i.box=child(k,f);i.size=i.box.size;
            }
            const p=[];
            p[axis]=pad[axis]+(reverse?inner(axis)-pos-main(i):pos)+k.margin[axis];
            p[cross]=pad[cross]+off+k.margin[cross]+(al==='center'?(target-i.size[cross])/2:
              al==='end'?target-i.size[cross]:al==='baseline'&&row?g.ascent-i.box.base-k.margin[1]:0);
            add(i.box,p[0],p[1]);pos+=main(i)+g.gap;
          }
          off+=g.extent+lineGap;
        }
      }
      const anchors={'top-left':[0,0],'top-right':[1,0],'bottom-left':[0,1],'bottom-right':[1,1],center:[.5,.5]};
      for(const k of n.kids.filter(k=>k.position&&k.position!=='flow')){
        ok(['absolute','overlay'].includes(k.position),'position');
        const ref=k.target?children.find(c=>c.box.node.id===k.target):null;
        ok(!k.target||ref,'missing overlay target '+k.target);
        const a=Array.isArray(k.anchor)?k.anchor:anchors[k.anchor??'top-left'],pivot=k.pivot??a;
        ok(a&&a.length===2&&a.every(x=>x>=0&&x<=1),'anchor');
        const box=child(k),p=a.map((v,j)=>(ref?(j?ref.y:ref.x):0)+(ref?ref.box.size[j]:size[j])*v-box.size[j]*pivot[j]);
        add(box,...p);
      }
      const scroll=[0,0];
      for(const a of [0,1]){
        if(size[a]<ext[a]||size[a]<n.policy[a].min||size[a]>n.policy[a].max)errors.push('size constraint');
        const end=max(children.filter(i=>!i.box.node.position||i.box.node.position==='flow').map(i=>
          (a?i.y:i.x)+i.box.size[a]+i.box.node.margin[a+2]));
        const over=end+pad[a+2]-size[a];
        if(over>.01){
          if(n.overflow==='scroll'||n.overflow===(a?'scroll-y':'scroll-x')||a&&n.overflow==='scroll-body')scroll[a]=over;
          else errors.push(a?'vertical overflow':'horizontal overflow');
        }
      }
      if(size.some(v=>!finite(v)||v<0))errors.push("invalid size");
      if(n.aspect&&Math.abs(size[0]-size[1]*n.aspect)>.01)errors.push('aspect mismatch');
      const box={node:n,size,base:base??size[1],text,children,errors,scroll,gridInfo,groups};
      bucket.set(signature,{key:keys.get(n),box});return box;
    }
    const av=[width-safe[0]-safe[2],height-safe[1]-safe[3]].map(x=>x/scale);
    ok(av.every(x=>x>0),'empty safe area');
    function allocate(raw,slots){
      function save(box){
        slots.set(box.node.id,box.size[0]);
        box.children.forEach(c=>save(c.box));
      }
      save(solve(prepare(raw),av));
      ids.clear();keys.clear();next.clear();
    }
    const grown=new Map();
    let expanded;
    for(;;){
      try{expanded=controlGroups(spec,av[0],bindings,measure,allocate,limits,grown,av[1],width/scale);break}
      catch(e){if(!e.retry||grown.has(e.retry[0]))throw e;grown.set(...e.retry)}
    }
    const root=prepare(expanded);
    const tree=solve(root,av),rects=Object.create(null),errors=[],order=[];
    const inset=[safe[0],safe[1],av[0]*scale,av[1]*scale];
    const targetsAll=[],decals=[];
    function visible(r,c){
      if(!c)return r;
      const x=Math.max(r[0],c[0]),y=Math.max(r[1],c[1]);
      return [x,y,Math.max(0,Math.min(r[0]+r[2],c[0]+c[2])-x),Math.max(0,Math.min(r[1]+r[3],c[1]+c[3])-y)];
    }
    function walk(box,x,y,clip){
      const n=box.node,b=[x,y,...box.size.map(v=>v*scale)],ex=quad(n.hitOutsets??bindings.components?.[n.component]?.geo?.hitOutsets);
      const hit=[x-ex[0]*scale,y-ex[1]*scale,b[2]+(ex[0]+ex[2])*scale,b[3]+(ex[1]+ex[3])*scale];
      const entry={component:n.component,rect:b,hit,clip,scroll:box.scroll.map(v=>v*scale),dataId:n.dataId,text:box.text};
      if(n.controlText)entry.fontPixels=box.text.size*scale;
      if(n.control)Object.assign(entry,{state:n.state,selected:n.selected,lines:n.lines,labelSize:n.labelSize,role:n.controlRole,interactive:n.interactive});
      if(n.radius!=null)entry.corners=outerCorners(n.radius,[0,0,0,0],...box.size).map(pair=>pair.map(v=>v*scale));
      if(n.outerFrom){
        const c=box.children.find(v=>v.box.node.id===n.outerFrom);
        ok(c&&c.box.node.radius,'inner radius missing');
        const edges=[c.x,c.y,box.size[0]-c.x-c.box.size[0],box.size[1]-c.y-c.box.size[1]];
        const radii=outerCorners(c.box.node.radius,edges,...box.size);
        const fixed=n.radius??bindings.components?.[n.component]?.geo?.radius;
        if(fixed!=null&&radii.some((pair,i)=>pair.some(v=>Math.abs(v-sides(fixed)[i])>.01)))errors.push(n.id+': locked radius mismatch');
        entry.corners=radii.map(pair=>pair.map(v=>v*scale));
      }
      entry.paint=[x+n.optical[0]*scale,y+n.optical[1]*scale,b[2],b[3]];
      if(n.interactive||n.control)targetsAll.push({n,r:visible(n.interactive?hit:b,clip)});
      if(n.control&&n.artOffset){
        entry.artOffset=n.artOffset;
        entry.artRect=b.map((v,i)=>v+(n.artOffset[i]??0)*scale);
      }
      rects[n.id]=entry;order.push(n.id);
      for(const e of box.errors)errors.push(n.id+': '+e);
      if(!clip&&b.some((v,i)=>i<2?(v<inset[i]-.01):(v+b[i-2]>inset[i]+inset[i-2]+.01)))errors.push(n.id+': unsafe');
      if(!clip&&n.interactive&&(hit[0]<inset[0]-.01||hit[1]<inset[1]-.01||
        hit[0]+hit[2]>inset[0]+inset[2]+.01||hit[1]+hit[3]>inset[1]+inset[3]+.01))errors.push(n.id+': unsafe target');
      if(n.control){
        const pin=box.children.find(c=>c.box.node.id===n.id+'.pin');
        const badge=box.children.find(c=>c.box.node.id===n.id+'.badge');
        const core=box.children.find(c=>c.box.node.id===n.id+'.content');
        if(pin&&pin.box.size[1]>box.size[1]+.01)errors.push(n.id+': pin taller than button');
        if(pin&&core&&overlap([pin.x,pin.y,...pin.box.size],
            [core.x+core.box.node.optical[0],core.y+core.box.node.optical[1],...core.box.size]))
          errors.push(n.id+': pin overlaps content');
        if(badge&&core){
          const collision=overlap([badge.x,badge.y,...badge.box.size],
            [core.x+core.box.node.optical[0],core.y+core.box.node.optical[1],...core.box.size]);
          if(collision)errors.push(n.id+': badge overlaps content');
        }
      }
      if(n.interactive||n.protect)for(const zone of view.protected||[])if(overlap(hit,zone))errors.push(n.id+': gameplay exclusion');
      let mask=clip;
      if(box.scroll.some(Boolean)){
        if(!clip)mask=b;
        else{const l=Math.max(x,clip[0]),t=Math.max(y,clip[1]);mask=[l,t,Math.max(0,Math.min(x+b[2],clip[0]+clip[2])-l),Math.max(0,Math.min(y+b[3],clip[1]+clip[3])-t)]}
      }
      const scroll=(view.scroll?.[n.id]||[0,0]).map((v,i)=>clamp(v,0,entry.scroll[i]));
      for(const c of box.children){
        walk(c.box,x+c.x*scale-scroll[0],y+c.y*scale-scroll[1],mask);
        const id=c.box.node.id;
        if(n.control&&(id===n.id+'.badge'||id===n.id+'.pin'))decals.push({id,owner:n.id,r:visible(rects[id].paint,mask)});
      }
    }
    walk(tree,safe[0],safe[1],null);
    function collides(a,b){return a[2]>0&&a[3]>0&&b[2]>0&&b[3]>0&&overlap(a,b)}
    targetsAll.sort((a,b)=>a.r[0]-b.r[0]);
    for(const [i,a] of targetsAll.entries()){
      for(let j=i+1;j<targetsAll.length;j++){
        const b=targetsAll[j];
        if(b.r[0]>=a.r[0]+a.r[2])break;
        if(collides(a.r,b.r)&&!a.n.allowHitOverlap?.includes(b.n.id)&&!b.n.allowHitOverlap?.includes(a.n.id))
          errors.push(a.n.id+'/'+b.n.id+': overlapping targets');
      }
    }
    for(const [i,a] of decals.entries()){
      for(const b of targetsAll)if(b.n.id!==a.owner&&collides(a.r,b.r))errors.push(a.id+' overlaps '+b.n.id);
      for(let j=0;j<i;j++)if(collides(a.r,decals[j].r))errors.push(a.id+' overlaps '+decals[j].id);
    }
    const changed=[...new Set([...order,...(last?.order||[])])].filter(k=>JSON.stringify(rects[k])!==JSON.stringify(last?.rects[k]));
    cache=next;previous=batch?undefined:key;
    last={rects,order,changed,errors,stats,scale,view};
    Object.defineProperty(last,'tree',{value:tree});
    return last;
  }
  function layoutBatch(entries){
    const limits={fonts:new Map(),widths:new Map(),heights:new Map()};
    const snapshot=()=>Object.fromEntries(Object.entries(limits).map(([k,v])=>[k,[...v]]));
    for(let i=0;i<=entries.length+3;i++){
      const before=JSON.stringify(snapshot());
      for(const e of entries)layout(e.spec,e.view,e.bindings,limits);
      const controlLimits=snapshot();
      if(before===JSON.stringify(controlLimits))return {controlLimits,results:entries.map(e=>layout(e.spec,e.view,{...e.bindings,controlLimits}))};
    }
    throw Error('unstable shared typography or widths');
  }
  return {layout,layoutBatch,invalidate(){generation++;cache.clear()}};
}
// Optional browser smoke check. Compare visible characters with the font fallback box.
// A matching bitmap is a warning, not proof of typographic correctness.
function missingGlyphs(ctx,text,font){
  const c=ctx.canvas.ownerDocument?.createElement('canvas')??new OffscreenCanvas(128,128);
  c.width=c.height=128;
  const probe=c.getContext('2d',{willReadFrequently:true});
  probe.font=font;
  function mask(ch){
    probe.clearRect(0,0,128,128);probe.fillText(ch,8,88,112);
    const bytes=probe.getImageData(0,0,128,128).data;
    let value='';
    for(let i=3;i<bytes.length;i+=4)if(bytes[i])value+=i+'-'+bytes[i]+',';
    return value;
  }
  const unknown=mask(String.fromCodePoint(0x10ffff));
  return [...new Set(text)].filter(ch=>{
    if(/[\s\p{Mark}\p{Cf}]/u.test(ch))return false;
    const value=mask(ch);return !value||value===unknown||ch==='\ufffd';
  });
}
function checkGlyphs(ctx,plan){
  function visit(box){
    const n=box.node;
    if(n.controlText){
      const missing=missingGlyphs(ctx,n.text,(n.weight??400)+' 48px '+(n.font??'sans-serif'));
      ok(!missing.length,'missing glyph '+n.id+' '+missing.join(' '));
    }
    box.children.forEach(c=>visit(c.box));
  }
  visit(plan.tree);
}
function canvasMeasure(ctx){
  return (text,size,n)=>{
    ctx.save();ctx.font=(n.weight??400)+' '+size+'px '+(n.font??'sans-serif');
    const m=ctx.measureText(text);ctx.restore();
    return {width:m.width,baseline:m.actualBoundingBoxAscent??size*.8,descent:m.actualBoundingBoxDescent??size*.2,left:m.actualBoundingBoxLeft??0,right:m.actualBoundingBoxRight??m.width};
  };
}
function canvas(ctx,result,paint){
  const nodes=[];
  function visit(box){
    const n=box.node,item=result.rects[n.id];
    if((n.interactive||n.position==='overlay'||n.control))nodes.push(n);
    ctx.save();
    if(item.clip){ctx.beginPath();ctx.rect(...item.clip);ctx.clip()}
    paint(ctx,n,item,result.scale);
    ctx.restore();
    const layer=k=>k.zIndex??(k.position==='overlay'?1:0);
    for(const child of [...box.children].sort((a,b)=>layer(a.box.node)-layer(b.box.node)))visit(child.box);
  }
  visit(result.tree);
  return (x,y)=>{
    const inside=r=>x>=r[0]&&x<r[0]+r[2]&&y>=r[1]&&y<r[1]+r[3];
    for(let i=nodes.length-1;i>=0;i--){
      const n=nodes[i],v=result.rects[n.id];
      if((n.interactive||n.control)&&inside(v.hit)&&(!v.clip||inside(v.clip)))return n.interactive?n.id:null;
    }
    return null;
  };
}
// Existing DOM nodes retain their event handlers. Use a dedicated, unstyled layout layer.
function dom(host,resolve,options={}){
  const measure=canvasMeasure(host.ownerDocument.createElement('canvas').getContext('2d'));
  const engine=create(options.metrics?recordMetrics(measure,options.metrics):measure),styles=new Map(),labels=new Map();
  const attrs=new Map(),baselineCache=new Map();
  let frame,active=new Set(),pending,last,alive=true;
  function render(spec,view,bindings){
    const result=engine.layout(spec,view,bindings);
    if(!result.errors.length)pending=[spec,view,bindings];
    if(result===last)return result;
    if(options.verifyGlyphs)checkGlyphs(host.ownerDocument.createElement("canvas").getContext("2d"),result);
    if(result.errors.length&&result.order.some(id=>result.rects[id].role))throw Error(result.errors.join('; '));
    const used=new Set(),scale=result.scale,px=x=>x*scale+'px';
    const css=a=>a==='start'||a==='end'?'flex-'+a:a;
    function apply(box,item,parent){
      const n=box.node,el=resolve(n.id,n,parent);
      ok(el&&(!parent||el.parentElement===parent),'DOM hierarchy mismatch '+n.id);
      used.add(el);if(!styles.has(el))styles.set(el,el.getAttribute('style'));
      ok(!n.interactive||!n.optical.some(Boolean),'offset the artwork child, not the interactive element');
      if(n.control){
        if(!attrs.has(el))attrs.set(el,['disabled','aria-selected','aria-disabled','inert','data-gk-state'].map(k=>[k,el.getAttribute(k)]));
        el.toggleAttribute('inert',!n.interactive);
        if('disabled' in el)el.disabled=!n.interactive;
        el.setAttribute('aria-disabled',String(!n.interactive));
        if(n.tab)el.setAttribute('aria-selected',String(n.selected));
        el.dataset.gkState=n.state??(n.selected?'selected':'normal');
        if(n.artOffset){
          el.style.setProperty('--gk-art-x',px(n.artOffset[0]));
          el.style.setProperty('--gk-art-y',px(n.artOffset[1]));
          options.art?.(el,n,result.rects[n.id].artRect);
        }
      }
      if(n.control&&n.hitOutsets)options.hit?.(el,n,result.rects[n.id].hit);
      if(n.controlText)el.style.pointerEvents='none';
      const s=el.style,abs=!item||n.position==='overlay'||n.position==='absolute',grid=box.gridInfo;
      const [l,t,r,b]=n.pad, [ml,mt,mr,mb]=n.margin;
      Object.assign(s,{display:box.text?'block':grid?'grid':'flex',position:abs?'absolute':'relative',
        boxSizing:'border-box',flex:'0 0 auto',width:px(box.size[0]),height:px(box.size[1]),minWidth:'0px',minHeight:'0px',
        margin:abs?'0px':[mt,mr,mb,ml].map(px).join(' '),padding:[t,r,b,l].map(px).join(' '),
        alignSelf:css(n.alignSelf??'auto'),alignItems:css(n.align),flexDirection:grid?'row':n.mode,
        flexWrap:n.wrap===true?'wrap':n.wrap||'nowrap',justifyContent:css(n.justify),
        alignContent:css(n.alignContent??'start'),columnGap:px(n.columnGap??n.gap??0),rowGap:px(n.rowGap??n.gap??0),
        overflowX:box.scroll[0]?'auto':'visible',overflowY:box.scroll[1]?'auto':'visible',
        left:!item?view.safe?.[0]+'px':abs?px(item.x):px(n.offset[0]),top:!item?view.safe?.[1]+'px':abs?px(item.y):px(n.offset[1]),
        translate:n.optical.some(Boolean)?n.optical.map(px).join(' '):'none',
        zIndex:n.zIndex!=null?String(n.zIndex):n.position==='overlay'?'1':'auto',gridColumn:'auto',gridRow:'auto'});
      if(!item){s.left=(view.safe?.[0]??0)+'px';s.top=(view.safe?.[1]??0)+'px'}
      const corners=result.rects[n.id].corners;
      if(corners)s.borderRadius=corners.map(v=>v[0]+'px').join(' ')+' / '+corners.map(v=>v[1]+'px').join(' ');
      if(box.text){
        if(!labels.has(el))labels.set(el,el.textContent);
        const content=box.text.lines.join('\n');
        if(content!==el.textContent)el.textContent=content;
        if(n.controlText){
          s.textAlign='left';s.letterSpacing='normal';s.whiteSpace='pre';
          s.webkitTextStrokeWidth=px(n.outline*2);
        }
        if(n.inkX!=null)s.textIndent=px(n.inkX);
        if(n.outline)s.webkitTextStrokeWidth=px(n.outline*2);
        Object.assign(s,{whiteSpace:'pre',fontSize:px(box.text.size),lineHeight:px(box.text.lineHeight),fontFamily:n.font??'sans-serif',fontWeight:String(n.weight??400)});
      }
      if(n.controlText){
        // Keep the measured outer rect unchanged. Align the ink baseline inside it.
        const token=JSON.stringify([s.fontFamily,s.fontWeight,s.fontSize,s.lineHeight]);
        const span=el.ownerDocument.createElement('span');
        span.style.cssText='position:relative;display:inline;font:inherit;line-height:inherit';
        span.textContent=el.textContent;
        el.replaceChildren(span);
        if(!baselineCache.has(token)){
          const probe=el.ownerDocument.createElement('span');
          probe.style.cssText='display:inline-block;vertical-align:baseline;width:0;height:0';
          el.prepend(probe);
          baselineCache.set(token,probe.getBoundingClientRect().top-el.getBoundingClientRect().top);
          probe.remove();
        }
        span.style.top=(n.inkY*scale-baselineCache.get(token))+'px';
      }
      if(grid){
        s.gridTemplateColumns='repeat('+grid.cols+', '+px(grid.cell)+')';s.gridAutoRows=px(grid.h);
        s.columnGap=px(grid.gx);s.rowGap=px(grid.gy);
        if(n.maxGap!=null&&n.justify.startsWith('space-'))s.justifyContent='center';
      }else if(box.groups.length===1){
        const g=box.groups[0],axis=n.mode.startsWith('row')?'columnGap':'rowGap';
        s[axis]=px(g.gap);
        if(n.justify.startsWith('space-')&&!(n.justify==='space-between'&&g.items.length===1))s.justifyContent='center';
      }
      // For bounded multi-line spacing and measured baselines, use one coordinate owner.
      if(!corners&&el.dataset.gkCorners){s.borderRadius='';delete el.dataset.gkCorners}
      if(corners)el.dataset.gkCorners='1';
      const managed=(!grid&&(box.groups.length>1&&(n.maxGap!=null||n.minGap!=null)||n.align==='baseline'||
        box.children.some(c=>c.box.node.alignSelf==='baseline')))||n.managed;
      let i=0;
      for(const c of box.children){
        const child=apply(c.box,c,el),k=c.box.node;
        if(k.position&&k.position!=='flow')continue;
        child.style.order=String(n.kids.indexOf(k));
        if(managed)Object.assign(child.style,{position:'absolute',margin:'0px',left:px(c.x),top:px(c.y)});
        else if(grid){
          const slot=k.slot??i;
          child.style.gridColumn=String(slot%grid.cols+1);child.style.gridRow=String(1+Math.floor(slot/grid.cols));
        }
        i++;
      }
      if(view.scroll?.[n.id]){el.scrollLeft=view.scroll[n.id][0];el.scrollTop=view.scroll[n.id][1]}
      return el;
    }
    apply(result.tree,null,null);
    for(const e of active)if(!used.has(e))e.style.display='none';
    last=result;active=used;return result;
  }
  function refresh(){
    if(!pending||!alive)return;
    const [spec,v,bindings]=pending;
    try{
      const result=render(spec,{...v,width:host.clientWidth,height:host.clientHeight,...options.view?.()},bindings);
      options.onLayout?.(result);
    }catch(error){if(options.onError)options.onError(error);else throw error}
  }
  function schedule(){if(!frame)frame=requestAnimationFrame(()=>{frame=0;refresh()})}
  const ro=typeof ResizeObserver!=='undefined'?new ResizeObserver(schedule):null;
  ro?.observe(host);
  const fonts=host.ownerDocument.fonts,loaded=()=>{baselineCache.clear();engine.invalidate();schedule()};
  fonts?.addEventListener('loadingdone',loaded);
  return {render,refresh,fontSizes:()=>{
    const out=Object.create(null);
    for(const id of last.order)if(last.rects[id].fontPixels!=null)
      out[id]=parseFloat(host.ownerDocument.defaultView.getComputedStyle(resolve(id)).fontSize);
    return out;
  },controlTexts:()=>{
    const out=Object.create(null);
    for(const id of last.order)if(last.rects[id].fontPixels!=null)out[id]=resolve(id).textContent;
    return out;
  },measure:()=>{
    const root=host.getBoundingClientRect(),out={};
    for(const id of last.order){const b=resolve(id).getBoundingClientRect();const v=last.rects[id];out[id]=[b.left-root.left-(v.paint[0]-v.rect[0]),b.top-root.top-(v.paint[1]-v.rect[1]),b.width,b.height]}
    return out;
  },destroy(){
    alive=false;ro?.disconnect();fonts?.removeEventListener('loadingdone',loaded);if(frame)cancelAnimationFrame(frame);
    for(const [el,style] of styles){delete el.dataset.gkCorners;style==null?el.removeAttribute('style'):el.setAttribute('style',style)}
    for(const [el,pairs] of attrs)for(const [k,v] of pairs)v==null?el.removeAttribute(k):el.setAttribute(k,v);
    for(const [el,text] of labels)el.textContent=text;
  }};
}
// Offset suggestions are opt-in. Never change a locked sprite or its hit area.
function opticalHint(alpha,w,h){
  ok(w*h===alpha.length&&w>0&&h>0,'alpha mask');
  let total=0,x=0,y=0;
  for(let i=0;i<alpha.length;i++){
    total+=alpha[i];x+=alpha[i]*(i%w+.5);y+=alpha[i]*(Math.floor(i/w)+.5);
  }
  ok(total>0,'empty icon');
  return [w/2-x/total,h/2-y/total];
}
function nestedRadius(outer,inset){
  ok(finite(outer)&&finite(inset)&&outer>=0&&inset>=0,'corner');
  return Math.max(0,outer-inset);
}
// Use measured ink including diacritics, and an explicit line box so labels sharing a
// size class do not jump between frames. All metrics below are in design units.
function button(spec,measure){
  const {id,label,fontSize,icon,style={},face=[0,0,0,0],outline=0}=spec;
  ok(typeof label==='string'&&finite(fontSize)&&fontSize>0&&measure,'label metrics required');
  const m=measure(label,fontSize,spec),a=m.baseline??fontSize*.8,d=m.descent??fontSize*.2;
  const line=Math.max(spec.lineHeight??fontSize*(style.lineRatio??1.25),a+d+2*outline);
  const inkWidth=Math.max(m.width,(m.left??0)+(m.right??m.width))+outline*2;
  const iconSize=icon?.size??line;
  const content=Math.max(line,icon?iconSize:0);
  const unit=style.unit??1;
  ok(unit>0&&finite(unit),'rounding unit');
  const snap=x=>Math.ceil(x/unit)*unit;
  const horizontal=snap(line*(style.sideRatio??1)),vertical=snap(line*(style.verticalRatio??.5));
  const pad=sides(spec.padding??[horizontal,vertical,horizontal,vertical]).slice();
  if(spec.visualPadding!=null){
    const edge=sides(spec.visualPadding);
    pad[0]=Math.max(0,edge[0]-(icon?.leadingInset??0));
    pad[2]=Math.max(0,edge[2]-(spec.trailingInset??0));
  }
  const gap=spec.gap??snap(line*(style.gapRatio??.2));
  const width=spec.width??{mode:'hug',min:style.minWidth??0,max:style.maxWidth??Number.MAX_SAFE_INTEGER};
  const height=spec.height??Math.max(style.minHeight??0,content+pad[1]+pad[3]+face[1]+face[3]);
  const children=[];
  if(icon)children.push({id:id+'.icon',width:iconSize,height:iconSize,optical:icon.optical});
  children.push({id:id+'.label',width:inkWidth,height:line,font:spec.font,weight:spec.weight,
      lineHeight:line,fontSize,text:label,optical:spec.optical,outline,
      inkX:outline+(m.left??0)+(inkWidth-2*outline-(m.left??0)-(m.right??m.width))/2,
      inkY:(line+a-d)/2});
  return {id,width,height,face,padding:pad,mode:'row',gap,justify:'center',align:'center',
    interactive:true,slice:spec.slice,children};
}
function drawLabel(ctx,node,entry,scale){
  const text=entry.text;if(!text)return;
  ctx.save();ctx.textBaseline='alphabetic';ctx.textAlign='left';
  ctx.font=(node.weight??400)+' '+text.size*scale+'px '+(node.font??'sans-serif');
  text.lines.forEach((line,i)=>{
    const x=entry.paint[0]+(node.pad[0]+(node.inkX??0))*scale;
    const y=entry.paint[1]+(node.pad[1]+(node.inkY??text.baseline)+i*text.lineHeight)*scale;
    if(node.outline){ctx.lineWidth=2*node.outline*scale;ctx.strokeText(line,x,y)}
    ctx.fillText(line,x,y);
  });
  ctx.restore();
}
// Radii are TL,TR,BR,BL pairs [rx,ry]. Insets are measured edge to edge.
// An asymmetrical frame needs elliptical corners to keep the centers identical.
function outerCorners(inner,insets,width,height){
  const [l,t,r,b]=insets;
  const radii=sides(inner);
  ok(radii.length===4&&[...radii,...insets].every(v=>finite(v)&&v>=0),'radius/inset');
  const corners=[[l,t],[r,t],[r,b],[l,b]].map(([x,y],i)=>[x+radii[i],y+radii[i]]);
  ok(corners[0][0]+corners[1][0]<=width&&corners[2][0]+corners[3][0]<=width&&
     corners[0][1]+corners[3][1]<=height&&corners[1][1]+corners[2][1]<=height,'corner collision: increase frame or adjust style');
  return corners;
}
function roundedPath(ctx,entry){
  ctx.beginPath();
  if(entry.corners)ctx.roundRect(...entry.paint,entry.corners.map(([x,y])=>({x,y})));
  else ctx.rect(...entry.paint);
}
function canvasAdapter(ctx,paint,options={}){
  const engine=create(canvasMeasure(ctx));
  let last,hit=()=>null,pending;
  const fonts=ctx.canvas?.ownerDocument?.fonts;
  function loaded(){
    engine.invalidate();
    if(pending){
      options.beforeRepaint?.();
      const result=update(...pending,true);
      options.onLayout?.(result);
    }
  }
  fonts?.addEventListener('loadingdone',loaded);
  function update(spec,view,bindings,force=false){
    const result=engine.layout(spec,view,bindings);
    if(result!==last||force){
      if(result.errors.length)throw Error(result.errors.join('; '));
      if(options.verifyGlyphs)checkGlyphs(ctx,result);
      hit=canvas(ctx,result,paint);last=result;pending=[spec,view,bindings];
    }
    return result;
  }
  return {update,destroy(){pending=null;fonts?.removeEventListener('loadingdone',loaded)},hit:(x,y)=>hit(x,y),invalidate:engine.invalidate};
}
const api={missingGlyphs,checkGlyphs,selectTab,recordMetrics,layoutValues,canvasAdapter,button,drawLabel,outerCorners,roundedPath,create,estimate,opticalHint,nestedRadius,canvasMeasure,canvas,dom,distribute};
if(typeof module!=='undefined'&&module.exports)module.exports=api;
else global.GameKitLayout=api;
if(typeof require!=='undefined'&&typeof module!=='undefined'&&require.main===module){
  const input=JSON.parse(require('node:fs').readFileSync(0,'utf8'));
  const solve=create((s,size,n)=>{
    const value=input.metrics?.[n.id]?.[size]?.[s];
    ok(value&&finite(value.width)&&value.width>=0,'missing runtime text measurement '+n.id);return value;
  });
  const result=solve.layout(input.spec,input.view,input.bindings);
  process.stdout.write(JSON.stringify(result));
}
})(globalThis);
