"""Mocked end-to-end test for booster-pack-simulator.html: every flow, no real network.

All traffic is answered from the mock data in helpers.py (Pokémon data files, Scryfall, YGOPRODeck, generated
images). Each scenario runs in its own fresh browser context; up to 4 run at once, and the timing-sensitive ones
(SERIAL) run alone at the end. Screenshots go to tests/shots/. Math.random is seeded, so packs repeat run to run.

Run:  py tests/test_mocked.py              all scenarios
      py tests/test_mocked.py podium phone  only scenarios whose name contains a word
      py tests/test_mocked.py -j 1          one at a time
Pass: every scenario PASS (each fails on any page error or unexpected console error/warning).
"""
import asyncio, json
from urllib.parse import urlparse, parse_qs
from helpers import (Ctx, PHONE, PAGE, handle, check, st, game, reveal_all, finish_open10, LS, cli,
                     PK_RAR, MT_RAR, YG_RAR, pk_cards, CALLS, OUT)   # noqa: F401  (handle/PAGE/OUT re-exported for older imports)

SERIAL = {'pack_hover', 'open10_flow', 'phone_open10'}   # timing checks: run alone so CPU load can't skew them

PODIUM = '''() => ({ranks: [...document.querySelectorAll(".podium .pc")].map(p => +p.dataset.rank), up: [...document.querySelectorAll(".podium .pc.up")].map(p => +p.dataset.rank),
  keys: document.querySelectorAll(".podium .pc[data-k]").length, best1: document.querySelector(".pc.p1").classList.contains("bestcard"),
  distinct: new Set([...document.querySelectorAll(".podium .pc")].map(p => p.dataset.k || p.dataset.kq)).size,
  tiers: [...document.querySelectorAll(".podium .pc")].map(p => +p.className.match(/\\bt(\\d)/)[1])})'''
ctr = lambda b: (b['x'] + b['width'] / 2, b['y'] + b['height'] * 0.4)


async def pack_check(x, tag):
    """The foil wrapper: both pieces, the face, the crinkle texture; then a mid-hover close-up of the pack."""
    p = x.p
    info = await p.evaluate('''() => { const b = document.querySelector('.pbody .pf'), t = document.querySelector('.ptop .pf');
      const art = b && b.querySelector('.art img');
      return {face: b ? b.className : '', both: !!(b && t),
              clip: [document.querySelector('.pbody').style.clipPath.slice(0, 8), document.querySelector('.ptop').style.clipPath.slice(0, 8)],
              crinkle: getComputedStyle(document.documentElement).getPropertyValue('--crinkle').trim().slice(0, 21),
              art: art ? (art.dataset.u || art.dataset.src || '') : '', cards: document.querySelectorAll('.pbase .pcard .back').length} }''')
    bb = await p.locator('#pack').bounding_box()
    await p.mouse.move(bb['x'] + bb['width'] * .75, bb['y'] + bb['height'] * .3, steps=5); await p.wait_for_timeout(500)
    await x.shot(f'{tag}_pack_hover', el='.packbox')
    await p.mouse.move(5, 5); await p.wait_for_timeout(350)
    assert info['both'] and info['clip'] == ['polygon(', 'polygon('] and info['crinkle'] == 'url(data:image/png;ba' and info['cards'] == 3, info
    return info


async def s_odds(b):
    """10k-pack simulation per game matches the expected odds; tier mapping; the Noctara set itself."""
    async with Ctx(b) as x:
        await x.go(); p = x.p
        sim = await p.evaluate('''() => {
          const {buildPack, expected, OSET, tierPkmn, tierMtg, tierYgo} = window.__bps;
          const mk = (game, rar, fn) => ({game, id:'x', name:'x', cards: rar.map((r,i)=>({k:game+i, name:'c'+i, num:i, rarity:r, tier:fn(r)}))});
          const sets = {orig: OSET, pkmn: mk('pkmn', %s, tierPkmn), mtg: mk('mtg', %s, tierMtg), ygo: mk('ygo', %s, tierYgo)};
          const res = {};
          for (const [g, set] of Object.entries(sets)) {
            set._by = null;
            const N = 10000, cnt = {}; let size = new Set(), dup = 0;
            for (let i=0;i<N;i++){ const p = buildPack(set); size.add(p.length); const ks = new Set(p.map(e=>e.c.k)); if (ks.size !== p.length) dup++;
              for (let j=1;j<p.length;j++) if (p[j].t < p[j-1].t) return {err:'not sorted '+g};
              for (const e of p) cnt[e.t] = (cnt[e.t]||0)+1; }
            const ex = expected(set), rows = {};
            for (const t of [1,2,3,4,5,6]) if (ex[t] || cnt[t]) rows[t] = {exp: +(ex[t]||0).toFixed(4), got: +((cnt[t]||0)/N).toFixed(4)};
            res[g] = {sizes:[...size], dup, rows};
          }
          return res;
        }''' % (json.dumps(PK_RAR), json.dumps(MT_RAR), json.dumps(YG_RAR)))
        print('ODDS SIMULATION (cards per pack by tier, 10k packs):', json.dumps(sim))
        check('err' not in sim, sim)
        for g, r in sim.items():
            check(len(r['sizes']) == 1 and r['dup'] == 0, f'{g}: pack size must be fixed and cards unique within a pack: {r}')
            for t, row in r['rows'].items():
                check(abs(row['got'] - row['exp']) <= max(0.02, 0.05 * row['exp']), f'{g} tier {t}: simulated {row["got"]} vs expected {row["exp"]}')
        tiers = await p.evaluate('''() => { const {tierPkmn,tierYgo,tierMtg}=window.__bps;
          const P=['Common','Uncommon','Rare','Rare Holo','Double Rare','Ultra Rare','Illustration Rare','Special Illustration Rare','Hyper Rare','Rare Holo V','Rare Holo VMAX','Rare Secret','Rare Rainbow','Trainer Gallery Rare Holo','ACE SPEC Rare','Rare Holo EX','Radiant Rare','Amazing Rare','Rare Holo Star','Promo',null];
          const Y=['Common','Short Print','Super Short Print','Rare','Super Rare','Ultra Rare','Secret Rare','Ultimate Rare','Ghost Rare','Starlight Rare','Quarter Century Secret Rare','Gold Rare','Platinum Secret Rare',"Collector's Rare",'Grand Master Rare'];
          return {P:Object.fromEntries(P.map(r=>[r,tierPkmn(r)])),Y:Object.fromEntries(Y.map(r=>[r,tierYgo(r)])),M:['common','uncommon','rare','mythic','special','bonus'].map(tierMtg)} }''')
        print('TIERS', json.dumps(tiers))
        # every name above is known; an invented one gets a fallback tier and is counted for the live report
        unk = await p.evaluate('''(() => { const B = window.__bps, before = JSON.stringify(B.UNK);
          return {before, t: [B.tierPkmn('Mega Sparkle Rare'), B.tierMtg('timeshifted'), B.tierYgo('Plasma Rare')], after: B.UNK} })()''')
        print('unknown rarities:', unk)
        check(unk == {'before': '{}', 't': [3, 1, 3], 'after': {'pkmn': {'mega sparkle rare': 1}, 'mtg': {'timeshifted': 1}, 'ygo': {'plasma rare': 1}}}, unk)
        g = await p.evaluate('''(C => ({n: C.length, keys: new Set(C.map(c => c.k)).size, nums: new Set(C.map(c => c.num)).size, tiers: [1,2,3,4,5,6].map(t => C.filter(c => c.tier === t).length),
          o1: C.find(c => c.k === 'o1').name, o72: C.find(c => c.k === 'o72').name, o73: C.find(c => c.k === 'o73').name, o78: C.find(c => c.k === 'o78').name, last: C.find(c => c.num === '150').numL,
          epic: C.find(c => c.tier === 4).rarity}))(window.__bps.OSET.cards)''')
        print('noctara set:', g)
        check(g == {'n': 150, 'keys': 150, 'nums': 150, 'tiers': [48, 36, 24, 12, 18, 12], 'o1': 'Cinderwick Fox', 'o72': 'Aurel, Crown of Noon', 'o73': 'Sunmaw Ascendant',
                    'o78': 'The Endless Morning', 'last': '150/138', 'epic': 'Epic'}, f'the 78 original cards keep their keys; tier 4 is Epic: {g}')
        return x.errors


