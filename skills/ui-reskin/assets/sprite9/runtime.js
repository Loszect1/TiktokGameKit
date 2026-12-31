/* GameKit Studio • portable sprite runtime. No document, window, CSS, image loader or game engine dependency. */
(function(g){'use strict';
const fail=m=>{throw Error(m)},ok=(x,m)=>x||fail(m),n=x=>typeof x==='number'&&Number.isFinite(x);
function checked(map,image,type){ok(map&&map.format==='gks-atlas/1'&&map.type===type,'wrong atlas type');
 ok(map.size&&Number.isInteger(map.size.w)&&map.size.w>0&&Number.isInteger(map.size.h)&&map.size.h>0,'atlas size');
 ok(!image||(image.width===map.size.w&&image.height===map.size.h),'PNG / JSON dimensions differ');
 for(const [id,f] of Object.entries(map.frames)){const a=f.rect;ok(a&&a.every(Number.isInteger)&&a.length===4&&a[0]>=0&&a[1]>=0&&a[2]>0&&a[3]>0&&a[0]+a[2]<=map.size.w&&a[1]+a[3]<=map.size.h,'rect: '+id);
 if(type==='slices'){const i=f.insets;ok(Array.isArray(i)&&i.length===4&&i.every(x=>Number.isInteger(x)&&x>=0)&&i[0]+i[2]<a[2]&&i[1]+i[3]<a[3]&&n(f.density)&&f.density>0,'insets/density: '+id);}}
 return map}
function parts(f,box,scale=1){ok(scale>0&&n(scale)&&box&&box.length===4&&box.every(n)&&box[2]>0&&box[3]>0,'size');const [x,y,w,h]=box,[sx,sy,sw,sh]=f.rect,[l,t,r,b]=f.insets,d=scale/f.density;
 const dx=[Math.round(x),Math.round(x+l*d),Math.round(x+w-r*d),Math.round(x+w)],dy=[Math.round(y),Math.round(y+t*d),Math.round(y+h-b*d),Math.round(y+h)];
 const min=f.min||[(l+r+1)/f.density,(t+b+1)/f.density];ok(w+1e-8>=min[0]*scale&&h+1e-8>=min[1]*scale&&dx[2]>dx[1]&&dy[2]>dy[1],'below nine-slice minimum: reflow layout instead of shrinking corners');const xx=[sx,sx+l,sx+sw-r,sx+sw],yy=[sy,sy+t,sy+sh-b,sy+sh],q=[];
 for(let j=0;j<3;j++)for(let i=0;i<3;i++){const u=xx[i+1]-xx[i],v=yy[j+1]-yy[j],a=dx[i+1]-dx[i],b=dy[j+1]-dy[j];if(u&&v&&a&&b)q.push([xx[i],yy[j],u,v,dx[i],dy[j],a,b])}return q}
function draw9(ctx,image,map,id,box,scale=1){const f=map.frames[id];ok(f,'unknown slice '+id);const q=parts(f,box,scale);ctx.save();ctx.imageSmoothingEnabled=map.filter!=='nearest';for(const a of q)ctx.drawImage(image,...a);ctx.restore();return q}
function icon(ctx,img,map,id,box){const f=map.frames[id];ok(f,'unknown icon '+id);const [ix,iy,w,h]=f.rect,[W,H]=f.sourceSize||[w,h],[ox,oy]=f.offset||[0,0];const k=Math.min(box[2]/W,box[3]/H);ctx.drawImage(img,ix,iy,w,h,box[0]+(box[2]-W*k)/2+ox*k,box[1]+(box[3]-H*k)/2+oy*k,w*k,h*k)}
function iconAt(ctx,img,map,id,x,y,scale=1){const f=map.frames[id];ok(f,'unknown icon '+id);const [ix,iy,w,h]=f.rect,[W,H]=f.sourceSize||[w,h],[ox,oy]=f.offset||[0,0],[px,py]=f.pivot||[.5,.5];ctx.drawImage(img,ix,iy,w,h,x+(ox-W*px)*scale,y+(oy-H*py)*scale,w*scale,h*scale)}
function anchor(view,size,x='center',y='center',safe=[0,0,0,0],gap=10){const [l,t,r,b]=safe,[w,h]=size;ok(view[0]-l-r-2*gap>=w&&view[1]-t-b-2*gap>=h,'reflow: unsafe anchor');return [x==='left'?l+gap:x==='right'?view[0]-r-gap-w:(l+view[0]-r-w)/2,y==='top'?t+gap:y==='bottom'?view[1]-b-gap-h:(t+view[1]-b-h)/2,w,h]}
function pointer(clientX,clientY,clientRect,backing){ok(clientRect.width>0&&clientRect.height>0,'empty surface');return [(clientX-clientRect.left)*backing[0]/clientRect.width,(clientY-clientRect.top)*backing[1]/clientRect.height]}
function hit(p,b){return p[0]>=b[0]&&p[0]<b[0]+b[2]&&p[1]>=b[1]&&p[1]<b[1]+b[3]}
function text(ctx,role,s,x,y,scale=1){ctx.save();ctx.textAlign=role.align||'center';ctx.textBaseline='middle';ctx.lineJoin='round';ctx.font=(role.weight||700)+' '+((role.size||16)*scale)+'px '+(role.font||'sans-serif');if(role.strokeWidth>0){ctx.strokeStyle=role.stroke;ctx.lineWidth=role.strokeWidth*scale;ctx.strokeText(s,x,y)}ctx.fillStyle=role.color;ctx.fillText(s,x,y);ctx.restore()}
function adapter(slices,icons,images){checked(slices,images.slices,'slices');checked(icons,images.icons,'icons');ok(slices.target===icons.target,'mixed project atlases');return {slice:(ctx,id,box,k=1)=>draw9(ctx,images.slices,slices,id,box,k),icon:(ctx,id,box)=>icon(ctx,images.icons,icons,id,box),label:(ctx,role,s,x,y,k=1)=>text(ctx,slices.typography[role],s,x,y,k),slices,icons}}
async function load(readJSON,readImage,root=''){const [s,i]=await Promise.all(['ui-slices','ui-icons'].map(x=>readJSON(root+x+'.json')));const [a,b]=await Promise.all([s,i].map(x=>readImage(root+x.image)));return adapter(s,i,{slices:a,icons:b})}
const api={checked,parts,draw9,icon,iconAt,anchor,pointer,hit,text,adapter,load};g.GKS9=api;if(typeof module!=='undefined')module.exports=api})(globalThis);
