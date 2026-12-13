"""Look lab: screenshots of one look (src/css/looks/<id>.css) in every main state of the app, mocked sources, seeded packs.

    py tests/looks.py zine                    every desktop state of the look "zine"
    py tests/looks.py zine pack stats         only those states
    py tests/looks.py zine --phone            the phone states (440 x 860)
    py tests/looks.py zine --all              desktop and phone
    py tests/looks.py classic pack            the app with no look, to compare
    py tests/looks.py --sheet                 one picture of every look's pack and cards screens (tests/shots/looks/sheet.png)

Desktop states: pack, dealt, cards, zoom, pile, open10live, open10, binder, stats, settings, keys, confirm, toast, pkmn, picker, god.
Phone states (saved with _phone): pack, pile, cards, open10, binder, stats, settings.
Saves tests/shots/looks/<id>/<state>.png and prints each path, then any page errors.

The page is a private build (tests/logs/looks/<id>.html) holding this one look only, so several looks can be worked on
at once without one's unfinished file breaking another's page.
"""
import asyncio, json, sys
from pathlib import Path
from playwright.async_api import async_playwright
import helpers
from helpers import Ctx, SHOTS, launch, game, reveal_all

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import build

OUTDIR = SHOTS / 'looks'
PHONE = dict(viewport={'width': 440, 'height': 860}, device_scale_factor=1, has_touch=True, is_mobile=True)
SET_LOOK = '''try { const p = JSON.parse(localStorage.getItem('bps.prefs') || '{}'); p.look = %s;
  localStorage.setItem('bps.prefs', JSON.stringify(p)) } catch (e) {}'''


def private_build(look):
    """The page with only this look's files in it (none for 'classic')."""
    keep = lambda n: not n.startswith('looks/') or n == 'looks/' + look
    css, js = list(build.CSS), list(build.JS)
    build.CSS[:] = [n for n in css if keep(n)]; build.JS[:] = [n for n in js if keep(n)]
    try: data = build.build()
    finally: build.CSS[:] = css; build.JS[:] = js
    out = ROOT / 'tests' / 'logs' / 'looks'; out.mkdir(parents=True, exist_ok=True)
    (out / f'{look}.html').write_bytes(data)
    return (out / f'{look}.html').resolve().as_uri()


class Scene:
    """One browser context walking through a few states; shot(name) saves a state if it was asked for."""
    def __init__(self, b, look, want, errors, phone=False, stack=False):
        self.b, self.look, self.want, self.errors, self.phone, self.stack = b, look, want, errors, phone, stack
    async def __aenter__(self):
        self.x = await Ctx(self.b, stack=self.stack, **(PHONE if self.phone else {})).__aenter__()
        if self.look != 'classic': await self.x.c.add_init_script(SET_LOOK % json.dumps(self.look))
        await self.x.go()
        await self.x.p.wait_for_timeout(500)
        return self
    async def __aexit__(self, *a):
        self.errors += [e for e in self.x.errors if 'ERR_FILE_NOT_FOUND' not in e]
        await self.x.__aexit__(*a)
    async def shot(self, name, full=False, el=None):
        key = name + ('_phone' if self.phone else '')
        if self.want and name not in self.want: return
        path = OUTDIR / self.look / f'{key}.png'; path.parent.mkdir(parents=True, exist_ok=True)
        if el: await self.x.p.locator(el).first.screenshot(path=str(path))
        else: await self.x.p.screenshot(path=str(path), full_page=full)
        print(path)


async def open10_done(p):
    await p.click('[data-act=open10]'); await p.wait_for_timeout(300); await p.keyboard.press('Space')
    await p.wait_for_function('window.__bps.st.bulkDone', timeout=30000); await p.wait_for_timeout(3200)


async def scene_pack(b, look, want, errors):          # pack, dealt, cards, zoom
    async with Scene(b, look, want, errors) as s:
        p = s.x.p
        await s.shot('pack')
        await p.click('[data-act=open]'); await p.wait_for_selector('.slot', timeout=15000); await p.wait_for_timeout(1400)
        await s.shot('dealt')
        await reveal_all(p); await p.wait_for_timeout(1200)
        await s.shot('cards', full=True)
        await p.locator('.slot.up').last.click(); await p.wait_for_selector('.zwrap'); await p.wait_for_timeout(600)
        await s.shot('zoom')


async def scene_pile(b, look, want, errors, phone=False):   # pile (one card at a time); on a phone also pack and cards
    async with Scene(b, look, want, errors, phone=phone, stack=True) as s:
        p = s.x.p
        if phone: await s.shot('pack')
        await p.click('[data-act=open]'); await p.wait_for_selector('.grid.stack .slot', timeout=15000); await p.wait_for_timeout(1500)
        for _ in range(5): await p.keyboard.press('Enter'); await p.wait_for_timeout(700)
        await p.wait_for_timeout(600)
        await s.shot('pile')
        if phone:
            await reveal_all(p); await p.wait_for_timeout(1200)
            await s.shot('cards', full=True)