async def s_card_keys(b):
    """Card keys (k) never change: saved collections are keyed by them. Known cards from each source, and Noctara."""
    async with Ctx(b) as x:
        await x.go(); p = x.p
        k = await p.evaluate('''async () => { const G = window.__bps.GAMES, nop = () => {};
          const pk = await G.pkmn.cards({id: 'sv9', total: 180}, nop), mt = await G.mtg.cards({id: 'tst', total: 266}, nop), yg = await G.ygo.cards({id: 'Phantom Test', name: 'Phantom Test', total: 101}, nop);
          const O = window.__bps.OSET.cards, on = id => (O.find(c => c.k === id) || {}).name;
          return {pkmn: [pk[0].k, pk[pk.length - 1].k], mtg: [mt.find(c => c.name === 'Spell 0').k, mt.find(c => c.name === 'Day // Night').k],
                  ygo: [yg.find(c => c.name === 'Duelist 2').k, yg.filter(c => c.name === 'Duelist 1').map(c => c.k).sort()],
                  orig: [on('o1'), on('o78'), on('o79'), on('o150')]} }''')
        print('card keys:', k)
        check(k == {'pkmn': ['sv9-1', 'sv9-160'], 'mtg': ['mtg-0', 'mtg-dfc'],
                    'ygo': ['1002_PHTS-EN002_(X)', ['1001_PHTS-EN001_(X)', '1001_PHTS-EN001_Grand Master Rare']],
                    'orig': ['Cinderwick Fox', 'The Endless Morning', 'Sparkling Newt', 'Crown of First Light']},
              f'card keys changed (saved collections would lose cards): {k}')
        return x.errors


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
        await p.wait_for_timeout(330); await x.shot('01c_orig_mid_tear', el='.packbox')
        await p.wait_for_timeout(330); await x.shot('01d_orig_peek', el='.packbox')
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
        await p.mouse.move(5, 5); await p.wait_for_timeout(250)
        print('face-down tilt:', bt); assert bt['st'] == 'down' and 'rotateY' in bt['tf'] and bt['hov'], bt
        assert await p.evaluate('document.querySelector(".slot .tilt").style.transform') == '', 'tilt clears on leave'
        # hold and drag to flip: right along row 1, down, left along row 2 (10 mouse moves in all)
        bbs = [await p.locator('.slot').nth(i).bounding_box() for i in range(10)]
        assert bbs[5]['y'] > bbs[4]['y'] + 50 and abs(bbs[0]['y'] - bbs[4]['y']) < 2, 'expected two rows of 5'
        await p.mouse.move(*ctr(bbs[0])); await p.mouse.down()
        await p.mouse.move(*ctr(bbs[4]), steps=4)
        await p.mouse.move(*ctr(bbs[9]), steps=2)
        await p.mouse.move(*ctr(bbs[5]), steps=4)
        await p.mouse.up()
        dirs = await p.evaluate('[...document.querySelectorAll(".slot")].map(s=>s.classList.contains("fl")?"l":s.classList.contains("fu")?"u":s.classList.contains("fd")?"d":"r")')
        print('drag flip directions:', ''.join(dirs))
        assert dirs == list('rrrrrllll') + ['d'], dirs
        await p.wait_for_selector('.sum', timeout=20000)
        o = await p.evaluate('({up:document.querySelectorAll(".slot[data-state=up]").length,zoom:document.querySelector("#zoom").hidden,tip:!!document.querySelector("#swipetip"),swiping:document.body.classList.contains("swiping")})')
        print('after drag:', o)
        assert o == {'up': 10, 'zoom': True, 'tip': False, 'swiping': False}, 'every card should flip, no zoom, tip gone'
        await p.wait_for_timeout(600)
        await x.shot('03_orig_revealed', full=True)
        last = p.locator('.slot').last
        bb = await last.bounding_box()
        await p.mouse.move(bb['x'] + bb['width'] * 0.8, bb['y'] + bb['height'] * 0.2); await p.wait_for_timeout(300)
        await last.screenshot(path=str(OUT / '04_tilt.png'))
        await last.click(); await p.wait_for_selector('#zoom:not([hidden])'); await p.wait_for_timeout(400)
        await x.shot('05_zoom')
        await p.keyboard.press('Escape')
        return x.errors


async def s_open10_flow(b):
    """One pack, then Open 10: tear scene, pack-by-pack reveal, Skip, podium; Binder; Stats (facts, money, prices)."""
    async with Ctx(b) as x:
        await x.go(); p = x.p
        await p.click('#pack', force=True); await p.wait_for_selector('.slot'); await reveal_all(p)
        await p.click('[data-act=open10]')
        await p.wait_for_function('document.querySelectorAll(".r10grid .pack").length === 10', timeout=2000)   # the second row comes 2 frames later
        sc = await p.evaluate('''() => ({packs: document.querySelectorAll('.r10grid .pack').length, main: document.querySelectorAll('#pack').length,
          cuts: new Set([...document.querySelectorAll('.r10grid .ptop')].map(p => p.style.clipPath)).size, brows: document.querySelectorAll('.brows').length})''')
        print('open 10 tear scene:', sc)
        assert sc == {'packs': 10, 'main': 0, 'cuts': 10, 'brows': 0}, sc
        await p.wait_for_timeout(1150)
        await x.shot('06b_open10_tearing')
        torn = await p.evaluate('document.querySelectorAll(".r10grid .pack.rip").length')
        assert torn == 10, f'all 10 packs should be ripping by now, got {torn}'
        await p.wait_for_selector('.brows', timeout=3000)
        o = await p.evaluate('({hero:document.querySelectorAll(".bestcard").length,bar:!!document.querySelector(".bulkbar"),tally:document.querySelector("#btally").textContent,'
                             'up:document.querySelectorAll(".mini.up").length,keys:document.querySelectorAll(".mini[data-k]").length,titles:document.querySelectorAll(".mini[title]").length,n:document.querySelectorAll(".mini").length})')
        print('open 10 at start:', o)
        assert o == {'hero': 0, 'bar': True, 'tally': '', 'up': 0, 'keys': 0, 'titles': 0, 'n': 100}, 'nothing should be revealed or spoiled at the start'
        await p.wait_for_timeout(2600)
        o = await p.evaluate('({up:document.querySelectorAll(".mini.up").length,keys:document.querySelectorAll(".mini[data-k]").length,done:document.querySelectorAll(".brow.done").length,'
                             'rsum:(document.querySelector(".brow.done .rsum")||{}).textContent,tally:document.querySelector("#btally").textContent,hero:document.querySelectorAll(".bestcard").length})')
        print('open 10 after 2.6 s:', o)
        assert 0 < o['up'] < 100 and o['keys'] == o['up'] and o['done'] >= 1 and 'best:' in o['rsum'] and o['tally'] and o['hero'] == 0, o
        await x.shot('06a_open10_live')
        mw = await p.evaluate('Math.round(document.querySelector(".mini").getBoundingClientRect().width)')
        sw = await p.evaluate('document.documentElement.scrollWidth')
        print('open 10 card width (desktop):', mw, '| scrollWidth', sw); assert mw >= 110 and sw <= 1280, (mw, sw)
        await p.set_viewport_size({'width': 1920, 'height': 1080}); await p.wait_for_timeout(300)
        mw2 = await p.evaluate('Math.round(document.querySelector(".mini").getBoundingClientRect().width)')
        sw2 = await p.evaluate('document.documentElement.scrollWidth')
        await x.shot('06c_open10_wide')
        print('open 10 card width (1920 wide):', mw2, '| scrollWidth', sw2); assert mw2 >= 140 and sw2 <= 1920, (mw2, sw2)
        await p.set_viewport_size({'width': 1280, 'height': 900}); await p.wait_for_timeout(200)
        await p.click('[data-act=skip10]'); await p.wait_for_selector('.brows.static')
        o = await p.evaluate('({hero:document.querySelectorAll(".bestcard").length,keys:document.querySelectorAll(".mini[data-k]").length,bar:!!document.querySelector(".bulkbar")})')
        assert o == {'hero': 1, 'keys': 100, 'bar': False}, o
        # finale podium: top 3 distinct cards, best in the middle, face-down and unzoomable at first, then turned #3, #2, #1
        p0 = await p.evaluate(PODIUM); print('podium at start:', p0)
        assert p0['ranks'] == [2, 1, 3] and p0['up'] == [] and p0['keys'] == 0 and p0['best1'] and p0['distinct'] == 3, p0
        assert p0['tiers'][1] >= max(p0['tiers'][0], p0['tiers'][2]) and p0['tiers'][0] >= p0['tiers'][2], 'best in the middle, #2 left, #3 right'
        await p.wait_for_timeout(1150)
        p1 = await p.evaluate(PODIUM); print('podium after 1.15 s:', p1['up'])
        assert sorted(p1['up']) == [2, 3], 'the #3 and #2 cards turn before the best one'
        await x.shot('06e_open10_podium_mid')
        await p.wait_for_timeout(1500)
        p2 = await p.evaluate(PODIUM); print('podium after 2.65 s:', p2['up'], '| zoomable', p2['keys'])
        assert sorted(p2['up']) == [1, 2, 3] and p2['keys'] == 3, p2
        await p.wait_for_timeout(500)
        await x.shot('06_open10', full=True)
        await p.click('[data-tab=binder]'); await p.wait_for_timeout(200); await p.click('[data-tab=open]'); await p.wait_for_timeout(200)
        p3 = await p.evaluate(PODIUM); assert sorted(p3['up']) == [1, 2, 3] and p3['keys'] == 3, f'coming back to the tab shows the podium face-up: {p3}'
        # binder + stats
        await p.click('[data-tab=binder]'); await p.wait_for_timeout(500)
        await x.shot('07_binder', full=True)
        await p.click('[data-act=seg][data-val=miss]'); await p.wait_for_timeout(200)
        await p.click('[data-tab=stats]'); await p.wait_for_timeout(500)
        await x.shot('08_stats', full=True)
        # tier 4 is called Epic (owner, 2026-12-03: "a foil Holo" was confusing); no "Holo" left in the Stats text
        ep = await p.evaluate('({row: [...document.querySelectorAll(".odds td.r")].map(td => td.textContent), holo: document.querySelector("#stage").innerText.includes("Holo")})')
        print('tier 4 name in Stats:', ep); assert 'Epic' in ep['row'] and not ep['holo'], ep
        # fun facts (QOL): 10 tiles; today's packs and the tracked counts match the 11 packs opened so far
        ff = await p.evaluate('''() => { const s = JSON.parse(localStorage.getItem("bps.stats")), g = s.sets["orig:gloam"];
          return {tiles: document.querySelectorAll("#facts .mi").length, owned: document.querySelectorAll(".odds td:last-child").length,
            today: Object.values(s.days || {}).reduce((a, b) => a + b, 0), trk: g.trk, trkCards: g.trkCards, newOK: g.newC > 0 && g.newC <= g.trkCards,
            best: !!s.bestPack, luck: document.querySelector("#facts .mi b").textContent} }''')
        print('fun facts:', ff)
        assert ff['tiles'] == 11 and ff['owned'] >= 5 and ff['today'] == 11 and ff['trk'] == 11 and ff['trkCards'] == 110 and ff['newOK'] and ff['luck'] != '', ff
        # money: 1 single pack + Open 10 = 11 Noctara packs at $3.99
        s = await p.evaluate(LS('stats'))
        shown = await p.locator('#spent').inner_text()
        print('money after 11 orig packs:', s['cents'], shown, '| set:', s['sets']['orig:gloam']['cents'], '| drought:', s['dry'])
        assert s['packs'] == 11 and s['cents'] == 11 * 399 and s['sets']['orig:gloam']['cents'] == 11 * 399 and shown == '$43.89', s
        assert s['dry']['packs'] + 0 <= 11 and 'unk' not in s['dry'], s['dry']
        # editing a price changes only packs opened afterwards
        await p.click('.prices summary')
        await p.fill('[data-price=orig]', '10'); await p.press('[data-price=orig]', 'Tab'); await p.wait_for_timeout(100)
        pr = await p.evaluate(LS('prefs'))
        assert pr['prices'] == {'orig': 10} and (await p.evaluate(LS('stats')))['cents'] == 4389, 'price edit must not change past spend'
        assert await p.input_value('[data-price=orig]') == '10.00' and await p.get_attribute('[data-setprice]', 'placeholder') == '10.00'
        await x.shot('08b_money_prices', el='#money')
        # tab back restores the bulk view without replaying
        await p.click('[data-tab=open]'); await p.wait_for_timeout(300)
        assert await p.locator('.brows.static').count() == 1, 'bulk restore'
        await p.click('[data-act=another]'); await p.wait_for_selector('#pack')
        await p.click('#pack', force=True); await p.wait_for_selector('.slot')
        s = await p.evaluate(LS('stats')); print('after 1 more orig pack at $10:', s['cents'])
        assert s['cents'] == 4389 + 1000 and s['packs'] == 12, s
        await reveal_all(p)
        assert not await p.evaluate('document.body.classList.contains("realback")'), 'Noctara keeps the original back'
        return x.errors


