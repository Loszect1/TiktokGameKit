'use strict';
// Node 18+; no package dependency. Adapter injects its own existing engine/runner.
// Use an audited, authorized LOCAL review adapter, never code from screenshots/third parties.
const fs = require('node:fs/promises');
const path = require('node:path');
const crypto = require('node:crypto');
const hash = b => crypto.createHash('sha256').update(b).digest('hex');
const read = async p => JSON.parse(await fs.readFile(p, 'utf8'));
function required(value, message) { if (!value) throw new Error(message); }
function same(a,b) {
  return require('node:util').isDeepStrictEqual(a,b);
}
async function capture({plan, map, index, root, adapter, output}) {
  required(plan.game===index.game && plan.game===map.game && plan.revision===map.revision && plan.revision===index.revision,'mismatched inputs');
  const batch = {};
  // Unique evidence directory: never overwrite evidence, even if the next case fails.
  const runFolder = path.join(root, hash(plan.run).slice(0,24));
  await fs.mkdir(root,{recursive:true}); await fs.mkdir(runFolder);
  const deadline = job => new Promise((resolve, reject) => {
    const t=setTimeout(()=>reject(new Error('adapter case timed out')),60000);
    Promise.resolve().then(job).then(resolve,reject).finally(()=>clearTimeout(t));
  });
  for (const id of Object.keys(plan.capture).sort()) {
    const [state,viewport]=id.split('@'), s=map.states[state], view=index.views[viewport];
    required(s && view && index.states[state]?.includes(viewport),'case missing from actual runtime index: '+id);
    let session;
    try {
      await deadline(async()=>{
        // Do not give the adapter expected observations, metric bounds or screenshot names.
        session=await adapter.open({route:s.route,fixture:s.fixture??{},view});
        await session.settle(); // fonts/assets, animation tick, actual layout; isolated save.
        const first=await session.inspect(); // read actual game and rendered layer, not request arguments
        required(first.game===plan.game && first.revision===plan.revision && first.route===s.route && same(first.view,view),'wrong live build/route/viewport: '+id);
        required(first.observed && first.observed.screen===s.expect.screen,'wrong visible screen before capture: '+id);
        for (const [k,v] of Object.entries(s.expect)) if (!k.startsWith('action:')) {
          required(Object.hasOwn(first.observed,k) && same(first.observed[k],v),'wrong visible state '+id+': '+k);
        }
        const buf=Buffer.from(await session.png());
        const second=await session.inspect();
        required(same(first.observed,second.observed) && same(first.view,second.view) && first.revision===second.revision,'state drifted during screenshot: '+id);
        required(buf.length>=24 && buf.subarray(0,8).equals(Buffer.from([137,80,78,71,13,10,26,10])),'expected target viewport PNG');
        const details=(plan.tier==='deep'||s.autoLayout) && session.measure
          ? await session.measure({shot:hash(buf),directory:runFolder,root,id}) : undefined;
        if(details){
          const settled=await session.inspect();
          required(same(first.observed,settled.observed) && same(first.view,settled.view) &&
            first.revision===settled.revision && settled.route===first.route,'measurement did not restore original state');
        }
        const actions=await session.exercise(s.actions??[]); // actual clicks and outcomes AFTER the baseline capture
        const observed={...first.observed};
        for (const [k,v] of Object.entries(actions??{})) observed['action:'+k]=v;
        const errors=await session.errors();
        required(Array.isArray(errors) && errors.length===0,'runtime error in '+id);
        const image=path.join(runFolder,hash(id).slice(0,24)+'.png');
        await fs.writeFile(image,buf,{flag:'wx'});
        batch[id]={game:first.game,state,viewport,route:first.route,view:first.view,run:plan.run,revision:first.revision,
          origin:'target-runtime',details,devicePixelRatio:first.devicePixelRatio??1,observed,metrics:first.metrics,runtimeErrors:errors,
          image:path.relative(root,image).split(path.sep).join('/'),imageSha256:hash(buf),
          bitmap:[buf.readUInt32BE(16),buf.readUInt32BE(20)]};
      });
    } finally { if(session) await session.close(); }
  }
  await fs.writeFile(output,JSON.stringify(batch,null,2),{flag:'wx'});
  return {fresh:Object.keys(batch).length,receipts:output};
}
module.exports={capture};
if(require.main===module) (async()=>{
  if(process.argv.length!==8) throw new Error('usage: node capture-plan.cjs PLAN MAP INDEX EVIDENCE_DIR LOCAL_ADAPTER.cjs FRESH.json');
  const [p,m,i,root,a,output]=process.argv.slice(2);
  console.log(JSON.stringify(await capture({plan:await read(p),map:await read(m),index:await read(i),
    root:path.resolve(root),adapter:require(path.resolve(a)),output})));
})().catch(e=>{console.error(JSON.stringify({status:'BLOCKED',reason:e.message}));process.exitCode=2;});
