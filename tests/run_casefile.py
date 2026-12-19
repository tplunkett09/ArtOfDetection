import asyncio
from playwright.async_api import async_playwright
U='http://localhost:8765/'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,has_touch=True)
        pg=await ctx.new_page(); errs=[]; pg.on('pageerror',lambda e: errs.append(str(e))); pg.on('console',lambda m: errs.append(m.text) if m.type=='error' and 'fonts' not in m.text else None)
        await pg.goto(U+'index.html'); await pg.wait_for_timeout(400)
        await pg.screenshot(path='/tmp/00_title.png')
        await pg.click('#caseFileBtn'); await pg.wait_for_selector('#intro:not([hidden])')
        await pg.screenshot(path='/tmp/01_intro.png')
        for i in range(3): await pg.click('#inext')
        await pg.screenshot(path='/tmp/02_desk.png')
        async def tap_line(sel, text=None):
            el = pg.locator(sel).filter(has_text=text) if text else pg.locator(sel)
            await el.first.click(); await pg.wait_for_timeout(150)
        # envelope 1
        for x in 'abcd':
            await pg.goto(U+'casefile.html#ex-'+x); await pg.wait_for_timeout(250)
        await pg.goto(U+'casefile.html#ex-c'); await pg.wait_for_timeout(300)
        await pg.screenshot(path='/tmp/03_exC.png', full_page=False)
        await tap_line('#ex-c .paper p','Most of the broken glass')
        await tap_line('#ex-c .paper p','M4RC')
        await pg.goto(U+'casefile.html#desk'); await pg.wait_for_timeout(300)
        await pg.click('#envs .opts button:has-text("Tall")') if False else None
        await pg.click('#envs .opts [data-a="x1"]'); await pg.wait_for_timeout(200)
        print('wrong seal msg:', await pg.inner_text('#envs .sealmsg'))
        await pg.screenshot(path='/tmp/04_seal.png')
        await pg.click('#envs .opts [data-a="ok"]'); await pg.wait_for_timeout(1200)
        print('after seal 2 at:', pg.url.split('#')[-1])
        # E: lipstick
        await pg.click('#lab-e [data-sw="coral"]'); print('coral:', await pg.inner_text('#lab-e .labmsg'))
        await pg.click('#lab-e [data-sw="fox"]'); await pg.wait_for_timeout(300); print('fox:', await pg.inner_text('#lab-e .labmsg'), '| napkin shown:', await pg.is_visible('#rv-e .hand'))
        await pg.screenshot(path='/tmp/05_exE.png')
        await tap_line('#rv-e p','Midnight cake')
        # F: lights
        await pg.goto(U+'casefile.html#ex-f'); await pg.wait_for_timeout(300)
        await pg.locator('#lightsbtn').scroll_into_view_if_needed(); await pg.wait_for_timeout(200)
        bb=await pg.locator('#lightsbtn').bounding_box()
        await pg.mouse.move(bb['x']+20,bb['y']+20); await pg.mouse.down(); await pg.wait_for_timeout(300); await pg.mouse.up(); await pg.wait_for_timeout(100)
        print('short press msg:', await pg.inner_text('#lab-f .labmsg'), '| dark:', await pg.is_visible('#darkroom'))
        await pg.mouse.down(); await pg.wait_for_timeout(1100); await pg.mouse.up(); await pg.wait_for_timeout(4500)
        print('long press dark:', await pg.is_visible('#darkroom'))
        await pg.screenshot(path='/tmp/06_ink.png')
        await pg.click('#lightson'); await pg.wait_for_timeout(300)
        print('transcript shown:', await pg.is_visible('#rv-f table'))
        await tap_line('#rv-f tbody tr','12:10'); await tap_line('#rv-f tbody tr','Finch')
        await pg.screenshot(path='/tmp/07_exF.png')
        await pg.goto(U+'casefile.html#ex-g'); await pg.wait_for_timeout(300)
        await tap_line('#ex-g tbody tr','11:42'); await tap_line('#ex-g tbody tr','Finch')
        await pg.goto(U+'casefile.html#desk'); await pg.wait_for_timeout(300)
        await pg.click('#envs .opts [data-a="ok"]'); await pg.wait_for_timeout(1200)
        # H: controller
        await pg.goto(U+'casefile.html#ex-h'); await pg.wait_for_timeout(300)
        await pg.locator('#coverbtn').scroll_into_view_if_needed()
        bb=await pg.locator('#coverbtn').bounding_box()
        await pg.mouse.move(bb['x']+20,bb['y']+20); await pg.mouse.down(); await pg.wait_for_timeout(900)
        await pg.screenshot(path='/tmp/08_covering.png')
        await pg.wait_for_timeout(1100); await pg.mouse.up(); await pg.wait_for_timeout(1300)
        await pg.locator('#padbox').scroll_into_view_if_needed()
        await pg.screenshot(path='/tmp/09_exH.png')
        print('controller log shown:', await pg.is_visible('#rv-h table'))
        await tap_line('#rv-h tbody tr','12:31')
        for x in 'ijk':
            await pg.goto(U+'casefile.html#ex-'+x); await pg.wait_for_timeout(250)
        await pg.goto(U+'casefile.html#ex-i'); await pg.wait_for_timeout(200); await tap_line('#ex-i tbody tr','worth way more')
        await pg.goto(U+'casefile.html#ex-j'); await pg.wait_for_timeout(200); await tap_line('#ex-j tbody tr','Walter')
        await pg.goto(U+'casefile.html#ex-k'); await pg.wait_for_timeout(300)
        await pg.screenshot(path='/tmp/10_exK.png')
        # notebook timeline
        await pg.goto(U+'casefile.html#notes'); await pg.wait_for_timeout(300)
        await pg.click('[data-npane="tl"]'); await pg.wait_for_timeout(300)
        await pg.screenshot(path='/tmp/11_timeline.png')
        # partner
        await pg.goto(U+'casefile.html#partner'); await pg.wait_for_timeout(300)
        await pg.evaluate("document.querySelector('[data-mode=easy]').click()")
        for q in ['Where should I start?','what is a pawn shop','I think it was marcus, his controller stopped at 11:42']:
            await pg.fill('#pin', q); await pg.click('#pform button'); await pg.wait_for_timeout(800)
        await pg.screenshot(path='/tmp/12_sam.png')
        print('sam last:', (await pg.locator('.msg.sam').last.inner_text())[:120])
        # wrong accusation: the burglar
        await pg.goto(U+'casefile.html#accuse'); await pg.wait_for_timeout(300)
        await pg.select_option('#who','burglar'); await pg.click('#check'); await pg.wait_for_timeout(200)
        print('burglar:', await pg.inner_text('#result'))
        # right accusation with proof
        await pg.select_option('#who','marcus'); await pg.wait_for_timeout(200)
        print('slots:', await pg.evaluate("[...document.querySelectorAll('.proofbtn')].map(b=>b.id)"))
        print('notes:', (await pg.evaluate("localStorage.getItem('aod-casefile-001-notes')")).replace('\n',' / ')[:900])
        async def pick(slot, text):
            await pg.click(f'#bp-{slot}'); await pg.wait_for_timeout(150)
            await pg.locator('#pslist .pitem').filter(has_text=text).first.click(); await pg.wait_for_timeout(150)
        await pick('against','12:31'); await pick('c-delia','Midnight cake'); await pick('c-finch','H. Finch'); await pick('c-walter','Walter')
        await pg.screenshot(path='/tmp/13_accuse.png')
        await pg.click('#check'); await pg.wait_for_timeout(500)
        print('verdict:', (await pg.inner_text('#result')).replace('\n',' | ')[:400])
        await pg.screenshot(path='/tmp/14_verdict.png', full_page=True)
        print('notes:', (await pg.evaluate("localStorage.getItem('aod-casefile-001-notes')")).replace('\n',' / ')[:600])
        print('errors:', errs)
        # landscape/desktop look
        p2=await b.new_page(viewport={'width':1280,'height':800}); await p2.goto(U+'casefile.html#ex-f'); await p2.wait_for_timeout(500); await p2.screenshot(path='/tmp/15_desktop.png')
        await b.close()
asyncio.run(main())
