"""Visual lab: renders one named state of the app (mocked sources, seeded packs) and saves a screenshot.

    py tests/lab.py rarities            one Gloamreach card of each rarity, face up
    py tests/lab.py zoom 6              the zoom view of a Gloamreach card of tier 1-6
    py tests/lab.py pack pkmn           the pack wrapper of a game (orig, pkmn, mtg, ygo)
    py tests/lab.py open10-live         Open 10 mid-reveal
    py tests/lab.py podium              the finished Open 10 podium
    py tests/lab.py binder | stats      a tab after one Open 10
    add --phone for a 390x844 phone, --full for the whole page

Saves tests/shots/lab_<view>[_<arg>][_phone].png and prints its path plus any page errors.
"""
import asyncio, sys
from playwright.async_api import async_playwright
from helpers import Ctx, PHONE, SHOTS, launch, game

LINEUP = '''(() => { const st = window.__bps.st, C = window.__bps.OSET.cards;
  st.pack = [1,2,3,4,5,6].map((t, i) => ({c: C.filter(c => c.tier === t)[3], t, foil: t >= 4, i, up: true, isNew: false})); st.mode = 'reveal'; })()'''


async def open10_done(p, speed='instant'):
    await p.click(f'[data-act=open10]'); await p.wait_for_timeout(250); await p.keyboard.press('Space')
    await p.wait_for_function('window.__bps.st.bulkDone', timeout=30000); await p.wait_for_timeout(3000)


async def view(x, name, arg):
    """Gets the page into the named state; returns the selector to screenshot (None = the viewport)."""
    p = x.p
    if name == 'rarities':
        await p.evaluate(LINEUP); await p.click('[data-tab=binder]'); await p.click('[data-tab=open]'); await p.wait_for_timeout(900)
        return '.grid'
    if name == 'zoom':
        t = int(arg or 6)
        await p.evaluate(f'window.__bps.zoom(window.__bps.OSET.cards.filter(c => c.tier === {t})[3], false)'); await p.wait_for_timeout(600)
        return None
    if name == 'pack':
        if arg and arg != 'orig': await game(p, arg)
        await p.wait_for_timeout(800)
        return '.packbox'
    if name == 'open10-live':
        await p.click('[data-act=open10]'); await p.wait_for_timeout(3500)
        return None
    if name == 'podium':
        await open10_done(p)
        return '.podium'
    if name in ('binder', 'stats'):
        await open10_done(p); await p.click(f'[data-tab={name}]'); await p.wait_for_timeout(600)
        return None
    raise SystemExit(f'unknown view {name!r}: see py tests/lab.py --help')


async def main(args):
    if not args or args[0] in ('-h', '--help'): print(__doc__); return
    phone, full = '--phone' in args, '--full' in args
    args = [a for a in args if not a.startswith('--')]
    name, arg = args[0], (args[1] if len(args) > 1 else '')
    out = SHOTS / f'lab_{name}{"_" + arg if arg else ""}{"_phone" if phone else ""}.png'
    async with async_playwright() as pw:
        b = await launch(pw)
        async with Ctx(b, **(PHONE if phone else {})) as x:
            await x.go()
            sel = await view(x, name, arg)
            if sel and not full: await x.p.locator(sel).first.screenshot(path=str(out))
            else: await x.p.screenshot(path=str(out), full_page=full)
            print(out)
            if x.errors: print('page errors:', *x.errors, sep='\n  ')
        await b.close()


if __name__ == '__main__':
    asyncio.run(main(sys.argv[1:]))
