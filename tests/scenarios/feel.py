"""The feel of the page (feel.css, browse.js, collect.js, haptics.js): moving between zoomed cards, what's new in the
Binder, how far the set is, tabs that keep their place, the pile spreading out, and the phone's ticks."""
from helpers import Ctx, LS, PHONE, check, reveal_all, text, texts

ZNAME = '.zinfo > b'
NAMES = 'window.__bps.st.pack.map(e => e.c.name)'


async def flip(p, i):
    await p.click(f'.slot >> nth={i}'); await p.wait_for_selector(f'.slot[data-i="{i}"][data-state=up]', timeout=8000)


async def s_zoom_browse(b):
    """The arrows and the arrow keys go through the cards turned so far (never a face-down one) and through the Binder as
    it is filtered; closing gives the focus back to the card last looked at."""
    async with Ctx(b) as x:
        await x.go(); p = x.p
        await p.click('[data-act=open]'); await p.wait_for_selector('.slot')
        names = await p.evaluate(NAMES)
        for i in (0, 1, 3): await flip(p, i)
        await p.wait_for_timeout(500); await p.click('.slot >> nth=0'); await p.wait_for_selector('#zoom .znav')
        check(await text(p, ZNAME) == names[0] and await p.locator('.zprev').is_disabled(), 'the first card has none before it')
        await p.click('.znext'); check(await text(p, ZNAME) == names[1], 'the arrow goes on')
        check(await p.evaluate('document.activeElement.matches(".znext")'), 'the arrow keeps the focus')
        await p.keyboard.press('ArrowRight')
        check(await text(p, ZNAME) == names[3] and await p.locator('.znext').is_disabled(), 'the face-down card is passed over, and the last is the last')
        await p.keyboard.press('ArrowRight'); check(await text(p, ZNAME) == names[3], 'it stops there')
        await p.keyboard.press('Escape')
        check(await p.evaluate('document.activeElement.dataset.i') == '3', 'the focus goes to the card last looked at')
        # the rest of the pack, then the summary's thumbnails
        await reveal_all(p); await p.wait_for_timeout(400)
        await p.click('.thumbs .th >> nth=1'); first = await text(p, ZNAME); await p.keyboard.press('ArrowLeft')
        check(await text(p, ZNAME) != first and await p.locator('.zprev').is_disabled(), 'the summary row can be gone through too')
        await p.keyboard.press('Escape')
        # the Binder: in its order, filtered
        await p.click('[data-tab=binder]'); await p.click('[data-key=bf][data-val=own]')
        own = await p.eval_on_selector_all('#bgrid .bc', 'L => L.map(e => e.title.split(" · ")[0])')
        await p.click('#bgrid .bc >> nth=0'); seen = [await text(p, ZNAME)]
        for _ in own[1:]: await p.keyboard.press('ArrowRight'); seen.append(await text(p, ZNAME))
        check(seen == own and len(own) == 8, (seen, own))
        await p.keyboard.press('Escape')
        # the best pull on the Stats page is one card by itself
        await p.click('[data-tab=stats]')
        if await p.locator('[data-best]').count():
            await p.click('[data-best] >> nth=0'); await p.wait_for_selector('.zcard')
            check(await p.locator('.znav').count() == 0, 'no arrows there')
            await p.keyboard.press('ArrowRight'); check(await p.locator('.zcard').count() == 1, 'and the key does nothing')
        return x.errors


async def s_zoom_swipe(b):
    """Phone: a sideways swipe on the zoomed card brings the next one, a short one springs back; the page behind stays put."""
    async with Ctx(b, **PHONE) as x:
        await x.go(); p = x.p
        await p.tap('[data-act=open]'); await p.wait_for_selector('.slot'); await reveal_all(p); await p.wait_for_timeout(500)
        names = await p.evaluate(NAMES)
        await p.tap('.slot >> nth=2'); await p.wait_for_selector('#zoom .znav'); await p.wait_for_timeout(450)
        bb = await p.locator('.zcard').bounding_box(); cx, cy = bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2
        n = [await p.locator(s).bounding_box() for s in ('.zprev', '.znext')]
        check(n[0]['x'] >= 0 and n[1]['x'] + n[1]['width'] <= 390, n)
        await x.touch([(cx, cy), (cx - 30, cy)], after=400)
        check(await text(p, ZNAME) == names[2] and not await p.evaluate('document.querySelector(".zcard").style.translate'), 'a short swipe springs back')
        await x.touch([(cx + 40, cy), (cx - 80, cy)], after=400); check(await text(p, ZNAME) == names[3], 'left: the next card')
        await x.touch([(cx - 40, cy), (cx + 80, cy)], after=400); check(await text(p, ZNAME) == names[2], 'right: the one before')
        check(await p.evaluate('getComputedStyle(document.documentElement).overflowY') == 'hidden', 'the page behind stays put')
        await p.tap('[data-act=closezoom]'); await p.wait_for_timeout(300)
        check(await p.evaluate('getComputedStyle(document.documentElement).overflowY') != 'hidden', 'and scrolls again after')
        check('Tap' in await p.evaluate('''() => { const B = window.__bps; document.querySelector('[data-act=another]').click();
            return document.querySelector('.hint').innerText.replace(/\\s+/g, ' ').replace(/^tap/i, 'Tap') }'''), 'phones tap, they do not click')
        return x.errors


