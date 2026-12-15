"""Looks (looks.js): the whole interface in another style, picked in Settings or with the L key."""
import os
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
    """Every look has a name, a bar color and its two files; picking one marks the page and saves; Classic undoes it and is
    saved too; with nothing saved the page is in the default look."""
    r = await p.evaluate("""() => { const B = window.__bps, bar = () => document.querySelector('meta[name=theme-color]').content, out = [];
      B.setLook('classic'); const bar0 = bar();
      for (const l of B.LOOKS) { B.setLook(l.id);
        out.push([l.id, !!l.name, /^#[0-9a-f]{6}$/i.test(l.bar || ''), document.body.dataset.look === l.id, B.prefs.look === l.id, bar() === l.bar]) }
      B.setLook('');
      const off = !('look' in document.body.dataset) && B.prefs.look === 'classic' && bar() === bar0, left = document.querySelectorAll('.lk').length;
      delete B.prefs.look; B.force({look: null}); const fresh = document.body.dataset.look;
      B.force({look: 'classic'}); const dev = document.body.dataset.look || 'classic';
      B.force({look: null}); const back = document.body.dataset.look;
      B.force({look: (window.__bpsDev || {}).look || null});   /* as this run started (py tests/run.py --look), for the checks after this one */
      return {out, off, left, fresh, dev, back, def: B.LOOK0, ids: B.LOOKS.map(l => l.id), bars: B.LOOKS.map(l => l.bar).includes(bar0),
              bad: B.cleanData({v: 1, prefs: {look: 'nope'}}).prefs.look, ok: B.cleanData({v: 1, prefs: {look: B.LOOKS[0].id}}).prefs.look,
              cl: B.cleanData({v: 1, prefs: {look: 'classic'}}).prefs.look} }""")
    check(len(r['ids']) >= 1 and len(set(r['ids'])) == len(r['ids']), r['ids'])
    check(all(all(row[1:]) for row in r['out']), r['out'])
    check(r['off'] and r['left'] == 0 and not r['bars'], f"Classic again: {r['off']}, {r['left']} look elements left behind")
    check(r['def'] in r['ids'] and r['fresh'] == r['def'] and r['back'] == r['def'], f"with nothing saved the page is in the default look: {r['fresh']}, {r['back']}")
    check(r['dev'] == 'classic', 'the dev switch `look` stands in for the default')
    check(r['bad'] is None and r['ok'] == r['ids'][0] and r['cl'] == 'classic', 'an unknown look is dropped from the saved prefs; Classic is kept')


async def s_looks(b):
    """A fresh page opens in the default look. The Settings row and the L key switch looks, Classic among them, and the
    choice is saved. Under every look: a pack opens and is revealed, Binder, Stats and Settings draw, the main controls
    are on screen and not covered, and nothing errors."""
    async with Ctx(b) as x:
        await x.go(); p = x.p
        look = lambda: p.evaluate('document.body.dataset.look || "classic"')
        ids, def0 = await p.evaluate('[window.__bps.LOOKS.map(l => l.id), window.__bps.LOOK0]')
        if not os.environ.get('BPS_LOOK'): check(await look() == def0 and 'look' not in await p.evaluate(LS('prefs')), 'a fresh page opens in the default look')
        other = [i for i in ids if i != def0][0]
        await p.click('#setsbtn'); await p.wait_for_selector('#settings')
        await p.select_option('[data-setting=look]', other)
        check(await look() == other and (await p.evaluate(LS('prefs'))).get('look') == other, 'the Settings row picks a look')
        await p.keyboard.press('Escape')
        await p.reload(); await p.wait_for_selector('#pack')
        check(await look() == other, 'the look is back after a reload')
        await p.locator('body').click(position={'x': 3, 'y': 3})
        seen = []
        for _ in range(len(ids) + 1): await p.keyboard.press('l'); seen.append(await look())
        check(seen[-1] == other and sorted(seen) == sorted(ids + ['classic']), f'L goes through every look and Classic, and comes back: {seen}')
        await p.click('#setsbtn'); await p.wait_for_selector('#settings')
        await p.select_option('[data-setting=look]', 'classic'); await p.keyboard.press('Escape')
        await p.reload(); await p.wait_for_selector('#pack')
        check(await look() == 'classic' and (await p.evaluate(LS('prefs'))).get('look') == 'classic', 'Classic is a choice that stays, not the lack of one')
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


