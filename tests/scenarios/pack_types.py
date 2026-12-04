"""Pack types: every template's odds, era layouts, premium packs, the Collector switch (Magic), saved picks."""
import json
from helpers import Ctx, LS, MT_RAR, PK_RAR, YG_RAR, check, fake_set, finish_open10, game, reveal_all


async def s_pack_types(b):
    """The Collector switch on the Magic pack screen (Noctara has none since 2026-12-03): wrapper, size, price, per-type
    stats, remembered; Open 10 uses it; the price can be edited in Stats; Pokémon shows its era line."""
    async with Ctx(b) as x:
        await x.go(); p = x.p
        check(await p.locator('[data-act=ptype]').count() == 0, 'Noctara has no pack-type switch')
        await game(p, 'mtg'); name = await p.evaluate('window.__bps.st.set.name')
        sw = await p.evaluate('[...document.querySelectorAll("[data-act=ptype]")].map(b => [b.dataset.val, b.classList.contains("on"), b.textContent])')
        print('switch:', sw); check(sw == [['play', True, 'Play Booster$5.49'], ['collector', False, 'Collector Booster$24.99']], sw)
        await p.click('[data-act=ptype][data-val=collector]'); await p.wait_for_timeout(300)
        w = await p.evaluate('''({col: !!document.querySelector(".pbody .pf.pt-collector .pcol"), tag: document.querySelector(".pcol").textContent, badge: document.querySelector(".pbadge").textContent,
          info: document.querySelector(".ptinfo").textContent, aria: document.querySelector("#pack").getAttribute("aria-label")})''')
        print('collector wrapper:', w)
        check(w['col'] and w['tag'] == 'COLLECTOR' and w['badge'] == '15 CARDS' and w['info'] == '15 cards per pack'
              and w['aria'] == f'Tear open a {name} Collector Booster', w)
        check((await p.evaluate(LS('prefs')))['ptype'] == {'mtg': 'collector'}, 'the pick is remembered per game')
        await x.shot('30_collector_pack', el='.packwrap')
        await p.click('[data-act=open]'); await p.wait_for_selector('.slot', timeout=3000)
        n = await p.locator('.slot').count(); check(n == 15, f'a Collector Booster has 15 cards, got {n}')
        s = await p.evaluate(LS('stats')); sk = await p.evaluate('window.__bps.setKey(window.__bps.st.set)'); ss = s['sets'][sk]
        check(s['cents'] == 2499 and ss['pt'] == {'collector': 1}, f'Collector: $24.99, counted per type: {s["cents"]} {ss}')
        # only Ultra and Secret make a sound in a Collector Booster (TPL quiet:5)
        await p.evaluate("""window.snd = []; const S = window.__bps.S;
          for (const f of ['flip', 'flipT', 'chime', 'chimeQ', 'charge']) { const o = S[f]; S[f] = function (...a) { window.snd.push(f); return o.apply(this, a) } } 0""")
        q = await p.evaluate('({quiet: window.__bps.st.pack.quiet, hush: window.__bps.st.pack.every(e => !!e.hush === e.t < 5), loud: window.__bps.st.pack.filter(e => e.t >= 5).length})')
        await reveal_all(p); snd = await p.evaluate('window.snd')   # before the High roller badge's chime (700 ms after); print('collector sounds:', q, snd)
        check(q['quiet'] == 5 and q['hush'] and snd.count('flip') == q['loud'] and snd.count('chime') == q['loud'], (q, snd))
        await x.shot('31_collector_reveal', el='.grid')
        # Open 10 uses the type too; then back to the Booster
        await p.evaluate('window.__bps.st.o10 = "instant"'); await p.click('[data-act=open10]'); await finish_open10(p)
        m = await p.evaluate('[...document.querySelectorAll(".brow")].map(r => r.querySelectorAll(".mini").length)')
        check(m == [15] * 10, f'Open 10 Collector rows: {m}')
        check((await p.evaluate(LS('stats')))['sets'][sk]['pt'] == {'collector': 11}, 'Open 10 counts its type')
        await p.click('[data-act=another]'); await p.click('[data-act=ptype][data-val=play]'); await p.wait_for_timeout(200)
        check(await p.evaluate('document.querySelector(".pbadge").textContent') == '12 CARDS' and await p.locator('.pcol').count() == 0, 'back to the Play Booster')
        # Stats: the Collector price can be edited; the odds table notes the mix
        await p.click('[data-tab=stats]'); await p.wait_for_timeout(300)
        await p.evaluate('document.querySelector(".prices").open = true')
        check(await p.locator('[data-price=orig-collector]').count() == 0, 'no Noctara Collector price')
        i = p.locator('[data-price=mtg-collector]'); check(await i.input_value() == '24.99', 'Collector price input')
        await i.fill('9.5'); await i.dispatch_event('change'); await p.wait_for_timeout(100)
        check(await i.input_value() == '9.50' and (await p.evaluate(LS('prefs')))['prices'] == {'mtg-collector': 9.5}, 'Collector price saved')
        await p.click(f'.setr[data-sk="{sk}"] summary'); await p.wait_for_selector('.setr[open] .odds')
        check('averaged over the pack types' in await p.inner_text('.setr[open]'), "the set's odds table explains the mix")
        await p.click('[data-tab=open]'); await p.click('[data-act=ptype][data-val=collector]')
        c0 = (await p.evaluate(LS('stats')))['cents']; await p.click('[data-act=open]'); await p.wait_for_timeout(300)
        check((await p.evaluate(LS('stats')))['cents'] - c0 == 950, 'the edited Collector price is used')
        # Pokémon: the era line, no switch
        await game(p, 'pkmn')
        e = await p.evaluate('({info: (document.querySelector(".ptinfo") || {}).textContent, sw: document.querySelectorAll("[data-act=ptype]").length, date: window.__bps.st.set.date})')
        check(e == {'info': 'Scarlet & Violet era pack · 10 cards per pack', 'sw': 0, 'date': '2025-03-28'}, e)
        return x.errors

