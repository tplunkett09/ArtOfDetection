import asyncio
from playwright.async_api import async_playwright
STUB=open('/tmp/trk/stub.js').read().replace("if(ratio>0.88) out.push","if(ratio>0.88 && !window.__noTV) out.push")
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream','--use-file-for-fake-video-capture=/tmp/trk/scene.y4m'])
        ctx = await b.new_context(viewport={'width':640,'height':360}, permissions=['camera'])
        pg = await ctx.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('console', lambda m: errs.append('console:'+m.text) if m.type=='error' else None)
        await pg.route('**/*mediapipe*/**', lambda r: r.abort())
        await pg.route('**/tfjs@*/**', lambda r: r.fulfill(body='', content_type='text/javascript'))
        await pg.route('**/coco-ssd@*/**', lambda r: r.fulfill(body=STUB, content_type='text/javascript'))
        await pg.goto('http://localhost:8765/index.html')
        await pg.click('#startBtn'); await pg.wait_for_selector('#shutter', state='visible', timeout=15000)
        # snap only while the TV is head-on (first 3s of each 8s loop)
        snaps=0
        while snaps<2:
            t=await pg.evaluate('document.getElementById("video").currentTime % 8')
            if 0.3<t<2.5:
                await pg.click('#shutter'); await pg.wait_for_selector('#shutter:not(.busy)'); snaps+=1
            await pg.wait_for_timeout(150)
        print('features saved per item:', await pg.evaluate('candidates.map(c=>c.cls+":"+(c.feat?c.feat.map(s=>s.p.length/2).join("/"):"none"))'))
        await pg.click('#manual'); await pg.wait_for_selector('#goCase')
        print('window ->', await pg.evaluate('state.cast.window.cls'), 'feat scales:', await pg.evaluate('(state.cast.window.feat||[]).length'))
        await pg.evaluate('''window.__noTV=true; window.__locks=[]; const _o=orbFind;
          orbFind=function(pid){ if((window.__ratio||1)>0.85) return false; const r=_o(pid); if(r) window.__locks.push(+(window.__ratio||0).toFixed(2)); return r; }''')
        await pg.click('#goCase')
        rows=[]
        for k in range(45):
            await pg.wait_for_timeout(300)
            rows.append(await pg.evaluate('({on:flow.window.on, vis:document.getElementById("prop-window").classList.contains("on"), r:+(window.__ratio||0).toFixed(2)})'))
            await pg.screenshot(path=f'/tmp/trk/a{k:02d}.png')
        print('track:',''.join('#' if x['on'] else ('v' if x['vis'] else '.') for x in rows))
        print('angle:',''.join('s' if x['r']<.85 else '-' for x in rows))
        print('ORB locks at side-on ratios:', await pg.evaluate('window.__locks'))
        print('errors', errs[:5]); await b.close()
asyncio.run(main())
