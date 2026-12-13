"""Draws the website's pictures into web/: the app icons and the link-preview image. All original (no real card art:
the preview shows Noctara). Run again only when the look should change:  py tests/webassets.py
    py tests/webassets.py pictures    only the screenshots (the link preview and the home page's three), not the icons
The screenshots are of the page as a new visitor sees it: in the default look. Each is saved in 256 dithered colours:
the default look's paper grain made full-colour ones twice as heavy, and a link preview over about 300 KB is skipped
by some chat apps.
"""
import asyncio, sys
from pathlib import Path
from playwright.async_api import async_playwright
from helpers import Ctx, launch, reveal_all

WEB = Path(__file__).resolve().parent.parent / 'web'
# the icon: a tilted booster card in the brand's orange on the app's dark background; pad = the card's share of the tile
ICON = '''<body style="margin:0;background:#151a27"><div style="width:100vw;height:100vh;display:grid;place-items:center;
  background:radial-gradient(circle at 50%% 30%%,#2a3350,#151a27 70%%)">
  <div style="width:%(w)dvw;aspect-ratio:5/7;border-radius:9%%/6.4%%;transform:rotate(-9deg);position:relative;
    background:linear-gradient(150deg,#ffb347,#ff6a3d 55%%,#c2371f);box-shadow:0 4vw 9vw rgba(0,0,0,.55),inset 0 0 0 1.6vw rgba(255,255,255,.28)">
    <div style="position:absolute;inset:27%% 21%%;background:#fff5d6;
      clip-path:polygon(50%% 0,60%% 40%%,100%% 50%%,60%% 60%%,50%% 100%%,40%% 60%%,0 50%%,40%% 40%%)"></div>
  </div></div></body>'''


def shrink(path):
    """A screenshot in 256 colours, dithered so the cards' soft gradients don't band. About 40% of the size."""
    from PIL import Image
    im = Image.open(path).convert('RGB')
    im.quantize(palette=im.quantize(256, method=Image.Quantize.MEDIANCUT), dither=Image.Dither.FLOYDSTEINBERG).save(path, optimize=True)


async def main():
    WEB.mkdir(exist_ok=True)
    async with async_playwright() as pw:
        b = await launch(pw)
        icons = (('icon-180', 180, 50), ('icon-192', 192, 50), ('icon-512', 512, 50), ('icon-maskable-512', 512, 38))
        for name, size, w in () if 'pictures' in sys.argv else icons:
            p = await b.new_page(viewport={'width': size, 'height': size})
            await p.set_content(ICON % {'w': w}); await p.screenshot(path=str(WEB / f'{name}.png')); await p.close()
        async with Ctx(b, viewport={'width': 1200, 'height': 630}) as x:
            await x.go(); p = x.p
            await p.click('#pack', force=True); await p.wait_for_selector('.slot'); await reveal_all(p); await p.wait_for_timeout(900)
            await p.evaluate('document.querySelector("#summary").remove(); document.querySelectorAll("#ctoast").forEach(t => t.remove()); scrollTo(0, 0)')
            await p.screenshot(path=str(WEB / 'preview.png')); shrink(WEB / 'preview.png')
        # the landing page's pictures (index.html): the pack, the binder, and a pack on a phone
        own = '''localStorage.setItem("bps.col", JSON.stringify({"orig:gloam": Object.fromEntries(
            Array.from({length: 250}, (_, i) => i + 1).filter(i => i * 7919 % 10 < 7).map(i => ["o" + i, 1 + i % 3]))}))'''
        async with Ctx(b, viewport={'width': 1200, 'height': 760}) as x:
            await x.go(own); p = x.p
            await p.wait_for_timeout(600); await p.screenshot(path=str(WEB / 'shot-pack.png')); shrink(WEB / 'shot-pack.png')
            await p.click('[data-tab=binder]'); await p.wait_for_selector('#bgrid'); await p.wait_for_timeout(900)
            await p.screenshot(path=str(WEB / 'shot-binder.png')); shrink(WEB / 'shot-binder.png')
        async with Ctx(b, viewport={'width': 390, 'height': 780}, device_scale_factor=2, has_touch=True, is_mobile=True) as x:
            await x.go(); p = x.p
            await p.click('#pack', force=True); await p.wait_for_selector('.slot'); await reveal_all(p); await p.wait_for_timeout(900)
            await p.evaluate('document.querySelectorAll("#ctoast").forEach(t => t.remove()); scrollTo(0, 0)')
            await p.screenshot(path=str(WEB / 'shot-phone.png')); shrink(WEB / 'shot-phone.png')
        await b.close()
    for f in sorted(WEB.glob('*.png')): print(f.name, f.stat().st_size // 1024, 'KB')

asyncio.run(main())