async def s_looks_tear(b):
    """Ten packs tearing at once (Open 10), on a phone, under every look and Classic: each pack keeps a pack's shape
    (a phone's single-pack sizing once stretched them tall), and the single pack's set dressing is not repeated ten times."""
    async with Ctx(b, viewport={'width': 440, 'height': 860}, device_scale_factor=1, has_touch=True, is_mobile=True) as x:
        await x.go(); p = x.p
        ids = await p.evaluate('window.__bps.LOOKS.map(l => l.id)')
        bad = []
        for i in ['classic'] + ids:
            await p.evaluate('id => { const B = window.__bps; B.setLook(id); B.st.mode = "pack"; B.renderPack(); scrollTo(0, 0) }', i)
            await p.wait_for_selector('#pack'); await p.click('[data-act=open10]'); await p.wait_for_selector('.rip10 .r10 .pack')
            r = await p.evaluate('''() => { const P = [...document.querySelectorAll('.r10 .pack')], show = (e, ps) => { const s = getComputedStyle(e, ps); return s.content !== 'none' && s.display !== 'none' };
              return {n: P.length, tall: P.map(e => e.offsetHeight / e.offsetWidth).filter(a => a < 1.6 || a > 2).map(a => +a.toFixed(2)),
                      extra: [...document.querySelectorAll('.r10 .packbox')].filter(e => show(e, '::before') || show(e, '::after')).length} }''')
            if r['n'] < 5 or r['tall']: bad.append(f"{i}: {r['n']} packs, height / width {r['tall']}")   # the second row comes a moment later
            if r['extra']: bad.append(f"{i}: {r['extra']} of the packs carry the single pack's decoration")
            await p.keyboard.press(' '); await p.wait_for_function('window.__bps.st.bulkDone', timeout=30000)
        check(not bad, '\n  '.join(['ten packs tearing:'] + bad))
        return x.errors


async def s_looks_labels(b):
    """A narrow phone, cards three across: the label under a card is not cut off under any look. "Uncommon · Foil" is the
    longest one in Noctara, and a look that letters it in capitals or pads it once showed "UNCOMMON · FO…"."""
    async with Ctx(b, viewport={'width': 360, 'height': 780}, device_scale_factor=1, has_touch=True, is_mobile=True) as x:
        await x.go(); p = x.p
        await p.click('#pack', force=True); await p.wait_for_selector('.slot'); await reveal_all(p)
        check(await p.evaluate('document.querySelector(".grid").classList.contains("fit")'), 'the dealt cards are in the phone layout')
        await p.evaluate('''() => { const t = document.querySelector('.slot.up:not(.t4):not(.t5):not(.t6) .tag');
            t.textContent = 'Uncommon \\u00b7 Foil'; t.id = 'longtag' }''')
        ids = await p.evaluate('window.__bps.LOOKS.map(l => l.id)')
        bad = []
        # each look in its own fonts, then in a wide one: a phone or a Linux computer doesn't have this computer's fonts
        for wide, i in [(w, i) for w in (False, True) for i in ['classic'] + ids]:
            if wide: await p.evaluate('''() => { if (document.querySelector('#widefont')) return;
                const s = document.createElement('style'); s.id = 'widefont';
                s.textContent = '.tag{font-family:Verdana,"DejaVu Sans",sans-serif!important}'; document.head.appendChild(s) }''')
            await p.evaluate('id => window.__bps.setLook(id)', i); await p.wait_for_timeout(150)
            over = await p.evaluate('(() => { const t = document.querySelector("#longtag"); return t.scrollWidth - t.clientWidth })()')
            if over > 0: bad.append(f'{i}{" in a wide font" if wide else ""}: {over}px too wide')
        check(not bad, 'the label under a card is cut off: ' + ', '.join(bad))
        return x.errors
