"""The real games: card keys, and loading Pokémon, Magic and Yu-Gi-Oh! from the mocked sources."""
from urllib.parse import urlparse, parse_qs
from helpers import Ctx, LS, check, ctr, game, pack_check, pk_cards, reveal_all


async def u_card_keys(p):
    """Card keys (k) never change: saved collections are keyed by them. Known cards from each source, and Noctara."""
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