async def s_pokemon(b):
    """Pokémon from the GitHub data files: pack art, click and fast-diagonal flips, picker, rarity notice."""
    async with Ctx(b) as x:
        await x.go(); p = x.p
        await game(p, 'pkmn'); await p.wait_for_timeout(600)
        await x.shot('09_pkmn_pack')
        pi = await pack_check(x, '09a_pkmn'); print('pkmn pack:', pi)
        assert 'g-pkmn' in pi['face'] and pi['art'].startswith('https://'), pi
        rot = await p.evaluate('''() => { const B = window.__bps, a = B.packArt(B.st.set).map(v => v.u), seen = [];
          for (let i = 0; i < a.length; i++) { B.st.artN++; B.renderPack(); seen.push(document.querySelector('.pbody .art img').dataset.u) }
          return {n: a.length, distinct: new Set(seen).size, tiers: B.packArt(B.st.set).map(v => v.c.tier)} }''')
        print('pkmn pack art variants:', rot)
        assert rot['n'] == 4 and rot['distinct'] == 4 and min(rot['tiers']) >= 3, rot
        n = len(await p.evaluate('window.__bps.st.set.cards')); assert n == len(pk_cards), (n, len(pk_cards))
        await p.click('[data-act=open]')
        await p.wait_for_selector('.slot'); await p.wait_for_timeout(1400)
        await x.shot('09b_pkmn_dealt_backs')   # original Pokémon-color back
        assert (await p.evaluate(LS('stats')))['cents'] == 449, 'one Pokémon pack is $4.49'
        # a plain click still flips one card
        await p.click('.slot >> nth=0'); await p.wait_for_timeout(600)
        assert await p.get_attribute('.slot >> nth=0', 'data-state') == 'up' and await p.locator('#zoom').is_hidden()
        # a fast diagonal with only 2 mouse moves still flips every card on the line (path interpolation)
        bbs = [await p.locator('.slot').nth(i).bounding_box() for i in range(10)]
        a, z = ctr(bbs[0]), ctr(bbs[9])
        hit = await p.evaluate('''([x0,y0,x1,y1]) => [...document.querySelectorAll(".slot")].map((s,i) => { const r = s.getBoundingClientRect(); let k = 0;
            for (let j = 0; j <= 400; j++) { const x = x0 + (x1-x0)*j/400, y = y0 + (y1-y0)*j/400; if (x >= r.left && x <= r.right && y >= r.top && y <= r.bottom) k++ }
            return Math.hypot(x1-x0, y1-y0) * k / 400 >= 20 ? i : -1 }).filter(i => i > 0)''', [*a, *z])
        await p.mouse.move(*a); await p.mouse.down(); await p.mouse.move(*z, steps=2); await p.mouse.up()
        await p.wait_for_timeout(100)
        states = await p.evaluate('[...document.querySelectorAll(".slot")].map(s=>s.dataset.state)')
        print('fast diagonal: cards on the line', hit, '| states', states)
        assert len(hit) >= 3 and all(states[i] != 'down' for i in hit), 'a quick sweep skipped a card'
        assert await p.locator('#zoom').is_hidden(), 'dragging from a revealed card must not open zoom'
        await reveal_all(p); await p.wait_for_timeout(500)
        await x.shot('10_pkmn_revealed', full=True)
        # set picker
        await p.click('#setbtn'); await p.wait_for_selector('.pki'); await p.wait_for_timeout(200)
        names = await p.locator('.pkn').all_inner_texts(); print('pkmn picker sets', names)
        assert names == ['Journey Test', 'Rarity Pending'], names
        await x.shot('11_picker')
        # set with missing rarities -> notice on the pack screen
        await p.click('.pki >> text=Rarity Pending')
        await p.wait_for_selector('#pack', timeout=10000); await p.wait_for_timeout(500)
        notice = await p.locator('.notice').inner_text(); print('rarity notice:', notice[:70])
        await x.shot('11b_pkmn_notice')
        assert not [c for c in x.calls if 'api.pokemontcg.io' in c], 'pokemon must load from GitHub, not the API'
        return x.errors


async def s_magic(b):
    """Magic from Scryfall: default-set rules, the 503 retry, no basics, set without booster data, DFC zoom, real back."""
    async with Ctx(b) as x:
        await x.go(); p = x.p
        await game(p, 'mtg'); await p.wait_for_timeout(500)
        s = await p.evaluate('({n:window.__bps.st.set.cards.length,name:window.__bps.st.set.name,dfc:window.__bps.st.set.cards.find(c=>c.k==="mtg-dfc"),basics:window.__bps.st.set.cards.filter(c=>c.k.startsWith("mtg-basic")).length})')
        print('mtg', s['name'], s['n'], 'basics in pool:', s['basics'], 'dfc img/back:', s['dfc']['img'], s['dfc'].get('imgB'))
        assert s['basics'] == 0 and s['n'] == 266 and s['dfc'].get('imgB'), s
        ub_calls = [c for c in x.calls if 'e%3Aubx' in c or 'e:ubx' in c]
        assert s['name'] == 'Testing Grounds', 'default should skip the UB expansion and the draft_innovation set'
        assert len(ub_calls) == 1 and 'page=2' not in ub_calls[0], ub_calls
        assert not [c for c in x.calls if 'e%3Ambx' in c or 'e:mbx' in c], 'non-expansion set should not be tried first'
        assert await p.evaluate('JSON.parse(localStorage.getItem("bps.prefs")).set.mtg.pick') == 'auto'
        sets_calls = len([c for c in x.calls if c.endswith('api.scryfall.com/sets')])
        assert sets_calls == 2, f'the first /sets call answers 503 and must be retried once (got {sets_calls} calls)'
        nob = await p.evaluate('window.__bps.GAMES.mtg.cards({id:"nob"},()=>{}).then(cs=>({n:cs.length,maxNum:Math.max(...cs.map(c=>+c.num)),island:cs.some(c=>c.name==="Island")}))')
        print('mtg set without booster data -> one print per card, no basics:', nob)
        assert nob == {'n': 60, 'maxNum': 60, 'island': False}, nob
        await x.shot('12_mtg_pack')
        mi = await pack_check(x, '12a_mtg'); print('mtg pack:', mi)
        assert 'g-mtg' in mi['face'] and 'art_crop' in mi['art'], mi
        assert await p.locator('.pbody .picon.on').count() == 1, 'gold set symbol (CSS mask) should show'
        # double-faced card: zoom, flip to the back
        await p.evaluate('window.__bps.zoom(window.__bps.st.set.cards.find(c=>c.k==="mtg-dfc"),false)')
        await p.wait_for_selector('#zoom:not([hidden]) [data-act=zflip]'); await p.wait_for_timeout(300)
        await p.click('[data-act=zflip]'); await p.wait_for_timeout(600)
        back = await p.evaluate('document.querySelector("#zoom .zface img").dataset.u')
        print('dfc zoom after flip shows:', back); assert back.endswith('dfc_b.jpg'), back
        await x.shot('12b_mtg_dfc_back')
        await p.keyboard.press('Escape')
        assert await p.evaluate('document.body.classList.contains("realback")'), 'magic should use the real card back'
        await p.click('#pack', force=True); await p.wait_for_selector('.slot'); await p.wait_for_timeout(1400)
        await x.shot('12c_mtg_dealt_backs')
        assert (await p.evaluate(LS('stats')))['cents'] == 549, 'one Magic pack is $5.49'
        await reveal_all(p); await p.wait_for_timeout(400)
        await x.shot('13_mtg_revealed', full=True)
        return x.errors


