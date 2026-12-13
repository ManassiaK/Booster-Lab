"""The Settings dialog: each feature's row (volume, Open 10 speed, motion, the rare tell, the starting game)."""
from helpers import Ctx, LS, check


async def u_settings_prefs(p):
    """vol, motion, start and tell survive cleanData when valid and are dropped when not."""
    r = await p.evaluate('''() => { const B = window.__bps, c = o => B.cleanData({v: 1, prefs: o}).prefs;
      const ok = c({vol: .4, motion: 'reduce', start: 'mtg', tell: false}), bad = c({vol: 2, motion: 'wild', start: 'nope', tell: 'x'});
      return {ok: [ok.vol, ok.motion, ok.start, ok.tell], bad: ['vol', 'motion', 'start', 'tell'].filter(k => k in bad)} }''')
    check(r == {'ok': [0.4, 'reduce', 'mtg', False], 'bad': []}, r)


async def set_input(p, sel, value):
    await p.evaluate('''([sel, v]) => { const i = document.querySelector(sel); i.value = v;
      i.dispatchEvent(new Event('input', {bubbles: true})); i.dispatchEvent(new Event('change', {bubbles: true})) }''', [sel, value])


async def s_settings(b):
    """The gear (and the , key) opens Settings; volume, speed, motion and the starting game save and apply, and survive
    a reload."""
    async with Ctx(b) as x:
        await x.go(); p = x.p
        await p.click('#setsbtn'); await p.wait_for_selector('#settings')
        labels = await p.locator('#settings .slab b').all_text_contents()   # the words, however the look letters them
        check(labels == ['Look', 'Volume', 'Music', 'Open 10 speed', 'One card at a time', 'Motion', 'Rare tell', 'Shards', 'Start with', 'Share'], labels)
        await x.shot('45_settings', el='#settings')
        await set_input(p, '[data-vol]', '40')
        await p.select_option('[data-o10]', 'fast')
        await p.select_option('[data-motion]', 'reduce')
        check(await p.evaluate('document.body.classList.contains("reduce")'), 'Less motion: body.reduce')
        await p.select_option('[data-setting=start]', 'chaos')
        pr = await p.evaluate(LS('prefs'))
        check([pr.get('vol'), pr.get('o10d'), pr.get('motion'), pr.get('start')] == [0.4, 'fast', 'reduce', 'chaos'], pr)
        await p.click('[data-act=showkeys]'); await p.wait_for_selector('#keys')
        await p.keyboard.press('Escape')
        await p.reload(); await p.wait_for_function('window.__bps && window.__bps.st.set && !window.__bps.st.loading')
        s = await p.evaluate('({g: window.__bps.st.game, red: document.body.classList.contains("reduce")})')
        check(s == {'g': 'chaos', 'red': True}, f'after a reload: {s}')
        await p.locator('body').click(position={'x': 5, 'y': 5}); await p.keyboard.press(',')
        await p.wait_for_selector('#settings')
        check(await p.input_value('[data-vol]') == '40' and await p.input_value('[data-o10]') == 'fast', 'the dialog shows the saved values')
        await p.select_option('[data-motion]', 'full')
        check(not await p.evaluate('document.body.classList.contains("reduce")'), 'Full motion')
        return x.errors
