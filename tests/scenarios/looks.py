"""Looks (looks.js): the whole interface in another style, picked in Settings or with the L key."""
from helpers import Ctx, LS, check, reveal_all

# on screen, not covered by anything, big enough to press: checked for the main controls under every look, and under
# Classic too, which proves the check itself. A control scrolled out of its own scrolling box is not this check's business.
HIT = '''sels => { const bad = [];
  const clipped = (e, x, y) => { for (let a = e.parentElement; a && a !== document.body; a = a.parentElement) {
      const s = getComputedStyle(a); if (s.overflowX === 'visible' && s.overflowY === 'visible') continue;
      const r = a.getBoundingClientRect(); if (x < r.left || x > r.right || y < r.top || y > r.bottom) return true }
    return false };
  for (const sel of sels) for (const e of document.querySelectorAll(sel)) {
    if (e.hidden || e.disabled || !e.getClientRects().length) continue;
    const r = e.getBoundingClientRect(), x = r.left + r.width / 2, y = r.top + r.height / 2, min = e.matches('input') ? 14 : 24;
    if (y < 0 || y > innerHeight || x < 0 || x > innerWidth || clipped(e, x, y)) continue;
    const top = document.elementFromPoint(x, y), lab = e.closest('label');
    if (!top || !(e === top || e.contains(top) || (lab && lab.contains(top))))
      bad.push(sel + ' is covered by ' + (top ? top.tagName + '.' + top.className : 'nothing'));
    else if (r.width < min || r.height < min) bad.push(sel + ' is only ' + Math.round(r.width) + 'x' + Math.round(r.height));
  }
  return bad }'''
WIDE = 'document.documentElement.scrollWidth - document.documentElement.clientWidth'   # decoration wider than a phone lets the page slide sideways
PACK_CONTROLS = ['.tabs button', '#setsbtn', '#mute', '.gchip', '#setbtn', '#pack', '[data-act=open]', '[data-act=open10]']


async def u_looks(p):
    """Every look has a name, a bar color and its two files; picking one marks the page, saves, and Classic undoes it."""
    r = await p.evaluate('''() => { const B = window.__bps, bar = () => document.querySelector('meta[name=theme-color]').content, bar0 = bar(), out = [];
      for (const l of B.LOOKS) { B.setLook(l.id);
        out.push([l.id, !!l.name, /^#[0-9a-f]{6}$/i.test(l.bar || ''), document.body.dataset.look === l.id, B.prefs.look === l.id, bar() === l.bar]) }
      B.setLook('');
      return {out, off: !('look' in document.body.dataset) && !('look' in B.prefs) && bar() === bar0, left: document.querySelectorAll('.lk').length,
              ids: B.LOOKS.map(l => l.id), bad: B.cleanData({v: 1, prefs: {look: 'nope'}}).prefs.look, ok: B.cleanData({v: 1, prefs: {look: B.LOOKS[0].id}}).prefs.look} }''')
    check(len(r['ids']) >= 1 and len(set(r['ids'])) == len(r['ids']), r['ids'])
    check(all(all(row[1:]) for row in r['out']), r['out'])
    check(r['off'] and r['left'] == 0, f"Classic again: {r['off']}, {r['left']} look elements left behind")
    check(r['bad'] is None and r['ok'] == r['ids'][0], 'an unknown look is dropped from the saved prefs')


