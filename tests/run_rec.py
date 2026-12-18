import asyncio, os
from playwright.async_api import async_playwright
STUB=open('/tmp/trk/stub.js').read()
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream','--use-file-for-fake-video-capture=/tmp/trk/scene.y4m'])
        ctx = await b.new_context(viewport={'width':640,'height':360}, permissions=['camera'], accept_downloads=True)
        pg = await ctx.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.route('**/*mediapipe*/**', lambda r: r.abort())
        await pg.route('**/tfjs@*/**', lambda r: r.fulfill(body='', content_type='text/javascript'))
        await pg.route('**/coco-ssd@*/**', lambda r: r.fulfill(body=STUB, content_type='text/javascript'))
        await pg.goto('http://localhost:8765/index.html?debug=1')
        await pg.click('#startBtn'); await pg.wait_for_selector('#shutter', state='visible', timeout=15000)
        for i in range(2):
            while not (0.3 < await pg.evaluate('document.getElementById("video").currentTime % 8') < 2.5): await pg.wait_for_timeout(100)
            await pg.click('#shutter'); await pg.wait_for_selector('#shutter:not(.busy)')
        await pg.click('#manual'); await pg.wait_for_selector('#goCase'); await pg.click('#goCase')
        await pg.click('#recBtn'); await pg.wait_for_timeout(5000)
        await pg.screenshot(path='/tmp/trk/debug_view.png')
        await pg.click('#recBtn'); await pg.wait_for_selector('#dlRec', timeout=10000)
        downloads=[]
        pg.on('download', lambda d: downloads.append(d))
        await pg.click('#dlRec'); await pg.wait_for_timeout(1500)
        paths=[]
        for d in downloads:
            fp='/tmp/trk/'+d.suggested_filename; await d.save_as(fp); paths.append(fp)
        print('recorded files:', [(os.path.basename(x), os.path.getsize(x)) for x in paths])
        import json; js=[x for x in paths if x.endswith('.json')][0]; S=json.load(open(js))
        print('session json: log frames', len(S['log']), '| events', [e['msg'] for e in S['events']][:4], '| detector', S['detector'])
        await ctx.close()
        # ---- replay in a fresh page with no camera
        ctx2 = await b.new_context(viewport={'width':640,'height':360})
        pg2 = await ctx2.new_page(); pg2.on('pageerror', lambda e: errs.append('replay:'+str(e)))
        await pg2.route('**/*mediapipe*/**', lambda r: r.abort())
        await pg2.route('**/tfjs@*/**', lambda r: r.fulfill(body='', content_type='text/javascript'))
        await pg2.route('**/coco-ssd@*/**', lambda r: r.fulfill(body=STUB, content_type='text/javascript'))
        await pg2.goto('http://localhost:8765/index.html?replay=1&debug=1')
        await pg2.set_input_files('#replayFiles', paths)
        await pg2.click('#replayGo')
        locked=False
        for k in range(40):
            await pg2.wait_for_timeout(250)
            if await pg2.evaluate('flow.window.on || document.getElementById("prop-window").classList.contains("on")'): locked=True; break
        await pg2.wait_for_timeout(800); await pg2.screenshot(path='/tmp/trk/replay_view.png')
        print('replay: phase', await pg2.evaluate('phase'), '| window found & tracked:', locked)
        print('errors', errs); await b.close()
asyncio.run(main())
