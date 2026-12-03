import json, os, struct, zlib, asyncio
from pathlib import Path
from urllib.parse import urlparse, parse_qs
from playwright.async_api import async_playwright

"""Mocked end-to-end test for booster-pack-simulator.html.

Intercepts ALL network traffic (no real API calls): serves fake Pokémon data files (GitHub) / Scryfall / YGOPRODeck
JSON and generated PNG images, runs a 10k-pack odds simulation per game, clicks through every flow,
and saves screenshots to tests/shots/. Expected console errors: 2x ERR_FAILED (Google Fonts, blocked on purpose)
and 1x 503 (a deliberate one-time Scryfall error that the app must retry by itself).

Run:  python tests/test_mocked.py
Browser: uses installed Chrome (channel="chrome") if available, else Playwright's Chromium.
         Set CHROME_PATH to force a specific executable.
"""
HERE = Path(__file__).resolve().parent
PAGE = (HERE.parent / 'booster-pack-simulator.html').resolve().as_uri()
OUT = HERE / 'shots'; OUT.mkdir(exist_ok=True)

def png(w, h, rgb):
    raw = b''.join(b'\x00' + bytes(rgb) * w for _ in range(h))
    def chunk(t, d): return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    return b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(raw)) + chunk(b'IEND', b'')

COLORS = [(200,60,60),(60,160,90),(60,110,200),(170,90,210),(220,180,50),(240,90,200),(90,90,110)]
def img_for(url):
    h = abs(hash(url)) % len(COLORS)
    return png(63, 88, COLORS[h])

# --- mock data ---
PK_RAR = ['Common']*60 + ['Uncommon']*40 + ['Rare']*12 + ['Rare Holo']*8 + ['Double Rare']*10 + ['Ultra Rare']*8 + ['Illustration Rare']*12 + ['Special Illustration Rare']*6 + ['Hyper Rare']*4
pk_cards = [{'id': f'sv9-{i+1}', 'name': f'Mon {i+1}', 'number': str(i+1), 'rarity': r,
             'images': {'small': f'https://images.pokemontcg.io/sv9/{i+1}.png', 'large': f'https://images.pokemontcg.io/sv9/{i+1}_hires.png'}} for i, r in enumerate(PK_RAR)]
MT_RAR = ['common']*101 + ['uncommon']*80 + ['rare']*60 + ['mythic']*20 + ['special']*5
mt_cards = [{'id': f'mtg-{i}', 'name': f'Spell {i}', 'collector_number': str(i+1), 'rarity': r, 'booster': True,
             'image_uris': {'small': f'https://cards.scryfall.io/small/{i}.jpg', 'normal': f'https://cards.scryfall.io/normal/{i}.jpg', 'large': f'https://cards.scryfall.io/large/{i}.jpg', 'art_crop': f'https://cards.scryfall.io/art_crop/{i}.jpg'}} for i, r in enumerate(MT_RAR)]
for c in mt_cards: c['type_line'] = 'Creature — Test'
# DFC example (front and back images)
mt_cards[5] = {'id': 'mtg-dfc', 'name': 'Day // Night', 'collector_number': '6', 'rarity': 'common', 'booster': True, 'type_line': 'Creature // Creature',
               'card_faces': [{'image_uris': {'normal': 'https://cards.scryfall.io/normal/dfc.jpg', 'large': 'https://cards.scryfall.io/large/dfc.jpg'}},
                              {'image_uris': {'normal': 'https://cards.scryfall.io/normal/dfc_b.jpg', 'large': 'https://cards.scryfall.io/large/dfc_b.jpg'}}]}
# basic lands flagged booster:true (must be left out)
mt_cards += [{'id': f'mtg-basic{i}', 'name': n, 'collector_number': str(300 + i), 'rarity': 'common', 'booster': True, 'type_line': f'Basic Land — {n}',
              'image_uris': {'normal': f'https://cards.scryfall.io/normal/b{i}.jpg'}} for i, n in enumerate(['Plains', 'Island', 'Swamp', 'Snow-Covered Forest'])]
mt_cards[-1]['type_line'] = 'Basic Snow Land — Forest'
# a new set with no booster data: 60 cards + showcase/borderless variants (same names, higher numbers) + basics
mt_nob = [{'id': f'nob-{i}', 'name': f'Nob {i}', 'collector_number': str(i + 1), 'rarity': ['common', 'uncommon', 'rare', 'mythic'][i % 4], 'booster': False,
           'type_line': 'Instant', 'image_uris': {'normal': f'https://cards.scryfall.io/normal/nob{i}.jpg'}} for i in range(60)]
mt_nob += [dict(c, id=c['id'] + 'v', collector_number=str(int(c['collector_number']) + 100), rarity='rare') for c in mt_nob[:30]]
mt_nob += [{'id': 'nob-isl', 'name': 'Island', 'collector_number': '200', 'rarity': 'common', 'booster': False, 'type_line': 'Basic Land — Island',
            'image_uris': {'normal': 'https://cards.scryfall.io/normal/isl.jpg'}}]
YG_RAR = ['Common']*60 + ['Rare']*15 + ['Super Rare']*10 + ['Ultra Rare']*8 + ['Secret Rare']*6 + ['Quarter Century Secret Rare']*2
yg_cards = []
for i, r in enumerate(YG_RAR):
    yg_cards.append({'id': 1000+i, 'name': f'Duelist {i}', 'type': 'Effect Monster',
        'card_sets': [{'set_name': 'Phantom Test', 'set_code': f'PHTS-EN{i:03d}', 'set_rarity': r, 'set_rarity_code': '(X)'},
                      {'set_name': 'Other Set', 'set_code': 'OTH-EN001', 'set_rarity': 'Common'}],
        'card_images': [{'id': 1000+i, 'image_url': f'https://images.ygoprodeck.com/images/cards/{1000+i}.jpg', 'image_url_small': f'https://images.ygoprodeck.com/images/cards_small/{1000+i}.jpg', 'image_url_cropped': f'https://images.ygoprodeck.com/images/cards_cropped/{1000+i}.jpg'}]})

PK_SETS = [{'id': 'sv9', 'name': 'Journey Test', 'series': 'Scarlet & Violet', 'total': len(pk_cards), 'releaseDate': '2025/03/28', 'images': {'logo': 'https://images.pokemontcg.io/sv9/logo.png'}},
           {'id': 'svp', 'name': 'SV Black Star Promos', 'series': 'Scarlet & Violet', 'total': 200, 'releaseDate': '2023/01/01', 'images': {}},
           {'id': 'sv0', 'name': 'Rarity Pending', 'series': 'Scarlet & Violet', 'total': 80, 'releaseDate': '2024/01/01', 'images': {}},
           {'id': 'tiny', 'name': 'Tiny', 'series': 'X', 'total': 20, 'releaseDate': '2020/01/01', 'images': {}}]
pk_nr = [{'id': f'sv0-{i+1}', 'name': f'Pending {i+1}', 'number': str(i+1), 'images': {'small': f'https://images.scrydex.com/pokemon/sv0-{i+1}/small', 'large': f'https://images.scrydex.com/pokemon/sv0-{i+1}/large'}}
         | ({'rarity': 'Common'} if i < 20 else {}) for i in range(80)]
# placeholder "New" prints (YGOPRODeck lists them next to real ones) must be skipped
yg_cards[0]['card_sets'].append({'set_name': 'Phantom Test', 'set_code': 'PHTS-EN000', 'set_rarity': 'New', 'set_rarity_code': ''})
yg_cards[1]['card_sets'].append({'set_name': 'Phantom Test', 'set_code': 'PHTS-EN001', 'set_rarity': 'Grand Master Rare', 'set_rarity_code': ''})
# step 0 defaults: a newer Universes Beyond expansion (2 search pages) the auto-pick must skip after page 1,
# and newer YGO sets with no Commons (one caught by name, one only by its cards)
mt_ub = [{'id': f'ubx-{i}', 'name': f'Crossover {i}', 'collector_number': str(i + 1), 'rarity': ['common', 'uncommon', 'rare', 'mythic'][i % 4], 'booster': True,
          'type_line': 'Creature — Hero', 'promo_types': ['universesbeyond'], 'image_uris': {'normal': f'https://cards.scryfall.io/normal/ubx{i}.jpg'}} for i in range(60)]