async def scene_bulk(b, look, want, errors, phone=False):   # open10live, open10, binder, stats, settings, keys, confirm, toast
    async with Scene(b, look, want, errors, phone=phone) as s:
        p = s.x.p
        if not phone and (not want or 'open10live' in want):
            await p.click('[data-act=open10]'); await p.wait_for_selector('.brows', timeout=20000); await p.wait_for_timeout(2600)
            await s.shot('open10live')
            await p.keyboard.press('Space'); await p.wait_for_function('window.__bps.st.bulkDone', timeout=30000); await p.wait_for_timeout(3200)
        else:
            await open10_done(p)
        await s.shot('open10', full=True)
        await p.click('[data-tab=binder]'); await p.wait_for_timeout(700)
        await s.shot('binder')
        await p.click('[data-tab=stats]'); await p.wait_for_timeout(700)
        await s.shot('stats', full=True)
        await p.evaluate('window.scrollTo(0, 0)')
        await p.click('#setsbtn'); await p.wait_for_selector('#settings'); await p.wait_for_timeout(400)
        await s.shot('settings')
        if phone: return
        await p.keyboard.press('Escape'); await p.wait_for_timeout(200)
        await p.keyboard.press('?'); await p.wait_for_timeout(400)
        await s.shot('keys')
        await p.keyboard.press('Escape'); await p.wait_for_timeout(200)
        await p.click('[data-act=resetall]'); await p.wait_for_selector('.dlg'); await p.wait_for_timeout(300)
        await s.shot('confirm')
        await p.click('.dlg [data-r="1"]'); await p.wait_for_timeout(900)
        await s.shot('toast')


async def scene_game(b, look, want, errors):          # pkmn (another game's pack screen), picker
    async with Scene(b, look, want, errors) as s:
        p = s.x.p
        await game(p, 'pkmn'); await p.wait_for_timeout(900)
        await s.shot('pkmn')
        await p.click('#setbtn'); await p.wait_for_selector('.pki', timeout=15000); await p.wait_for_timeout(400)
        await s.shot('picker')


async def scene_god(b, look, want, errors):           # god (a god pack: the gold banner and mat, every card Epic or better)
    async with Scene(b, look, want, errors) as s:
        p = s.x.p
        await s.x.force({'god': 1})
        await p.click('[data-act=open]'); await p.wait_for_selector('.slot', timeout=20000); await p.wait_for_timeout(2600)
        await reveal_all(p); await p.wait_for_timeout(1500)
        await s.shot('god', full=True)


DESK = [({'pack', 'dealt', 'cards', 'zoom'}, scene_pack), ({'pile'}, scene_pile),
        ({'open10live', 'open10', 'binder', 'stats', 'settings', 'keys', 'confirm', 'toast'}, scene_bulk), ({'pkmn', 'picker'}, scene_game), ({'god'}, scene_god)]
PHONES = [({'pack', 'pile', 'cards'}, scene_pile), ({'open10', 'binder', 'stats', 'settings'}, scene_bulk)]


async def run(look, want, desk, phone):
    helpers.PAGE = private_build(look)
    errors = []
    async with async_playwright() as pw:
        b = await launch(pw)
        jobs = []
        if desk: jobs += [fn(b, look, want, errors) for states, fn in DESK if not want or states & want]
        if phone: jobs += [fn(b, look, want, errors, phone=True) for states, fn in PHONES if not want or states & want]
        res = await asyncio.gather(*jobs, return_exceptions=True)
        await b.close()
    for r in res:
        if isinstance(r, Exception): print('SCENE FAILED:', repr(r)[:400])
    if errors: print('page errors:', *sorted(set(errors)), sep='\n  ')


def sheet():
    """One picture: each look's pack screen and revealed cards side by side (shots that already exist)."""
    from PIL import Image, ImageDraw
    ids = ['classic'] + list(build.LOOKS)
    rows = []
    for i in ids:
        pics = [OUTDIR / i / n for n in ('pack.png', 'cards.png', 'stats.png')]
        if all(p.exists() for p in pics): rows.append((i, [Image.open(p).convert('RGB') for p in pics]))
    if not rows: print('no shots yet: run each look first'); return
    W, H, pad = 640, 450, 14
    out = Image.new('RGB', (pad + 3 * (W + pad), pad + len(rows) * (H + pad + 22)), '#1b1b1f')
    d = ImageDraw.Draw(out)
    for r, (name, ims) in enumerate(rows):
        y = pad + r * (H + pad + 22)
        d.text((pad, y), name, fill='#ffffff')
        for c, im in enumerate(ims):
            im = im.crop((0, 0, im.width, min(im.height, im.width * H // W))).resize((W, H))
            out.paste(im, (pad + c * (W + pad), y + 18))
    out.save(OUTDIR / 'sheet.png'); print(OUTDIR / 'sheet.png')


if __name__ == '__main__':
    args = sys.argv[1:]
    if not args or args[0] in ('-h', '--help'): print(__doc__); sys.exit()
    if '--sheet' in args: sheet(); sys.exit()
    flags = {a for a in args if a.startswith('--')}; args = [a for a in args if not a.startswith('--')]
    look, want = args[0], set(args[1:])
    if look != 'classic' and look not in build.LOOKS: sys.exit(f'unknown look {look!r}: one of classic, ' + ', '.join(build.LOOKS))
    asyncio.run(run(look, want, desk='--phone' not in flags or '--all' in flags, phone='--phone' in flags or '--all' in flags))