async def s_fresh(b):
    """New cards: no dot before every card is shown, then the dot, NEW in the Binder and the New filter, until it's left;
    the summary says how far the set is."""
    async with Ctx(b) as x:
        await x.go(); p = x.p
        dot = lambda: p.locator('.tabs [data-tab=binder] .newdot').count()
        await p.click('[data-act=open]'); await p.wait_for_selector('.slot')
        await flip(p, 0); check(await dot() == 0, 'nothing is given away while cards are face-down')
        await reveal_all(p); check(await dot() == 1, 'the dot')
        check('8 of 250 collected' in await text(p, '.sumprog') and '+8' in await text(p, '.sumprog'), await text(p, '.sumprog'))
        check(await text(p, '.tabs [data-tab=binder]') == 'Binder', 'the tab keeps its name')
        await p.click('[data-tab=binder]')
        check(await dot() == 0 and await p.locator('.bc .newb').count() == 8, 'NEW on each of them')
        await p.click('[data-key=bf][data-val=new]'); check(await p.locator('#bgrid .bc').count() == 8, 'the New filter')
        await p.wait_for_timeout(900); await x.shot('94_binder_new', el='section')
        await p.click('[data-tab=open]'); await p.click('[data-tab=binder]')
        check(await p.locator('.bc .newb').count() == 0 and await p.locator('#bgrid .bc').count() == 250 and 'New' not in await texts(p.locator('.segs button')), 'seen: back to all cards')
        # another pack: only its own new cards count
        await p.click('[data-tab=open]'); await p.click('[data-act=another]'); await p.click('[data-act=open]'); await p.wait_for_selector('.slot'); await reveal_all(p)
        r = await p.evaluate('({n: window.__bps.st.pack.filter(e => e.isNew).length, own: Object.keys(window.__bps.setCol(window.__bps.st.set)).length})')
        check(f'{r["own"]} of 250' in await text(p, '.sumprog'), r)
        await p.click('[data-tab=binder]'); check(await p.locator('.bc .newb').count() == r['n'], r)
        return x.errors


async def s_tab_places(b):
    """Each tab keeps its place; one not opened yet starts at the top, and the tab you're on scrolls back to the top."""
    async with Ctx(b, viewport={'width': 1280, 'height': 600}, reduced_motion='reduce') as x:
        await x.go(); p = x.p; y = lambda: p.evaluate('Math.round(scrollY)')
        await p.click('[data-tab=binder]'); await p.evaluate('scrollTo(0, 900)'); await p.evaluate('document.querySelector("[data-tab=stats]").click()')
        check(await y() == 0, 'Stats starts at the top')
        await p.evaluate('document.querySelector("[data-tab=binder]").click()'); check(abs(await y() - 900) <= 20, ('the Binder is where it was', await y()))   # pockets coming into view can shift it a little
        await p.evaluate('document.querySelector("[data-tab=binder]").click()'); check(await y() == 0, 'its own tab: back to the top')
        return x.errors