async def s_yugioh_saved_data(b):
    """Yu-Gi-Oh!: default-set rules, plain <img>; then Stats: saved data, per-set price, reset prices, clear images,
    reset this set, and a reload served from the cache."""
    async with Ctx(b) as x:
        await x.go(); p = x.p
        await game(p, 'ygo'); await p.wait_for_timeout(500)
        s = await p.evaluate('({n:window.__bps.st.set.cards.length,name:window.__bps.st.set.name})')
        print('ygo', s)
        assert s['n'] == 102, 'expected 101 prints + 1 Grand Master, no New placeholder'
        ci = [parse_qs(urlparse(c).query).get('cardset', [''])[0] for c in x.calls if 'cardinfo.php' in c]
        assert s['name'] == 'Phantom Test', 'default should skip sets with no Commons'
        assert ci == ['Shiny Showcase', 'Phantom Test'], f'name-filtered premium set must not be loaded; no-Commons set rejected by its cards: {ci}'
        ysets = await p.evaluate('window.__bps.GAMES.ygo.sets().then(l=>l.map(s=>s.name))')
        assert 'Future Pack' not in ysets, ysets
        await x.shot('14_ygo_pack')
        yi = await pack_check(x, '14a_ygo'); print('ygo pack:', yi)
        assert 'g-ygo' in yi['face'] and 'printed' in yi['face'] and 'cropped' in yi['art'], yi
        await p.click('#pack', force=True); await p.wait_for_selector('.slot'); await p.wait_for_timeout(1400)
        assert not await p.evaluate('document.body.classList.contains("realback")'), 'ygo uses its original CSS back'
        await x.shot('14b_ygo_dealt_backs')
        await reveal_all(p); await p.wait_for_timeout(400)
        imgs = await p.evaluate('[...document.querySelectorAll(".slot img")].map(i=>i.src.slice(0,30))')
        await x.shot('15_ygo_revealed', full=True)
        assert imgs and all(s.startswith('https:') for s in imgs), f'ygo images should be plain <img> (known no-CORS host): {imgs[:3]}'
        # saved data, shown in Stats
        await p.click('[data-tab=stats]'); await p.wait_for_timeout(800)
        print('saved data:', await p.locator('#saved').inner_text())
        await x.shot('15b_saved_data', full=True)
        s = await p.evaluate(LS('stats'))
        assert s['cents'] == 449 and s['sets']['ygo:Phantom Test']['cents'] == 449, s
        # a per-set price applies to that set only; the price editor stays open across renders
        await p.click('.prices summary')
        await p.fill('[data-setprice]', '7'); await p.press('[data-setprice]', 'Tab'); await p.wait_for_timeout(100)
        assert (await p.evaluate(LS('prefs')))['setPrice'] == {'ygo:Phantom Test': 7}
        await p.click('[data-tab=open]'); await p.click('[data-act=another]'); await p.wait_for_selector('#pack')
        await p.click('#pack', force=True); await p.wait_for_selector('.slot')
        s = await p.evaluate(LS('stats'))
        assert s['cents'] == 449 + 700 and s['sets']['ygo:Phantom Test']['cents'] == 449 + 700, s
        await p.click('[data-tab=stats]'); await p.wait_for_timeout(300)
        assert await p.locator('.prices[open]').count() == 1, 'the price editor should stay open across renders'
        await p.click('[data-act=resetprices]'); await p.wait_for_timeout(100)
        pr = await p.evaluate(LS('prefs'))
        assert 'prices' not in pr and 'setPrice' not in pr and await p.input_value('[data-price=orig]') == '3.99' and await p.input_value('[data-setprice]') == '', pr
        # "Clear saved images" empties IndexedDB
        await p.click('[data-act=clearimgs]'); await p.wait_for_selector('#confirm:not([hidden])')
        await p.click('#confirm [data-r="1"]'); await p.wait_for_timeout(800)
        saved = await p.locator('#saved').inner_text(); print('after clearing images:', saved)
        assert ' 0 saved images' in saved, saved
        # reset this set, with the in-page confirm
        await p.click('[data-act=resetset]'); await p.wait_for_selector('#confirm:not([hidden])')
        await x.shot('16_confirm')
        await p.click('#confirm [data-r="1"]'); await p.wait_for_timeout(300)
        s = await p.evaluate(LS('stats'))
        assert s['cents'] == 0 and 'ygo:Phantom Test' not in s['sets'], f'reset this set should subtract its spend: {s}'
        # reload: the game is remembered and the cards come from the cache (no new card API calls)
        before = len([c for c in x.calls if 'cardinfo.php' in c])
        await p.reload(); await p.wait_for_selector('#pack', timeout=10000)
        after = len([c for c in x.calls if 'cardinfo.php' in c])
        g = await p.evaluate('window.__bps.st.game')
        assert after == before and g == 'ygo', f'reload should reuse the cached cards: cardinfo calls {before} -> {after}, game {g}'
        return x.errors


async def s_instant_images(b):
    """Instant on a set with real images: face-down with a count until every image is in, then all at once."""
    async with Ctx(b) as x:
        await x.go(); p = x.p
        await game(p, 'pkmn')
        await p.evaluate('localStorage.setItem("bps.prefs", JSON.stringify(Object.assign(JSON.parse(localStorage.getItem("bps.prefs")), {o10: "instant"})))')
        await p.reload(); await p.wait_for_selector('#pack', timeout=15000)
        await p.click('[data-act=open10]'); await p.wait_for_timeout(150)
        wt = await p.evaluate('({prog: (document.querySelector("#bprog") || {}).textContent || "", static: document.querySelectorAll(".brows.static").length, up: document.querySelectorAll(".mini.up").length})')
        print('instant, waiting for images:', wt)
        assert wt['static'] == 0 and wt['up'] == 0 and 'Getting your cards ready' in wt['prog'], wt
        await p.wait_for_selector('.brows.static', timeout=15000); await p.wait_for_timeout(100)
        im = await p.evaluate('(a => ({n: a.length, loaded: a.filter(i => i.complete && i.naturalWidth > 0).length}))([...document.querySelectorAll(".mini img")])')
        print('instant, images when shown:', im)
        assert im['n'] >= 90 and im['loaded'] >= im['n'] - 2, 'cards were shown before their images loaded'
        await x.shot('06d_open10_instant')
        return x.errors


LEGACY = '''if(!localStorage.getItem("bps.seeded")){localStorage.setItem("bps.seeded","1");
  localStorage.setItem("bps.prefs",JSON.stringify({muted:true,game:"ygo",set:{
    ygo:{id:"Magnificent Mock",name:"Magnificent Mock",total:120},      /* old auto-pick (newest set): re-picked */
    mtg:{id:"nob",name:"No Booster Data",total:91,sub:"expansion"}}}));  /* old, not the newest: treated as hand-picked */
  localStorage.setItem("bps.col",JSON.stringify({"ygo:Old Pack":{"x":2}}));
  localStorage.setItem("bps.stats",JSON.stringify({packs:7,cards:63,best:{t:6,name:"Old Secret",rarity:"Secret Rare",set:"Gloamreach",sk:"orig:gloam",k:"o150",orig:true},sets:{   /* v1 stats: no spend yet */
    "ygo:Old Pack":{packs:5,cards:45,tiers:{1:40,3:4,6:1},name:"Old Pack",game:"ygo"},
    "orig:gloam":{packs:0,cards:0,tiers:{},name:"Gloamreach",game:"orig"},   /* the original set before its rename to Noctara */
    "mtg:nob":{packs:2,cards:24,tiers:{1:24},name:"No Booster Data",game:"mtg"}}}));
  localStorage.setItem("bps.set.mtg.zzz.v3","[1,2,3]");localStorage.setItem("bps.set.mtg.yyy.v4","[4]");localStorage.setItem("bps.sets.mtg.v3",JSON.stringify({t:1,list:[]}));
  localStorage.setItem("bps.cidx",JSON.stringify({"set.mtg.zzz.v3":1}))}'''

async def s_legacy_saves(b):
    """Saved data from older versions: set re-pick rules, old cache keys cleaned up, v1 stats backfilled, hand-picked UB kept."""
    async with Ctx(b) as x:
        await x.go(LEGACY); p = x.p
        r = await p.evaluate('({name:window.__bps.st.set.name,prefs:JSON.parse(localStorage.getItem("bps.prefs")),keys:Object.keys(localStorage).filter(k=>/\\.v[34]$/.test(k)),'
                             'cidx:JSON.parse(localStorage.getItem("bps.cidx")||"{}"),col:localStorage.getItem("bps.col"),packs:JSON.parse(localStorage.getItem("bps.stats")).packs})')
        print('legacy ygo pref ->', r['name'], r['prefs']['set']['ygo'].get('pick'), '| old v3 keys left:', r['keys'])
        assert r['name'] == 'Phantom Test' and r['prefs']['set']['ygo']['pick'] == 'auto', r
        assert r['keys'] == [] and 'set.mtg.zzz.v3' not in r['cidx'], 'old DV keys should be cleaned up'
        assert r['col'] == '{"ygo:Old Pack":{"x":2}}' and r['packs'] == 7, 'collection and stats must be untouched'
        m = await p.evaluate(LS('stats'))
        print('v1 stats backfill:', m['cents'], {k: v['cents'] for k, v in m['sets'].items()}, m['dry'])
        assert m['cents'] == 5 * 449 + 2 * 549 and m['sets']['ygo:Old Pack']['cents'] == 2245 and m['dry'] == {'packs': 0, 'cents': 0, 'unk': 1}, m
        assert m['sets']['orig:gloam']['name'] == 'Noctara' and m['best']['set'] == 'Noctara' and m['sets']['ygo:Old Pack']['name'] == 'Old Pack', 'Gloamreach is renamed Noctara in saved stats'
        assert await p.evaluate('localStorage.getItem("bps.schema")') == '3', 'the save is marked with the current schema after migrating'
        await game(p, 'mtg')
        r = await p.evaluate('({name:window.__bps.st.set.name,pick:JSON.parse(localStorage.getItem("bps.prefs")).set.mtg.pick})')
        print('legacy mtg pref (not newest) ->', r)
        assert r == {'name': 'No Booster Data', 'pick': 'hand'}, r
        # a hand-picked set is never replaced, even a Universes Beyond one
        await p.evaluate('''(()=>{const p=JSON.parse(localStorage.getItem("bps.prefs"));p.game="mtg";p.set.mtg={id:"ubx",name:"Crossover Test",total:60,sub:"expansion",pick:"hand"};localStorage.setItem("bps.prefs",JSON.stringify(p))})()''')
        await p.reload(); await p.wait_for_selector('#pack', timeout=15000)
        r = await p.evaluate('({name:window.__bps.st.set.name,n:window.__bps.st.set.cards.length,ub:window.__bps.st.set.cards.filter(c=>c.ub).length})')
        print('hand-picked UB set ->', r)
        assert r == {'name': 'Crossover Test', 'n': 60, 'ub': 60}, r
        await x.shot('16b_handpicked_ub')
        return x.errors


