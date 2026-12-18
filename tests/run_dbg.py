import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html?debug=1'); await pg.wait_for_timeout(500)
        print("global dbg seen by MediaPipe:", await pg.evaluate("typeof dbg"), "| dev view object:", await pg.evaluate("typeof devView"), "| errors", errs)
        await b.close()
asyncio.run(main())
