"""Stress test for booster-pack-simulator.html: rapid, out-of-order and hostile input on top of the mocked sources.

Each scenario runs in its own fresh browser context and fails on any page error (uncaught exception or rejected
promise), any unexpected console error, or a broken end state. Reuses the mocks from test_mocked.py (no real network).

Run:  py tests/test_stress.py            (all scenarios)
      py tests/test_stress.py tear open10 (only scenarios whose name contains one of the words)
"""
import asyncio, os, sys, time
from playwright.async_api import async_playwright
from test_mocked import handle, PAGE

EXPECTED = ('ERR_FAILED', 'status of 503')   # fonts blocked on purpose; the deliberate Scryfall retry
RESULTS = []

async def launch(p):
    if os.environ.get('CHROME_PATH'):
        return await p.chromium.launch(executable_path=os.environ['CHROME_PATH'])
    try:
        return await p.chromium.launch(channel='chrome')
    except Exception:
        return await p.chromium.launch()

class Ctx:
    def __init__(self, b, **opts):
        self.b, self.opts, self.errors = b, opts, []
    async def __aenter__(self):
        self.c = await self.b.new_context(**({'viewport': {'width': 1280, 'height': 900}} | self.opts))
        self.p = await self.c.new_page()
        self.p.on('pageerror', lambda e: self.errors.append(f'pageerror: {e}'))
        self.p.on('console', lambda m: self.errors.append(f'console {m.type}: {m.text}') if m.type == 'error' and not any(x in m.text for x in EXPECTED) else None)
        await self.p.route('**/*', lambda r: handle(r) if not r.request.url.startswith('file:') else r.continue_())
        return self
    async def go(self, init_js=None):
        if init_js: await self.p.add_init_script(init_js)
        await self.p.goto(PAGE); await self.p.wait_for_selector('#pack', timeout=15000)
    async def __aexit__(self, *a):
        await self.c.close()

def check(cond, msg):
    if not cond: raise AssertionError(msg)

async def st(p, expr):
    return await p.evaluate(f'(() => {{ const st = window.__bps.st; return {expr}; }})()')

async def settle(p, ms=300):
    await p.wait_for_timeout(ms)

async def game(p, g):
    await p.click(f'.gchip[data-g={g}]')
    await p.wait_for_function(f'window.__bps.st.set && window.__bps.st.set.game === "{g}" && !window.__bps.st.loading && document.querySelector("#pack")', timeout=20000)

async def finish_open10(p):
    await p.wait_for_function('window.__bps.st.bulkDone', timeout=60000)
    await p.wait_for_timeout(2800)   # the podium finale

# ---------------- scenarios ----------------
SPY = """window.__b = []; const F = window.__bps.FX, o = F.burst; F.burst = function (x, y, ...a) { window.__b.push([Math.round(x), Math.round(y)]); return o.call(F, x, y, ...a); };"""
CORNER = 'window.__b.filter(([x, y]) => x < 5 && y < 5).length'


async def s_switch_game_mid_tear(b):
    async with Ctx(b) as x:
        await x.go(); p = x.p
        await p.click('#pack', force=True); await p.wait_for_timeout(300)
        await p.click('.gchip[data-g=pkmn]'); await p.wait_for_timeout(1500)
        await p.wait_for_function('window.__bps.st.set && window.__bps.st.set.game === "pkmn"', timeout=20000); await settle(p, 600)
        check(await p.locator('#pack').count() == 1 and await p.locator('.slot').count() == 0, 'after switching game mid-tear the new game shows its pack, not a reveal')
        return x.errors

async def s_open10_mid_tear(b):
    async with Ctx(b) as x:
        await x.go(); p = x.p
        await p.click('#pack', force=True); await p.wait_for_timeout(200)
        await p.click('[data-act=open10]'); await p.wait_for_timeout(1400)
        check(await st(p, 'st.mode') == 'bulk', 'Open 10 pressed during a tear should win')
        await finish_open10(p)
        check(await p.locator('.podium .pc.up').count() == 3, 'podium should finish')
        return x.errors