async def s_backup(b):
    """Save a backup file, reset everything, restore it (Stats shows a note); bad and newer files are refused;
    Stats suggests a backup after 100 packs."""
    async with Ctx(b) as x:
        await x.go(); p = x.p
        await p.click('#pack', force=True); await p.wait_for_selector('.slot'); await reveal_all(p)
        await p.click('[data-tab=stats]'); await p.wait_for_selector('#bkinfo')
        assert 'No backup yet' in await p.inner_text('#bkinfo')
        async with p.expect_download() as dl:
            await p.click('[data-act=export]')
        d = await dl.value; path = await d.path(); name = d.suggested_filename
        data = json.loads(open(path, encoding='utf-8').read())
        print('backup file:', name, {k: (v if not isinstance(v, dict) else len(v)) for k, v in data.items()})
        assert name.startswith('booster-lab-backup-') and name.endswith('.json'), name
        assert data['app'] == 'Booster Lab' and data['kind'] == 'backup' and data['schema'] == 3 and data['stats']['packs'] == 1 and data['col'], data.keys()
        assert 'Last backup' in await p.inner_text('#bkinfo') and 'Saved booster-lab-backup' in await p.inner_text('#bkmsg')
        await x.shot('22_backup', el='#stage')
        # reset everything, then restore from the file
        await p.click('[data-act=resetall]'); await p.click('#confirm [data-r="1"]'); await p.wait_for_timeout(200)
        assert (await p.evaluate(LS('stats')))['packs'] == 0
        async def restore(file_path, confirm=True):
            async with p.expect_file_chooser() as fc:
                await p.click('[data-act=import]')
            await (await fc.value).set_files(file_path)
            if confirm:
                await p.wait_for_selector('#confirm:not([hidden])'); txt = await p.inner_text('#confirm')
                async with p.expect_navigation():
                    await p.click('#confirm [data-r="1"]')
                return txt
        txt = await restore(path); print('restore dialog:', txt.replace('\n', ' | '))
        assert '1 packs opened' in txt and 'different cards' in txt, txt
        await p.wait_for_selector('#bkmsg', timeout=15000)
        r = await p.evaluate('({tab: window.__bps.st.tab, msg: document.querySelector("#bkmsg").textContent, packs: JSON.parse(localStorage.getItem("bps.stats")).packs, col: Object.keys(JSON.parse(localStorage.getItem("bps.col"))).length, schema: localStorage.getItem("bps.schema")})')
        print('after restore:', r)
        assert r == {'tab': 'stats', 'msg': 'Backup restored.', 'packs': 1, 'col': 1, 'schema': '3'}, r
        # files that aren't backups, or come from a newer version, are refused with a message
        import os, tempfile
        tmp = tempfile.mkdtemp()
        for fname, body, want in [('junk.json', '{not json', "couldn't be read"), ('other.json', '{"hello": 1}', "isn't a Booster Lab backup"),
                                  ('newer.json', json.dumps(dict(data, schema=99)), 'newer version')]:
            fp = os.path.join(tmp, fname); open(fp, 'w', encoding='utf-8').write(body)
            await restore(fp, confirm=False); await p.wait_for_timeout(200)
            m = await p.inner_text('#bkmsg'); assert want in m, (fname, m)
            assert await p.locator('#confirm').is_hidden()
        # a v1 backup (before spend tracking) is upgraded on restore, like an old save
        old = dict(data, schema=1, stats={'packs': 5, 'cards': 50, 'best': None, 'sets': {'orig:gloam': {'packs': 5, 'cards': 50, 'tiers': {'1': 50}, 'name': 'Gloamreach', 'game': 'orig'}}})
        fp = os.path.join(tmp, 'old.json'); open(fp, 'w', encoding='utf-8').write(json.dumps(old))
        await restore(fp); await p.wait_for_selector('#bkmsg', timeout=15000)
        s = await p.evaluate(LS('stats')); assert s['cents'] == 5 * 399 and s['packs'] == 5 and s['sets']['orig:gloam']['name'] == 'Noctara', s
        # 100+ packs since the last backup: Stats suggests one
        await p.evaluate('(() => { const s = JSON.parse(localStorage.getItem("bps.stats")); s.packs = 140; localStorage.setItem("bps.stats", JSON.stringify(s)); })()')
        await p.reload(); await p.wait_for_selector('#pack'); await p.click('[data-tab=stats]'); await p.wait_for_selector('#bkinfo')
        info = await p.inner_text('#bkinfo'); print('backup hint:', info[:90])
        assert 'Back up your collection?' in info and await p.locator('#bkinfo.bkdue').count() == 1, info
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


async def s_phone_open10(b):
    """Phone Open 10: Normal start to finish in 12-30 s; tap and Space skip; leaving the tab finishes it; Instant; Binder, Stats."""
    async with Ctx(b, **PHONE) as x:
        await x.go(); p = x.p
        t0 = asyncio.get_running_loop().time()
        await p.tap('[data-act=open10]'); await p.wait_for_timeout(3000)
        await x.shot('19_m_open10')
        mw = await p.evaluate('Math.round(document.querySelector(".mini").getBoundingClientRect().width)')
        sw = await p.evaluate('document.documentElement.scrollWidth')
        print('open 10 card width (phone):', mw, '| scrollWidth', sw); assert mw >= 55 and sw <= 390, (mw, sw)
        await p.wait_for_selector('.bestcard', timeout=60000)
        dur = asyncio.get_running_loop().time() - t0; print(f'open 10 at Normal took {dur:.1f} s')
        assert 12 < dur < 30, dur
        # a click on the tear scene skips to the pack-by-pack reveal (not the summary)
        await p.tap('[data-act=open10]'); await p.wait_for_timeout(400)
        await x.shot('19a_m_open10_tearing')
        await p.tap('.r10grid', force=True); await p.wait_for_selector('.brows.live', timeout=1000)
        assert await p.locator('.bestcard').count() == 0 and await p.locator('.r10grid').count() == 0
        await p.keyboard.press(' '); await p.wait_for_selector('.brows.static', timeout=2000)
        # Space skips (here pressed during the tear scene)
        await p.tap('[data-act=open10]'); await p.wait_for_timeout(1200)
        assert await p.locator('.bestcard').count() == 0
        await p.keyboard.press(' '); await p.wait_for_selector('.brows.static', timeout=2000)
        assert await p.locator('.bestcard').count() == 1, 'Space should skip to the summary'
        # leaving the tab mid-reveal shows it finished on return
        await p.tap('[data-act=open10]'); await p.wait_for_timeout(900)
        await p.tap('[data-tab=binder]'); await p.wait_for_timeout(300); await p.tap('[data-tab=open]'); await p.wait_for_timeout(300)
        o = await p.evaluate('({static:document.querySelectorAll(".brows.static").length,hero:document.querySelectorAll(".bestcard").length,done:window.__bps.st.bulkDone})')
        print('open 10 after leaving the tab:', o); assert o == {'static': 1, 'hero': 1, 'done': True}, o
        await p.wait_for_timeout(1500)
        assert await p.locator('.brows.static').count() == 1, 'the old sequence must not resume'
        # Instant (remembered) = everything at once
        await p.tap('[data-act=o10speed][data-val=instant]')
        assert (await p.evaluate(LS('prefs'))).get('o10') == 'instant'
        await p.tap('[data-act=open10]'); await p.wait_for_selector('.brows.static', timeout=3000)
        assert await p.locator('.brows.static').count() == 1 and await p.locator('.bestcard').count() == 1, 'instant (Noctara: no images to wait for) shows everything at once'
        await p.wait_for_timeout(800)
        await x.shot('19b_m_open10_done')
        await p.tap('[data-tab=binder]'); await p.wait_for_timeout(400)
        await x.shot('20_m_binder')
        await p.tap('[data-tab=stats]'); await p.wait_for_timeout(400)
        await x.shot('21_m_stats', full=True)
        sw = await p.evaluate('document.documentElement.scrollWidth')
        assert sw <= 390, f'the phone Stats tab scrolls sideways ({sw})'
        return x.errors


