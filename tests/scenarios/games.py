"""The real games: card keys, and loading Pokémon, Magic and Yu-Gi-Oh! from the mocked sources."""
from urllib.parse import urlparse, parse_qs
from helpers import Ctx, LS, check, ctr, game, pack_check, pk_cards, reveal_all


async def u_card_keys(p):
    """Card keys (k) never change: saved collections are keyed by them. Known cards from each source, and Noctara."""
    k = await p.evaluate('''async () => { const G = window.__bps.GAMES, nop = () => {};
      const pk = await G.pkmn.cards({id: 'sv9', total: 180}, nop), mt = await G.mtg.cards({id: 'tst', total: 266}, nop), yg = await G.ygo.cards({id: 'Phantom Test', name: 'Phantom Test', total: 101}, nop);
      const gw = await G.gwent.cards({id: 'BaseSet', name: 'Base Set', total: 66}, nop);
      const O = window.__bps.OSET.cards, on = id => (O.find(c => c.k === id) || {}).name;
      return {pkmn: [pk[0].k, pk[pk.length - 1].k], mtg: [mt.find(c => c.name === 'Spell 0').k, mt.find(c => c.name === 'Day // Night').k],
              ygo: [yg.find(c => c.name === 'Duelist 2').k, yg.filter(c => c.name === 'Duelist 1').map(c => c.k).sort()],
              gwent: [gw.find(c => c.name === 'Geralt Mock').k, gw.find(c => c.name === 'Alzur Mock').k, gw.find(c => c.name === 'Gwent 100').k],
              orig: [on('o1'), on('o78'), on('o79'), on('o150')]} }''')
    print('card keys:', k)
    check(k == {'pkmn': ['sv9-1', 'sv9-160'], 'mtg': ['mtg-0', 'mtg-dfc'],
                'ygo': ['1002_PHTS-EN002_(X)', ['1001_PHTS-EN001_(X)', '1001_PHTS-EN001_Grand Master Rare']],
                'gwent': ['gw400001', 'gw400002', 'gw400100'],
                'orig': ['Cinderwick Fox', 'The Endless Morning', 'Sparkling Newt', 'Crown of First Light']},
          f'card keys changed (saved collections would lose cards): {k}')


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
        assert names == ['Journey Test', 'Journey Test', 'Rarity Pending'], names   # Recent (the auto-picked set), then all sets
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
        assert await p.evaluate('document.body.classList.contains("realback")'), 'ygo uses the real card back (Yugipedia)'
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
        # a per-set price (in the set's row of Your sets) applies to that set only; the price editor stays open across renders
        await p.click('.prices summary'); await p.click('.setr[data-sk="ygo:Phantom Test"] summary')
        await p.fill('[data-setprice]', '7'); await p.press('[data-setprice]', 'Tab'); await p.wait_for_timeout(100)
        assert (await p.evaluate(LS('prefs')))['setPrice'] == {'ygo:Phantom Test': 7}
        await p.click('[data-tab=open]'); await p.click('[data-act=another]'); await p.wait_for_selector('#pack')
        await p.click('#pack', force=True); await p.wait_for_selector('.slot')
        s = await p.evaluate(LS('stats'))
        assert s['cents'] == 449 + 700 and s['sets']['ygo:Phantom Test']['cents'] == 449 + 700, s
        await p.click('[data-tab=stats]'); await p.wait_for_timeout(300)
        assert await p.locator('.prices[open]').count() == 1 and await p.locator('.setr[open]').count() == 1, 'the price editor and the row stay open'
        await p.click('[data-act=resetprices]'); await p.wait_for_timeout(100)
        pr = await p.evaluate(LS('prefs'))
        assert 'prices' not in pr and 'setPrice' not in pr and await p.input_value('[data-price=orig]') == '3.99' and await p.input_value('[data-setprice]') == '', pr
        # "Clear saved images" empties IndexedDB
        await p.click('[data-act=clearimgs]'); await p.wait_for_selector('#confirm:not([hidden])')
        await p.click('#confirm [data-r="1"]'); await p.wait_for_timeout(800)
        saved = await p.locator('#saved').inner_text(); print('after clearing images:', saved)
        assert ' 0 saved images' in saved, saved
        # reset this set (its row's button), with the in-page confirm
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


