import asyncio, sys, math, statistics as st
import numpy as np, cv2
from playwright.async_api import async_playwright
sys.path.insert(0,'/tmp/trk')
STUB=open('/tmp/trk/stub.js').read()
URL=sys.argv[1]
MODE=sys.argv[2] if len(sys.argv)>2 else 'coco'
# ground truth: same pose() as make_video.py
tw,th=220,130
def pose(t):
    t=t%8
    k=0 if t<3 else (t-3)/3 if t<6 else 1-(t-6)/2
    s=math.sin(k*math.pi/2); cx=320-90*s; cy=150; yaw=0.42*s; w=tw*(1-0.25*s); hl=th; hr=th*(1-yaw); x0=cx-w/2
    return np.float32([[x0,cy-hl/2],[x0+w,cy-hr/2],[x0+w,cy+hr/2],[x0,cy+hl/2]])
src=np.float32([[0,0],[tw,0],[tw,th],[0,th]])
inset=(.03,.04,.03,.06)
inner=np.float32([[tw*inset[0],th*inset[1]],[tw*(1-inset[2]),th*inset[1]],[tw*(1-inset[2]),th*(1-inset[3])],[tw*inset[0],th*(1-inset[3])]])
def truth(t):
    M=cv2.getPerspectiveTransform(src,pose(t)); return cv2.perspectiveTransform(inner[None],M)[0]
JS='''async () => { const out=[]; const t0=performance.now(); const v=document.getElementById('video'); window.__ev=[]; const _l=lockFlow,_q=lockFlowQuad,_n=nudgeFlow; lockFlow=function(){__ev.push(['det',v.currentTime%8]); return _l.apply(null,arguments)}; lockFlowQuad=function(){__ev.push(['orb',v.currentTime%8]); return _q.apply(null,arguments)}; nudgeFlow=function(){__ev.push(['nudge',v.currentTime%8]); return _n.apply(null,arguments)};
  while(performance.now()-t0<6000){ await new Promise(r=>requestAnimationFrame(r));
    const el=document.getElementById('prop-window'); const on=el.classList.contains('on');
    const F=flow.window;
    out.push({t:v.currentTime, on, q: on && track.window.quad ? track.window.quad.flat() : null, st:{n:F.n, fr:F.frames, orb:!!F.viaOrb, fail:F.fail||0, on:F.on, H:F.H?F.H.map(x=>+x.toFixed(4)):null}}); }
  return {out, ev:window.__ev}; }'''
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream','--use-file-for-fake-video-capture=/tmp/trk/scene.y4m'])
        ctx = await b.new_context(viewport={'width':640,'height':360}, permissions=['camera'])
        pg = await ctx.new_page()
        if MODE=='mp':
            await pg.route('**/storage.googleapis.com/**', lambda r: r.fulfill(body=b'\0\0\0\0TFL3'+b'\0'*200000, content_type='application/octet-stream', headers={'access-control-allow-origin':'*'}))
            await pg.route('**/*mediapipe*/vision_bundle.mjs', lambda r: r.fulfill(body=open('/tmp/trk/mp_stub.mjs').read(), content_type='text/javascript'))
        else:
            await pg.route('**/*mediapipe*/**', lambda r: r.abort())
        await pg.route('**/tfjs@*/**', lambda r: r.fulfill(body='', content_type='text/javascript'))
        await pg.route('**/coco-ssd@*/**', lambda r: r.fulfill(body=STUB, content_type='text/javascript'))
        await pg.goto(URL)
        await pg.click('#startBtn'); await pg.wait_for_selector('#shutter', state='visible', timeout=15000)
        for i in range(2):
            while not (0.3 < await pg.evaluate('document.getElementById("video").currentTime % 8') < 2.5): await pg.wait_for_timeout(100)
            await pg.click('#shutter'); await pg.wait_for_selector('#shutter:not(.busy)')
        print('detector:', await pg.evaluate('model && model.name'))
        await pg.click('#manual'); await pg.wait_for_selector('#goCase'); await pg.click('#goCase')
        await pg.wait_for_timeout(1500)
        while not (2.3 < await pg.evaluate('document.getElementById("video").currentTime % 8') < 2.6): await pg.wait_for_timeout(50)
        R = await pg.evaluate(JS); rows=R['out']; print('events:', [(e[0],round(e[1],1)) for e in R['ev']])
        errs=[]; vis=0
        for r in rows:
            if r['on'] and r['q']:
                vis+=1; T=truth(r['t']); Q=np.array(r['q']).reshape(4,2)
                errs.append(float(np.mean(np.linalg.norm(Q-T,axis=1))))
        line=[]
        for i in range(0,len(rows),12):
            chunk=[r for r in rows[i:i+12]]
            es=[float(np.mean(np.linalg.norm(np.array(r['q']).reshape(4,2)-truth(r['t']),axis=1))) for r in chunk if r['on'] and r['q']]
            line.append(f"{chunk[0]['t']%8:.1f}:{(round(max(es)) if es else '-')}")
        print(' '.join(line))
        bad=[r for r in rows if r['on'] and r['q'] and float(np.mean(np.linalg.norm(np.array(r['q']).reshape(4,2)-truth(r['t']),axis=1)))>40]
        if bad:
            i=rows.index(bad[0])
            for r in rows[max(0,i-6):i+4]:
                e=float(np.mean(np.linalg.norm(np.array(r['q']).reshape(4,2)-truth(r['t']),axis=1))) if r['q'] else None
                print(' t%.2f err %s st %s' % (r['t']%8, None if e is None else round(e), {k:v for k,v in r['st'].items() if k!='H'}), 'H', r['st']['H'][:6] if r['st']['H'] else None)
        errs.sort()
        pct=lambda a,p: round(a[int(len(a)*p)],1) if a else None
        print(f'visible {vis}/{len(rows)} frames | error px  median {pct(errs,.5)}  90th {pct(errs,.9)}  worst {pct(errs,.999)}  | frames >20px off: {sum(e>20 for e in errs)}')
        await b.close()
asyncio.run(main())