async def s_pack_types(b):
    """Pack types: every template's simulation matches its expected odds; Pokémon eras by date; Yu-Gi-Oh! premium;
    the Collector switch (wrapper, size, price, per-type stats, remembered); expectedMix; saved prefs are cleaned."""
    async with Ctx(b) as x:
        await x.go(); p = x.p
        sim = await p.evaluate('''() => {
          const {buildPack, expected, expectedMix, packTypes, TPL, OSET, tierPkmn, tierMtg, tierYgo} = window.__bps;
          const mk = (game, rar, fn, date) => ({game, id:'x', name:'x', date, cards: rar.map((r,i)=>({k:game+i, name:'c'+i, num:i, rarity:r, tier:fn(r)}))});
          const sets = {orig: OSET, pkmn: mk('pkmn', %s, tierPkmn, '2025-01-01'), mtg: mk('mtg', %s, tierMtg), ygo: mk('ygo', %s, tierYgo)};
          const res = {};
          for (const [g, set] of Object.entries(sets)) for (const t of TPL[g]) {
            set._by = null;
            const N = 6000, cnt = {}, size = new Set(); let dup = 0;
            for (let i = 0; i < N; i++) { const p = buildPack(set, t); size.add(p.length); if (new Set(p.map(e => e.c.k)).size !== p.length) dup++;
              for (const e of p) cnt[e.t] = (cnt[e.t] || 0) + 1 }
            const ex = expected(set, t), rows = {};
            for (const r of [1,2,3,4,5,6]) if (ex[r] || cnt[r]) rows[r] = {exp: +(ex[r] || 0).toFixed(4), got: +((cnt[r] || 0) / N).toFixed(4)};
            res[g + ':' + t.id] = {sizes: [...size], n: t.slots.reduce((a, s) => a + s.n, 0), dup, rows};
          }
          const pk = d => packTypes(mk('pkmn', %s, tierPkmn, d))[0].id;
          const eras = Object.fromEntries(['1999-01-09', '2003-06-17', '2003-06-18', '2005-01-01', '2010-01-01', '2017-02-03', '2020-01-01', '2023-03-31', '2025-01-01', ''].map(d => [d, pk(d)]));
          const prem = mk('ygo', ['Ultra Rare', 'Secret Rare', 'Ultra Rare', 'Starlight Rare', 'Super Rare'], tierYgo);
          const ygo = {premium: packTypes(prem).map(t => t.id), core: packTypes(sets.ygo).map(t => t.id), orig: packTypes(OSET).map(t => t.id), mtg: packTypes(sets.mtg).map(t => t.id)};
          OSET._by = null; const b = expected(OSET, TPL.orig[0]), c = expected(OSET, TPL.orig[1]), m = expectedMix(OSET, {packs: 4, pt: {collector: 1}});
          const mixOk = [1,2,3,4,5,6].every(t => Math.abs((m[t] || 0) - (.75 * (b[t] || 0) + .25 * (c[t] || 0))) < 1e-9);
          const plain = expectedMix(OSET, {packs: 0}), plainOk = [1,2,3,4,5,6].every(t => (plain[t] || 0) === (b[t] || 0));
          return {res, eras, ygo, mixOk, plainOk};
        }''' % (json.dumps(PK_RAR), json.dumps(MT_RAR), json.dumps(YG_RAR), json.dumps(PK_RAR)))
        print('PACK TYPES (cards per pack by tier, 6k packs each):', json.dumps(sim['res']))
        for k, r in sim['res'].items():
            check(r['sizes'] == [r['n']] and r['dup'] == 0, f'{k}: fixed size {r["n"]} and unique cards: {r}')
            for t, row in r['rows'].items():
                check(abs(row['got'] - row['exp']) <= max(0.025, 0.05 * row['exp']), f'{k} tier {t}: simulated {row["got"]} vs expected {row["exp"]}')
        print('eras:', sim['eras'], 'types:', sim['ygo'])
        check(sim['eras'] == {'1999-01-09': 'wotc', '2003-06-17': 'wotc', '2003-06-18': 'ex', '2005-01-01': 'ex', '2010-01-01': 'dpxy', '2017-02-03': 'swsh',
                              '2020-01-01': 'swsh', '2023-03-31': 'sv', '2025-01-01': 'sv', '': 'sv'}, sim['eras'])
        check(sim['ygo'] == {'premium': ['premium'], 'core': ['core'], 'orig': ['booster', 'collector'], 'mtg': ['play', 'collector']}, sim['ygo'])
        check(sim['mixOk'] and sim['plainOk'], 'expectedMix weights the pack types by packs opened')
        # the switch on the Noctara pack screen
        sw = await p.evaluate('[...document.querySelectorAll("[data-act=ptype]")].map(b => [b.dataset.val, b.classList.contains("on"), b.textContent])')
        print('switch:', sw); check(sw == [['booster', True, 'Booster$3.99'], ['collector', False, 'Collector pack$11.99']], sw)
        await p.click('[data-act=ptype][data-val=collector]'); await p.wait_for_timeout(300)
        w = await p.evaluate('''({col: !!document.querySelector(".pbody .pf.pt-collector .pcol"), tag: document.querySelector(".pcol").textContent, badge: document.querySelector(".pbadge").textContent,
          sub: document.querySelector(".psub").textContent, info: document.querySelector(".ptinfo").textContent, aria: document.querySelector("#pack").getAttribute("aria-label")})''')
        print('collector wrapper:', w)
        check(w == {'col': True, 'tag': 'COLLECTOR', 'badge': '5 CARDS', 'sub': '5 CARD COLLECTOR PACK', 'info': '5 cards per pack', 'aria': 'Tear open a Noctara Collector pack'}, w)
        check((await p.evaluate(LS('prefs')))['ptype'] == {'orig': 'collector'}, 'the pick is remembered per game')
        await x.shot('30_collector_pack', el='.packwrap')
        await p.click('[data-act=open]'); await p.wait_for_selector('.slot', timeout=3000)
        n = await p.locator('.slot').count(); check(n == 5, f'a Collector pack has 5 cards, got {n}')
        s = await p.evaluate(LS('stats')); ss = s['sets']['orig:gloam']
        check(s['cents'] == 1199 and ss['pt'] == {'collector': 1} and all(int(t) >= 3 for t in ss['tiers']), f'Collector: $11.99, counted per type, Rare or better only: {s["cents"]} {ss}')
        await reveal_all(p); await x.shot('31_collector_reveal', el='.grid')
        # Open 10 uses the type too; then back to the Booster
        await p.click('[data-act=o10speed][data-val=instant]') if await p.locator('[data-act=o10speed]').count() else None
        await p.evaluate('window.__bps.st.tab'); await p.click('[data-act=open10]'); await finish_open10(p)
        m = await p.evaluate('[...document.querySelectorAll(".brow")].map(r => r.querySelectorAll(".mini").length)')
        check(m == [5] * 10, f'Open 10 Collector rows: {m}')
        check((await p.evaluate(LS('stats')))['sets']['orig:gloam']['pt'] == {'collector': 11}, 'Open 10 counts its type')
        await p.click('[data-act=another]'); await p.click('[data-act=ptype][data-val=booster]'); await p.wait_for_timeout(200)
        check(await p.evaluate('document.querySelector(".pbadge").textContent') == '10 CARDS' and await p.locator('.pcol').count() == 0, 'back to the Booster')
        # Stats: the Collector price can be edited; the odds table notes the mix
        await p.click('[data-tab=stats]'); await p.wait_for_timeout(300)
        await p.evaluate('document.querySelector(".prices").open = true')
        i = p.locator('[data-price=orig-collector]'); check(await i.input_value() == '11.99', 'Collector price input')
        await i.fill('9.5'); await i.dispatch_event('change'); await p.wait_for_timeout(100)
        check(await i.input_value() == '9.50' and (await p.evaluate(LS('prefs')))['prices'] == {'orig-collector': 9.5}, 'Collector price saved')
        check('averaged over the pack types' in await p.inner_text('.stats'), 'the odds table explains the mix')
        await p.click('[data-tab=open]'); await p.click('[data-act=ptype][data-val=collector]')
        c0 = (await p.evaluate(LS('stats')))['cents']; await p.click('[data-act=open]'); await p.wait_for_timeout(300)
        check((await p.evaluate(LS('stats')))['cents'] - c0 == 950, 'the edited Collector price is used')
        # Pokémon: the era line, no switch
        await game(p, 'pkmn')
        e = await p.evaluate('({info: (document.querySelector(".ptinfo") || {}).textContent, sw: document.querySelectorAll("[data-act=ptype]").length, date: window.__bps.st.set.date})')
        check(e == {'info': 'Scarlet & Violet era pack · 10 cards per pack', 'sw': 0, 'date': '2025-03-28'}, e)
        # saved prefs of the wrong shape are cleaned
        cl = await p.evaluate('''(() => { const p = window.__bps.cleanData({schema: 2, prefs: {ptype: {orig: 'collector', mtg: 5}, chase: {'orig:gloam': {k: 'o3', n: -2, got: 7}, 'x:y': 'bad', 'a:b': {n: 1}}}}).prefs;
          return {ptype: p.ptype, chase: p.chase, bad: window.__bps.cleanData({prefs: {ptype: 'x', chase: []}}).prefs} })()''')
        print('cleaned prefs:', cl)
        check(cl['ptype'] == {'orig': 'collector'} and cl['chase'] == {'orig:gloam': {'k': 'o3', 'n': 0}} and 'ptype' not in cl['bad'] and 'chase' not in cl['bad'], cl)
        return x.errors


