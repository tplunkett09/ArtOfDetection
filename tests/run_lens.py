import asyncio, sys
from playwright.async_api import async_playwright
STUB=open('/tmp/trk/stub_lm.js').read()
async def case(b, name, model_route, ua=None):
    ctx = await b.new_context(viewport={'width':390,'height':844}, user_agent=ua) if ua else await b.new_context(viewport={'width':390,'height':844})
    pg = await ctx.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
    reqs=[]; pg.on('request', lambda r: reqs.append(r.url) if ('mediapipe' in r.url) else None)
    await pg.route('**/cdn.jsdelivr.net/npm/@mediapipe/**', lambda r: r.abort())
    await pg.route('**/tfjs@*/**', lambda r: r.fulfill(body='', content_type='text/javascript'))
    await pg.route('**/coco-ssd@*/**', lambda r: r.fulfill(body=STUB, content_type='text/javascript'))
    await pg.route('**/storage.googleapis.com/**', model_route)
    await pg.goto('http://localhost:8765/index.html'); await pg.evaluate('localStorage.clear()'); await pg.reload()
    t=asyncio.get_event_loop().time()
    await pg.click('#startBtn')
    for i in range(12):
        await pg.wait_for_timeout(5000)
        if not await pg.is_visible('#loading'): break
        print('   t=%ds' % (5*i+5), (await pg.inner_text('#loadMsg'))[:100].replace('\n',' '))
    await pg.wait_for_selector('#loading', state='hidden', timeout=1000)
    dt=asyncio.get_event_loop().time()-t
    info = await pg.evaluate('({name:detInfo.name, better:detInfo.better, problems:detInfo.problems, ios:IOS})')
    local = [u.split('/')[-1] for u in reqs if 'localhost' in u]
    print(f'{name}: loaded in {dt:.1f}s | {info} | built-in files fetched: {local}')
    await pg.click('#menuBtn'); await pg.wait_for_timeout(300)
    await pg.screenshot(path=f'/tmp/lens_{name}.png')
    print('   menu text:', (await pg.inner_text('#sheet')).split("Detective's lens")[-1].split('Title')[0].replace('\n',' / ')[:300], '| errors', errs)
    cached = await pg.evaluate("(async()=>{const c=await caches.open('aod-models-v1');return (await c.keys()).length})()")
    print('   models kept on phone after failure:', cached)
    await ctx.close()
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream','--use-file-for-fake-video-capture=/tmp/trk/scene.y4m'])
        await case(b, 'blocked', lambda r: r.abort())
        await case(b, 'junkmodel', lambda r: r.fulfill(body=b'\x00'*5000, content_type='application/octet-stream', headers={'access-control-allow-origin':'*'}))
        await case(b, 'iphone_junk', lambda r: r.fulfill(body=b'\x00'*5000, content_type='application/octet-stream', headers={'access-control-allow-origin':'*'}),
                   ua='Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Mobile/15E148 Safari/604.1')
        await b.close()
asyncio.run(main())
