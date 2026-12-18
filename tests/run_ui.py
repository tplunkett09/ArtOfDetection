import asyncio, sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for vw in [(390,844),(844,390)]:
            pg = await b.new_page(viewport={'width':vw[0],'height':vw[1]})
            errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.route('**/cdn.jsdelivr.net/**', lambda r: r.abort())
            await pg.goto('file:///home/claude/artofdetection/index.html')
            await pg.evaluate("localStorage.clear()"); await pg.reload()
            await pg.click('#practiceBtn'); await pg.wait_for_timeout(1500)
            tag=f'{vw[0]}x{vw[1]}'
            await pg.screenshot(path=f'/tmp/{tag}_1open.png')
            print(tag,'open: lead visible', await pg.is_visible('#lead'), '| i button', await pg.is_visible('#infoBtn'))
            await pg.wait_for_timeout(5500)
            print(tag,'after 7s: lead visible', await pg.is_visible('#lead'), '| i button', await pg.is_visible('#infoBtn'))
            await pg.screenshot(path=f'/tmp/{tag}_2folded.png')
            await pg.click('#infoBtn'); await pg.wait_for_timeout(300)
            print(tag,'tap i: lead visible', await pg.is_visible('#lead'))
            await pg.click('#lead'); await pg.wait_for_timeout(700)
            print(tag,'tap box: folded', await pg.is_visible('#infoBtn'))
            # snap two, start the case
            for i in range(2):
                await pg.wait_for_selector('#shutter:not(.busy)', state='visible'); await pg.click('#shutter'); await pg.wait_for_timeout(1300)
            await pg.click('#manual'); await pg.wait_for_selector('#goCase')
            await pg.click('#sheetX'); await pg.wait_for_timeout(600)
            print(tag,'✕ on intro -> sheet closed', not await pg.is_visible('#sheetWrap.on'), '| lead:', (await pg.inner_text('#leadKicker')))
            await pg.click('#nbBtn'); await pg.wait_for_timeout(300)
            await pg.mouse.click(vw[0]//2, 8); await pg.wait_for_timeout(300)
            print(tag,'backdrop tap closes notebook', not await pg.is_visible('#sheetWrap.on'))
            await pg.click('#menuBtn'); await pg.wait_for_timeout(300)
            await pg.screenshot(path=f'/tmp/{tag}_3menu.png')
            await pg.click('#sheet >> text=Start the case over'); await pg.wait_for_timeout(300)
            await pg.screenshot(path=f'/tmp/{tag}_4confirm.png')
            await pg.click('text=Yes, start over'); await pg.wait_for_timeout(1200)
            print(tag,'after restart: title screen', await pg.is_visible('#startBtn'), '| areas', await pg.evaluate("JSON.parse(localStorage.getItem('aod-case001-v4')||'{}').areas?.length||0"), '| errors', errs)
            await pg.close()
        await b.close()
asyncio.run(main())
