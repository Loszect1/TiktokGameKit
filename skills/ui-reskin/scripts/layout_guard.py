"""Observable layout contracts, independent of art colors. No target adapter is assumed.
All boxes and input coordinates are physical screenshot pixels. Never convert design units twice."""
import json
import math
import re
from pathlib import Path
import ui_review as q

ROLES = frozenset(("safeArea","hudCluster","popupShell","titleFrame","contentPanel","itemGroup",
                   "itemRow","actionRow","button","icon","label","statusBadge","progressTrack","progressFill"))
PAIRS = 1.01  # two differently rounded visible edges, physical pixels
ID = re.compile(r"[A-Za-z][A-Za-z0-9_.-]*\Z")

def fail(ok, msg):
    if not ok: raise ValueError("layout: "+msg)

def num(v):
    return type(v) in (int,float) and math.isfinite(v)

def obj(v):
    fail(isinstance(v,dict),"object required"); return v

def seq(v,n=None):
    fail(isinstance(v,list) and (n is None or len(v)==n),"invalid list/vector"); return v

def name(s):
    fail(isinstance(s,str) and bool(ID.fullmatch(s)),"invalid stable ID"); return s

def keys(obj_, required, optional=()):
    given=set(obj(obj_)); fail(set(required)<=given<=set(required)|set(optional),"unexpected/missing keys: "+str(sorted(given^set(required))))

def vec(v,n):
    fail(all(num(i) for i in seq(v,n)),"nonfinite coordinate"); return v

def box(v):
    x,y,w,h=vec(v,4);fail(w>0 and h>0,"empty visible box");return (x,y,x+w,y+h)

def contains(a,b,slack=PAIRS):
    return a[0]-slack<=b[0] and a[1]-slack<=b[1] and a[2]+slack>=b[2] and a[3]+slack>=b[3]

def ranges(v):
    for x in seq(v,4): fail(x is None or (num(x) and x>=0),"inset/gap needs a nonnegative DU or null")

def token(v):
    fail(isinstance(v,str) and v.strip(),"missing source/proof identifier");return v