async def u_pack_types(p):
    """Every pack type's 6k-pack simulation matches its expected odds; Pokémon eras by release date; Yu-Gi-Oh! premium
    sets; expectedMix weights the types by the packs opened."""
    sim = await p.evaluate("""() => { const B = window.__bps, sets = {orig: B.OSET, pkmn: %s, mtg: %s, ygo: %s}, res = {};
      for (const [g, set] of Object.entries(sets)) for (const t of B.TPL[g]) {
        set._by = null;
        const N = 6000, cnt = {}, size = new Set(); let dup = 0;
        for (let i = 0; i < N; i++) { const p = B.buildPack(set, t); size.add(p.length); if (new Set(p.map(e => e.c.k)).size !== p.length) dup++;
          for (const e of p) cnt[e.t] = (cnt[e.t] || 0) + 1 }
        const ex = B.expected(set, t), rows = {};
        for (const r of [1,2,3,4,5,6]) if (ex[r] || cnt[r]) rows[r] = {exp: +(ex[r] || 0).toFixed(4), got: +((cnt[r] || 0) / N).toFixed(4)};
        res[g + ':' + t.id] = {sizes: [...size], n: B.packSize(t), dup, rows} }
      const pk = d => { const s = sets.pkmn; s.date = d; return B.packTypes(s)[0].id };
      const eras = Object.fromEntries(['1999-01-09', '2003-06-17', '2003-06-18', '2005-01-01', '2010-01-01', '2017-02-03', '2020-01-01', '2023-03-31', '2025-01-01', ''].map(d => [d, pk(d)]));
      const prem = %s;
      const types = {premium: B.packTypes(prem).map(t => t.id), core: B.packTypes(sets.ygo).map(t => t.id), orig: B.packTypes(B.OSET).map(t => t.id), mtg: B.packTypes(sets.mtg).map(t => t.id)};
      /* the removed Noctara Collector pack still counts for packs already opened with it */
      B.OSET._by = null; const b = B.expected(B.OSET, B.TPL.orig[0]), c = B.expected(B.OSET, B.TPL.orig[1]), m = B.expectedMix(B.OSET, {packs: 4, pt: {collector: 1}});
      const mixOk = [1,2,3,4,5,6].every(t => Math.abs((m[t] || 0) - (.75 * (b[t] || 0) + .25 * (c[t] || 0))) < 1e-9);
      const plain = B.expectedMix(B.OSET, {packs: 0}), plainOk = [1,2,3,4,5,6].every(t => (plain[t] || 0) === (b[t] || 0));
      const cq = B.buildPack(sets.mtg, B.TPL.mtg[1]), quiet = [cq.quiet, cq.every(e => !!e.hush === e.t < 5), B.buildPack(sets.mtg, B.TPL.mtg[0]).some(e => e.hush)];
      return {res, eras, types, mixOk, plainOk, quiet} }""" % (fake_set('pkmn', rarities=PK_RAR, date='2025-01-01'), fake_set('mtg', rarities=MT_RAR),
                                                     fake_set('ygo', rarities=YG_RAR), fake_set('ygo', rarities=['Ultra Rare', 'Secret Rare', 'Ultra Rare', 'Starlight Rare', 'Super Rare'])))
    print('PACK TYPES (cards per pack by tier, 6k packs each):', json.dumps(sim['res']))
    for k, r in sim['res'].items():
        check(r['sizes'] == [r['n']] and r['dup'] == 0, f'{k}: fixed size {r["n"]} and unique cards: {r}')
        for t, row in r['rows'].items():
            check(abs(row['got'] - row['exp']) <= max(0.025, 0.05 * row['exp']), f'{k} tier {t}: simulated {row["got"]} vs expected {row["exp"]}')
    print('eras:', sim['eras'], 'types:', sim['types'])
    check(sim['eras'] == {'1999-01-09': 'wotc', '2003-06-17': 'wotc', '2003-06-18': 'ex', '2005-01-01': 'ex', '2010-01-01': 'dpxy', '2017-02-03': 'swsh',
                          '2020-01-01': 'swsh', '2023-03-31': 'sv', '2025-01-01': 'sv', '': 'sv'}, sim['eras'])
    check(sim['types'] == {'premium': ['premium'], 'core': ['core'], 'orig': ['booster'], 'mtg': ['play', 'collector']}, sim['types'])
    check(sim['mixOk'] and sim['plainOk'], 'expectedMix weights the pack types by packs opened')
    check(sim['quiet'] == [5, True, False], f'Collector Booster: cards below Ultra are hushed, Play Booster none: {sim["quiet"]}')


async def u_clean_prefs(p):
    """Saved pack-type picks and chase cards of the wrong shape are cleaned."""
    # saved prefs of the wrong shape are cleaned
    cl = await p.evaluate('''(() => { const p = window.__bps.cleanData({schema: 2, prefs: {ptype: {orig: 'collector', mtg: 'collector', ygo: 5, x: 'y'}, chase: {'orig:gloam': {k: 'o3', n: -2, got: 7}, 'x:y': 'bad', 'a:b': {n: 1}}}}).prefs;
      return {ptype: p.ptype, chase: p.chase, bad: window.__bps.cleanData({prefs: {ptype: 'x', chase: []}}).prefs} })()''')
    print('cleaned prefs:', cl)
    check(cl['ptype'] == {'mtg': 'collector'} and cl['chase'] == {'orig:gloam': {'k': 'o3', 'n': 0}} and 'ptype' not in cl['bad'] and 'chase' not in cl['bad'], cl)
