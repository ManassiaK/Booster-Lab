"""Opening one pack: the wrapper and its hover, the tear, flipping, Skip waits for images, phone swipes."""
import json
from helpers import Ctx, SHOTS, PHONE, ctr, game, pack_check

SERIAL = {'pack_hover'}   # timing checks: run alone so CPU load can't skew them


async def s_pack_hover(b):
    """Hover never jiggles the float; the tilt follows the cursor; the rip sound; mute; the Noctara wrapper."""
    async with Ctx(b) as x:
        await x.go(); p = x.p
        await p.wait_for_timeout(500)
        await x.shot('01_orig_pack')
        pk = await p.locator('#pack').bounding_box()
        await p.evaluate('''() => { const el = document.querySelector('#pack'); window.__samp = []; window.__sampOn = true;
          const f = t => { if (!window.__sampOn) return; const cs = getComputedStyle(el), m = new DOMMatrix(cs.transform);
            window.__samp.push({t, a: Math.atan2(m.b, m.a) * 180 / Math.PI, ty: m.f, ry: parseFloat(cs.getPropertyValue('--ry')) || 0,
              anim: cs.animationName + '|' + cs.animationDuration + '|' + cs.animationPlayState}); requestAnimationFrame(f) };
          requestAnimationFrame(f) }''')
        for i in range(10):
            await p.mouse.move(pk['x'] + pk['width'] * (0.85 if i % 2 else 0.15), pk['y'] + pk['height'] * 0.2)
            await p.wait_for_timeout(50)
            await p.mouse.move(pk['x'] - 120, pk['y'] + pk['height'] * 0.5)
            await p.wait_for_timeout(50)
        await p.wait_for_timeout(700)
        samp = await p.evaluate('window.__sampOn = false, window.__samp')
        def rate(key):   # fastest change over any ~1-frame window (>= 16 ms; headless rAF can run far above 60 fps)
            out, j = 0, 0
            for i, a in enumerate(samp):
                j = max(j, i + 1)
                while j < len(samp) and samp[j]['t'] - a['t'] < 16: j += 1
                if j < len(samp): out = max(out, abs(samp[j][key] - a[key]) / (samp[j]['t'] - a['t']))
            return out
        anims = {s['anim'] for s in samp}
        jig = {'frames': len(samp), 'anims': sorted(anims), 'float_deg_per_ms': round(rate('a'), 4), 'float_px_per_ms': round(rate('ty'), 4),
               'tilt_deg_per_ms': round(rate('ry'), 3), 'max_tilt': round(max(abs(s['ry']) for s in samp), 2), 'tilt_at_rest': samp[-1]['ry']}
        print('hover jiggle:', jig)
        assert anims == {'wob|4.6s|running'}, 'the float animation must never change on hover'
        assert jig['float_deg_per_ms'] < 0.012 and jig['float_px_per_ms'] < 0.03, 'the float pose jumped'
        assert jig['max_tilt'] > 2 and jig['tilt_deg_per_ms'] < 0.3, 'tilt should follow the cursor without snapping'
        assert abs(jig['tilt_at_rest']) < 0.05, 'tilt should ease back to rest after leaving'
        await p.mouse.move(pk['x'] + pk['width'] * 0.8, pk['y'] + pk['height'] * 0.25)
        await p.wait_for_timeout(600)
        await x.shot('01b_orig_pack_hover', el='.packwrap')
        # the idle float is small, and fades to nothing while hovering (its size follows --lift)
        flt = '''async () => { const el = document.querySelector('#pack'), a = [], y = []; const t0 = performance.now();
          while (performance.now() - t0 < 2400) { const m = new DOMMatrix(getComputedStyle(el).transform); a.push(Math.abs(Math.atan2(m.b, m.a) * 180 / Math.PI)); y.push(Math.abs(m.f));
            await new Promise(r => requestAnimationFrame(r)) } return {deg: +Math.max(...a).toFixed(3), px: +Math.max(...y).toFixed(2)} }'''
        hov = await p.evaluate(flt)
        await p.mouse.move(5, 5); await p.wait_for_timeout(700)
        idle = await p.evaluate(flt)
        print('float while hovering / idle:', hov, idle)
        assert hov['deg'] < 0.05 and hov['px'] < 0.3, hov
        assert 0.15 < idle['deg'] <= 0.41 and idle['px'] <= 3.05, idle
        # the rip sound, rendered offline: not silent, not clipping, different every time; mute silences it
        snd = await p.evaluate('''async () => { const S = window.__bps.S, keep = {ctx: S.ctx, master: S.master};
          const run = async () => { const o = new OfflineAudioContext(2, 44100 * 1.3, 44100); S.ctx = o; S._nb = null; S.vb = null;
            S.master = o.createGain(); S.master.gain.value = .55; S.master.connect(o.destination);
            S.tearAt('pinch', 0); S.tearAt('rip', .12); S.tearAt('peek', .57); const b = await o.startRendering();
            let pk = 0, ss = 0, n = 0, late = 0; for (let ch = 0; ch < 2; ch++) { const d = b.getChannelData(ch);
              for (let i = 0; i < d.length; i++) { const x = d[i]; pk = Math.max(pk, Math.abs(x)); ss += x * x; n++; if (i > 44100 * .2 && i < 44100 * .5) late = Math.max(late, Math.abs(x)) } }
            return {pk, rms: Math.sqrt(ss / n), late, sig: Array.from(b.getChannelData(0).slice(9000, 9006)).join()} };
          const a = await run(), b = await run(); Object.assign(S, keep); S._nb = null; S.vb = null;
          return {peak: +a.pk.toFixed(3), rms: +a.rms.toFixed(4), ripping: a.late > .02, differs: a.sig !== b.sig, keys: Object.keys(window.__bps.S.P).length} }''')
        print('rip sound (offline render):', snd)
        assert 0.08 < snd['peak'] < 0.9 and snd['rms'] > 0.005 and snd['ripping'] and snd['differs'] and snd['keys'] == 21, snd
        await p.click('#mute'); assert not await p.evaluate('!!window.__bps.S.ok()'), 'mute must silence the sound'
        await p.click('#mute'); assert await p.evaluate('!!window.__bps.S.ok()'), 'unmute brings it back'
        oi = await pack_check(x, '01e_orig'); print('orig pack:', oi)
        assert 'g-orig' in oi['face'] and oi['art'] == ''
        return x.errors


