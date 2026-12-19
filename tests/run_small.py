import asyncio
from playwright.async_api import async_playwright
STUB=open('/tmp/trk/stub_small.js').read()
async def trial(b, mode, url):
    ctx = await b.new_context(viewport={'width':640,'height':360}, permissions=['camera'])
    pg = await ctx.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.route('**/*mediapipe*/**', lambda r: r.abort())
    await pg.route('**/tfjs@*/**', lambda r: r.fulfill(body='', content_type='text/javascript'))
    await pg.route('**/coco-ssd@*/**', lambda r: r.fulfill(body=STUB, content_type='text/javascript'))
    await pg.goto(url)
    await pg.click('#startBtn'); await pg.wait_for_selector('#shutter', state='visible', timeout=15000)
    for i in range(2): await pg.click('#shutter'); await pg.wait_for_selector('#shutter:not(.busy)')
    print('   snap:', await pg.evaluate("JSON.stringify(state.areas.map(a=>[a.n,a.lm.length])) + ' cands ' + JSON.stringify(candidates.map(c=>c.cls))"), (await pg.evaluate('document.body.innerText')).replace('\n',' / ')[:300])
    print('   cands:', await pg.evaluate("JSON.stringify(candidates.map(c=>[c.area,c.cls,c.label,(c.bbox||[]).map(Math.round),+c.score.toFixed(2)]))"))
    await pg.click('#manual', timeout=5000); await pg.wait_for_selector('#goCase'); await pg.click('#goCase')
    lm = await pg.evaluate('state.cast.mug.cls + " @ " + JSON.stringify(state.cast.mug.bbox||state.cast.mug.box||null)')
    await pg.evaluate(f"orbFind = () => false; window.__mode = '{mode}'; state.step = CASE.steps.findIndex(s => s.prop === 'mug'); save(); startStep();")
    found_at = None
    for i in range(40):
        await pg.wait_for_timeout(250)
        if await pg.evaluate('typeof seen === "function" && (seen("mug") || state.step !== CASE.steps.findIndex(s => s.prop === "mug"))'): found_at = (i+1)*.25; break
    held = 0
    if found_at:
        for i in range(40):
            await pg.wait_for_timeout(250)
            held += await pg.evaluate('flow.mug.on ? 1 : 0')
    r0 = held
    r = await pg.evaluate('({ found: track.mug.hits > 0 || flow.mug.on, locked: flow.mug.on, hits: track.mug.hits, zoom: (typeof devView!=="undefined" && devView.zoom) ? devView.zoom.join(",") : "none" })')
    r['at'] = found_at; r['held'] = r0
    print('   direct:', await pg.evaluate('(async()=>{if(typeof detectZoomed!=="function")return "n/a";const W=video.videoWidth,H=video.videoHeight; const r=[W*.25,H*.25,W*.5,H*.5].map(Math.round); const z=await detectZoomed(detCan||video, r); return JSON.stringify({W,H,zc:[zoomCan.width,zoomCan.height],z})})()'))
    print('   probe:', await pg.evaluate('JSON.stringify({preds:(devView.predsAll||[]).map(p=>p.class+":"+p.score.toFixed(2)+(p.zoomed?"z":"")), near:track.mug.near, heat, area:devView.area && [devView.area.seen,devView.area.total,devView.area.ok], snapH:!!state.cast.mug.hist, sim:+bestSim(state.cast.mug, fingerprint(detCan||video,[270,140,40,50])).toFixed(2), cast:{cls:state.cast.mug.cls, manual:state.cast.mug.manual, area:state.cast.mug.area}, step:curStep()})'))
    await ctx.close()
    return lm, r, errs
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream','--use-file-for-fake-video-capture=/tmp/trk/scene.y4m'])
        for name, url in [('before', 'http://localhost:8766/index.html'), ('after ', 'http://localhost:8765/index.html')]:
            lm, r, errs = await trial(b, 'hunt', url)
            print(f"{name}: mug hidden in {lm} | found: {r['found']} (seen after {r['at']}s, locked {r['locked']}, hits {r['hits']}) | stayed locked {r['held']}/40 checks over 10s | last zoom {r['zoom']} {errs or ''}")
        await b.close()
asyncio.run(main())
