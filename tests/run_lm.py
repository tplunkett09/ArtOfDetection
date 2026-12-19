import asyncio
from playwright.async_api import async_playwright
STUB=open('/tmp/trk/stub_lm.js').read()
async def trial(b, mode):
    ctx = await b.new_context(viewport={'width':640,'height':360}, permissions=['camera'])
    pg = await ctx.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.route('**/*mediapipe*/**', lambda r: r.abort())
    await pg.route('**/tfjs@*/**', lambda r: r.fulfill(body='', content_type='text/javascript'))
    await pg.route('**/coco-ssd@*/**', lambda r: r.fulfill(body=STUB, content_type='text/javascript'))
    await pg.goto('http://localhost:8765/index.html')
    await pg.click('#startBtn'); await pg.wait_for_selector('#shutter', state='visible', timeout=15000)
    for i in range(2): await pg.click('#shutter'); await pg.wait_for_selector('#shutter:not(.busy)')
    await pg.click('#manual'); await pg.wait_for_selector('#goCase'); await pg.click('#goCase')
    lm = await pg.evaluate('state.areas[state.cast.mug.area].lm.map(l=>l.c).join(",")')
    await pg.evaluate("const c = state.cast.mug; c.views = []; c.hist = c.hist.map((v, i) => v*.3 + (i === 4 ? .7 : 0));")   # saved colours now mostly green: an 'angle change'
    await pg.evaluate(f"orbFind = () => false; window.__mode = '{mode}'; state.step = CASE.steps.findIndex(s => s.prop === 'mug'); save(); startStep();")
    await pg.wait_for_timeout(4000)
    r = await pg.evaluate('({ sim: +bestSim(state.cast.mug, fingerprint(video, [410*video.videoWidth/640, 40*video.videoHeight/360, 70*video.videoWidth/640, 85*video.videoHeight/360])).toFixed(2), found: track.mug.hits > 0 || flow.mug.on, area: devView.area ? devView.area.seen + "/" + devView.area.total + (devView.area.ok ? " ok" : "") : null, heat: +heat.toFixed(2) })')
    await ctx.close()
    return lm, r, errs
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream','--use-file-for-fake-video-capture=/tmp/trk/scene.y4m'])
        for mode, want in [('hunt', True), ('nolm', False), ('wrongside', False)]:
            lm, r, errs = await trial(b, mode)
            print(f"{mode:10s} landmarks saved [{lm}] | seen {r['area']} | instinct {r['heat']} | colour match {r['sim']} | cup accepted: {r['found']} {'✓' if r['found']==want else '✗ WRONG'} {errs or ''}")
        await b.close()
asyncio.run(main())