async def s_tab_switch_mid_flip(b):
    async with Ctx(b) as x:
        await x.go(); p = x.p
        await p.click('#pack', force=True); await p.wait_for_selector('.slot'); await p.wait_for_timeout(900)
        await p.evaluate('''() => { const s = [...document.querySelectorAll('.slot')].find(s => !s.classList.contains('t5') && !s.classList.contains('t6') && !s.classList.contains('t4')); s.click(); }''')
        await p.wait_for_timeout(100); await p.click('[data-tab=binder]'); await p.wait_for_timeout(600)
        check(await p.locator('#summary').count() == 0, 'no pack summary on the Binder tab')
        await p.click('[data-tab=open]'); await settle(p, 400)
        n_up = await p.locator('.slot[data-state=up]').count()
        check(n_up == 1, f'the card flipped before the tab switch should stay flipped (got {n_up})')
        # a hit card interrupted mid-flip must not throw its sparks into the top-left corner
        await p.evaluate(SPY)
        await p.evaluate('document.querySelector(".slot:last-child").click()'); await p.wait_for_timeout(150)
        await p.click('[data-tab=binder]'); await p.wait_for_timeout(1500); await p.click('[data-tab=open]'); await p.wait_for_timeout(300)
        check(await p.evaluate(CORNER) == 0, f'sparks landed in the corner: {await p.evaluate("window.__b")}')
        return x.errors

async def s_podium_tab_flick(b):
    async with Ctx(b) as x:
        await x.go(); p = x.p
        for at in [520, 1000, 1500, 1950]:   # just after #3 turns, #2 turns, the charge starts, the best turns
            await p.click('[data-act=open10]'); await p.wait_for_timeout(250); await p.click('[data-act=skip10]')
            await p.wait_for_function('window.__bps.st.bulkDone', timeout=20000); await p.evaluate(SPY)
            await p.wait_for_timeout(at); await p.click('[data-tab=binder]'); await p.wait_for_timeout(60); await p.click('[data-tab=open]')
            await p.wait_for_timeout(2600)
            check(await p.evaluate(CORNER) == 0, f'podium sparks in the corner (flick at {at} ms): {await p.evaluate("window.__b")}')
            check(await p.locator('.podium .pc.up').count() == 3 and await p.locator('.pc.charging').count() == 0, 'podium face-up, nothing left charging')
        return x.errors

async def s_rapid_tabs_open10(b):
    async with Ctx(b) as x:
        await x.go(); p = x.p
        await p.click('[data-act=open10]')
        for i in range(30):
            await p.click(['[data-tab=binder]', '[data-tab=stats]', '[data-tab=open]'][i % 3]); await p.wait_for_timeout(37 + (i * 13) % 90)
        await p.click('[data-tab=open]'); await settle(p, 500)
        check(await st(p, 'st.bulkDone') and await p.locator('.brows.static').count() == 1, 'leaving the tab mid Open 10 finishes it')
        check(await p.locator('.podium .pc').count() == 3 and await p.locator('.podium .pc.up').count() == 3, 'restored podium is face-up')
        check(await p.locator('.r10grid').count() == 0, 'no tear scene left over')
        return x.errors

async def s_space_spam(b):
    async with Ctx(b) as x:
        await x.go(); p = x.p
        await p.click('[data-act=open10]'); await p.wait_for_timeout(300)
        for _ in range(15):
            await p.keyboard.press('Space'); await p.wait_for_timeout(20)
        await finish_open10(p)
        check(await p.locator('.r10grid').count() == 0 and await p.locator('.bulkbar').count() == 0, 'summary shown, no scene or bar left')
        check(await p.locator('.podium .pc.up').count() == 3, 'podium turned')
        return x.errors

async def s_double_click_open10(b):
    async with Ctx(b) as x:
        await x.go(); p = x.p
        await p.dblclick('[data-act=open10]'); await p.wait_for_timeout(500)
        check(await p.locator('.r10grid').count() == 1, 'a double-click on Open 10 should not skip the tear scene')
        await p.keyboard.press('Space'); await finish_open10(p)
        # Open 10 more, double-clicked at the bottom of the finished page
        await p.dblclick('[data-act=open10]'); await p.wait_for_timeout(500)
        check(await p.locator('.r10grid').count() == 1, 'a double-click on Open 10 more should not skip the tear scene')
        return x.errors

