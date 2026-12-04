"""The rare tell: a face-down Ultra or Secret shimmers and hums; Settings turns it off."""
from helpers import Ctx, LS, check

MARKS = '''() => { const B = window.__bps; return [...document.querySelectorAll('.slot')].map(s =>
  [B.st.pack[+s.dataset.i].t, s.dataset.state, s.classList.contains('tell')]) }'''


async def god_pack(x):
    """Opens forced god packs until one holds an Ultra or Secret (nearly always the first)."""
    p = x.p
    for _ in range(5):
        if await p.locator('[data-act=another]').count(): await p.click('[data-act=another]')
        await x.force({'god': 1}); await p.click('[data-act=open]'); await p.wait_for_selector('.slot')
        if any(t >= 5 for t, _, _ in await p.evaluate(MARKS)): return
    raise AssertionError('no Ultra or Secret in 5 god packs')


async def s_rare_tell(b):
    """Only face-down Ultras and Secrets get the tell; pointing at one hums; Settings switches it off for good."""
    async with Ctx(b) as x:
        await x.go(); p = x.p
        await p.evaluate('() => { const S = window.__bps.S; window.hums = 0; S.hum = () => window.hums++ }')
        await god_pack(x)
        m = await p.evaluate(MARKS)
        check(all(tell == (t >= 5) for t, _, tell in m), m)
        i = next(n for n, (t, _, _) in enumerate(m) if t >= 5)
        await p.hover(f'.slot >> nth={i}'); await p.wait_for_timeout(100)
        check(await p.evaluate('window.hums') >= 1, 'pointing at a tell card hums')
        await p.evaluate('document.body.classList.add("reduce")')   # the still version, for a steady screenshot
        await x.shot('46_rare_tell', el='.grid')
        await p.evaluate('document.body.classList.remove("reduce")')
        await p.click(f'.slot >> nth={i}'); await p.wait_for_timeout(1500)
        h = await p.evaluate('window.hums'); await p.mouse.move(5, 5); await p.hover(f'.slot >> nth={i}')
        check(await p.evaluate('window.hums') == h, 'a flipped card stays quiet')
        await p.click('#setsbtn'); await p.uncheck('[data-tell]')
        check((await p.evaluate(LS('prefs'))).get('tell') is False, 'saved off')
        check(await p.locator('.slot.tell').count() == 0, 'the shown pack loses its tells')
        await p.keyboard.press('Escape')
        await p.click('[data-act=another]'); await x.force({'god': 1}); await p.click('[data-act=open]'); await p.wait_for_selector('.slot')
        check(await p.locator('.slot.tell').count() == 0, 'no tells while switched off')
        return x.errors
