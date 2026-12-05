"""One card at a time: a single pack as a pile, turned card by card; Settings switches back to the grid."""
from helpers import Ctx, LS, PHONE, check, game

ST = '''() => { const q = s => document.querySelectorAll(s).length, c = document.querySelector('.slot.cur'), b = c && c.getBoundingClientRect(),
    a = document.querySelector('.actions').getBoundingClientRect();
  return {stack: q('.grid.stack'), n: q('.slot'), up: q('.slot.up'), gone: q('.slot.gone'), dots: q('.stkdots i.on'), cur: c ? +c.dataset.i : -1,
    w: b ? Math.round(b.width) : 0, fits: !!b && b.top >= 0 && a.bottom <= innerHeight + 1, hint: (document.querySelector('#stkhint') || {}).textContent || '',
    sum: q('#summary .sum')} }'''


async def turn(p, how='click'):
    """One step on the pile, then waits until the top card is face-up."""
    if how == 'key': await p.keyboard.press('ArrowRight')
    else: await p.click('.slot.cur', force=True)
    await p.wait_for_selector('.slot.cur[data-state=up]', timeout=8000)


async def s_stack_reveal(b):
    """Computer: every pack size is one pile; clicks and keys turn it card by card; the last tap lays out the grid."""
    async with Ctx(b, stack=True) as x:
        await x.go(); p = x.p
        await p.click('[data-act=open]'); await p.wait_for_selector('.grid.stack .slot.cur')
        s = await p.evaluate(ST)
        check(s['stack'] == 1 and s['n'] == 8 and s['up'] == 0 and s['cur'] == 0 and s['fits'] and s['w'] >= 300 and s['hint'] == 'Card 1 of 8', s)
        await p.evaluate('document.body.classList.add("reduce")')   # the top card sways: the still version, for steady screenshots
        await p.wait_for_timeout(700); await x.shot('57_stack_down')
        await turn(p); s = await p.evaluate(ST)
        check(s['up'] == 1 and s['gone'] == 0 and s['dots'] == 1 and s['cur'] == 0, s)
        await turn(p); s = await p.evaluate(ST)   # the second tap sends card 1 away and flips card 2
        check(s['up'] == 2 and s['gone'] == 1 and s['cur'] == 1 and s['hint'] == 'Card 2 of 8', s)
        await turn(p, 'key'); s = await p.evaluate(ST)
        check(s['up'] == 3 and s['gone'] == 2 and s['cur'] == 2, s)
        await p.locator('.slot.cur').focus(); await p.keyboard.press('Enter'); await p.wait_for_selector('.slot.cur[data-state=up][data-i="3"]')
        # away and back mid-pack: the pile comes back at the same card
        await p.click('[data-tab=stats]'); await p.click('[data-tab=open]'); await p.wait_for_selector('.grid.stack')
        s = await p.evaluate(ST); check(s['up'] == 4 and s['cur'] == 3 and s['gone'] == 3, s)
        await p.wait_for_timeout(500); await x.shot('58_stack_up')
        for _ in range(4): await turn(p)
        s = await p.evaluate(ST)
        check(s['up'] == 8 and s['stack'] == 1 and s['sum'] == 1 and 'whole pack' in s['hint'], s)
        await p.click('.slot.cur', force=True); await p.wait_for_selector('.grid:not(.stack)')
        s = await p.evaluate(ST); check(s['stack'] == 0 and s['up'] == 8 and s['gone'] == 0 and s['sum'] == 1, s)
        await p.click('.slot >> nth=0'); await p.wait_for_selector('.zcard'); await p.keyboard.press('Escape')   # the grid's cards zoom as before
        # the other games: 10 cards
        for g in ('pkmn', 'mtg', 'ygo'):
            await game(p, g); await p.click('[data-act=open]'); await p.wait_for_selector('.grid.stack .slot.cur')
            s = await p.evaluate(ST); check(s['stack'] == 1 and s['n'] >= 9 and s['fits'] and s['w'] >= 300, (g, s))
        # Settings: off = the grid, at once and for the next packs
        await p.click('#setsbtn'); await p.uncheck('[data-stack]')
        check((await p.evaluate(LS('prefs'))).get('stack') is False, 'saved off')
        check(await p.locator('.grid.stack').count() == 0 and await p.locator('.grid .slot').count() >= 9, 'the shown pack becomes the grid')
        await p.keyboard.press('Escape')
        await p.click('[data-act=another]'); await p.click('[data-act=open]'); await p.wait_for_selector('.slot')
        check(await p.locator('.grid.stack').count() == 0 and await p.locator('#swipetip').count() == 1, 'the grid while switched off')
        await p.click('#setsbtn'); await p.check('[data-stack]')
        check('stack' not in await p.evaluate(LS('prefs')), 'on again is the default')
        check(await p.locator('.grid.stack').count() == 1, 'back to the pile')
        check(not x.errors, x.errors)


