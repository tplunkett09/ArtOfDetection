import asyncio, statistics as st
from playwright.async_api import async_playwright
STUB=open('/tmp/trk/stub.js').read()
JS='''async () => { const out=[]; const t0=performance.now(); window.__ev=[]; window.__why=[];
  const _l=lockFlow, _n=nudgeFlow, _q=lockFlowQuad, _lose=loseFlow;
  lockFlow=function(){ window.__ev.push('lock'); return _l.apply(null, arguments); };
  nudgeFlow=function(){ window.__ev.push('nudge'); return _n.apply(null, arguments); };
  lockFlowQuad=function(){ window.__ev.push('orblock'); return _q.apply(null, arguments); };
  loseFlow=function(){ window.__ev.push('lost'); return _lose.apply(null, arguments); };
  const raw=[];
  while(performance.now()-t0<1500){ await new Promise(r=>requestAnimationFrame(r)); const q=track.window.quad; if(q) out.push(q.flat());
     if(flow.window.on && flow.window.baseRef) raw.push(flowQuad('window').flat()); }
  lockFlow=_l; nudgeFlow=_n; lockFlowQuad=_q; loseFlow=_lose;
  return {out, raw, ev:window.__ev}; }'''
import sys
URL=sys.argv[1]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream','--use-file-for-fake-video-capture=/tmp/trk/scene.y4m'])
        ctx = await b.new_context(viewport={'width':640,'height':360}, permissions=['camera'])
        pg = await ctx.new_page()
        await pg.route('**/*mediapipe*/**', lambda r: r.abort())
        await pg.route('**/tfjs@*/**', lambda r: r.fulfill(body='', content_type='text/javascript'))
        await pg.route('**/coco-ssd@*/**', lambda r: r.fulfill(body=STUB, content_type='text/javascript'))
        await pg.goto(URL)
        await pg.click('#startBtn'); await pg.wait_for_selector('#shutter', state='visible', timeout=15000)
        snaps=0
        while snaps<2:
            t=await pg.evaluate('document.getElementById("video").currentTime % 8')
            if 0.3<t<2.5: await pg.click('#shutter'); await pg.wait_for_selector('#shutter:not(.busy)'); snaps+=1
            await pg.wait_for_timeout(150)
        await pg.click('#manual'); await pg.wait_for_selector('#goCase'); await pg.click('#goCase')
        res=[]
        for cyc in range(3):
            while True:   # wait for the still, head-on part of the loop
                t=await pg.evaluate('document.getElementById("video").currentTime % 8')
                if 0.6<t<1.0: break
                await pg.wait_for_timeout(50)
            r=await pg.evaluate(JS); qs=r['out']; raw=r['raw']
            def shake(Q):
                if len(Q)<6: return None
                v=[abs(Q[t][i]-2*Q[t-1][i]+Q[t-2][i]) for t in range(2,len(Q)) for i in range(8)]
                return round(sum(v)/len(v),3)
            res.append((shake(qs), r['ev']))
        print('shake (px per frame, lower is steadier):', res)
        await b.close()
asyncio.run(main())