def geometry(rule, nodes, s):
    k=rule['kind']
    def ex(v): return rr(v,'ink')
    def rr(v,typ):
        fail(v in nodes,"unbound node: "+str(v));return box(nodes[v][typ])
    def near(a,b,what,eps=PAIRS):
        fail(abs(a-b)<=eps+1e-7,what+" drift")
    if k=='distributed':
        distributed(rule,nodes,s)
    elif k in ('padding','margin'):
        keys(rule,('kind','parent','children','min'),('exact','centerX','centerY'))
        if k=='margin': fail(nodes[rule['parent']]['role']=='safeArea',"margin parent must be safeArea")
        else: fail(nodes[rule['parent']]['role']!='safeArea',"screen margin is not panel padding")
        parent=rr(rule['parent'],'inner');ids=seq(rule['children']);fail(ids and len(set(ids))==len(ids) and rule['parent'] not in ids,"invalid contents")
        c=[ex(i) for i in ids]; ink=min(r[0] for r in c),min(r[1] for r in c),max(r[2] for r in c),max(r[3] for r in c)
        actual=[ink[0]-parent[0],ink[1]-parent[1],parent[2]-ink[2],parent[3]-ink[3]]
        minimum=rule['min'];ranges(minimum);fail(all(v is not None for v in minimum),"minimum required on all sides")
        fail(all(x+PAIRS>=a*s for x,a in zip(actual,minimum)), k+" too small at visible edge")
        if 'exact' in rule:
            ranges(rule['exact'])
            for x,a in zip(actual,rule['exact']):
                if a is not None: near(x,a*s,k)
        for i,opt in enumerate(('centerX','centerY')):
            if opt in rule:
                fail(type(rule[opt]) is bool,"center flag must be boolean")
                if rule[opt]: near(actual[i]/2,actual[i+2]/2,k+" center",PAIRS)
    elif k in ('gap','align'):
        a,b=ex(rule['a']),ex(rule['b']);fail(rule['a']!=rule['b'],"endpoints must differ")
        if k=='gap':
            keys(rule,('kind','a','b','axis','value'));fail(rule['axis'] in ('x','y') and num(rule['value']) and rule['value']>=0,"invalid sibling gap")
            i=0 if rule['axis']=='x' else 1;near(b[i]-a[i+2],rule['value']*s,"sibling gap")
        else:
            keys(rule,('kind','a','b','edge'));edge=rule['edge'];fail(edge in ('left','top','right','bottom','centerX','centerY'),"unknown alignment")
            def val(r):return dict(left=r[0],top=r[1],right=r[2],bottom=r[3],centerX=(r[0]+r[2])/2,centerY=(r[1]+r[3])/2)[edge]
            near(val(a),val(b),"group "+edge)
    elif k=='verticalBalance':
        keys(rule,('kind','shell','title','first','last','ratio'))
        fail(nodes[rule['shell']]['role']=='popupShell' and nodes[rule['title']]['role']=='titleFrame',"invalid popup anchors")
        top=ex(rule['first'])[1]-ex(rule['title'])[3];bot=rr(rule['shell'],'inner')[3]-ex(rule['last'])[3]
        ratio=rule['ratio'];fail(num(ratio) and ratio>0 and min(top,bot)>0,"invalid title/footer gaps")
        near(top,bot*ratio,k,PAIRS*(1+ratio))
    elif k=='rhythm':
        keys(rule,('kind','basis','dimension','from','to','range'))
        ref=rr(rule['basis'],'inner');dim=rule['dimension'];fail(dim in ('width','height'),'unknown rhythm basis')
        def endpoint(z):
            keys(z,('node','box','edge'))
            fail(z['box'] in ('inner','ink') and z['edge'] in ('top','bottom','left','right'),'invalid visible edge')
            return rr(z['node'],z['box'])[('left','top','right','bottom').index(z['edge'])]
        axis=lambda e: 'x' if e in ('left','right') else 'y'
        fail(axis(rule['from']['edge'])==axis(rule['to']['edge']),'mixed rhythm axes')
        low,high=vec(rule['range'],2);fail(0<=low<=high<=1,'invalid approved normalized gap')
        span=ref[2]-ref[0] if dim=='width' else ref[3]-ref[1]
        space=endpoint(rule['to'])-endpoint(rule['from'])
        fail(low*span-PAIRS<=space<=high*span+PAIRS,'gap outside approved rhythm budget')
    elif k=='slot':
        keys(rule,('kind','parent','item','anchor','offset','dataId'))
        parent=rr(rule['parent'],'inner');item=ex(rule['item']);ax,ay=vec(rule['anchor'],2);dx,dy=vec(rule['offset'],2)
        fail(all(0<=x<=1 for x in (ax,ay)) and token(rule['dataId'])==nodes[rule['item']].get('dataId'),"wrong data ID in stable slot")
        near(item[0]-parent[0]-(parent[2]-parent[0])*ax,dx*s,"stable slot x")
        near(item[1]-parent[1]-(parent[3]-parent[1])*ay,dy*s,"stable slot y")
    else:raise ValueError("layout: unknown rule: "+str(k))

def validate(contract, mapped_states):
    keys(contract,('schema','families','states'))
    fail(contract['schema']==1,'unsupported layout contract')
    fam=obj(contract['families']);st=obj(contract['states'])
    fail(fam and set(st)==set(mapped_states),'state coverage must match the source index')
    used=set()
    for key,v in st.items():
        if isinstance(v,dict):
            keys(v,('notApplicable',));token(v['notApplicable']);continue
        fail(name(v) in fam,'unknown family');used.add(v)
    fail(used==set(fam),'unused/unmapped family')
    for f,spec in fam.items():
        name(f);keys(spec,('roles','relations','actions'),('legacyAliases',))
        roles=obj(spec['roles']);fail(roles,'family has no roles')
        for i,r in roles.items():name(i);fail(r in ROLES,'unknown semantic role (never infer from color)')
        aliases=obj(spec.get('legacyAliases',{}))
        for alias,target in aliases.items():
            token(alias);fail(alias not in roles and target in roles,'legacy source alias must map unambiguously to a declared node')
        rules=seq(spec['relations']);fail(rules,'at least one measured spatial rule is required')
        for rule in rules:
            kind=obj(rule).get('kind');fail(kind in ('margin','padding','gap','align','slot','verticalBalance','rhythm','distributed'),'unknown relationship')
            if kind in ('margin','padding'): ids=[rule['parent'],*seq(rule['children'])]
            elif kind in ('gap','align'): ids=[rule['a'],rule['b']]
            elif kind=='distributed':ids=[rule['parent'],*seq(rule['items'])]
            elif kind=='rhythm': ids=[rule['basis'],rule['from']['node'],rule['to']['node']]
            elif kind=='slot': ids=[rule['parent'],rule['item']]
            else:ids=[rule[x] for x in ('shell','title','first','last')]
            fail(all(i in roles for i in ids),'rule references unmapped role')
        acts=obj(spec['actions'])
        for key,a in acts.items():
            name(key);keys(a,('after','gesture','target','callback','outcome','dataId'))
            fail(a['after'] in ('resize','scroll','resize+scroll') and a['gesture'] in ('tap','drag'),'invalid probe')
            fail(a['target'] in roles and roles[a['target']] not in ('safeArea','label','icon','progressFill'),'invalid interaction target')
            for field in ('callback','outcome','dataId'):token(a[field])

