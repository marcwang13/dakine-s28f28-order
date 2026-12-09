import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1840,'height':1200})
        await pg.goto('file://'+__import__('os').path.abspath('dakine_tree.html')+'')
        await pg.evaluate("document.querySelectorAll('img').forEach(i=>i.loading='eager')")
        await pg.wait_for_timeout(1500)
        await pg.emulate_media(media='print')
        h=await pg.evaluate('document.documentElement.scrollHeight')
        await pg.pdf(path='DAKINE_S28F28_系列樹狀圖.pdf',width='1840px',height=f'{h+40}px',print_background=True)
        await pg.set_viewport_size({'width':1840,'height':h}); 
        await pg.screenshot(path='full.png',full_page=True)
        await pg.locator('section.map').screenshot(path='map.png')
        print(h); await b.close()
asyncio.run(main())