async def s_gwent(b):
    """Gwent from gwent.one: one request for every card, the sets cut from it (starter cards in the Base Set; tokens,
    leaders and tiny sets left out), the Base Set as the default, the keg, drawn card frames, plain <img> art,
    the Faction and Type binder filters, the Premium Keg."""
    async with Ctx(b) as x:
        await x.go(); p = x.p
        await game(p, 'gwent'); await p.wait_for_timeout(500)
        s = await p.evaluate('''() => { const S = window.__bps.st.set, c = S.cards;
          return {n: c.length, name: S.name, id: S.id, leaders: c.filter(x => x.ty === 'Ability').length, keys: c.slice(0, 2).map(x => x.k),
                  starter: c.filter(x => x.name === 'Gwent 100').length, special: c.find(x => x.name === 'Alzur Mock'),
                  geralt: c.find(x => x.name === 'Geralt Mock'), nums: new Set(c.map(x => x.num)).size} }''')
        print('gwent', s)
        assert s['name'] == 'Base Set' and s['id'] == 'BaseSet', 'the default set is the Base Set, not the newest'
        assert s['n'] == 66 and s['leaders'] == 0 and s['starter'] == 1 and s['nums'] == 66, s
        assert s['geralt']['tier'] == 5 and s['geralt']['gold'] == 1 and s['geralt']['pw'] == 4 and s['geralt']['fa'] == 'Monster', s['geralt']
        assert s['special']['tier'] == 1 and 'gold' not in s['special'] and 'pw' not in s['special'] and s['special']['ty'] == 'Special', s['special']
        assert all(k.startswith('gw4') for k in s['keys']), s['keys']
        sets = await p.evaluate('window.__bps.GAMES.gwent.sets().then(l => l.map(s => [s.name, s.total, s.date]))')
        print('gwent sets:', sets)
        assert sets == [['Mystery Drop', 25, ''], ['Crimson Curse', 30, '2019-03-28'], ['Base Set', 66, '2018-10-23']], sets
        assert len([c for c in x.calls if 'api.gwent.one' in c]) == 1, 'every set comes from the one request'
        await x.shot('17_gwent_pack')
        gi = await pack_check(x, '17a_gwent'); print('gwent pack:', gi)
        assert 'g-gwent' in gi['face'] and gi['art'].startswith('https://gwent.one/'), gi
        assert await p.locator('.ptypes button').count() == 2, 'Keg and Premium Keg'
        assert await p.evaluate('document.body.classList.contains("realback")') is False, 'Gwent has its own drawn back'
        await p.click('#pack', force=True); await p.wait_for_selector('.slot'); await p.wait_for_timeout(1400)
        await x.shot('17b_gwent_dealt_backs')
        assert (await p.evaluate(LS('stats')))['cents'] == 99, 'one keg is $0.99'
        await reveal_all(p); await p.wait_for_timeout(500)
        f = await p.evaluate('''() => ({slots: document.querySelectorAll('.slot').length, frames: document.querySelectorAll('.slot .gc').length,
          badges: document.querySelectorAll('.slot .gpw').length, names: [...document.querySelectorAll('.slot .gnm b')].map(b => b.textContent),
          imgs: [...document.querySelectorAll('.slot .gc img')].map(i => i.src.slice(0, 22)),
          ar: getComputedStyle(document.querySelector('.slot .inner')).aspectRatio})''')
        print('gwent faces:', f)
        assert f['slots'] == 5 and f['frames'] == 5 and f['badges'] == 5 and all(n.startswith(('Gwent', 'Geralt', 'Alzur')) for n in f['names']), f
        assert all(u == 'https://gwent.one/imag' for u in f['imgs']), f'gwent art is a plain <img> (no CORS on gwent.one): {f["imgs"]}'
        assert f['ar'].replace(' ', '') == '150/215', f['ar']
        await x.shot('18_gwent_revealed', full=True)
        # the zoom shows the frame too, over the large art
        await p.click('.slot >> nth=4'); await p.wait_for_selector('#zoom:not([hidden]) .gc'); await p.wait_for_timeout(400)
        assert (await p.evaluate('document.querySelector("#zoom .gc img").dataset.u || document.querySelector("#zoom .gc img").src')).find('/art/high/') > 0
        await x.shot('18b_gwent_zoom'); await p.keyboard.press('Escape')
        # the binder filters by faction and type
        await p.click('[data-tab=binder]'); await p.wait_for_selector('.bfilt')
        labels = await p.evaluate('[...document.querySelectorAll(".bfilt select")].map(s => s.getAttribute("aria-label"))')
        assert labels == ['Rarity', 'Faction', 'Type'], labels
        await p.select_option('[data-bsel=fa]', 'Monsters'); await p.wait_for_timeout(200)
        n = await p.evaluate('window.__bps.binderCards(window.__bps.st.set, {}).length'); print('monsters:', n)
        assert 0 < n < 66, n
        await p.select_option('[data-bsel=fa]', ''); await p.click('[data-tab=open]')
        # the Premium Keg: every card a foil, its own price
        await p.click('[data-act=another]'); await p.wait_for_selector('#pack')
        await p.click('[data-act=ptype][data-val=premium]'); await p.wait_for_selector('.pf.pt-premium')
        await p.click('#pack', force=True); await p.wait_for_selector('.slot')
        foils = await p.evaluate('window.__bps.st.pack.map(e => e.foil)'); assert foils == [True] * 5, foils
        assert (await p.evaluate(LS('stats')))['cents'] == 99 + 299, 'a Premium Keg is $2.99'
        # another set loads from the same data: no second request
        await p.click('[data-act=another]'); await p.wait_for_selector('#pack')
        await p.click('#setbtn'); await p.wait_for_selector('.pki'); await p.click('.pki >> text=Crimson Curse')
        await p.wait_for_function('window.__bps.st.set && window.__bps.st.set.id === "CrimsonCurse" && !window.__bps.st.loading', timeout=10000)
        assert len([c for c in x.calls if 'api.gwent.one' in c]) == 1, [c for c in x.calls if 'api.gwent.one' in c]
        assert await p.evaluate('window.__bps.st.set.cards.length') == 30
        return x.errors