def image(root, desc):
    from PIL import Image
    keys(desc,('file','sha256'))
    p=q.checked_file(root,desc['file']);fail(q.hashfile(p)==desc['sha256'],'wrong/missing probe image')
    with Image.open(p) as im:
        fail(im.format=='PNG','probe requires lossless screenshot');return list(im.size)

def action(plan, actual, root, row):
    keys(actual,('after','gesture','target','callback','outcome','dataId','trusted','dispatch','chronology',
                 'pointer','hit','clip','pre','post','source','targetRevision','startRoute','endRoute','viewBefore','viewAfter',
                 'scrollBefore','scrollAfter'))
    for key in ('after','gesture','target','callback','outcome','dataId'):fail(actual[key]==plan[key],'real action mismatch: '+key)
    fail(actual['source'] in ('native-touch','browser-pointer','engine-pointer') and actual['trusted'] is True,'synthetic callback or missing trusted input')
    fail(actual['dispatch']==plan['target'] and actual['targetRevision']==row['revision'] and actual['startRoute']==row['route'],'intercepted target or wrong build/route')
    token(actual['endRoute'])
    if plan['outcome'].startswith('route:'):fail(actual['endRoute']==plan['outcome'][6:],'wrong destination route')
    events=[];after=plan['after']; vb,va=vec(actual['viewBefore'],2),vec(actual['viewAfter'],2)
    fail(all(n>0 for n in [*vb,*va]),'invalid viewport')
    if 'resize' in after: fail(vb!=va,'resize probe did not resize');events.append('resize-settled')
    sb,sa=actual['scrollBefore'],actual['scrollAfter'];fail(num(sb) and num(sa),'invalid scroll offset')
    if 'scroll' in after: fail(sb!=sa,'scroll probe did not scroll');events.append('scroll-settled')
    events+=['pointerdown']+(['pointermove'] if plan['gesture']=='drag' else [])+['pointerup','observed-outcome']
    fail(actual['chronology']==events,'expected settled layout before pointer and observed outcome')
    x,y=vec(actual['pointer'],2)
    for rect in ('hit','clip'):
        a,b,c,d=box(actual[rect]);fail(a<=x<c and b<=y<d,'touch outside visible hit/clip')
    pre=image(root,actual['pre']);post=image(root,actual['post'])
    fail(pre==post==va==row['bitmap'] and 0<=x<va[0] and 0<=y<va[1],'probe not captured at final case viewport')

def observe(spec,ob,row,root,reference=(1080,1920)):
    keys(ob,('game','revision','shot','route','state','nodes','actions'))
    for field in ('game','revision','route','state'):fail(ob[field]==row[field],'wrong capture '+field)
    fail(ob['shot']==row['imageSha256'],'geometry not bound to verified capture')
    w,h=vec(row['bitmap'],2);s=min(w/reference[0],h/reference[1]);fail(s>0,'bad Expand measurement')
    nodes=obj(ob['nodes']);roles=spec['roles'];fail(set(nodes)==set(roles),'missing/unexpected visible role')
    for i,r in roles.items():
        n=nodes[i]; keys(n,('role','inner','ink'),('dataId',))
        fail(n['role']==r,'role binding changed (art color is irrelevant)')
        if 'dataId' in n:token(n['dataId'])
        inner,ink=box(n['inner']),box(n['ink']);fail(contains(ink,inner),'inner face outside visible bounds')
        if r=='safeArea':fail(contains((0,0,w,h),ink),'safe area outside viewport')
    for rule in spec['relations']: geometry(rule,nodes,s)
    actual=obj(ob['actions']);fail(set(actual)==set(spec['actions']),'missing/extra required input probes')
    for key,plan in spec['actions'].items():action(plan,actual[key],root,row)
    return (len(spec['relations']),len(spec['actions']))