async def s_chase(b):
    """Chase card: pick it from a missing binder card, odds in zoom and on the pack screen (they match a simulation),
    the count, the celebration on a single-pack flip and in Open 10, Pulled after N, and Stop chasing."""
    async with Ctx(b) as x:
        await x.go(); p = x.p
        # odds: cardChance against a 30k-pack simulation, for a Common, a Rare and a Secret, in both pack types
        sim = await p.evaluate('''() => { const {buildPack, cardChance, TPL, OSET} = window.__bps, C = OSET.cards, out = [];
          for (const t of TPL.orig) for (const tier of [1, 3, 6]) { const c = C.find(c => c.tier === tier); let hit = 0;
            for (let i = 0; i < 30000; i++) if (buildPack(OSET, t).some(e => e.c.k === c.k)) hit++;
            out.push([t.id, tier, +cardChance(OSET, c, t).toFixed(4), +(hit / 30000).toFixed(4)]) }
          return out }''')
        print('chase odds (type, tier, cardChance, simulated):', sim)
        for t, tier, exp, got in sim:
            check(abs(exp - got) <= max(0.004, 0.08 * exp), f'{t} tier {tier}: cardChance {exp} vs simulated {got}')
        check(await p.locator('.chasepick').count() == 1, 'the pack screen offers to pick a chase card')
        await p.click('[data-act=chasebinder]'); await p.wait_for_selector('.binder')
        check(await p.locator('.btip').count() == 1, 'the binder explains how to pick one')
        k = 'o1'   # Cinderwick Fox, a Common: missing, so it opens greyed out
        await p.click(f'.bc.miss[data-k={k}]'); await p.wait_for_selector('#zoom:not([hidden]) .zo')
        z = await p.evaluate('({odds: document.querySelector(".zo").textContent, miss: !!document.querySelector(".zcard.zmiss"), btn: document.querySelector("[data-act=chase]").textContent})')
        exp = await p.evaluate(f'(() => {{ const B = window.__bps, c = B.OSET.cards.find(c => c.k === "{k}"); return Math.round(1 / B.cardChance(B.OSET, c)) }})()')
        print('zoom:', z, 'expected 1 in', exp)
        check(z == {'odds': f'1 in {exp} packs (Booster)', 'miss': True, 'btn': 'Chase this card'}, z)
        await p.click('[data-act=chase]'); await p.wait_for_timeout(150)
        check(await p.evaluate('document.querySelector("[data-act=chase]").textContent') == 'Stop chasing', 'the button flips to Stop chasing')
        check((await p.evaluate(LS('prefs')))['chase'] == {'orig:gloam': {'k': k, 'n': 0}}, 'saved per set')
        await x.shot('32_chase_zoom')
        await p.keyboard.press('Escape')
        check(await p.locator(f'.bc.chased[data-k={k}]').count() == 1 and await p.locator('.btip').count() == 0, 'the binder marks the chase card')
        await p.click('[data-tab=open]'); await p.wait_for_selector('.chase')
        ch = await p.inner_text('.chase'); print('chip:', ascii(ch.replace('\n', ' | ')))
        check('Cinderwick Fox' in ch and f'1 in {exp} packs' in ch and '50% chance within' in ch and 'not pulled yet' in ch, ch)
        await x.shot('33_chase_chip', el='.packwrap')
        # a pack without it counts; the single-pack celebration plays when a chase card flips (marked by hand here)
        await p.click('[data-act=open]'); await p.wait_for_selector('.slot', timeout=3000)
        n1 = (await p.evaluate(LS('prefs')))['chase']['orig:gloam']
        had = await p.evaluate(f'window.__bps.st.pack.some(e => e.c.k === "{k}")')
        check(n1['n'] == 1 and ('got' in n1) == had, f'one pack counted: {n1}, pulled: {had}')
        if not had: await p.evaluate('(() => { const e = window.__bps.st.pack[9]; e.chase = 1; e.cs = 0 })()')   # mark one by hand (unless the real one is here)
        await reveal_all(p); await p.wait_for_selector('#ctoast.show', timeout=3000)
        t = await p.evaluate('({toast: document.querySelector("#ctoast").textContent, ring: document.querySelectorAll(".slot.chasehit").length, thumb: document.querySelectorAll(".th.chasehit").length, role: document.querySelector("#ctoast").getAttribute("role")})')
        print('single-pack celebration:', t)
        check(t['toast'].startswith('Chase card pulled!') and t['ring'] == 1 and t['thumb'] == 1 and t['role'] == 'status', t)
        await p.wait_for_timeout(5000); check(await p.locator('#ctoast.show').count() == 0, 'the toast goes away')
        # Open 10 (instant) until the real chase card comes up: it's ringed, toasted, and the count stops there
        if not had:
            await p.click('[data-act=open10]'); await p.click('[data-act=o10speed][data-val=instant]')
            for _ in range(8):
                await p.wait_for_function('window.__bps.st.bulkDone', timeout=30000); await p.wait_for_timeout(2300)
                if (await p.evaluate(LS('prefs')))['chase']['orig:gloam'].get('got'): break
                await p.click('[data-act=open10]')
            c = (await p.evaluate(LS('prefs')))['chase']['orig:gloam']
            o = await p.evaluate(f'''({{toast: document.querySelector("#ctoast").textContent, ring: document.querySelectorAll(".mini.chasehit").length,
              first: window.__bps.st.bulk.findIndex(E => E.some(e => e.chase)), pk: window.__bps.st.bulk.map(E => E.some(e => e.c.k === "{k}"))}})''')
            print('open 10 pull:', c, o)
            check(c.get('got') and o['ring'] == 1 and o['toast'] == f'Chase card pulled!Cinderwick Fox · after {c["n"]} packs', (c, o))
            check(o['pk'].index(True) == o['first'], 'the first copy is the chase pull')
            await x.shot('34_chase_open10')
            await p.click('[data-act=another]')
        else:
            await p.click('[data-act=another]')
        ch = await p.inner_text('.chase'); print('chip after:', ascii(ch.replace('\n', ' | ')))
        check('Pulled after' in ch and await p.locator('.chase.got [data-act=chasebinder]').count() == 1, ch)
        # chase again, then stop from the chip
        await p.click('[data-act=chasebinder]'); await p.click(f'.bc[data-k=o2]'); await p.click('[data-act=chase]'); await p.keyboard.press('Escape')
        await p.click('[data-tab=open]'); await p.click('[data-act=unchase]'); await p.wait_for_timeout(100)
        check((await p.evaluate(LS('prefs')))['chase'] == {} and await p.locator('.chasepick').count() == 1, 'Stop chasing clears it')
        return x.errors


FIRST0 = '''(() => { const r = Math.random; let first = true; Math.random = () => first ? (first = false, 0) : r() })()'''   # the next roll is 0: a god pack


async def s_god_pack(b):
    """God packs: odds include them, a forced one is all Epic+ foils with the banner, counted in Stats, and an Open 10 row turns gold."""
    async with Ctx(b) as x:
        await x.go(); p = x.p
        g = await p.evaluate('''() => { const {buildPack, TPL, OSET, GOD, canGod, expected, cardChance} = window.__bps; let ok = 0, bad = [];
          for (let i = 0; i < 300; i++) { const P = buildPack(OSET, TPL.orig[0], true); if (P.god && P.length === 10 && P.every(e => e.t >= 4 && e.foil) && new Set(P.map(e => e.c.k)).size === 10) ok++; else bad.push(P.map(e => e.t)) }
          const tiny = {game: 'orig', id: 't', name: 't', cards: OSET.cards.filter(c => c.tier <= 4).slice(0, 60)};
          return {ok, bad: bad.slice(0, 2), GOD, canTiny: canGod(tiny, TPL.orig[0]), canO: canGod(OSET, TPL.orig[0])} }''')
        print('god packs:', g)
        check(g['ok'] == 300 and abs(g['GOD'] - 1 / 500) < 1e-12 and g['canO'] and not g['canTiny'], g)
        await p.evaluate(FIRST0); await p.click('[data-act=open]'); await p.wait_for_selector('.godban', timeout=4000)
        s = await p.evaluate('({god: window.__bps.st.pack.god, all: window.__bps.st.pack.every(e => e.t >= 4 && e.foil), grid: !!document.querySelector(".grid.godpack"), live: document.querySelector("#live").textContent})')
        await p.wait_for_timeout(200); s['live'] = await p.evaluate('document.querySelector("#live").textContent')
        print('single god pack:', s)
        check(s['god'] and s['all'] and s['grid'] and 'God pack' in s['live'], s)
        await x.shot('35_god_pack')
        st_ = await p.evaluate(LS('stats')); check(st_['god'] == 1 and st_['sets']['orig:gloam']['god'] == 1, st_.get('god'))
        await p.click('[data-tab=stats]'); await p.wait_for_selector('#facts')
        check('God packs' in await p.inner_text('#facts'), 'the God packs fun fact')
        await p.click('[data-tab=open]')
        await p.evaluate(FIRST0); await p.click('[data-act=open10]'); await p.wait_for_timeout(300); await p.keyboard.press(' ')
        await p.wait_for_function('window.__bps.st.bulkDone', timeout=30000); await p.wait_for_timeout(500)
        o = await p.evaluate('({rows: [...document.querySelectorAll(".brow")].map(r => r.classList.contains("god")), chip: (document.querySelector(".godchip") || {}).textContent})')
        print('open 10 god row:', o); check(o == {'rows': [True] + [False] * 9, 'chip': 'God pack'}, o)
        return x.errors