async def s_single_pack(b):
    """The staged tear, face-down tilt, drag-to-flip in every direction, hover tilt and zoom."""
    async with Ctx(b) as x:
        await x.go(); p = x.p
        pk = await p.locator('#pack').bounding_box()
        await p.mouse.move(pk['x'] + pk['width'] * 0.8, pk['y'] + pk['height'] * 0.25); await p.wait_for_timeout(600)
        pose = 'JSON.stringify((cs=>{const m=new DOMMatrix(cs.transform);return [Math.atan2(m.b,m.a)*180/Math.PI,m.f,cs.animationName,cs.animationPlayState]})(getComputedStyle(document.querySelector("#pack"))))'
        before = json.loads(await p.evaluate(pose))
        await p.evaluate('''() => { const p = document.querySelector('#pack'); window.__ph = [];
          const f = () => { if (!p.isConnected) return; for (const c of ['pinch', 'rip', 'peek', 'drop']) if (p.classList.contains(c) && !window.__ph.includes(c)) window.__ph.push(c); requestAnimationFrame(f) }; f() }''')
        await p.click('#pack', force=True)
        after = json.loads(await p.evaluate(pose))
        print('tear pose before/after:', [round(v, 2) if isinstance(v, float) else v for v in before], [round(v, 2) if isinstance(v, float) else v for v in after])
        assert after[2:] == ['wob', 'paused'] and abs(after[0] - before[0]) < 0.5 and abs(after[1] - before[1]) < 3, 'tear should freeze the float, not snap it'
        for ms, name in ((330, '01c_orig_mid_tear'), (330, '01d_orig_peek')):
            await p.wait_for_timeout(ms)
            try: await x.shot(name, el='.packbox')
            except Exception as e: print('skipped', name, '(the tear had already finished on this slow machine):', str(e)[:60])
        await p.wait_for_selector('.slot', timeout=3000)
        ph = await p.evaluate('window.__ph'); print('tear phases:', ph)
        btns = await p.evaluate('[...document.querySelectorAll(".actions .btn")].map(b => b.dataset.act + (b.classList.contains("primary") ? "*" : ""))')
        print('reveal buttons:', btns); assert btns == ['another*', 'open10'], 'no Reveal all; Open another is the gold button'
        assert ph == ['pinch', 'rip', 'peek', 'drop'], ph
        await p.wait_for_timeout(1200)
        await x.shot('02_orig_dealt')
        # face-down cards follow the cursor too (QOL), and drop it when it leaves
        b0 = await p.locator('.slot').nth(0).bounding_box()
        await p.mouse.move(b0['x'] + b0['width'] * .85, b0['y'] + b0['height'] * .15, steps=3); await p.wait_for_timeout(250)
        bt = await p.evaluate('({tf: document.querySelector(".slot .tilt").style.transform, st: document.querySelector(".slot").dataset.state, hov: document.querySelector(".slot").classList.contains("hov")})')
        await x.shot('02b_back_tilt')
        await p.mouse.move(5, 5)   # the spring settles
        try: await p.wait_for_function('!document.querySelector(".slot").classList.contains("hov")', timeout=10000)
        except Exception: pass
        print('face-down tilt:', bt); assert bt['st'] == 'down' and 'rotateY' in bt['tf'] and bt['hov'], bt
        assert await p.evaluate('document.querySelector(".slot .tilt").style.transform') == '', 'tilt clears on leave'
        # hold and drag to flip: right along row 1, down, left along row 2 (8 cards: two rows of 4)
        bbs = [await p.locator('.slot').nth(i).bounding_box() for i in range(8)]
        assert bbs[4]['y'] > bbs[3]['y'] + 50 and abs(bbs[0]['y'] - bbs[3]['y']) < 2, 'expected two rows of 4'
        await p.mouse.move(*ctr(bbs[0])); await p.mouse.down()
        await p.mouse.move(*ctr(bbs[3]), steps=4)
        await p.mouse.move(*ctr(bbs[7]), steps=2)
        await p.mouse.move(*ctr(bbs[4]), steps=4)
        await p.mouse.up()
        dirs = await p.evaluate('[...document.querySelectorAll(".slot")].map(s=>s.classList.contains("fl")?"l":s.classList.contains("fu")?"u":s.classList.contains("fd")?"d":"r")')
        print('drag flip directions:', ''.join(dirs))
        assert dirs == list('rrrrlll') + ['d'], dirs
        await p.wait_for_selector('.sum', timeout=20000)
        o = await p.evaluate('({up:document.querySelectorAll(".slot[data-state=up]").length,zoom:document.querySelector("#zoom").hidden,tip:!!document.querySelector("#swipetip"),swiping:document.body.classList.contains("swiping")})')
        print('after drag:', o)
        assert o == {'up': 8, 'zoom': True, 'tip': False, 'swiping': False}, 'every card should flip, no zoom, tip gone'
        await p.wait_for_timeout(600)
        await x.shot('03_orig_revealed', full=True)
        last = p.locator('.slot').last
        bb = await last.bounding_box()
        await p.mouse.move(bb['x'] + bb['width'] * 0.8, bb['y'] + bb['height'] * 0.2); await p.wait_for_timeout(300)
        await last.screenshot(path=str(SHOTS / '04_tilt.png'))
        await last.click(); await p.wait_for_selector('#zoom:not([hidden])'); await p.wait_for_timeout(400)
        await x.shot('05_zoom')
        await p.keyboard.press('Escape')
        return x.errors


