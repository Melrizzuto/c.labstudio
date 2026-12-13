"""Rifà solo n_hover: si torna in cima, il cursore passa sopra sei latte e ognuna si apre."""
import asyncio, os, glob
from playwright.async_api import async_playwright
OUT = '/home/claude/amarelli/ep/dopo3'; W, H = 1280, 720
CUR = """const c=document.createElement('div');c.id='fakecur';c.style.cssText='position:fixed;left:0;top:0;width:28px;height:34px;z-index:99999;pointer-events:none;transform:translate(-200px,-200px)';
c.innerHTML='<svg width="28" height="34" viewBox="0 0 28 34"><path d="M2 2 L2 27 L8.5 21 L13 31 L17.5 29 L13 19.5 L22 19.5 Z" fill="#fff" stroke="#111" stroke-width="2.2" stroke-linejoin="round"/></svg>';
document.body.appendChild(c);addEventListener('mousemove',e=>{c.style.transform=`translate(${e.clientX-2}px,${e.clientY-2}px)`},true);"""
def sm(t): return t * t * (3 - 2 * t)
async def main():
    for f in glob.glob(OUT + '/n_hover_*.jpg') + glob.glob(OUT + '/n_reveal_*.jpg'): os.remove(f)
    n = 0; nr = 0
    async def shot():
        nonlocal n; await pg.screenshot(path=f'{OUT}/n_hover_{n:04d}.jpg', type='jpeg', quality=88); n += 1
    async def rshot():
        nonlocal nr; await pg.screenshot(path=f'{OUT}/n_reveal_{nr:04d}.jpg', type='jpeg', quality=88); nr += 1
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': W, 'height': H})
        await pg.goto('file:///home/claude/amarelli/v13/index.html'); await pg.wait_for_timeout(800)
        await pg.evaluate("document.documentElement.style.scrollBehavior='auto'")
        await pg.mouse.move(W - 30, H - 30)
        await pg.click('#skip')
        for i in range(70):                                   # le latte arrivano, la pagina resta in cima
            await pg.evaluate('scrollTo(0,0)'); await pg.wait_for_timeout(28); await rshot()
        await pg.evaluate(CUR); await pg.mouse.move(W - 60, H - 40)
        x, y = W - 60, H - 40
        for name in ['Spezzatina', 'Black Label', 'Garantita Pura', 'Rombetti', 'Sassolini', 'Senatori']:
            bx = await pg.locator(f'.tl[data-n="{name}"]').bounding_box()
            tx, ty = bx['x'] + bx['width'] * 0.55, bx['y'] + bx['height'] * 0.55
            for i in range(1, 8):
                k = sm(i / 7); await pg.mouse.move(x + (tx - x) * k, y + (ty - y) * k); await pg.wait_for_timeout(16); await shot()
            x, y = tx, ty
            for i in range(13): await pg.wait_for_timeout(28); await shot()
        await b.close()
    print('fotogrammi', nr, n)
asyncio.run(main())
