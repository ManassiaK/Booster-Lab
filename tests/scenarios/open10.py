"""Open 10: the tear scene, rows, the podium, on desktop and phone."""
import asyncio
from helpers import Ctx, LS, PHONE, PODIUM, check, reveal_all

SERIAL = {'phone_open10', 'open10_flow'}   # timing checks: run alone so CPU load can't skew them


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
        assert ff['tiles'] == 10 and ff['owned'] >= 5 and ff['today'] == 11 and ff['trk'] == 11 and ff['trkCards'] == 110 and ff['newOK'] and ff['luck'] != '', ff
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
        await p.click('.setr[data-sk="orig:gloam"] summary')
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


async def s_phone_open10(b):
    """Phone Open 10: Normal start to finish in 12-30 s; tap and Space skip; leaving the tab finishes it; Turbo; Binder, Stats."""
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
        # Turbo (kept for this visit, not saved): twice as fast as Fast, about 2 s of tearing plus ~3 s of cards
        await p.tap('[data-act=o10speed][data-val=turbo]')
        assert 'o10' not in await p.evaluate(LS('prefs')) and await p.evaluate('window.__bps.st.o10') == 'turbo'
        t0 = await p.evaluate('performance.now()')
        await p.tap('[data-act=open10]'); await p.wait_for_function('window.__bps.st.bulkDone', timeout=15000)
        dt = (await p.evaluate('performance.now()')) - t0; print(f'turbo open 10: {dt / 1000:.1f} s')
        assert 3000 < dt < 9000, f'turbo took {dt:.0f} ms'
        assert await p.locator('.brows.static').count() == 1, 'turbo finishes'
        await p.wait_for_timeout(800)
        await x.shot('19b_m_open10_done')
        await p.tap('[data-tab=binder]'); await p.wait_for_timeout(400)
        await x.shot('20_m_binder')
        await p.tap('[data-tab=stats]'); await p.wait_for_timeout(400)
        await x.shot('21_m_stats', full=True)
        sw = await p.evaluate('document.documentElement.scrollWidth')
        assert sw <= 390, f'the phone Stats tab scrolls sideways ({sw})'
        return x.errors


async def u_turbo_sounds(p):
    """Turbo's own sounds (owner, 2026-12-03): a light flick per card with no thud, a riffle per pack, and chimes that
    play at once with full-length notes, each fading out the one before (no queue, no lag). Other speeds are unchanged."""
    r = await p.evaluate('''async () => { const B = window.__bps, S = B.S; S.init(); const keep = [S.ok, S.tone, S.snap, S._cg, S._fk];
      S.ok = () => true; const T = [], N = []; S.tone = (t, hz, d) => T.push(d); S.snap = () => N.push(1);
      S._fk = 0; S.flick(); const flick = {snaps: N.length, tones: T.length};
      T.length = 0; S._cg = null; S.chimeT(4); const first = S._cg, epic = T.slice(); S.chimeT(6); const second = S._cg;
      await new Promise(r => setTimeout(r, 120));
      const out = {flick, epicNotes: epic.length, longest: Math.max(...epic), choked: first.gain.value < 0.05, fresh: second.gain.value > 0.9};
      [S.ok, S.tone, S.snap, S._cg, S._fk] = keep; return out }''')
    print('turbo sounds:', r)
    check(r['flick'] == {'snaps': 1, 'tones': 0} and r['epicNotes'] == 6 and r['longest'] >= 0.6 and r['choked'] and r['fresh'], r)