async def s_instant_images(b):
    """Skip on a set with real images: face-down with a count until every image is in, then all at once. A saved Instant
    (gone since 2026-12-03) starts as Turbo."""
    async with Ctx(b) as x:
        await x.go(); p = x.p
        await game(p, 'pkmn')
        await p.evaluate('localStorage.setItem("bps.prefs", JSON.stringify(Object.assign(JSON.parse(localStorage.getItem("bps.prefs")), {o10d: "instant"})))')
        await p.reload(); await p.wait_for_selector('#pack', timeout=15000)
        assert await p.evaluate('window.__bps.prefs.o10d') == 'turbo', 'a saved Instant becomes Turbo'
        await p.click('[data-act=open10]'); await p.click('[data-act=skip10]'); await p.wait_for_timeout(150)
        wt = await p.evaluate('({prog: (document.querySelector("#bprog") || {}).textContent || "", static: document.querySelectorAll(".brows.static").length, up: document.querySelectorAll(".mini.up").length})')
        print('instant, waiting for images:', wt)
        assert wt['static'] == 0 and wt['up'] == 0 and 'Getting your cards ready' in wt['prog'], wt
        await p.wait_for_selector('.brows.static', timeout=15000); await p.wait_for_timeout(100)
        im = await p.evaluate('(a => ({n: a.length, loaded: a.filter(i => i.complete && i.naturalWidth > 0).length}))([...document.querySelectorAll(".mini img")])')
        print('instant, images when shown:', im)
        assert im['n'] >= 90 and im['loaded'] >= im['n'] - 2, 'cards were shown before their images loaded'
        await x.shot('06d_open10_instant')
        return x.errors