async def s_speed_changes(b):
    async with Ctx(b) as x:
        await x.go(); p = x.p
        await p.click('[data-act=open10]'); await p.wait_for_selector('.brows.live', timeout=5000)
        for v in ['fast', 'normal', 'fast']:
            await p.click(f'[data-act=o10speed][data-val={v}]'); await p.wait_for_timeout(400)
        await p.click('[data-act=o10speed][data-val=instant]')
        await finish_open10(p)
        check(await p.locator('.mini[data-k]').count() == 100, 'every mini zoomable after Instant mid-run')
        check(await p.evaluate('JSON.parse(localStorage.getItem("bps.prefs")).o10') == 'instant', 'speed remembered')
        return x.errors

async def s_open10_chain(b):
    async with Ctx(b) as x:
        await x.go(); p = x.p
        for i in range(4):
            await p.click('[data-act=open10]'); await p.wait_for_timeout(250)
            await p.click('[data-act=skip10]')
            await p.wait_for_function('window.__bps.st.bulkDone', timeout=20000)
            await p.wait_for_timeout([200, 900, 1500, 50][i])   # cut the podium short at different points
        await finish_open10(p)
        check(await p.locator('.podium .pc.up').count() == 3, 'last podium completes')
        packs = await p.evaluate('JSON.parse(localStorage.getItem("bps.stats")).packs')
        check(packs == 40, f'4 x Open 10 = 40 packs recorded, got {packs}')
        return x.errors

async def s_back_mid_finale(b):
    async with Ctx(b) as x:
        await x.go(); p = x.p
        await p.click('[data-act=open10]'); await p.wait_for_timeout(250); await p.click('[data-act=skip10]')
        await p.wait_for_function('window.__bps.st.bulkDone', timeout=20000); await p.wait_for_timeout(700)
        await p.click('[data-act=another]'); await p.wait_for_timeout(2500)
        check(await p.locator('#pack').count() == 1 and await p.locator('.podium').count() == 0, 'back to single packs during the finale')
        return x.errors

async def s_hidden_window(b):
    async with Ctx(b) as x:
        await x.go(); p = x.p
        await p.click('[data-act=open10]'); await p.wait_for_timeout(700)   # mid tear scene
        await p.evaluate('Object.defineProperty(document, "hidden", {configurable: true, get: () => true}); document.dispatchEvent(new Event("visibilitychange"))')
        await p.wait_for_timeout(2500)
        check(await st(p, 'st.bulkDone') and await p.locator('.brows.static').count() == 1, 'hiding the window finishes Open 10')
        check(await p.locator('.r10grid').count() == 0, 'the tear scene is gone')
        check(await p.locator('.podium .pc.up').count() == 3, 'hidden finish shows the podium face-up')
        return x.errors

async def s_many_packs(b):
    async with Ctx(b) as x:
        await x.go(); p = x.p
        t0 = time.time()
        for i in range(25):
            await p.click('[data-act=open]'); await p.wait_for_selector('.slot', timeout=5000)
            await p.evaluate('void window.__bps.revealAll()')
            await p.wait_for_selector('.sum', timeout=30000)
            await p.click('[data-act=another]'); await p.wait_for_selector('#pack', timeout=5000)
        el = time.time() - t0
        m = await p.evaluate('({nodes: document.getElementsByTagName("*").length, packs: JSON.parse(localStorage.getItem("bps.stats")).packs, ps: 0})')
        print(f'    25 packs in {el:.1f}s, DOM nodes {m["nodes"]}, packs recorded {m["packs"]}')
        check(m['packs'] == 25 and m['nodes'] < 3000, m)
        return x.errors