async def s_fan_out(b):
    """The last tap spreads the pile into the grid: the cards move, then rest exactly in their places. Not with reduced motion."""
    MOVING = 'document.querySelectorAll(".slot").length && [...document.querySelectorAll(".slot")].filter(s => s.getAnimations().some(a => !(a instanceof CSSTransition || a instanceof CSSAnimation))).length'
    for motion in ('no-preference', 'reduce'):
        async with Ctx(b, stack=True, reduced_motion=motion) as x:
            await x.go(); p = x.p
            await p.click('[data-act=open]'); await p.wait_for_selector('.grid.stack .slot.cur')
            for _ in range(60):
                # looks and clicks in one go: a click too many would lay the grid out already
                if await p.evaluate('''() => { const c = document.querySelector(".slot.cur");
                    if (window.__bps.st.pack.every(e => e.up)) return c.dataset.state === "up";
                    c.click(); return false }'''): break
                await p.wait_for_timeout(120)
            await p.wait_for_timeout(900)
            n = await p.evaluate(f'() => {{ document.querySelector(".slot.cur").click(); return {MOVING} }}')
            check(n == (8 if motion == 'no-preference' else 0), (motion, n))
            await p.wait_for_timeout(1300)
            r = await p.evaluate(f'({{moving: {MOVING}, fan: !!document.querySelector(".fan"), stack: !!document.querySelector(".stack"), tops: new Set([...document.querySelectorAll(".slot")].map(s => Math.round(s.getBoundingClientRect().top))).size}})')
            check(r['moving'] == 0 and not r['fan'] and not r['stack'] and r['tops'] <= 3, (motion, r))
            check(not x.errors, x.errors)


async def s_haptics(b):
    """A phone that can vibrate: a tick for the tear and one per card by its tier; Settings turns it off."""
    async with Ctx(b, **PHONE) as x:
        await x.go(dev={'haptic': 1}); p = x.p
        await p.tap('[data-act=open]'); await p.wait_for_selector('.slot'); await reveal_all(p)
        r = await p.evaluate('({log: window.__bps.HAPTIC.log.slice(), t: window.__bps.st.pack.map(e => e.t)})')
        check(r['log'][0] == 'tear' and sorted(r['log'][1:]) == sorted(r['t']), r)
        await p.tap('[data-act=another]'); await p.tap('#setsbtn'); await p.uncheck('[data-haptic]')
        check((await p.evaluate(LS('prefs'))).get('haptic') is False, 'saved off')
        await p.evaluate('window.__bps.HAPTIC.log.length = 0; window.__bps.buzz(5)')
        check(await p.evaluate('window.__bps.HAPTIC.log.length') == 0, 'off means off')
        await p.check('[data-haptic]'); check('haptic' not in await p.evaluate(LS('prefs')), 'on is the default')
        await p.evaluate('window.__bps.force({haptic: 0})'); await p.keyboard.press('Escape')
        return x.errors


async def s_new_pack_drops(b):
    """Open another drops the next pack in; opening it at once (the O key) cuts the drop short, and dialogs can't be clicked while they fade."""
    async with Ctx(b) as x:
        await x.go(); p = x.p
        DROP = '!!document.querySelector("#pack") && document.querySelector("#pack").getAnimations().some(a => a === document.querySelector("#pack")._drop)'
        await p.click('[data-act=open]'); await p.wait_for_selector('.slot'); await reveal_all(p)
        check(await p.evaluate(f'() => {{ document.querySelector("[data-act=another]").click(); return {DROP} }}'), 'it drops in')
        await p.wait_for_timeout(700); check(not await p.evaluate(DROP), 'and rests')
        await p.click('[data-act=open]'); await p.wait_for_selector('.slot'); await reveal_all(p)
        await p.keyboard.press('o'); check(not await p.evaluate(DROP), 'opened at once: no drop left'); await p.wait_for_selector('.slot', timeout=9000)
        await p.click('#setsbtn'); await p.wait_for_selector('.dlg,.pk')
        r = await p.evaluate('''() => { const m = [...document.querySelectorAll('.modal')].find(m => !m.hidden); m.hidden = true; return getComputedStyle(m).pointerEvents }''')
        check(r == 'none', r)
        return x.errors


async def s_phone_width(b):
    """No look is ever wider than a phone's screen, not even while a pack drops in leaning: a phone would zoom the page out."""
    for look in ('zine', 'tv', 'lab', 'tele', 'shop', 'news', 'classic'):
        async with Ctx(b, **(PHONE | {'viewport': {'width': 360, 'height': 780}})) as x:
            await x.p.add_init_script('''window.wide = 0; (function f() { const d = document.documentElement;
                if (d) window.wide = Math.max(window.wide, innerWidth, d.scrollWidth); requestAnimationFrame(f) })()''')
            await x.go(dev={'look': look}); await x.p.wait_for_timeout(700)
            w = await x.p.evaluate('window.wide'); check(w == 360, (look, w))
            check(not x.errors, x.errors)
