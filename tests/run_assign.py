import asyncio, json
from playwright.async_api import async_playwright
CASES = {
 'office: monitor + chair + bottle': [('tv',0),('chair',0),('bottle',1)],
 'office: monitor + 2 chairs + bottle + plant': [('tv',0),('chair',0),('chair',1),('bottle',1),('potted plant',1)],
 'office: monitor + chair + bottle + cup': [('tv',0),('chair',0),('bottle',1),('cup',1)],
 'living room: tv + couch + cup + plant': [('tv',0),('couch',0),('cup',1),('potted plant',1)],
 'only chairs + tv': [('tv',0),('chair',0),('chair',1)],
 'YOUR DESK (yolov8s)': [('laptop',0),('chair',0),('cup',0),('dining table',0),('book',0),('chair',0)],
 'YOUR DESK (tumbler missed)': [('laptop',0),('chair',0),('dining table',0),('book',0)],
 'YOUR DESK + auto spots': [('laptop',0),('chair',0),('spot',0),('spot',0),('spot',0)],
 'bare room, only spots': [('spot',0),('spot',0),('spot',1),('spot',1)],
}
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page()
        await pg.route('**/cdn.jsdelivr.net/**', lambda r: r.abort())
        await pg.goto('http://localhost:8765/index.html')
        for name, items in CASES.items():
            res = await pg.evaluate('''(items) => { candidates = items.map(([c,a],i) => ({ area:a, cls:c, label: c === 'spot' ? 'on your desk, spot ' + i : LABEL[c], score: c === 'spot' ? .6 : .9 - i*.01, img:null, hist:null, feat:null, bbox:[i*100, 0, 80, 80] }));
               const r = assign(true); return { ok: !!r, cast: r ? Object.fromEntries(Object.entries(r).map(([k,v]) => [k, v.cls])) : null, missing }; }''', items)
            print(f"{name:45s} ->", res['cast'] if res['ok'] else 'NOT ENOUGH, still need: ' + '; '.join(res['missing']))
        await b.close()
asyncio.run(main())
