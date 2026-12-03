"""God packs."""
from helpers import Ctx, LS, check


async def s_god_pack(b):
    """A forced god pack (dev switch) is all Epic+ foils with the banner, counted in Stats; in Open 10 its row turns gold."""
    async with Ctx(b) as x:
        await x.go(); p = x.p
        await x.force({'god': 1}); await p.click('[data-act=open]'); await p.wait_for_selector('.godban', timeout=4000)
        s = await p.evaluate('({god: window.__bps.st.pack.god, all: window.__bps.st.pack.every(e => e.t >= 4 && e.foil), grid: !!document.querySelector(".grid.godpack"), live: document.querySelector("#live").textContent})')
        await p.wait_for_timeout(200); s['live'] = await p.evaluate('document.querySelector("#live").textContent')
        print('single god pack:', s)
        check(s['god'] and s['all'] and s['grid'] and 'God pack' in s['live'], s)
        await x.shot('35_god_pack')
        st_ = await p.evaluate(LS('stats')); check(st_['god'] == 1 and st_['sets']['orig:gloam']['god'] == 1, st_.get('god'))
        await p.click('[data-tab=stats]'); await p.wait_for_selector('#facts')
        check('God packs' in await p.inner_text('#facts'), 'the God packs fun fact')
        await p.click('[data-tab=open]')
        await x.force({'god': 1}); await p.click('[data-act=open10]'); await p.wait_for_timeout(300); await p.keyboard.press(' ')
        await p.wait_for_function('window.__bps.st.bulkDone', timeout=30000); await p.wait_for_timeout(500)
        o = await p.evaluate('({rows: [...document.querySelectorAll(".brow")].map(r => r.classList.contains("god")), chip: (document.querySelector(".godchip") || {}).textContent})')
        print('open 10 god row:', o); check(o == {'rows': [True] + [False] * 9, 'chip': 'God pack'}, o)
        return x.errors


async def u_god_packs(p):
    """God packs: all Epic or better, all foil, no repeats, pack-sized; only in sets with enough Epic+ cards; 1 in 500."""
    g = await p.evaluate('''() => { const {buildPack, TPL, OSET, GOD, canGod, expected, cardChance} = window.__bps; let ok = 0, bad = [];
      for (let i = 0; i < 300; i++) { const P = buildPack(OSET, TPL.orig[0], true); if (P.god && P.length === 10 && P.every(e => e.t >= 4 && e.foil) && new Set(P.map(e => e.c.k)).size === 10) ok++; else bad.push(P.map(e => e.t)) }
      const tiny = {game: 'orig', id: 't', name: 't', cards: OSET.cards.filter(c => c.tier <= 4).slice(0, 60)};
      return {ok, bad: bad.slice(0, 2), GOD, canTiny: canGod(tiny, TPL.orig[0]), canO: canGod(OSET, TPL.orig[0])} }''')
    print('god packs:', g)
    check(g['ok'] == 300 and abs(g['GOD'] - 1 / 500) < 1e-12 and g['canO'] and not g['canTiny'], g)