async def s_wallet(b):
    """Play-money wallet: off by default; start, pay per pack, daily allowance, too little money blocks opening, top up, turn off."""
    async with Ctx(b) as x:
        await x.go(); p = x.p
        check(await p.locator('.wallet').count() == 0, 'no wallet until it is turned on')
        await p.click('[data-tab=stats]'); await p.evaluate('document.querySelector("details.wallet").open = true')
        await p.click('[data-act=walleton]'); await p.wait_for_timeout(100)
        w = (await p.evaluate(LS('prefs')))['wallet']; check(w['bal'] == 5000 and w['daily'] == 1000 and w['last'], w)
        await x.shot('36_wallet_stats', el='#money')
        await p.click('[data-tab=open]'); await p.wait_for_selector('.wallet')
        check('$50.00' in await p.inner_text('.wallet') and '12 packs left' in await p.inner_text('.wallet'), await p.inner_text('.wallet'))
        await p.click('[data-act=open]'); await p.wait_for_selector('.slot')
        check((await p.evaluate(LS('prefs')))['wallet']['bal'] == 5000 - 399, 'a pack costs its price')
        # 3 days later: +$30; then nearly empty: the buttons are disabled and the pack can't be torn
        await p.evaluate('''(() => { const p = JSON.parse(localStorage.getItem("bps.prefs")); const d = new Date(Date.now() - 3 * 864e5);
          p.wallet.last = d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0"); localStorage.setItem("bps.prefs", JSON.stringify(p)) })()''')
        await p.reload(); await p.wait_for_selector('#pack')
        check((await p.evaluate(LS('prefs')))['wallet']['bal'] == 5000 - 399 + 3000, 'three days of allowance')
        await p.evaluate('(() => { const p = JSON.parse(localStorage.getItem("bps.prefs")); p.wallet.bal = 300; localStorage.setItem("bps.prefs", JSON.stringify(p)) })()')
        await p.reload(); await p.wait_for_selector('#pack')
        d = await p.evaluate('({open: document.querySelector("[data-act=open]").disabled, ten: document.querySelector("[data-act=open10]").disabled, cls: document.querySelector(".wallet").className})')
        check(d == {'open': True, 'ten': True, 'cls': 'wallet empty'}, d)
        n0 = (await p.evaluate(LS('stats')))['packs']; await p.evaluate('document.querySelector("#pack").click()'); await p.wait_for_selector('#ctoast.show.warn', timeout=2000)
        check('Not enough play money' in await p.inner_text('#ctoast') and (await p.evaluate(LS('stats')))['packs'] == n0 and await p.locator('#pack').count() == 1, 'blocked without money')
        await x.shot('37_wallet_empty')
        await p.click('[data-tab=stats]'); await p.evaluate('document.querySelector("details.wallet").open = true')
        i = p.locator('[data-wallet=daily]'); await i.fill('5'); await i.dispatch_event('change')
        await p.click('[data-act=walletadd]'); w = (await p.evaluate(LS('prefs')))['wallet']
        check(w['bal'] == 2300 and w['daily'] == 500, w)
        await p.click('[data-act=walletoff]'); check('wallet' not in await p.evaluate(LS('prefs')), 'turned off')
        await p.click('[data-tab=open]'); check(not await p.evaluate('document.querySelector("[data-act=open]").disabled'), 'opening works again')
        return x.errors


async def s_chaos(b):
    """Chaos pack: mixes Noctara with saved sets of the other games (no downloads), cards go into their own sets' collections."""
    async with Ctx(b) as x:
        await x.go(); p = x.p
        await game(p, 'chaos')
        c = await p.evaluate('({info: document.querySelector(".ptinfo").textContent, n: window.__bps.st.set.cards.length, face: !!document.querySelector(".pbody .pf.g-chaos .cq"), btn: document.querySelector("#setbtn").disabled})')
        print('chaos (Noctara only):', ascii(c)); check(c == {'info': 'Mixes Noctara', 'n': 150, 'face': True, 'btn': True}, c)
        await game(p, 'pkmn'); calls = len(x.calls); await game(p, 'chaos')
        c = await p.evaluate('({info: document.querySelector(".ptinfo").textContent, n: window.__bps.st.set.cards.length, sk: [...new Set(window.__bps.st.set.cards.map(c => c.sk))]})')
        data = [u for u in x.calls[calls:] if not any(h in u for h in ('images.', 'cards.scryfall.io', 'svgs.scryfall.io', 'backs.scryfall.io'))]   # images from the last screen may still load
        print('chaos (with Pokémon):', ascii(c), 'card-data requests:', data)
        check(c['info'] == 'Mixes Noctara · Journey Test' and c['sk'] == ['orig:gloam', 'pkmn:sv9'] and c['n'] > 150 and not data, c)
        await x.shot('38_chaos_pack', el='.packwrap')
        for _ in range(3):
            await p.click('[data-act=open]'); await p.wait_for_selector('.slot'); await p.click('[data-act=another]')
        col = await p.evaluate(LS('col')); s = await p.evaluate(LS('stats'))
        tot = lambda sk: sum(col.get(sk, {}).values())
        print('chaos pulls by set:', {k: tot(k) for k in col}, 'chaos stats:', s['sets']['chaos:mix']['packs'], s['sets']['chaos:mix']['cents'])
        check('chaos:mix' not in col and tot('orig:gloam') + tot('pkmn:sv9') == 30 and s['sets']['chaos:mix']['packs'] == 3 and s['sets']['chaos:mix']['cents'] == 3 * 499, (col.keys(), s['sets']['chaos:mix']))
        await p.click('[data-tab=binder]'); own = await p.locator('.bc:not(.miss)').count()
        check(own == len(col.get('orig:gloam', {})) + len(col.get('pkmn:sv9', {})), f'the chaos binder shows both sets: {own}')
        k = await p.evaluate('Object.keys(JSON.parse(localStorage.getItem("bps.col"))["pkmn:sv9"] || {})[0] || ""')
        if k:
            await p.click(f'.bc[data-k="{k}"]'); await p.wait_for_selector('#zoom:not([hidden])')
            check((await p.inner_text('#zoom .zm')).startswith('Journey Test · #'), 'zoom names the card\'s own set')
            await p.keyboard.press('Escape')
        return x.errors


async def s_keyboard_a11y(b):
    """P2: zoom keeps focus inside and gives it back; arrow keys move between cards; pulls are announced; long set names fit."""
    async with Ctx(b) as x:
        await x.go(); p = x.p
        await p.click('[data-act=open]'); await p.wait_for_selector('.slot'); await reveal_all(p)
        await p.focus('.slot[data-i="0"]'); await p.keyboard.press('ArrowRight')
        a = await p.evaluate('document.activeElement.dataset.i'); await p.keyboard.press('ArrowDown')
        b_ = await p.evaluate('document.activeElement.dataset.i'); await p.keyboard.press('ArrowUp'); await p.keyboard.press('ArrowLeft')
        c = await p.evaluate('document.activeElement.dataset.i')
        print('arrows:', a, b_, c); check((a, b_, c) == ('1', '6', '0'), (a, b_, c))
        await p.keyboard.press('Enter'); await p.wait_for_selector('#zoom:not([hidden])'); await p.wait_for_timeout(100)
        inside = await p.evaluate('document.querySelector("#zoom").contains(document.activeElement)')
        n = await p.evaluate('document.querySelectorAll("#zoom button").length')
        for _ in range(n + 1): await p.keyboard.press('Tab')
        still = await p.evaluate('document.querySelector("#zoom").contains(document.activeElement)')
        await p.keyboard.press('Shift+Tab'); still2 = await p.evaluate('document.querySelector("#zoom").contains(document.activeElement)')
        await p.keyboard.press('Escape'); await p.wait_for_timeout(100)
        back = await p.evaluate('document.activeElement.matches(".slot") && document.activeElement.dataset.i')
        print('focus:', inside, still, still2, back); check(inside and still and still2 and back == '0', (inside, still, still2, back))
        role = await p.evaluate('[document.querySelector("#live").getAttribute("aria-live"), document.querySelector("#live").textContent]')
        print('live region:', role); check(role[0] == 'polite' and role[1].startswith('Pack done:'), role)
        # binder arrows
        await p.click('[data-tab=binder]'); await p.focus('.bc[data-k]'); await p.keyboard.press('ArrowRight')
        check(await p.evaluate('document.activeElement.matches(".bc[data-k]") && document.activeElement !== document.querySelector(".bc[data-k]")'), 'arrows in the binder')
        # the confirm dialog: focus starts on Cancel and comes back to the button
        await p.click('[data-tab=stats]'); await p.focus('[data-act=resetall]'); await p.keyboard.press('Enter'); await p.wait_for_timeout(150)
        f = await p.evaluate('document.activeElement.dataset.r'); await p.keyboard.press('Escape'); await p.wait_for_timeout(150)
        check(f == '0' and await p.evaluate('document.activeElement.dataset.act') == 'resetall', 'confirm dialog focus')
        # long set names: smaller type, at most 3 lines, inside the wrapper, for every game
        await p.click('[data-tab=open]')
        L = await p.evaluate('''() => { const B = window.__bps, name = 'The Lord of the Rings: Tales of Middle-earth Remastered', out = {};
          for (const g of ['orig', 'pkmn', 'mtg', 'ygo', 'chaos']) { const d = document.createElement('div'); d.style.cssText = 'position:fixed;left:0;top:0;width:240px;height:420px';
            document.body.appendChild(d); d.innerHTML = B.packHTMLFor({game: g, id: 'x', name, logo: '', cards: B.OSET.cards});
            const pf = d.querySelector('.pbody .pf'), n = pf.querySelector('.pname'), a = pf.getBoundingClientRect(), r = n.getBoundingClientRect();
            out[g] = {cls: pf.classList.contains('nm-xl'), fits: r.left >= a.left - 1 && r.right <= a.right + 1 && n.scrollHeight <= n.clientHeight + 2, lines: Math.round(r.height / parseFloat(getComputedStyle(n).lineHeight))}; d.remove() }
          return out }''')
        print('long names:', L)
        check(all(v['cls'] and v['fits'] and v['lines'] <= 3 for k, v in L.items()), L)
        t = await p.evaluate('document.querySelector("#setbtn").title'); check(t == 'Noctara', t)
        return x.errors



if __name__ == '__main__':   # importable: test_stress.py and lab.py reuse helpers
    cli(globals(), SERIAL)
