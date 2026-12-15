"""Keyboard shortcuts: the registry (shortcut() in hooks.js) and the ? list."""
from helpers import Ctx, LS, check


async def u_shortcut_keys(p):
    """Every registered key is one lower-case character, used once, with a label."""
    r = await p.evaluate('() => window.__bps.KEYS.map(s => [s.key, !!s.label])')
    keys = [k for k, _ in r]
    check(len(keys) == len(set(keys)) and all(len(k) == 1 and k == k.lower() and lab for k, lab in r), r)
    check(set('otcmpbs/?') <= set(keys), keys)


async def s_shortcuts(b):
    """O opens (and goes on to the next pack), T opens 10, B/S/P switch tabs, / searches the Binder (typing there is
    not a shortcut), M mutes, Ctrl+key does nothing, ? lists the keys and blocks the others until closed."""
    async with Ctx(b) as x:
        await x.go(); p = x.p; kb = p.keyboard
        pid = lambda: p.evaluate('window.__bps.st.packId')
        await p.locator('body').click(position={'x': 5, 'y': 5})   # focus the page, not a button
        await kb.press('o'); await p.wait_for_selector('.slot')
        first = await pid()
        await p.wait_for_selector('[data-act=another]')
        await kb.press('o'); await p.wait_for_function(f'window.__bps.st.packId > {first} && window.__bps.st.mode === "reveal"')
        await kb.press('b'); check(await p.evaluate('window.__bps.st.tab') == 'binder', 'B: binder')
        await kb.press('/'); check(await p.evaluate('document.activeElement.id') == 'bq', '/: search box')
        await kb.type('s'); check(await p.evaluate('window.__bps.st.tab') == 'binder' and await p.input_value('#bq') == 's', 'typing is not a shortcut')
        await kb.press('Escape'); await p.evaluate('document.activeElement.blur()')
        await kb.press('s'); check(await p.evaluate('window.__bps.st.tab') == 'stats', 'S: stats')
        await kb.press('Control+b'); check(await p.evaluate('window.__bps.st.tab') == 'stats', 'Ctrl+B: not a shortcut')
        muted = (await p.evaluate(LS('prefs'))).get('muted', False)
        await kb.press('m'); check((await p.evaluate(LS('prefs')))['muted'] == (not muted), 'M: mute')
        await kb.press('p'); check(await p.evaluate('window.__bps.st.tab') == 'open', 'P: the Open tab')
        await kb.press('Shift+?'); await p.wait_for_selector('#keys')
        rows = await p.locator('#keys .kr').count()
        check(rows >= 13, f'{rows} rows in the list')
        await x.shot('43_shortcuts', el='#keys')
        await kb.press('b'); check(await p.evaluate('window.__bps.st.tab') == 'open', 'no shortcuts behind a dialog')
        await kb.press('Shift+?'); check(await p.evaluate('document.querySelector("#picker").hidden'), '? closes its list')
        await p.wait_for_selector('#picker', state='hidden', timeout=2000)   # it fades out first
        await kb.press('t'); await p.wait_for_function('window.__bps.st.mode === "bulk"')
        return x.errors
