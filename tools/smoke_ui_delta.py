"""Browser regression for the delta flow; requires Node Playwright and an installed Chromium.
No external network, user data or actual game files. Runs only the annotated synthetic fixture.
"""
import argparse,json,os,subprocess,sys,tempfile
from pathlib import Path
W=Path(__file__).resolve().parents[1];S=W/'skills/ui-reskin/scripts';T=W/'tests'
sys.path[:0]=[str(S),str(T)]
import ui_review as q
from test_ui_delta import maps,token


def smoke(browser):
    results={}
    fixture=T/'fixtures/ui-delta'
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp);e=d/'evidence';raw=(fixture/'mini-game.html').read_text(encoding='utf8');game=d/'game.html'
        game.write_text(raw,encoding='utf8');m,i=maps(2)
        env=dict(os.environ,GAMEKIT_CHROME=str(browser),GAMEKIT_UI_FIXTURE=str(game))
        def save(n,v):
            f=d/n;f.write_text(json.dumps(v),encoding='utf8');return f
        def go(run,prior=None,event='edit',expected=0,wrong=False):
            p,_,_=q.make_plan(m,i,prior,e,event,run)
            if len(p['capture'])!=expected:raise AssertionError((run,p))
            output=d/(run+'-fresh.json')
            args=['node',str(S/'capture-plan.cjs'),str(save('plan-'+run+'.json',p)),str(save('map-'+run+'.json',m)),str(save('idx-'+run+'.json',i)),str(e),str(fixture/'browser-adapter.cjs'),str(output)]
            cp=subprocess.run(args,env=env,capture_output=True,text=True,timeout=100)
            if wrong:
                if cp.returncode==0 or 'wrong visible screen' not in cp.stderr:raise AssertionError((cp.stdout,cp.stderr))
                results[run]='BLOCKED as expected';return
            if cp.returncode!=0:raise RuntimeError(cp.stderr)
            l=q.verify(m,i,prior,q.load(output),e,event,run)
            if l['artistApproved']:raise AssertionError()
            results[run]={'mode':l['mode'],'fresh':l['fresh'],'reused':l['reused']};return l
        first=go('baseline',event='baseline',expected=6)
        i['revision']=m['revision']='R2';m['units']['hud']['sha256']=token('new actual HUD fill')
        game.write_text(raw.replace('data-revision="R1"','data-revision="R2"').replace('#1188bb','#ef7030'),encoding='utf8')
        second=go('hud-edit',first,expected=4)
        for s in ['play','settings']:
            for v in ['small','tall']:
                k=s+'@'+v;r=q.diff_images(e/first['entries'][k]['receipt']['image'],e/second['entries'][k]['receipt']['image'])
                if not r['pixelsChanged']:raise AssertionError('missing actual visual change: '+k)
        none=go('no-change',second,expected=0)
        m['units']['font']['sha256']=token('new actual global font size')
        raw2=game.read_text().replace('18px sans-serif','20px sans-serif');game.write_text(raw2,encoding='utf8')
        full=go('global-font',none,expected=6);go('final-export',full,event='export',expected=6)
        m['states']['settings']['expect']['screen']='Home'
        go('wrong-visible-state',full,expected=2,wrong=True)
        results['fixture']='3 player routes x 2 actual Chromium viewport sizes; isolated; not production or device QA'
    return results
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--browser',required=True,type=Path)
    print(json.dumps(smoke(p.parse_args().browser),indent=2))