def auto_layout(config, row, components=None, actual=None, reference=None):
    """Replay only trusted bundled code. No project script is evaluated by this checker."""
    import subprocess
    view = row["view"]
    dpr = row.get("devicePixelRatio", 1)
    w,h = row["bitmap"]
    ref = reference or config.get("reference")
    scale = min(w/ref[0], h/ref[1]) if ref else dpr
    payload = dict(spec=config["spec"], view=dict(width=w,height=h,scale=scale,
        safe=[n*dpr for n in view["safeInsets"]],protected=config.get("protected",[]),
        scroll=config.get("scroll",{})), bindings=dict(tokens=config.get("tokens",{}),
        layout=config.get("layout"),locale=config.get("locale"),fontRevision=config.get("fontRevision"),
        controlLimits=config.get("controlLimits"),data=config.get("data",{}),components=components or {}), metrics=config.get("metrics",{}))
    try:
        process = subprocess.run(["node",str(Path(__file__).resolve().parents[1]/"assets/layout.js")],
             input=json.dumps(payload,allow_nan=False),text=True,capture_output=True,timeout=12)
    except (OSError,subprocess.TimeoutExpired) as e:
        raise ValueError("Auto Layout replay unavailable: "+str(e)) from e
    fail(process.returncode==0,"layout replay failed: "+process.stderr[:400])
    plan=json.loads(process.stdout)
    fail(not plan["errors"],"overflow/unsafe layout: "+str(plan["errors"][:5]))
    observed = (row.get("details") or {}).get("auto",{})
    if observed:
        fail(observed.get("shot")==row["imageSha256"],"auto layout shot mismatch")
        rects=obj(observed["rects"])
        fail(set(rects)==set(plan["rects"]),"unexpected or missing dynamic node")
        for key,r in rects.items():
            fail(all(abs(a-b)<=1.01 for a,b in zip(vec(r,4),plan["rects"][key]["rect"])),key+" incorrect placement")
    expected_fonts = {k: v["fontPixels"] for k,v in plan["rects"].items() if "fontPixels" in v}
    if expected_fonts:
        if config.get("verifyControlText") or "controlTexts" in observed:
            texts=obj(observed.get("controlTexts", {}))
            fail(set(texts)==set(expected_fonts),"missing control text evidence")
            for k in expected_fonts:
                fail(texts[k]=="\n".join(plan["rects"][k]["text"]["lines"]),k+" wrong rendered text")
        fonts=obj(observed.get("fontSizes", {}))
        fail(set(fonts)==set(expected_fonts),"missing control font evidence")
        for k,expected in expected_fonts.items():
            fail(isinstance(fonts[k],(float,int)) and not isinstance(fonts[k],bool)
                 and abs(fonts[k]-expected)<0.05,k+" wrong rendered font size")
    if actual is not None:
        fail(bool(actual),"no bound runtime components")
        for iid,item in actual.items():
            expected=plan["rects"].get(iid)
            fail(expected and expected.get("component")==item["component"],"missing layout binding "+iid)
            fail(all(abs(a-b)<=1.01 for a,b in zip(vec(item["rect"],4),expected["rect"])),iid+" unauthorized reflow")
    else:
        fail(bool(observed),"missing measured Auto Layout data")
    return plan["rects"]


def distributed(rule, nodes, scale):
    """Measure edge free space separately from the base gap and any maximum cap."""
    keys(rule,("kind","parent","items","axis","mode"),("padding","gap","min","max"))
    fail(rule["axis"] in ("x","y"),"axis")
    axis=int(rule["axis"]=="y")
    start,end=axis,axis+2
    frame=box(nodes[rule["parent"]]["inner"])
    pads=vec(rule.get("padding",[0,0]),2)
    left,right=frame[start]+pads[0]*scale,frame[end]-pads[1]*scale
    ids=seq(rule["items"])
    fail(bool(ids) and len(set(ids))==len(ids),"unique distributed items required")
    boxes=[box(nodes[key]["ink"]) for key in ids]
    n=len(boxes)
    base=rule.get("gap",0)*scale
    low=rule.get("min",0)*scale
    high=rule.get("max",float("inf"))*scale
    free=right-left-sum(b[end]-b[start] for b in boxes)-base*(n-1)
    fail(free>=-PAIRS and 0<=base<=high and 0<=low<=high,"distributed overflow/limits")
    mode=rule["mode"]
    divisor={"space-between":n-1,"space-around":n,"space-evenly":n+1}.get(mode)
    fail(divisor is not None,"bad distribution")
    extra=min(max(0,free)/divisor,high-base) if divisor else 0
    cursor=left+((free-extra*(n-1))/2 if divisor else 0)
    for i,b in enumerate(boxes):
        fail(abs(b[start]-cursor)<=PAIRS,"distributed start/gap differs")
        if i:fail(low-PAIRS<=b[start]-boxes[i-1][end]<=high+PAIRS,"distributed gap outside limits")
        cursor+=b[end]-b[start]+base+extra