async def s_phone_swipe(b):
    """Phone: one touch swipe flips the cards on screen; swipes off the cards or on face-up cards still scroll."""
    async with Ctx(b, **PHONE) as x:
        await x.go(); p = x.p
        await p.wait_for_timeout(400)
        await x.shot('17_m_pack')
        await p.tap('#pack', force=True); await p.wait_for_selector('.slot'); await p.wait_for_timeout(900)
        tip = await p.evaluate('(t => t && getComputedStyle(t.querySelector(".tt")).display !== "none" && getComputedStyle(t.querySelector(".tm")).display === "none")(document.querySelector("#swipetip"))')
        assert tip, 'phones should show the swipe tip'
        tb = await p.evaluate('(r => [r.left + r.width / 2 - 60, r.top + r.height / 2])(document.querySelector("#swipetip").getBoundingClientRect())')
        await x.touch([tb, [tb[0] + 120, tb[1]]])   # from the middle: a swipe from the screen edge is the browser's back gesture
        assert await p.locator('.slot[data-state=up]').count() == 0, 'a swipe that starts off the cards must not flip anything'
        await p.evaluate('scrollTo(0, 0)'); await p.wait_for_timeout(100)
        c = await p.evaluate('[...document.querySelectorAll(".slot")].map(s => (r => [Math.round(r.left + r.width / 2), Math.round(r.top + r.height / 2), Math.round(r.top)])(s.getBoundingClientRect()))')
        vh = await p.evaluate('innerHeight'); vis = [q for q in c if q[1] < vh - 30]   # a finger can only reach what's on screen
        rows = {}
        for cx, cy, top in vis: rows.setdefault(top, []).append([cx, cy])
        path = []
        for i, top in enumerate(sorted(rows)): path += sorted(rows[top], reverse=bool(i % 2))   # snake through the rows
        sy0 = await p.evaluate('scrollY')
        await x.touch(path)
        await p.wait_for_timeout(1300)   # suspense on rare cards
        o = await p.evaluate('({up: document.querySelectorAll(".slot[data-state=up]").length, n: document.querySelectorAll(".slot").length, zoom: document.querySelector("#zoom").hidden, sy: scrollY, swiping: document.body.classList.contains("swiping")})')
        print('touch swipe:', o, '| on screen', len(vis), 'in', len(rows), 'rows | scrollY before', sy0)
        assert o['up'] == len(vis) and o['zoom'] and not o['swiping'] and abs(o['sy'] - sy0) < 2, 'one touch swipe over the cards on screen flips them all, without scrolling or zooming'
        if len(vis) < len(c):   # the rest: scroll down (from a face-up card) and swipe again
            await x.touch([[vis[0][0], vis[-1][1]], [vis[0][0], vis[-1][1] - 300]], steps=6); await p.wait_for_timeout(300)
            c2 = await p.evaluate('[...document.querySelectorAll(".slot[data-state=down]")].map(s => (r => [r.left + r.width / 2, r.top + r.height / 2])(s.getBoundingClientRect()))')
            assert c2 and all(cy < vh for _, cy in c2), f'scrolling from a face-up card should bring the rest on screen: {c2}'
            await x.touch([[c2[0][0] - 30, c2[0][1]]] + [[cx + 30, cy] for cx, cy in c2]); await p.wait_for_timeout(1300)
            left = await p.locator('.slot[data-state=down]').count(); print('after scrolling and a second swipe, face-down left:', left)
            assert left == 0
        await p.wait_for_selector('.sum', timeout=20000); await p.wait_for_timeout(400)
        await x.touch([[c[0][0], c[0][1]], [c[0][0], c[0][1] - 250]], steps=6)
        sy1 = await p.evaluate('scrollY'); print('swipe up on a face-up card scrolls:', sy1)
        assert sy1 > 50 and await p.locator('#zoom').is_hidden(), 'face-up cards must still scroll the page'
        await p.evaluate('scrollTo(0, 0)')
        await x.shot('18_m_revealed', full=True)
        return x.errors
