import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        try:
            b=await p.webkit.launch()
            for rm in('no-preference','reduce'):
                d=dict(p.devices['iPhone 13']);c=await b.new_context(**d,reduced_motion=rm);g=await c.new_page();er=[];g.on('pageerror',lambda e:er.append(str(e)))
                await g.goto('http://localhost:8124/?lang=zh');await g.wait_for_timeout(4000)
                print(rm,await g.evaluate("({t:vd.currentTime,p:vd.paused,w:document.documentElement.scrollWidth,h:document.querySelector('h1').textContent})"),er)
                await g.screenshot(path=f'ip-{rm}.png')
            await b.close()
        except Exception as e: print('WK',str(e)[:600])
asyncio.run(main())