async def s_looks(b):
    """Under every look: a pack opens and is revealed, Binder, Stats, Settings and the set picker draw, the main controls
    are on screen and not covered, and nothing errors. The Settings row and the L key switch looks; the choice is saved."""
    async with Ctx(b) as x:
        await x.go(); p = x.p
        ids = await p.evaluate('window.__bps.LOOKS.map(l => l.id)')
        await p.click('#setsbtn'); await p.wait_for_selector('#settings')
        await p.select_option('[data-look]', ids[0])
        check(await p.evaluate('document.body.dataset.look') == ids[0] and (await p.evaluate(LS('prefs'))).get('look') == ids[0], 'the Settings row picks a look')
        await p.keyboard.press('Escape')
        await p.reload(); await p.wait_for_selector('#pack')
        check(await p.evaluate('document.body.dataset.look') == ids[0], 'the look is back after a reload')
        await p.locator('body').click(position={'x': 3, 'y': 3})
        for _ in range(len(ids)): await p.keyboard.press('l')
        check(await p.evaluate('document.body.dataset.look || ""') == '', 'L goes through every look and back to Classic')
        bad = []
        async def hit(i, where, sels):
            bad.extend(f'{i or "classic"}, {where}: {m}' for m in await p.evaluate(HIT, sels))
        for i in [''] + ids:
            await p.evaluate('id => { window.__bps.setLook(id); scrollTo(0, 0) }', i); await p.wait_for_timeout(250)
            await hit(i, 'pack screen', PACK_CONTROLS)
            await p.click('[data-act=open]'); await p.wait_for_selector('.slot', timeout=15000)
            await reveal_all(p)
            await hit(i, 'cards', ['[data-act=another]', '.tabs button'])
            await p.click('[data-tab=binder]'); await p.wait_for_selector('.binder .bc')
            await hit(i, 'Binder', ['.seg button', '.binder select', '.tabs button'])
            await p.click('[data-tab=stats]'); await p.wait_for_selector('.stats .kpi')
            await p.evaluate('window.scrollTo(0, 0)')
            await p.click('#setsbtn'); await p.wait_for_selector('#settings')
            await hit(i, 'Settings', ['#settings .x', '#settings select', '#settings input'])
            await p.keyboard.press('Escape')
            await p.evaluate('scrollTo(0, document.documentElement.scrollHeight)'); await p.wait_for_timeout(150)
            await hit(i, 'the end of Stats', ['[data-act=resetall]', '[data-act=export]'])   # nothing fixed to the screen's edge covers the last buttons
            await p.click('[data-tab=open]'); await p.click('[data-act=another]'); await p.wait_for_selector('#pack')   # a new sealed pack
        await p.evaluate('window.__bps.setLook("")')
        check(not bad, '\n  '.join(['controls covered or too small:'] + bad))
        return x.errors


async def s_looks_phone(b):
    """On a phone, under every look, the pack and its buttons, then the dealt pile and "Open another", fit one screen
    (owner, 2026-12-04), the controls are not covered, and nothing is wider than the screen."""
    async with Ctx(b, stack=True, viewport={'width': 440, 'height': 860}, device_scale_factor=1, has_touch=True, is_mobile=True) as x:
        await x.go(); p = x.p
        ids = await p.evaluate('window.__bps.LOOKS.map(l => l.id)')
        fits = lambda sel: p.evaluate('''sel => { const e = document.querySelector(sel); if (!e) return 'missing';
            const r = e.getBoundingClientRect(); return r.bottom <= innerHeight + 1 && r.top >= 0 ? '' : Math.round(r.top) + '..' + Math.round(r.bottom) + ' of ' + innerHeight }''', sel)
        bad = []
        for i in [''] + ids:
            n = i or 'classic'
            await p.evaluate('id => { const B = window.__bps; B.setLook(id); B.st.mode = "pack"; B.renderPack(); scrollTo(0, 0) }', i)
            await p.wait_for_selector('#pack'); await p.wait_for_timeout(300)
            for sel in ['#pack', '[data-act=open]', '[data-act=open10]']:
                off = await fits(sel); bad += [f'{n}, pack screen: {sel} is at {off}'] if off else []
            bad += [f'{n}, pack screen: {m}' for m in await p.evaluate(HIT, PACK_CONTROLS)]
            wide = await p.evaluate(WIDE); bad += [f'{n}, pack screen: the page slides {wide}px sideways'] if wide > 0 else []
            await p.click('[data-act=open]'); await p.wait_for_selector('.grid.stack .slot', timeout=15000); await p.wait_for_timeout(1300)
            for sel in ['.grid.stack .slot.cur .inner', '[data-act=another]']:
                off = await fits(sel); bad += [f'{n}, pile: {sel} is at {off}'] if off else []
            w = await p.evaluate('document.querySelector(".grid.stack .slot.cur .inner").getBoundingClientRect().width')
            bad += [f'{n}, pile: the card is only {w:.0f}px wide'] if w < 250 else []
            bad += [f'{n}, pile: {m}' for m in await p.evaluate(HIT, ['[data-act=another]', '.gchip'])]
            wide = await p.evaluate(WIDE); bad += [f'{n}, pile: the page slides {wide}px sideways'] if wide > 0 else []
        check(not bad, '\n  '.join(['on a phone:'] + bad))
        await p.evaluate('window.__bps.setLook("")')
        return x.errors