async def s_resize_during(b):
    async with Ctx(b) as x:
        await x.go(); p = x.p
        await p.click('[data-act=open10]')
        for w, h in [(390, 844), (1920, 1080), (800, 600), (1280, 900)] * 3:
            await p.set_viewport_size({'width': w, 'height': h}); await p.wait_for_timeout(150)
        await p.keyboard.press('Space'); await finish_open10(p)
        sw = await p.evaluate('document.documentElement.scrollWidth')
        check(sw <= 1280, f'no sideways scroll after resizing ({sw})')
        return x.errors

async def s_reduced_motion(b):
    async with Ctx(b, reduced_motion='reduce') as x:
        await x.go(); p = x.p
        await p.click('#pack', force=True); await p.wait_for_selector('.slot', timeout=3000)
        await p.evaluate('void window.__bps.revealAll()'); await p.wait_for_selector('.sum', timeout=20000)
        await p.click('[data-act=open10]'); await p.wait_for_timeout(300)
        check(await p.locator('.r10grid').count() == 0, 'reduced motion skips the tear scene')
        await p.keyboard.press('Space'); await p.wait_for_function('window.__bps.st.bulkDone', timeout=20000); await p.wait_for_timeout(200)
        check(await p.locator('.podium .pc.up').count() == 3, 'reduced motion: podium face-up at once')
        return x.errors

async def s_keyboard(b):
    async with Ctx(b) as x:
        await x.go(); p = x.p
        await p.focus('#pack'); await p.keyboard.press('Enter'); await p.wait_for_selector('.slot', timeout=4000); await p.wait_for_timeout(1000)
        await p.focus('.slot'); await p.keyboard.press('Enter'); await p.wait_for_timeout(1700)
        check(await p.locator('.slot[data-state=up]').count() >= 1, 'Enter flips a focused card')
        await p.focus('.slot[data-state=up]'); await p.keyboard.press('Enter'); await p.wait_for_timeout(200)
        check(await p.locator('#zoom').is_visible(), 'Enter on a revealed card zooms')
        await p.keyboard.press('Escape'); await p.wait_for_timeout(100)
        check(await p.locator('#zoom').is_hidden(), 'Escape closes zoom')
        return x.errors

async def s_zoom_mid_run(b):
    async with Ctx(b) as x:
        await x.go(); p = x.p
        await p.click('[data-act=open10]'); await p.wait_for_selector('.mini[data-k]', timeout=8000)
        await p.click('.mini[data-k]'); await p.wait_for_timeout(300)
        check(await p.locator('#zoom').is_visible(), 'a turned mini zooms mid-run')
        await p.keyboard.press('Escape'); await p.keyboard.press('Space'); await finish_open10(p)
        await p.click('.pc.p1'); await p.wait_for_timeout(200)
        check(await p.locator('#zoom').is_visible(), 'the best podium card zooms')
        return x.errors

async def s_reset_mid_open10(b):
    async with Ctx(b) as x:
        await x.go(); p = x.p
        await p.click('[data-act=open10]'); await p.wait_for_selector('.brows.live', timeout=5000); await p.wait_for_timeout(500)
        await p.click('[data-tab=stats]'); await p.wait_for_timeout(300)
        await p.click('[data-act=resetall]'); await p.click('#confirm [data-r="1"]'); await p.wait_for_timeout(300)
        await p.click('[data-tab=open]'); await settle(p, 500)
        check(await p.locator('#pack').count() == 1, 'after Reset everything the Open tab shows a fresh pack')
        s = await p.evaluate('JSON.parse(localStorage.getItem("bps.stats"))')
        check(s['packs'] == 0, 'stats reset')
        return x.errors

async def s_game_chip_spam(b):
    async with Ctx(b) as x:
        await x.go(); p = x.p
        for g in ['pkmn', 'mtg', 'ygo', 'orig', 'pkmn', 'ygo', 'mtg', 'pkmn', 'orig', 'ygo']:
            await p.click(f'.gchip[data-g={g}]'); await p.wait_for_timeout(60)
        await p.wait_for_function('window.__bps.st.set && window.__bps.st.set.game === "ygo" && !window.__bps.st.loading', timeout=30000); await settle(p, 800)
        s = await st(p, '({game: st.game, set: st.set.game, body: document.body.dataset.game, chip: document.querySelector(".gchip.on").dataset.g, pack: !!document.querySelector("#pack")})')
        check(s == {'game': 'ygo', 'set': 'ygo', 'body': 'ygo', 'chip': 'ygo', 'pack': True}, s)
        return x.errors