yg_shiny = [{'id': 5000 + i, 'name': f'Shiny {i}', 'type': 'Effect Monster',
             'card_sets': [{'set_name': 'Shiny Showcase', 'set_code': f'SHSC-EN{i:03d}', 'set_rarity': ['Ultra Rare', 'Secret Rare'][i % 2], 'set_rarity_code': '(UR)'}],
             'card_images': [{'id': 5000 + i, 'image_url': f'https://images.ygoprodeck.com/images/cards/{5000 + i}.jpg'}]} for i in range(60)]
CALLS = []
FAIL_ONCE = {'scryfall_sets'}   # first Scryfall /sets call answers 503: the app should retry by itself
async def handle(route):
    url = route.request.url; u = urlparse(url); q = parse_qs(u.query)
    CALLS.append(url)
    cors = {'Access-Control-Allow-Origin': '*'}
    if 'fonts.g' in u.netloc:
        return await route.abort()
    if u.netloc == 'raw.githubusercontent.com' and u.path.startswith('/PokemonTCG/pokemon-tcg-data/master/'):
        await asyncio.sleep(0.3)
        rest = u.path.split('/master/', 1)[1]
        if rest == 'sets/en.json':
            return await route.fulfill(status=200, headers=cors, content_type='text/plain', body=json.dumps(PK_SETS))
        data = {'cards/en/sv9.json': pk_cards, 'cards/en/sv0.json': pk_nr}.get(rest)
        if data is None:
            return await route.fulfill(status=404, headers=cors, body='404: Not Found')
        return await route.fulfill(status=200, headers=cors, content_type='text/plain', body=json.dumps(data))
    if u.netloc == 'api.pokemontcg.io':   # the real API fails every file:// request; the app must not need it
        return await route.fulfill(status=500, headers=cors, body='')
    if u.netloc == 'api.scryfall.com':
        if u.path == '/sets':
            if 'scryfall_sets' in FAIL_ONCE:
                FAIL_ONCE.discard('scryfall_sets')
                return await route.fulfill(status=503, headers=cors, body='')
            return await route.fulfill(status=200, headers=cors, content_type='application/json', body=json.dumps({'data': [
                {'code': 'fut', 'name': 'Future Set', 'set_type': 'expansion', 'released_at': '2099-01-01', 'card_count': 300, 'digital': False},
                {'code': 'mbx', 'name': 'Mystery Remix', 'set_type': 'draft_innovation', 'released_at': '2025-10-01', 'card_count': 120, 'digital': False},
                {'code': 'ubx', 'name': 'Crossover Test', 'set_type': 'expansion', 'released_at': '2025-09-01', 'card_count': 260, 'digital': False},
                {'code': 'tst', 'name': 'Testing Grounds', 'set_type': 'expansion', 'released_at': '2025-08-01', 'card_count': 266, 'digital': False, 'icon_svg_uri': 'https://svgs.scryfall.io/sets/tst.svg'},
                {'code': 'nob', 'name': 'No Booster Data', 'set_type': 'expansion', 'released_at': '2025-01-01', 'card_count': 91, 'digital': False},
                {'code': 'dig', 'name': 'Digital Only', 'set_type': 'expansion', 'released_at': '2024-08-01', 'card_count': 266, 'digital': True}]}))
        if u.path == '/cards/search' and q.get('q') == ['e:ubx']:
            page = int(q.get('page', ['1'])[0]); body = {'object': 'list', 'total_cards': len(mt_ub), 'has_more': page == 1, 'data': mt_ub[:40] if page == 1 else mt_ub[40:]}
            if page == 1: body['next_page'] = 'https://api.scryfall.com/cards/search?q=e%3Aubx&unique=prints&order=set&page=2'
            return await route.fulfill(status=200, headers=cors, content_type='application/json', body=json.dumps(body))
        if u.path == '/cards/search' and q.get('q') == ['e:nob']:
            return await route.fulfill(status=200, headers=cors, content_type='application/json', body=json.dumps({'object': 'list', 'total_cards': len(mt_nob), 'has_more': False, 'data': mt_nob}))
        if u.path == '/cards/search':
            page = int(q.get('page', ['1'])[0]); size = 175
            chunk = mt_cards[(page-1)*size: page*size]; more = page*size < len(mt_cards)
            body = {'object': 'list', 'total_cards': len(mt_cards), 'has_more': more, 'data': chunk}
            if more: body['next_page'] = f'https://api.scryfall.com/cards/search?q=e%3Atst&unique=prints&order=set&page={page+1}'
            return await route.fulfill(status=200, headers=cors, content_type='application/json', body=json.dumps(body))
    if u.netloc == 'db.ygoprodeck.com':
        if u.path.endswith('cardsets.php'):
            return await route.fulfill(status=200, headers=cors, content_type='application/json', body=json.dumps([
                {'set_name': 'Magnificent Mock', 'set_code': 'MAMK', 'num_of_cards': 120, 'tcg_date': '2025-09-15'},
                {'set_name': 'Shiny Showcase', 'set_code': 'SHSC', 'num_of_cards': 60, 'tcg_date': '2025-08-01'},
                {'set_name': 'Phantom Test', 'set_code': 'PHTS', 'num_of_cards': 101, 'tcg_date': '2025-05-01', 'set_image': 'https://images.ygoprodeck.com/images/sets/PHTS.jpg'},
                {'set_name': 'Mega Tin 2025', 'set_code': 'MP25', 'num_of_cards': 300, 'tcg_date': '2025-09-01'},
                {'set_name': 'Future Pack', 'set_code': 'FUT', 'num_of_cards': 100, 'tcg_date': '2099-01-01'},
                {'set_name': 'Old Pack', 'set_code': 'OLD', 'num_of_cards': 60, 'tcg_date': '2002-01-01'}]))
        if u.path.endswith('cardinfo.php'):
            data = {'Phantom Test': yg_cards, 'Shiny Showcase': yg_shiny}.get(q.get('cardset', [''])[0])
            assert data is not None, q
            return await route.fulfill(status=200, headers=cors, content_type='application/json', body=json.dumps({'data': data}))
    if any(h in u.netloc for h in ['images.pokemontcg.io', 'images.scrydex.com', 'cards.scryfall.io', 'svgs.scryfall.io', 'backs.scryfall.io']):
        return await route.fulfill(status=200, headers=cors, content_type='image/png', body=img_for(url))
    if 'images.ygoprodeck.com' in u.netloc:
        # no CORS header: page must fall back to direct <img>
        return await route.fulfill(status=200, content_type='image/png', body=img_for(url))
    print('UNHANDLED', url)
    return await route.abort()

# --- step 5: the foil wrapper. Checks the two pieces and the face, then a mid-hover close-up of the pack ---
async def pack_check(page, tag):
    info = await page.evaluate('''() => { const b = document.querySelector('.pbody .pf'), t = document.querySelector('.ptop .pf');
      const art = b && b.querySelector('.art img');
      return {face: b ? b.className : '', both: !!(b && t),
              clip: [document.querySelector('.pbody').style.clipPath.slice(0, 8), document.querySelector('.ptop').style.clipPath.slice(0, 8)],
              crinkle: getComputedStyle(document.documentElement).getPropertyValue('--crinkle').trim().slice(0, 21),
              art: art ? (art.dataset.u || art.dataset.src || '') : '', cards: document.querySelectorAll('.pbase .pcard .back').length} }''')
    bb = await page.locator('#pack').bounding_box()
    await page.mouse.move(bb['x'] + bb['width'] * .75, bb['y'] + bb['height'] * .3, steps=5); await page.wait_for_timeout(500)
    await page.locator('.packbox').screenshot(path=str(OUT / f'{tag}_pack_hover.png'))
    await page.mouse.move(5, 5); await page.wait_for_timeout(350)
    assert info['both'] and info['clip'] == ['polygon(', 'polygon('] and info['crinkle'] == 'url(data:image/png;ba' and info['cards'] == 3, info
    return info