async def s_stack_phone(b):
    """Phone: the pile and its buttons fit the screen; taps and a sideways swipe turn the cards."""
    async with Ctx(b, stack=True, **PHONE) as x:
        await x.go(); p = x.p
        await p.tap('[data-act=open]'); await p.wait_for_selector('.grid.stack .slot.cur')
        s = await p.evaluate(ST); check(s['fits'] and s['w'] >= 240 and s['n'] == 8, s)
        await p.tap('.slot.cur'); await p.wait_for_selector('.slot.cur[data-state=up]')
        bb = await p.locator('.slot.cur').bounding_box(); cx, cy = bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2
        await p.evaluate('''([x, y]) => { const c = document.querySelector('.slot.cur'), ev = (t, px) => c.dispatchEvent(new PointerEvent(t,
            {bubbles: true, isPrimary: true, pointerType: 'touch', clientX: px, clientY: y})); ev('pointerdown', x); ev('pointerup', x - 90) }''', [cx, cy])
        await p.wait_for_selector('.slot.cur[data-i="1"][data-state=up]', timeout=8000)
        s = await p.evaluate(ST); check(s['gone'] == 1 and s['up'] == 2 and s['fits'], s)
        # tilt by moving the phone: two readings of the motion sensor lean the top card; off puts it back
        g = await p.evaluate('''async () => { const B = window.__bps, ok = await B.gyroOn(), ev = (b, g) => dispatchEvent(new DeviceOrientationEvent('deviceorientation', {beta: b, gamma: g}));
            ev(40, 0); ev(40, 15); await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
            const c = document.querySelector('.slot.cur'), t = c.querySelector('.tilt').style.transform, hov = c.classList.contains('hov');
            B.gyroOff(); await new Promise(r => setTimeout(r, 1500)); return {ok, t, hov, after: c.querySelector('.tilt').style.transform, hov2: c.classList.contains('hov')} }''')
        check(g['ok'] and 'rotateY(' in g['t'] and 'rotateY(0.0deg)' not in g['t'] and g['hov'] and not g['after'] and not g['hov2'], g)
        await p.evaluate('document.body.classList.add("reduce")'); await p.wait_for_timeout(500); await x.shot('59_stack_phone')
        check(not x.errors, x.errors)


async def s_stack_flick(b):
    """Physics: the pile's face-up top card can be dragged; a short drag springs back, a long one or a flick sends it away."""
    async with Ctx(b, stack=True) as x:
        await x.go(); p = x.p
        await p.click('[data-act=open]'); await p.wait_for_selector('.grid.stack .slot.cur')
        await p.click('.slot.cur'); await p.wait_for_selector('.slot.cur[data-state=up]')
        bb = await p.locator('.slot.cur').bounding_box(); cx, cy = bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2
        get = '''(() => { const c = document.querySelector('.slot[data-i="0"]'); return {dx: parseFloat(c.style.getPropertyValue('--dx')) || 0,
            drag: c.classList.contains('drag'), gone: c.classList.contains('gone'), gx: c.style.getPropertyValue('--gx'),
            cur: +document.querySelector('.slot.cur').dataset.i} })()'''
        # a short drag: the card follows, then the spring brings it home and it is still the top card
        await p.mouse.move(cx, cy); await p.mouse.down(); await p.mouse.move(cx + 40, cy, steps=8); await p.wait_for_timeout(120)
        s = await p.evaluate(get); check(s['drag'] and 30 < s['dx'] < 50 and not s['gone'], s)
        await p.wait_for_timeout(400); await p.mouse.up(); await p.wait_for_timeout(1500)
        s = await p.evaluate(get); check(not s['drag'] and s['dx'] == 0 and not s['gone'] and s['cur'] == 0, s)
        # a long drag to the right: it flies off to the right and the next card turns
        await p.mouse.move(cx, cy); await p.mouse.down(); await p.mouse.move(cx + bb['width'] * .6, cy, steps=6); await p.mouse.up()
        await p.wait_for_selector('.slot.cur[data-i="1"][data-state=up]', timeout=8000)
        s = await p.evaluate(get); check(s['gone'] and s['gx'] == '1' and s['cur'] == 1, s)
        # a quick flick to the left over a short distance also sends the card away
        await p.wait_for_timeout(500)
        await p.mouse.move(cx, cy); await p.mouse.down(); await p.mouse.move(cx - 60, cy, steps=2); await p.mouse.up()
        await p.wait_for_selector('.slot.cur[data-i="2"]', timeout=8000)
        g = await p.evaluate('document.querySelector(\'.slot[data-i="1"]\').style.getPropertyValue("--gx")'); check(g == '-1', g)
        check(not x.errors, x.errors)