async def s_picker_during_load(b):
    async with Ctx(b) as x:
        await x.go(); p = x.p
        await game(p, 'pkmn')
        await p.click('#setbtn'); await p.wait_for_selector('.pki', timeout=10000)
        await p.click('.pki >> nth=0'); await p.wait_for_timeout(30)
        await p.click('.gchip[data-g=mtg]')
        await p.wait_for_function('window.__bps.st.set && window.__bps.st.set.game === "mtg" && !window.__bps.st.loading', timeout=30000); await settle(p, 500)
        check(await st(p, 'st.game') == 'mtg' and await p.locator('#pack').count() == 1, 'the later choice wins')
        return x.errors

async def s_corrupt_storage(b):
    async with Ctx(b) as x:
        await x.go('''if (!sessionStorage.getItem("seeded")) { sessionStorage.setItem("seeded", 1);
            localStorage.setItem("bps.stats", "{not json"); localStorage.setItem("bps.col", "[]"); localStorage.setItem("bps.prefs", '{"game":"nope","set":null,"o10":"warp"}');
            localStorage.setItem("bps.cidx", "7"); }''')
        p = x.p
        await p.click('#pack', force=True); await p.wait_for_selector('.slot', timeout=4000)
        await p.evaluate('void window.__bps.revealAll()'); await p.wait_for_selector('.sum', timeout=20000)
        await p.click('[data-act=open10]'); await p.wait_for_timeout(200); await p.keyboard.press('Space'); await finish_open10(p)
        await p.click('[data-tab=stats]'); await p.wait_for_timeout(500); await p.click('[data-tab=binder]'); await p.wait_for_timeout(300)
        await p.click('[data-tab=open]'); await game(p, 'pkmn')
        s = await p.evaluate('({prefs: JSON.parse(localStorage.getItem("bps.prefs")), stats: JSON.parse(localStorage.getItem("bps.stats")).packs})')
        check(s['prefs']['set'].get('pkmn') and 'o10' not in s['prefs'] and s['stats'] == 11, f'broken saves are replaced by working ones: {s}')
        return x.errors

async def s_storage_full(b):
    async with Ctx(b) as x:
        await x.go('''const _set = Storage.prototype.setItem; Storage.prototype.setItem = function (k, v) { if (String(v).length > 2000) throw new DOMException("full", "QuotaExceededError"); return _set.call(this, k, v); };''')
        p = x.p
        await game(p, 'pkmn')
        await p.click('#pack', force=True); await p.wait_for_selector('.slot', timeout=4000)
        await p.evaluate('void window.__bps.revealAll()'); await p.wait_for_selector('.sum', timeout=20000)
        await game(p, 'orig')
        return x.errors

async def s_no_indexeddb(b):
    async with Ctx(b) as x:
        await x.go('Object.defineProperty(window, "indexedDB", {get() { throw new Error("blocked"); }});')
        p = x.p
        await game(p, 'pkmn')
        await p.click('#pack', force=True); await p.wait_for_selector('.slot', timeout=4000)
        await p.evaluate('void window.__bps.revealAll()'); await p.wait_for_selector('.sum', timeout=20000)
        await p.wait_for_timeout(500)
        n = await p.evaluate('[...document.querySelectorAll(".slot img")].filter(i => i.complete && i.naturalWidth).length')
        check(n >= 8, f'images still show without IndexedDB ({n})')
        await p.click('[data-tab=stats]'); await p.wait_for_timeout(600)
        return x.errors