async def main():
    errors = []
    async with async_playwright() as p:
        if os.environ.get('CHROME_PATH'):
            b = await p.chromium.launch(executable_path=os.environ['CHROME_PATH'])
        else:
            try:
                b = await p.chromium.launch(channel='chrome')
            except Exception:
                b = await p.chromium.launch()
        ctx = await b.new_context(viewport={'width': 1280, 'height': 900})
        page = await ctx.new_page()
        page.on('console', lambda m: errors.append(f'[{m.type}] {m.text}') if m.type in ('error', 'warning') else None)
        page.on('pageerror', lambda e: errors.append(f'[pageerror] {e}'))
        await page.route('**/*', lambda r: handle(r) if not r.request.url.startswith('file:') else r.continue_())
        await page.goto(PAGE)
        await page.wait_for_selector('#pack')
        await page.wait_for_timeout(500)
        await page.screenshot(path=str(OUT / '01_orig_pack.png'))

        # --- odds simulation on all four templates ---
        sim = await page.evaluate('''() => {
          const {buildPack, expected, OSET, tierPkmn, tierMtg, tierYgo} = window.__bps;
          const mk = (game, rar, fn) => ({game, id:'x', name:'x', cards: rar.map((r,i)=>({k:game+i, name:'c'+i, num:i, rarity:r, tier:fn(r)}))});
          const sets = {
            orig: OSET,
            pkmn: mk('pkmn', %s, tierPkmn),
            mtg: mk('mtg', %s, tierMtg),
            ygo: mk('ygo', %s, tierYgo),
          };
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
        print('ODDS SIMULATION (per pack, 10k packs):')
        print(json.dumps(sim, indent=1))

        # tier mapping spot checks
        tiers = await page.evaluate('''() => { const {tierPkmn,tierYgo,tierMtg}=window.__bps;
          const P=['Common','Uncommon','Rare','Rare Holo','Double Rare','Ultra Rare','Illustration Rare','Special Illustration Rare','Hyper Rare','Rare Holo V','Rare Holo VMAX','Rare Secret','Rare Rainbow','Trainer Gallery Rare Holo','ACE SPEC Rare','Rare Holo EX','Radiant Rare','Amazing Rare','Rare Holo Star','Promo',null];
          const Y=['Common','Short Print','Super Short Print','Rare','Super Rare','Ultra Rare','Secret Rare','Ultimate Rare','Ghost Rare','Starlight Rare','Quarter Century Secret Rare','Gold Rare','Platinum Secret Rare',"Collector's Rare",'Grand Master Rare'];
          return {P:Object.fromEntries(P.map(r=>[r,tierPkmn(r)])),Y:Object.fromEntries(Y.map(r=>[r,tierYgo(r)])),M:['common','uncommon','rare','mythic','special','bonus'].map(tierMtg)} }''')
        print('TIERS', json.dumps(tiers, indent=1))

        # --- step 1: hover jiggle. Sample the float pose and the tilt every frame while hovering in and out rapidly ---
        pk = await page.locator('#pack').bounding_box()
        await page.evaluate('''() => { const el = document.querySelector('#pack'); window.__samp = []; window.__sampOn = true;
          const f = t => { if (!window.__sampOn) return; const cs = getComputedStyle(el), m = new DOMMatrix(cs.transform);
            window.__samp.push({t, a: Math.atan2(m.b, m.a) * 180 / Math.PI, ty: m.f, ry: parseFloat(cs.getPropertyValue('--ry')) || 0,
              anim: cs.animationName + '|' + cs.animationDuration + '|' + cs.animationPlayState}); requestAnimationFrame(f) };
          requestAnimationFrame(f) }''')
        for i in range(10):
            await page.mouse.move(pk['x'] + pk['width'] * (0.85 if i % 2 else 0.15), pk['y'] + pk['height'] * 0.2)
            await page.wait_for_timeout(50)
            await page.mouse.move(pk['x'] - 120, pk['y'] + pk['height'] * 0.5)
            await page.wait_for_timeout(50)
        await page.wait_for_timeout(700)
        samp = await page.evaluate('window.__sampOn = false, window.__samp')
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
        await page.mouse.move(pk['x'] + pk['width'] * 0.8, pk['y'] + pk['height'] * 0.25)
        await page.wait_for_timeout(600)
        await page.locator('.packwrap').screenshot(path=str(OUT / '01b_orig_pack_hover.png'))
        # the idle float is small, and fades to nothing while hovering (its size follows --lift)
        flt = '''async () => { const el = document.querySelector('#pack'), a = [], y = []; const t0 = performance.now();
          while (performance.now() - t0 < 2400) { const m = new DOMMatrix(getComputedStyle(el).transform); a.push(Math.abs(Math.atan2(m.b, m.a) * 180 / Math.PI)); y.push(Math.abs(m.f));
            await new Promise(r => requestAnimationFrame(r)) } return {deg: +Math.max(...a).toFixed(3), px: +Math.max(...y).toFixed(2)} }'''
        hov = await page.evaluate(flt)
        await page.mouse.move(5, 5); await page.wait_for_timeout(700)
        idle = await page.evaluate(flt)
        print('float while hovering / idle:', hov, idle)
        assert hov['deg'] < 0.05 and hov['px'] < 0.3, hov
        assert 0.15 < idle['deg'] <= 0.41 and idle['px'] <= 3.05, idle
        await page.mouse.move(pk['x'] + pk['width'] * 0.8, pk['y'] + pk['height'] * 0.25); await page.wait_for_timeout(600)

        # --- step 6: the rip sound, rendered offline: not silent, not clipping, different every time; mute silences it ---
        snd = await page.evaluate('''async () => { const S = window.__bps.S, keep = {ctx: S.ctx, master: S.master};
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
        await page.click('#mute'); assert not await page.evaluate('!!window.__bps.S.ok()'), 'mute must silence the sound'
        await page.click('#mute'); assert await page.evaluate('!!window.__bps.S.ok()'), 'unmute brings it back'
        oi = await pack_check(page, '01e_orig'); print('orig pack:', oi)
        assert 'g-orig' in oi['face'] and oi['art'] == ''
        # --- original set flow ---
        pose = 'JSON.stringify((cs=>{const m=new DOMMatrix(cs.transform);return [Math.atan2(m.b,m.a)*180/Math.PI,m.f,cs.animationName,cs.animationPlayState]})(getComputedStyle(document.querySelector("#pack"))))'
        before = json.loads(await page.evaluate(pose))
        await page.evaluate('''() => { const p = document.querySelector('#pack'); window.__ph = [];
          const f = () => { if (!p.isConnected) return; for (const c of ['pinch', 'rip', 'peek', 'drop']) if (p.classList.contains(c) && !window.__ph.includes(c)) window.__ph.push(c); requestAnimationFrame(f) }; f() }''')
        await page.click('#pack', force=True)
        after = json.loads(await page.evaluate(pose))
        print('tear pose before/after:', [round(x, 2) if isinstance(x, float) else x for x in before], [round(x, 2) if isinstance(x, float) else x for x in after])
        assert after[2:] == ['wob', 'paused'] and abs(after[0] - before[0]) < 0.5 and abs(after[1] - before[1]) < 3, 'tear should freeze the float, not snap it'
        await page.wait_for_timeout(330)
        await page.locator('.packbox').screenshot(path=str(OUT / '01c_orig_mid_tear.png'))
        await page.wait_for_timeout(330)
        await page.locator('.packbox').screenshot(path=str(OUT / '01d_orig_peek.png'))
        await page.wait_for_selector('.slot', timeout=3000)
        ph = await page.evaluate('window.__ph'); print('tear phases:', ph)
        btns = await page.evaluate('[...document.querySelectorAll(".actions .btn")].map(b => b.dataset.act + (b.classList.contains("primary") ? "*" : ""))')
        print('reveal buttons:', btns); assert btns == ['another*', 'open10'], 'no Reveal all; Open another is the gold button'
        assert ph == ['pinch', 'rip', 'peek', 'drop'], ph
        await page.wait_for_timeout(1200)
        await page.screenshot(path=str(OUT / '02_orig_dealt.png'))
        # face-down cards follow the cursor too (QOL), and drop it when it leaves
        b0 = await page.locator('.slot').nth(0).bounding_box()
        await page.mouse.move(b0['x'] + b0['width'] * .85, b0['y'] + b0['height'] * .15, steps=3); await page.wait_for_timeout(250)
        bt = await page.evaluate('({tf: document.querySelector(".slot .tilt").style.transform, st: document.querySelector(".slot").dataset.state, hov: document.querySelector(".slot").classList.contains("hov")})')
        await page.screenshot(path=str(OUT / '02b_back_tilt.png'))
        await page.mouse.move(5, 5); await page.wait_for_timeout(250)
        print('face-down tilt:', bt); assert bt['st'] == 'down' and 'rotateY' in bt['tf'] and bt['hov'], bt
        assert await page.evaluate('document.querySelector(".slot .tilt").style.transform') == '', 'tilt clears on leave'
        # --- step 4: hold and drag to flip: right along row 1, down, left along row 2 (10 mouse moves in all) ---
        bbs = [await page.locator('.slot').nth(i).bounding_box() for i in range(10)]
        ctr = lambda b: (b['x'] + b['width'] / 2, b['y'] + b['height'] * 0.4)
        assert bbs[5]['y'] > bbs[4]['y'] + 50 and abs(bbs[0]['y'] - bbs[4]['y']) < 2, 'expected two rows of 5'
        await page.mouse.move(*ctr(bbs[0])); await page.mouse.down()
        await page.mouse.move(*ctr(bbs[4]), steps=4)
        await page.mouse.move(*ctr(bbs[9]), steps=2)
        await page.mouse.move(*ctr(bbs[5]), steps=4)
        await page.mouse.up()
        dirs = await page.evaluate('[...document.querySelectorAll(".slot")].map(s=>s.classList.contains("fl")?"l":s.classList.contains("fu")?"u":s.classList.contains("fd")?"d":"r")')
        print('drag flip directions:', ''.join(dirs))
        assert dirs == list('rrrrrllll') + ['d'], dirs
        await page.wait_for_selector('.sum', timeout=20000)
        o = await page.evaluate('({up:document.querySelectorAll(".slot[data-state=up]").length,zoom:document.querySelector("#zoom").hidden,tip:!!document.querySelector("#swipetip"),swiping:document.body.classList.contains("swiping")})')
        print('after drag:', o)
        assert o == {'up': 10, 'zoom': True, 'tip': False, 'swiping': False}, 'every card should flip, no zoom, tip gone'
        await page.wait_for_timeout(600)
        await page.screenshot(path=str(OUT / '03_orig_revealed.png'), full_page=True)
        # hover tilt on last card
        last = page.locator('.slot').last
        bb = await last.bounding_box()
        await page.mouse.move(bb['x'] + bb['width']*0.8, bb['y'] + bb['height']*0.2)
        await page.wait_for_timeout(300)
        await last.screenshot(path=str(OUT / '04_tilt.png'))
        # zoom
        await last.click()
        await page.wait_for_selector('#zoom:not([hidden])')
        await page.wait_for_timeout(400)
        await page.screenshot(path=str(OUT / '05_zoom.png'))
        await page.keyboard.press('Escape')
        # --- step 3: Open 10 reveals pack by pack, nothing spoiled up front, Skip finishes ---
        await page.click('[data-act=open10]')
        # the tear scene first: 10 packs, each with its own tear line, all torn, then the reveal
        sc = await page.evaluate('''() => ({packs: document.querySelectorAll('.r10grid .pack').length, main: document.querySelectorAll('#pack').length,
          cuts: new Set([...document.querySelectorAll('.r10grid .ptop')].map(p => p.style.clipPath)).size, brows: document.querySelectorAll('.brows').length})''')
        print('open 10 tear scene:', sc)
        assert sc == {'packs': 10, 'main': 0, 'cuts': 10, 'brows': 0}, sc
        await page.wait_for_timeout(1150)
        await page.screenshot(path=str(OUT / '06b_open10_tearing.png'))
        torn = await page.evaluate('document.querySelectorAll(".r10grid .pack.rip").length')
        assert torn == 10, f'all 10 packs should be ripping by now, got {torn}'
        await page.wait_for_selector('.brows', timeout=3000)
        o = await page.evaluate('({hero:document.querySelectorAll(".bestcard").length,bar:!!document.querySelector(".bulkbar"),tally:document.querySelector("#btally").textContent,'
                                'up:document.querySelectorAll(".mini.up").length,keys:document.querySelectorAll(".mini[data-k]").length,titles:document.querySelectorAll(".mini[title]").length,n:document.querySelectorAll(".mini").length})')
        print('open 10 at start:', o)
        assert o == {'hero': 0, 'bar': True, 'tally': '', 'up': 0, 'keys': 0, 'titles': 0, 'n': 100}, 'nothing should be revealed or spoiled at the start'
        await page.wait_for_timeout(2600)
        o = await page.evaluate('({up:document.querySelectorAll(".mini.up").length,keys:document.querySelectorAll(".mini[data-k]").length,done:document.querySelectorAll(".brow.done").length,'
                                'rsum:(document.querySelector(".brow.done .rsum")||{}).textContent,tally:document.querySelector("#btally").textContent,hero:document.querySelectorAll(".bestcard").length})')
        print('open 10 after 2.6 s:', o)
        assert 0 < o['up'] < 100 and o['keys'] == o['up'] and o['done'] >= 1 and 'best:' in o['rsum'] and o['tally'] and o['hero'] == 0, o
        await page.screenshot(path=str(OUT / '06a_open10_live.png'))
        mw = await page.evaluate('Math.round(document.querySelector(".mini").getBoundingClientRect().width)')
        sw = await page.evaluate('document.documentElement.scrollWidth')
        print('open 10 card width (desktop):', mw, '| scrollWidth', sw); assert mw >= 110 and sw <= 1280, (mw, sw)
        await page.set_viewport_size({'width': 1920, 'height': 1080}); await page.wait_for_timeout(300)
        mw2 = await page.evaluate('Math.round(document.querySelector(".mini").getBoundingClientRect().width)')
        sw2 = await page.evaluate('document.documentElement.scrollWidth')
        await page.screenshot(path=str(OUT / '06c_open10_wide.png'))
        print('open 10 card width (1920 wide):', mw2, '| scrollWidth', sw2); assert mw2 >= 140 and sw2 <= 1920, (mw2, sw2)
        await page.set_viewport_size({'width': 1280, 'height': 900}); await page.wait_for_timeout(200)
        await page.click('[data-act=skip10]'); await page.wait_for_selector('.brows.static')
        o = await page.evaluate('({hero:document.querySelectorAll(".bestcard").length,keys:document.querySelectorAll(".mini[data-k]").length,bar:!!document.querySelector(".bulkbar")})')
        assert o == {'hero': 1, 'keys': 100, 'bar': False}, o
        # finale podium: top 3 distinct cards, best in the middle, face-down and unzoomable at first, then turned #3, #2, #1
        pod = '''() => ({ranks: [...document.querySelectorAll(".podium .pc")].map(p => +p.dataset.rank), up: [...document.querySelectorAll(".podium .pc.up")].map(p => +p.dataset.rank),
          keys: document.querySelectorAll(".podium .pc[data-k]").length, best1: document.querySelector(".pc.p1").classList.contains("bestcard"),
          distinct: new Set([...document.querySelectorAll(".podium .pc")].map(p => p.dataset.k || p.dataset.kq)).size,
          tiers: [...document.querySelectorAll(".podium .pc")].map(p => +p.className.match(/\\bt(\\d)/)[1])})'''
        p0 = await page.evaluate(pod); print('podium at start:', p0)
        assert p0['ranks'] == [2, 1, 3] and p0['up'] == [] and p0['keys'] == 0 and p0['best1'] and p0['distinct'] == 3, p0
        assert p0['tiers'][1] >= max(p0['tiers'][0], p0['tiers'][2]) and p0['tiers'][0] >= p0['tiers'][2], 'best in the middle, #2 left, #3 right'
        await page.wait_for_timeout(1150)
        p1 = await page.evaluate(pod); print('podium after 1.15 s:', p1['up'])
        assert sorted(p1['up']) == [2, 3], 'the #3 and #2 cards turn before the best one'
        await page.screenshot(path=str(OUT / '06e_open10_podium_mid.png'))
        await page.wait_for_timeout(1500)
        p2 = await page.evaluate(pod); print('podium after 2.65 s:', p2['up'], '| zoomable', p2['keys'])
        assert sorted(p2['up']) == [1, 2, 3] and p2['keys'] == 3, p2
        await page.wait_for_timeout(500)
        await page.screenshot(path=str(OUT / '06_open10.png'), full_page=True)
        await page.click('[data-tab=binder]'); await page.wait_for_timeout(200); await page.click('[data-tab=open]'); await page.wait_for_timeout(200)
        p3 = await page.evaluate(pod); assert sorted(p3['up']) == [1, 2, 3] and p3['keys'] == 3, f'coming back to the tab shows the podium face-up: {p3}'
        # binder + stats
        await page.click('[data-tab=binder]'); await page.wait_for_timeout(500)
        await page.screenshot(path=str(OUT / '07_binder.png'), full_page=True)
        await page.click('[data-act=seg][data-val=miss]'); await page.wait_for_timeout(200)
        await page.click('[data-tab=stats]'); await page.wait_for_timeout(500)
        await page.screenshot(path=str(OUT / '08_stats.png'), full_page=True)
        # tier 4 is called Epic (owner, 2026-12-03: "a foil Holo" was confusing); no "Holo" left in the Stats text
        ep = await page.evaluate('({card: window.__bps.OSET.cards.find(c => c.tier === 4).rarity, row: [...document.querySelectorAll(".odds td.r")].map(td => td.textContent), holo: document.querySelector("#stage").innerText.includes("Holo")})')
        g = await page.evaluate('''(C => ({n: C.length, keys: new Set(C.map(c => c.k)).size, nums: new Set(C.map(c => c.num)).size, tiers: [1,2,3,4,5,6].map(t => C.filter(c => c.tier === t).length),
          o1: C.find(c => c.k === 'o1').name, o72: C.find(c => c.k === 'o72').name, o73: C.find(c => c.k === 'o73').name, o78: C.find(c => c.k === 'o78').name, last: C.find(c => c.num === '150').numL}))(window.__bps.OSET.cards)''')
        print('gloamreach set:', g)
        assert g == {'n': 150, 'keys': 150, 'nums': 150, 'tiers': [48, 36, 24, 12, 18, 12], 'o1': 'Cinderwick Fox', 'o72': 'Aurel, Crown of Noon', 'o73': 'Sunmaw Ascendant', 'o78': 'The Endless Morning', 'last': '150/138'}, 'the 78 original cards keep their keys'
        print('tier 4 name:', ep); assert ep['card'] == 'Epic' and 'Epic' in ep['row'] and not ep['holo'], ep
        # fun facts (QOL): 10 tiles; today's packs and the tracked counts match the 11 packs opened so far
        ff = await page.evaluate('''() => { const s = JSON.parse(localStorage.getItem("bps.stats")), g = s.sets["orig:gloam"];
          return {tiles: document.querySelectorAll("#facts .mi").length, owned: document.querySelectorAll(".odds td:last-child").length,
            today: Object.values(s.days || {}).reduce((a, b) => a + b, 0), trk: g.trk, trkCards: g.trkCards, newOK: g.newC > 0 && g.newC <= g.trkCards,
            best: !!s.bestPack, luck: document.querySelector("#facts .mi b").textContent} }''')
        print('fun facts:', ff)
        assert ff['tiles'] == 10 and ff['owned'] >= 5 and ff['today'] == 11 and ff['trk'] == 11 and ff['trkCards'] == 110 and ff['newOK'] and ff['luck'] != '', ff
        # --- step 2: money. 1 single pack + Open 10 = 11 Gloamreach packs at $3.99 ---
        cents = 'JSON.parse(localStorage.getItem("bps.stats"))'
        s = await page.evaluate(cents)
        shown = await page.locator('#spent').inner_text()
        print('money after 11 orig packs:', s['cents'], shown, '| set:', s['sets']['orig:gloam']['cents'], '| drought:', s['dry'])
        assert s['packs'] == 11 and s['cents'] == 11 * 399 and s['sets']['orig:gloam']['cents'] == 11 * 399 and shown == '$43.89', s
        assert s['dry']['packs'] + 0 <= 11 and 'unk' not in s['dry'], s['dry']
        # editing a price changes only packs opened afterwards
        await page.click('.prices summary')
        await page.fill('[data-price=orig]', '10'); await page.press('[data-price=orig]', 'Tab'); await page.wait_for_timeout(100)
        p = await page.evaluate('JSON.parse(localStorage.getItem("bps.prefs"))')
        assert p['prices'] == {'orig': 10} and (await page.evaluate(cents))['cents'] == 4389, 'price edit must not change past spend'
        assert await page.input_value('[data-price=orig]') == '10.00' and await page.get_attribute('[data-setprice]', 'placeholder') == '10.00'
        await page.locator('#money').screenshot(path=str(OUT / '08b_money_prices.png'))
        # tab back restores bulk view without replaying
        await page.click('[data-tab=open]'); await page.wait_for_timeout(300)
        assert await page.locator('.brows.static').count() == 1, 'bulk restore'
        await page.click('[data-act=another]'); await page.wait_for_selector('#pack')
        await page.click('#pack', force=True); await page.wait_for_selector('.slot')
        s = await page.evaluate(cents); print('after 1 more orig pack at $10:', s['cents'])
        assert s['cents'] == 4389 + 1000 and s['packs'] == 12, s
        await page.evaluate('void window.__bps.revealAll()'); await page.wait_for_selector('.sum', timeout=20000)

        # --- pokemon ---
        assert not await page.evaluate('document.body.classList.contains("realback")'), 'gloamreach keeps the original back'
        await page.click('.gchip[data-g=pkmn]')
        await page.wait_for_selector('#pack', timeout=10000)
        await page.wait_for_timeout(600)
        await page.screenshot(path=str(OUT / '09_pkmn_pack.png'))
        pi = await pack_check(page, '09a_pkmn'); print('pkmn pack:', pi)
        assert 'g-pkmn' in pi['face'] and pi['art'].startswith('https://'), pi
        rot = await page.evaluate('''() => { const B = window.__bps, a = B.packArt(B.st.set).map(v => v.u), seen = [];
          for (let i = 0; i < a.length; i++) { B.st.artN++; B.renderPack(); seen.push(document.querySelector('.pbody .art img').dataset.u) }
          return {n: a.length, distinct: new Set(seen).size, tiers: B.packArt(B.st.set).map(v => v.c.tier)} }''')
        print('pkmn pack art variants:', rot)
        assert rot['n'] == 4 and rot['distinct'] == 4 and min(rot['tiers']) >= 3, rot
        n = len(await page.evaluate('window.__bps.st.set.cards'))
        print('pokemon cards loaded', n, 'expected', len(pk_cards))
        await page.click('[data-act=open]')
        await page.wait_for_selector('.slot'); await page.wait_for_timeout(1400)
        await page.screenshot(path=str(OUT / '09b_pkmn_dealt_backs.png'))   # original Pokémon-color back
        # a plain click still flips one card
        await page.click('.slot >> nth=0'); await page.wait_for_timeout(600)
        assert await page.get_attribute('.slot >> nth=0', 'data-state') == 'up' and await page.locator('#zoom').is_hidden()
        # a fast diagonal with only 2 mouse moves still flips every card on the line (path interpolation)
        bbs = [await page.locator('.slot').nth(i).bounding_box() for i in range(10)]
        a, z = ctr(bbs[0]), ctr(bbs[9])
        hit = await page.evaluate('''([x0,y0,x1,y1]) => [...document.querySelectorAll(".slot")].map((s,i) => { const r = s.getBoundingClientRect(); let k = 0;
            for (let j = 0; j <= 400; j++) { const x = x0 + (x1-x0)*j/400, y = y0 + (y1-y0)*j/400; if (x >= r.left && x <= r.right && y >= r.top && y <= r.bottom) k++ }
            return Math.hypot(x1-x0, y1-y0) * k / 400 >= 20 ? i : -1 }).filter(i => i > 0)''', [*a, *z])
        await page.mouse.move(*a); await page.mouse.down(); await page.mouse.move(*z, steps=2); await page.mouse.up()
        await page.wait_for_timeout(100)
        states = await page.evaluate('[...document.querySelectorAll(".slot")].map(s=>s.dataset.state)')
        print('fast diagonal: cards on the line', hit, '| states', states)
        assert len(hit) >= 3 and all(states[i] != 'down' for i in hit), 'a quick sweep skipped a card'
        assert await page.locator('#zoom').is_hidden(), 'dragging from a revealed card must not open zoom'
        await page.evaluate('void window.__bps.revealAll()')
        await page.wait_for_selector('.sum', timeout=20000); await page.wait_for_timeout(500)
        await page.screenshot(path=str(OUT / '10_pkmn_revealed.png'), full_page=True)
        # set picker
        await page.click('#setbtn'); await page.wait_for_selector('.pki'); await page.wait_for_timeout(200)
        names = await page.locator('.pkn').all_inner_texts(); print('pkmn picker sets', names)
        assert names == ['Journey Test', 'Rarity Pending'], names
        await page.screenshot(path=str(OUT / '11_picker.png'))
        # set with missing rarities -> notice on the pack screen
        await page.click('.pki >> text=Rarity Pending')
        await page.wait_for_selector('#pack', timeout=10000); await page.wait_for_timeout(500)
        notice = await page.locator('.notice').inner_text(); print('rarity notice:', notice[:70])
        await page.screenshot(path=str(OUT / '11b_pkmn_notice.png'))
        assert not [c for c in CALLS if 'api.pokemontcg.io' in c], 'pokemon must load from GitHub, not the API'

        # --- magic ---
        await page.click('.gchip[data-g=mtg]')
        await page.wait_for_selector('#pack', timeout=15000); await page.wait_for_timeout(500)
        st = await page.evaluate('({n:window.__bps.st.set.cards.length,name:window.__bps.st.set.name,dfc:window.__bps.st.set.cards.find(c=>c.k==="mtg-dfc"),basics:window.__bps.st.set.cards.filter(c=>c.k.startsWith("mtg-basic")).length})')
        print('mtg', st['name'], st['n'], 'basics in pool:', st['basics'], 'dfc img/back:', st['dfc']['img'], st['dfc'].get('imgB'))
        assert st['basics'] == 0 and st['n'] == 266 and st['dfc'].get('imgB'), st
        ub_calls = [c for c in CALLS if 'e%3Aubx' in c or 'e:ubx' in c]
        print('mtg default:', st['name'], '| Universes Beyond set requests (page 1 only):', len(ub_calls))
        assert st['name'] == 'Testing Grounds', 'default should skip the UB expansion and the draft_innovation set'
        assert len(ub_calls) == 1 and 'page=2' not in ub_calls[0], ub_calls
        assert not [c for c in CALLS if 'e%3Ambx' in c or 'e:mbx' in c], 'non-expansion set should not be tried first'
        assert await page.evaluate('JSON.parse(localStorage.getItem("bps.prefs")).set.mtg.pick') == 'auto'
        print('scryfall /sets calls (first one was a 503, should be retried):', len([c for c in CALLS if c.endswith('api.scryfall.com/sets')]))
        nob = await page.evaluate('window.__bps.GAMES.mtg.cards({id:"nob"},()=>{}).then(cs=>({n:cs.length,maxNum:Math.max(...cs.map(c=>+c.num)),island:cs.some(c=>c.name==="Island")}))')
        print('mtg set without booster data -> one print per card, no basics:', nob)
        assert nob == {'n': 60, 'maxNum': 60, 'island': False}, nob
        await page.screenshot(path=str(OUT / '12_mtg_pack.png'))
        mi = await pack_check(page, '12a_mtg'); print('mtg pack:', mi)
        assert 'g-mtg' in mi['face'] and 'art_crop' in mi['art'], mi
        assert await page.locator('.pbody .picon.on').count() == 1, 'gold set symbol (CSS mask) should show'
        # double-faced card: zoom, flip to the back
        await page.evaluate('window.__bps.zoom(window.__bps.st.set.cards.find(c=>c.k==="mtg-dfc"),false)')
        await page.wait_for_selector('#zoom:not([hidden]) [data-act=zflip]'); await page.wait_for_timeout(300)
        await page.click('[data-act=zflip]'); await page.wait_for_timeout(600)
        back = await page.evaluate('document.querySelector("#zoom .zface img").dataset.u')
        print('dfc zoom after flip shows:', back); assert back.endswith('dfc_b.jpg'), back
        await page.screenshot(path=str(OUT / '12b_mtg_dfc_back.png'))
        await page.keyboard.press('Escape')
        assert await page.evaluate('document.body.classList.contains("realback")'), 'magic should use the real card back'
        await page.click('#pack', force=True); await page.wait_for_selector('.slot'); await page.wait_for_timeout(1400)
        await page.screenshot(path=str(OUT / '12c_mtg_dealt_backs.png'))
        await page.evaluate('void window.__bps.revealAll()'); await page.wait_for_selector('.sum', timeout=20000); await page.wait_for_timeout(400)
        await page.screenshot(path=str(OUT / '13_mtg_revealed.png'), full_page=True)

        # --- yugioh ---
        await page.click('.gchip[data-g=ygo]')
        await page.wait_for_selector('#pack', timeout=15000); await page.wait_for_timeout(500)
        st = await page.evaluate('({n:window.__bps.st.set.cards.length,name:window.__bps.st.set.name})')
        print('ygo', st)
        assert st['n'] == 102, 'expected 101 prints + 1 Grand Master, no New placeholder'
        ci = [parse_qs(urlparse(c).query).get('cardset', [''])[0] for c in CALLS if 'cardinfo.php' in c]
        print('ygo default:', st['name'], '| cardinfo calls:', ci)
        assert st['name'] == 'Phantom Test', 'default should skip sets with no Commons'
        assert ci == ['Shiny Showcase', 'Phantom Test'], 'name-filtered premium set must not be loaded; no-Commons set rejected by its cards'
        ysets = await page.evaluate('window.__bps.GAMES.ygo.sets().then(l=>l.map(s=>s.name))')
        print('ygo sets offered:', ysets); assert 'Future Pack' not in ysets
        await page.screenshot(path=str(OUT / '14_ygo_pack.png'))
        yi = await pack_check(page, '14a_ygo'); print('ygo pack:', yi)
        assert 'g-ygo' in yi['face'] and 'printed' in yi['face'] and 'cropped' in yi['art'], yi
        await page.click('#pack', force=True); await page.wait_for_selector('.slot'); await page.wait_for_timeout(1400)
        assert not await page.evaluate('document.body.classList.contains("realback")'), 'ygo uses its original CSS back'
        await page.screenshot(path=str(OUT / '14b_ygo_dealt_backs.png'))
        await page.evaluate('void window.__bps.revealAll()'); await page.wait_for_selector('.sum', timeout=20000); await page.wait_for_timeout(400)
        imgs = await page.evaluate('[...document.querySelectorAll(".slot img")].map(i=>i.src.slice(0,30))')
        print('ygo img srcs (should be direct https, not blob):', imgs[:3])
        await page.screenshot(path=str(OUT / '15_ygo_revealed.png'), full_page=True)
        ygo_img_calls = [c for c in CALLS if 'images.ygoprodeck.com/images/cards' in c]
        print('ygo image requests:', len(ygo_img_calls), 'unique:', len(set(ygo_img_calls)))
        assert all(s.startswith('https:') for s in imgs), 'ygo images should be plain <img> (known no-CORS host)'

        # saved data: shown in Stats, and "Clear saved images" empties IndexedDB
        await page.click('[data-tab=stats]'); await page.wait_for_timeout(800)
        print('saved data:', await page.locator('#saved').inner_text())
        await page.screenshot(path=str(OUT / '15b_saved_data.png'), full_page=True)
        # money across games: 12 orig (11 x 3.99 + 10.00) + 1 pkmn 4.49 + 1 mtg 5.49 + 1 ygo 4.49
        s = await page.evaluate(cents); total = 4389 + 1000 + 449 + 549 + 449
        print('money, all games:', s['cents'], 'expected', total, '|', {k: v['cents'] for k, v in s['sets'].items()})
        assert s['cents'] == total and s['sets']['ygo:Phantom Test']['cents'] == 449, s
        # a per-set price applies to that set only (the editor remembers being open from the Gloamreach step)
        assert await page.locator('.prices[open]').count() == 1, 'price editor should still be open'
        await page.fill('[data-setprice]', '7'); await page.press('[data-setprice]', 'Tab'); await page.wait_for_timeout(100)
        assert (await page.evaluate('JSON.parse(localStorage.getItem("bps.prefs"))'))['setPrice'] == {'ygo:Phantom Test': 7}
        await page.click('[data-tab=open]'); await page.click('[data-act=another]'); await page.wait_for_selector('#pack')
        await page.click('#pack', force=True); await page.wait_for_selector('.slot')
        s = await page.evaluate(cents); total += 700
        assert s['cents'] == total and s['sets']['ygo:Phantom Test']['cents'] == 449 + 700, s
        await page.click('[data-tab=stats]'); await page.wait_for_timeout(300)
        assert await page.locator('.prices[open]').count() == 1, 'the price editor should stay open across renders'
        await page.click('[data-act=resetprices]'); await page.wait_for_timeout(100)
        p = await page.evaluate('JSON.parse(localStorage.getItem("bps.prefs"))')
        assert 'prices' not in p and 'setPrice' not in p and await page.input_value('[data-price=orig]') == '3.99' and await page.input_value('[data-setprice]') == '', p
        await page.click('[data-act=clearimgs]'); await page.wait_for_selector('#confirm:not([hidden])')
        await page.click('#confirm [data-r="1"]'); await page.wait_for_timeout(800)
        saved = await page.locator('#saved').inner_text(); print('after clearing images:', saved)
        assert ' 0 saved images' in saved, saved
        await page.click('[data-tab=open]')

        # reset flow with in-page confirm
        await page.click('[data-tab=stats]'); await page.wait_for_timeout(300)
        await page.click('[data-act=resetset]'); await page.wait_for_selector('#confirm:not([hidden])')
        await page.screenshot(path=str(OUT / '16_confirm.png'))
        await page.click('#confirm [data-r="1"]'); await page.wait_for_timeout(300)
        s = await page.evaluate(cents); print('after resetting Phantom Test:', s['cents'])
        assert s['cents'] == total - (449 + 700) and 'ygo:Phantom Test' not in s['sets'], 'reset this set should subtract its spend'

        # reload: persistence + cache (no new card API calls for ygo)
        before = len([c for c in CALLS if 'cardinfo.php' in c])
        await page.reload(); await page.wait_for_selector('#pack', timeout=10000)
        after = len([c for c in CALLS if 'cardinfo.php' in c])
        print('ygo cardinfo calls before/after reload:', before, after, '| game after reload:', await page.evaluate('window.__bps.st.game'))
        print('stats after reload', await page.evaluate('JSON.parse(localStorage.getItem("bps.stats")).packs'))

        # --- step 0: prefs saved before v2, hand-picked sets, old cache versions ---
        # --- Instant on a set with real images: face-down with a count until every image is in, then all at once ---
        ic = await b.new_context(viewport={'width': 1280, 'height': 900})
        ip = await ic.new_page(); await ip.route('**/*', lambda r: handle(r) if not r.request.url.startswith('file:') else r.continue_()); await ip.goto(PAGE); await ip.wait_for_selector('#pack', timeout=15000)
        await ip.click('.gchip[data-g=pkmn]'); await ip.wait_for_selector('#pack', timeout=15000)
        await ip.evaluate('localStorage.setItem("bps.prefs", JSON.stringify(Object.assign(JSON.parse(localStorage.getItem("bps.prefs")), {o10: "instant"})))')
        await ip.reload(); await ip.wait_for_selector('#pack', timeout=15000)
        await ip.click('[data-act=open10]'); await ip.wait_for_timeout(150)
        wt = await ip.evaluate('({prog: (document.querySelector("#bprog") || {}).textContent || "", static: document.querySelectorAll(".brows.static").length, up: document.querySelectorAll(".mini.up").length})')
        print('instant, waiting for images:', wt)
        assert wt['static'] == 0 and wt['up'] == 0 and 'Getting your cards ready' in wt['prog'], wt
        await ip.wait_for_selector('.brows.static', timeout=15000); await ip.wait_for_timeout(100)
        im = await ip.evaluate('(a => ({n: a.length, loaded: a.filter(i => i.complete && i.naturalWidth > 0).length}))([...document.querySelectorAll(".mini img")])')
        print('instant, images when shown:', im)
        assert im['n'] >= 90 and im['loaded'] >= im['n'] - 2, 'cards were shown before their images loaded'
        await ip.screenshot(path=str(OUT / '06d_open10_instant.png'))
        await ic.close()

        lg = await b.new_context(viewport={'width': 1280, 'height': 900})
        await lg.add_init_script('''if(!localStorage.getItem("bps.seeded")){localStorage.setItem("bps.seeded","1");
          localStorage.setItem("bps.prefs",JSON.stringify({muted:true,game:"ygo",set:{
            ygo:{id:"Magnificent Mock",name:"Magnificent Mock",total:120},      /* old auto-pick (newest set): re-picked */
            mtg:{id:"nob",name:"No Booster Data",total:91,sub:"expansion"}}}));  /* old, not the newest: treated as hand-picked */
          localStorage.setItem("bps.col",JSON.stringify({"ygo:Old Pack":{"x":2}}));
          localStorage.setItem("bps.stats",JSON.stringify({packs:7,cards:63,best:null,sets:{   /* v1 stats: no spend yet */
            "ygo:Old Pack":{packs:5,cards:45,tiers:{1:40,3:4,6:1},name:"Old Pack",game:"ygo"},
            "mtg:nob":{packs:2,cards:24,tiers:{1:24},name:"No Booster Data",game:"mtg"}}}));
          localStorage.setItem("bps.set.mtg.zzz.v3","[1,2,3]");localStorage.setItem("bps.set.mtg.yyy.v4","[4]");localStorage.setItem("bps.sets.mtg.v3",JSON.stringify({t:1,list:[]}));
          localStorage.setItem("bps.cidx",JSON.stringify({"set.mtg.zzz.v3":1}))}''')
        lp = await lg.new_page()
        lp.on('pageerror', lambda e: errors.append(f'[legacy pageerror] {e}'))
        await lp.route('**/*', lambda r: handle(r) if not r.request.url.startswith('file:') else r.continue_())
        await lp.goto(PAGE); await lp.wait_for_selector('#pack', timeout=15000)
        r = await lp.evaluate('({name:window.__bps.st.set.name,prefs:JSON.parse(localStorage.getItem("bps.prefs")),keys:Object.keys(localStorage).filter(k=>/\\.v[34]$/.test(k)),'
                              'cidx:JSON.parse(localStorage.getItem("bps.cidx")||"{}"),col:localStorage.getItem("bps.col"),packs:JSON.parse(localStorage.getItem("bps.stats")).packs})')
        print('legacy ygo pref ->', r['name'], r['prefs']['set']['ygo'].get('pick'), '| old v3 keys left:', r['keys'])
        assert r['name'] == 'Phantom Test' and r['prefs']['set']['ygo']['pick'] == 'auto', r
        assert r['keys'] == [] and 'set.mtg.zzz.v3' not in r['cidx'], 'old DV keys should be cleaned up'
        assert r['col'] == '{"ygo:Old Pack":{"x":2}}' and r['packs'] == 7, 'collection and stats must be untouched'
        m = await lp.evaluate('JSON.parse(localStorage.getItem("bps.stats"))')
        print('v1 stats backfill:', m['cents'], {k: v['cents'] for k, v in m['sets'].items()}, m['dry'])
        assert m['cents'] == 5 * 449 + 2 * 549 and m['sets']['ygo:Old Pack']['cents'] == 2245 and m['dry'] == {'packs': 0, 'cents': 0, 'unk': 1}, m
        await lp.click('.gchip[data-g=mtg]'); await lp.wait_for_function('window.__bps.st.set && document.querySelector("#pack")', timeout=15000)   # the old pack can still be showing while the set loads
        r = await lp.evaluate('({name:window.__bps.st.set.name,pick:JSON.parse(localStorage.getItem("bps.prefs")).set.mtg.pick})')
        print('legacy mtg pref (not newest) ->', r)
        assert r == {'name': 'No Booster Data', 'pick': 'hand'}, r
        # a hand-picked set is never replaced, even a Universes Beyond one
        await lp.evaluate('''(()=>{const p=JSON.parse(localStorage.getItem("bps.prefs"));p.game="mtg";p.set.mtg={id:"ubx",name:"Crossover Test",total:60,sub:"expansion",pick:"hand"};localStorage.setItem("bps.prefs",JSON.stringify(p))})()''')
        await lp.reload(); await lp.wait_for_selector('#pack', timeout=15000)
        r = await lp.evaluate('({name:window.__bps.st.set.name,n:window.__bps.st.set.cards.length,ub:window.__bps.st.set.cards.filter(c=>c.ub).length})')
        print('hand-picked UB set ->', r)
        assert r == {'name': 'Crossover Test', 'n': 60, 'ub': 60}, r
        await lp.screenshot(path=str(OUT / '16b_handpicked_ub.png'))
        await lg.close()

        # --- mobile ---
        m = await b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, has_touch=True, is_mobile=True)
        mp = await m.new_page()
        mp.on('pageerror', lambda e: errors.append(f'[mobile pageerror] {e}'))
        await mp.route('**/*', lambda r: handle(r) if not r.request.url.startswith('file:') else r.continue_())
        await mp.goto(PAGE); await mp.wait_for_selector('#pack'); await mp.wait_for_timeout(400)
        await mp.screenshot(path=str(OUT / '17_m_pack.png'))
        await mp.tap('#pack', force=True); await mp.wait_for_selector('.slot'); await mp.wait_for_timeout(900)
        # --- touch swipe to flip (owner, 2026-12-03): real touch events through CDP, so touch-action is honoured ---
        cdp = await m.new_cdp_session(mp)
        async def touch_path(pts, steps=4):
            await cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': pts[0][0], 'y': pts[0][1]}]})
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                for k in range(1, steps + 1):
                    await cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': x0 + (x1 - x0) * k / steps, 'y': y0 + (y1 - y0) * k / steps}]})
                    await mp.wait_for_timeout(16)
            await cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
            await mp.wait_for_timeout(150)
        tip = await mp.evaluate('(t => t && getComputedStyle(t.querySelector(".tt")).display !== "none" && getComputedStyle(t.querySelector(".tm")).display === "none")(document.querySelector("#swipetip"))')
        assert tip, 'phones should show the swipe tip'
        tb = await mp.evaluate('(r => [r.left + r.width / 2 - 60, r.top + r.height / 2])(document.querySelector("#swipetip").getBoundingClientRect())')
        await touch_path([tb, [tb[0] + 120, tb[1]]])   # from the middle: a swipe from the screen edge is the browser's back gesture
        assert await mp.locator('.slot[data-state=up]').count() == 0, 'a swipe that starts off the cards must not flip anything'
        await mp.evaluate('scrollTo(0, 0)'); await mp.wait_for_timeout(100)
        c = await mp.evaluate('[...document.querySelectorAll(".slot")].map(s => (r => [Math.round(r.left + r.width / 2), Math.round(r.top + r.height / 2), Math.round(r.top)])(s.getBoundingClientRect()))')
        vh = await mp.evaluate('innerHeight'); vis = [p for p in c if p[1] < vh - 30]   # a finger can only reach what's on screen
        rows = {}
        for x, y, top in vis: rows.setdefault(top, []).append([x, y])
        path = []
        for i, top in enumerate(sorted(rows)): path += sorted(rows[top], reverse=bool(i % 2))   # snake through the rows
        sy0 = await mp.evaluate('scrollY')
        await touch_path(path)
        await mp.wait_for_timeout(1300)   # suspense on rare cards
        o = await mp.evaluate('({up: document.querySelectorAll(".slot[data-state=up]").length, n: document.querySelectorAll(".slot").length, zoom: document.querySelector("#zoom").hidden, sy: scrollY, swiping: document.body.classList.contains("swiping")})')
        print('touch swipe:', o, '| on screen', len(vis), 'in', len(rows), 'rows | scrollY before', sy0)
        assert o['up'] == len(vis) and o['zoom'] and not o['swiping'] and abs(o['sy'] - sy0) < 2, 'one touch swipe over the cards on screen flips them all, without scrolling or zooming'
        if len(vis) < len(c):   # the rest: scroll down (from a face-up card) and swipe again
            await touch_path([[vis[0][0], vis[-1][1]], [vis[0][0], vis[-1][1] - 300]], steps=6); await mp.wait_for_timeout(300)
            c2 = await mp.evaluate('[...document.querySelectorAll(".slot[data-state=down]")].map(s => (r => [r.left + r.width / 2, r.top + r.height / 2])(s.getBoundingClientRect()))')
            assert c2 and all(y < vh for _, y in c2), f'scrolling from a face-up card should bring the rest on screen: {c2}'
            await touch_path([[c2[0][0] - 30, c2[0][1]]] + [[x + 30, y] for x, y in c2]); await mp.wait_for_timeout(1300)
            left = await mp.locator('.slot[data-state=down]').count(); print('after scrolling and a second swipe, face-down left:', left)
            assert left == 0
        await mp.wait_for_selector('.sum', timeout=20000); await mp.wait_for_timeout(400)
        await touch_path([[c[0][0], c[0][1]], [c[0][0], c[0][1] - 250]], steps=6)
        sy1 = await mp.evaluate('scrollY'); print('swipe up on a face-up card scrolls:', sy1)
        assert sy1 > 50 and await mp.locator('#zoom').is_hidden(), 'face-up cards must still scroll the page'
        await mp.evaluate('scrollTo(0, 0)')
        await mp.screenshot(path=str(OUT / '18_m_revealed.png'), full_page=True)
        # Open 10 at Normal speed, start to finish (target 15-25 s)
        t0 = asyncio.get_running_loop().time()
        await mp.tap('[data-act=open10]'); await mp.wait_for_timeout(3000)
        await mp.screenshot(path=str(OUT / '19_m_open10.png'))
        mw = await mp.evaluate('Math.round(document.querySelector(".mini").getBoundingClientRect().width)')
        sw = await mp.evaluate('document.documentElement.scrollWidth')
        print('open 10 card width (phone):', mw, '| scrollWidth', sw); assert mw >= 55 and sw <= 390, (mw, sw)
        await mp.wait_for_selector('.bestcard', timeout=60000)
        dur = asyncio.get_running_loop().time() - t0; print(f'open 10 at Normal took {dur:.1f} s')
        assert 12 < dur < 30, dur
        # a click on the tear scene skips to the pack-by-pack reveal (not the summary)
        await mp.tap('[data-act=open10]'); await mp.wait_for_timeout(400)
        await mp.screenshot(path=str(OUT / '19a_m_open10_tearing.png'))
        await mp.tap('.r10grid', force=True); await mp.wait_for_selector('.brows.live', timeout=1000)
        assert await mp.locator('.bestcard').count() == 0 and await mp.locator('.r10grid').count() == 0
        await mp.keyboard.press(' '); await mp.wait_for_selector('.brows.static', timeout=2000)
        # Space skips (here pressed during the tear scene)
        await mp.tap('[data-act=open10]'); await mp.wait_for_timeout(1200)
        assert await mp.locator('.bestcard').count() == 0
        await mp.keyboard.press(' '); await mp.wait_for_selector('.brows.static', timeout=2000)
        assert await mp.locator('.bestcard').count() == 1, 'Space should skip to the summary'
        # leaving the tab mid-reveal shows it finished on return
        await mp.tap('[data-act=open10]'); await mp.wait_for_timeout(900)
        await mp.tap('[data-tab=binder]'); await mp.wait_for_timeout(300); await mp.tap('[data-tab=open]'); await mp.wait_for_timeout(300)
        o = await mp.evaluate('({static:document.querySelectorAll(".brows.static").length,hero:document.querySelectorAll(".bestcard").length,done:window.__bps.st.bulkDone})')
        print('open 10 after leaving the tab:', o); assert o == {'static': 1, 'hero': 1, 'done': True}, o
        await mp.wait_for_timeout(1500)
        assert await mp.locator('.brows.static').count() == 1, 'the old sequence must not resume'
        # Instant (remembered) = everything at once
        await mp.tap('[data-act=o10speed][data-val=instant]')
        assert (await mp.evaluate('JSON.parse(localStorage.getItem("bps.prefs")).o10')) == 'instant'
        await mp.tap('[data-act=open10]'); await mp.wait_for_selector('.brows.static', timeout=3000)
        assert await mp.locator('.brows.static').count() == 1 and await mp.locator('.bestcard').count() == 1, 'instant (Gloamreach: no images to wait for) shows everything at once'
        await mp.wait_for_timeout(800)
        await mp.screenshot(path=str(OUT / '19b_m_open10_done.png'))
        await mp.tap('[data-tab=binder]'); await mp.wait_for_timeout(400)
        await mp.screenshot(path=str(OUT / '20_m_binder.png'))
        await mp.tap('[data-tab=stats]'); await mp.wait_for_timeout(400)
        await mp.screenshot(path=str(OUT / '21_m_stats.png'), full_page=True)
        sw = await mp.evaluate('document.documentElement.scrollWidth')
        print('mobile scrollWidth', sw)
        await b.close()
    print('ERRORS:', errors if errors else 'none')

if __name__ == '__main__':   # importable: tests/test_stress.py reuses handle() and PAGE
    asyncio.run(main())