async def s_images_fail(b):
    async with Ctx(b) as x:
        await x.p.route('**/images.pokemontcg.io/**', lambda r: r.abort())
        await x.go(); p = x.p
        await game(p, 'pkmn')
        await p.click('#pack', force=True); await p.wait_for_selector('.slot', timeout=4000)
        await p.evaluate('void window.__bps.revealAll()'); await p.wait_for_selector('.sum', timeout=20000); await p.wait_for_timeout(500)
        fb = await p.locator('.slot .ci.fb').count()
        check(fb >= 8, f'failed images show the name fallback ({fb})')
        await p.click('[data-act=open10]'); await p.wait_for_timeout(300); await p.keyboard.press('Space')
        await p.wait_for_function('window.__bps.st.bulkDone', timeout=20000)
        x.errors = [e for e in x.errors if 'ERR_FAILED' not in e]
        return x.errors

async def s_touch_mixed(b):
    async with Ctx(b, viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True, device_scale_factor=2) as x:
        await x.go(); p = x.p
        cdp = await x.c.new_cdp_session(p)
        async def swipe(pts, steps=4):
            await cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': pts[0][0], 'y': pts[0][1]}]})
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                for k in range(1, steps + 1):
                    await cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': x0 + (x1 - x0) * k / steps, 'y': y0 + (y1 - y0) * k / steps}]}); await p.wait_for_timeout(16)
            await cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []}); await p.wait_for_timeout(120)
        for rnd in range(3):
            await p.tap('#pack', force=True); await p.wait_for_selector('.slot'); await p.wait_for_timeout(1000)
            c = await p.evaluate('[...document.querySelectorAll(".slot")].map(s => (r => [r.left + r.width / 2, r.top + r.height / 2])(s.getBoundingClientRect())).filter(([x, y]) => y < innerHeight - 30)')
            await p.tap('.slot >> nth=1'); await p.wait_for_timeout(50)          # tap one, then swipe through all
            await swipe(c[:6]); await swipe(c[6:] or c[:1]); await p.wait_for_timeout(1400)
            await p.evaluate('void window.__bps.revealAll()'); await p.wait_for_selector('.sum', timeout=20000)
            check(await p.locator('#zoom').is_hidden(), 'swipes never open zoom')
            await p.tap('[data-act=another]'); await p.wait_for_selector('#pack')
        return x.errors

async def s_mobile_widths(b):
    async with Ctx(b, viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True, device_scale_factor=2) as x:
        await x.go(); p = x.p
        await p.tap('#pack', force=True); await p.wait_for_selector('.slot'); await p.wait_for_timeout(900)
        out = {}
        for tab in ['open', 'binder', 'stats']:
            await p.tap(f'[data-tab={tab}]'); await p.wait_for_timeout(400)
            out[tab] = await p.evaluate('''() => ({sw: document.documentElement.scrollWidth, wide: [...document.querySelectorAll("body *")].filter(e => { const r = e.getBoundingClientRect(); return r.right > innerWidth + 1 && r.width > 0 && getComputedStyle(e).position !== "fixed"; }).slice(0, 4).map(e => e.tagName + "." + e.className + " " + Math.round(e.getBoundingClientRect().right))})''')
        print('    phone widths:', out)
        for tab, o in out.items():
            check(o['sw'] <= 390, f'{tab} scrolls sideways on a phone: {o}')
        return x.errors

SCENARIOS = [(n[2:], f) for n, f in list(globals().items()) if n.startswith('s_')]

async def main():
    want = sys.argv[1:]
    async with async_playwright() as pw:
        b = await launch(pw)
        for name, fn in SCENARIOS:
            if want and not any(w in name for w in want): continue
            t0 = time.time()
            try:
                errs = await fn(b)
                ok = not errs
                RESULTS.append((name, ok, errs or []))
                print(f'{"PASS" if ok else "FAIL"}  {name}  ({time.time() - t0:.1f}s)' + ('' if ok else '\n      ' + '\n      '.join(errs[:6])))
            except Exception as e:
                RESULTS.append((name, False, [repr(e)]))
                print(f'FAIL  {name}  ({time.time() - t0:.1f}s)\n      {str(e)[:400]}')
        await b.close()
    bad = [r for r in RESULTS if not r[1]]
    print(f'\n{len(RESULTS) - len(bad)} of {len(RESULTS)} scenarios passed')
    sys.exit(1 if bad else 0)

if __name__ == '__main__':
    asyncio.run(main())
