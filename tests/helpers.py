"""Shared test code: the mocked card sources, a browser context per scenario, fake sets, and the runners.

The tests live in tests/scenarios/<feature>.py, found automatically (load_scenarios). A file can hold:
- `async def s_<name>(b)`: a browser scenario. It opens its own context with `async with Ctx(b) as x`, checks things
  with check()/assert, and returns x.errors (page errors and unexpected console errors/warnings). test_mocked.py runs
  them in parallel; names in the file's SERIAL set run alone (timing checks).
- `async def u_<name>(p)`: a unit check of pure logic. test_unit.py runs them all in ONE loaded page (p), no clicking.
"""
import asyncio, json, os, struct, sys, time, traceback, zlib
from pathlib import Path
from urllib.parse import urlparse, parse_qs
from playwright.async_api import async_playwright

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PAGE = (ROOT / 'booster-pack-simulator.html').resolve().as_uri()
SHOTS = HERE / 'shots'
if os.environ.get('BPS_LOOK'): SHOTS /= 'look'   # a run in another look (--look) must not end up in the baseline
SHOTS.mkdir(parents=True, exist_ok=True)
OUT = SHOTS   # old name
EXPECTED = ('ERR_FAILED', 'status of 503')   # fonts blocked on purpose; the deliberate one-time Scryfall 503

# ---------------- mock images and data ----------------
def png(w, h, rgb):
    raw = b''.join(b'\x00' + bytes(rgb) * w for _ in range(h))
    def chunk(t, d): return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    return b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(raw)) + chunk(b'IEND', b'')

COLORS = [(200,60,60),(60,160,90),(60,110,200),(170,90,210),(220,180,50),(240,90,200),(90,90,110)]
def img_for(url):   # crc32, not hash(): the same URL gets the same color in every run (stable screenshots)
    return png(63, 88, COLORS[zlib.crc32(url.encode()) % len(COLORS)])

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

CALLS = []                      # every request, all contexts (each Ctx also keeps its own list: x.calls)
# Gwent: api.gwent.one answers every card at once; the app cuts the sets from it (the tests' copy has a few sets, plus
# the kinds of rows that must be left out: NonOwnable cards, leader abilities, a set too small to list)
GW_RAR = ['Common']*5 + ['Rare']*3 + ['Epic']*2 + ['Legendary']
GW_FACTIONS = ['Neutral', 'Monster', 'Nilfgaard', 'Northern Realms', 'Scoiatael', 'Skellige', 'Syndicate']
def gw_card(i, set_, rarity, name=None, type_='Unit', faction=None, color=None):
    return {'id': {'art': 3000 + i, 'card': 400000 + i, 'audio': 0},
            'attributes': {'set': set_, 'type': type_, 'armor': 0, 'color': color or ('Gold' if rarity in ('Epic', 'Legendary') else 'Bronze'),
                           'power': 0 if type_ != 'Unit' else 3 + i % 9, 'reach': 0, 'artist': 'Mock Artist', 'rarity': rarity,
                           'faction': faction or GW_FACTIONS[i % 7], 'related': '', 'provision': 4 + i % 11, 'factionSecondary': ''},
            'name': name or f'Gwent {i}', 'category': ['Human, Soldier', 'Witcher', '', 'Beast'][i % 4], 'ability': 'Deploy: mock.',
            'ability_html': '', 'keyword_html': '', 'flavor': 'Mock flavor.'}
gw_cards = [gw_card(i, 'BaseSet', GW_RAR[i % 11]) for i in range(60)]
gw_cards[1] = gw_card(1, 'BaseSet', 'Legendary', name='Geralt Mock')
gw_cards[2] = gw_card(2, 'BaseSet', 'Common', name='Alzur Mock', type_='Special')
gw_cards += [gw_card(100 + i, 'Unmillable', ['Common', 'Rare', 'Epic'][i % 3]) for i in range(6)]       # starter cards: part of the Base Set
gw_cards += [gw_card(200 + i, 'CrimsonCurse', GW_RAR[i % 11]) for i in range(30)]
gw_cards += [gw_card(300 + i, 'Mystery Drop', GW_RAR[i % 11]) for i in range(25)]                         # a set name the app doesn't know: listed as is, first
gw_cards += [gw_card(400 + i, 'BaseSet', 'Legendary', type_='Ability', color='Leader') for i in range(3)]   # leader abilities: never in kegs
gw_cards += [gw_card(500 + i, 'NonOwnable', 'Common') for i in range(5)]                                   # tokens
gw_cards += [gw_card(600 + i, 'Tiny Set', 'Epic') for i in range(5)]                                       # too small to list
GW_DATA = {'request': {'message': f'{len(gw_cards)} rows returned', 'status': 200, 'REQUEST': {'version': '14.12.0', 'response': 'json', 'language': 'en'}},
           'response': {str(i): c for i, c in enumerate(gw_cards)}}

FAIL_ONCE = {'scryfall_sets'}   # default for callers without a Ctx

async def handle(route, calls=None, fail=None):
    """Answers every non-file request from the mock data. `fail` holds 'scryfall_sets' until the first /sets call,
    which answers 503 (the app must retry by itself). Each Ctx passes its own calls list and fail set."""
    calls = CALLS if calls is None else calls
    fail = FAIL_ONCE if fail is None else fail
    url = route.request.url; u = urlparse(url); q = parse_qs(u.query)
    calls.append(url)
    if calls is not CALLS: CALLS.append(url)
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
            if 'scryfall_sets' in fail:
                fail.discard('scryfall_sets')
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
            if data is None:   # a set the mocks have no cards for (the real API also answers 400)
                return await route.fulfill(status=400, headers=cors, content_type='application/json', body=json.dumps({'error': 'No card matching your query was found in the database.'}))
            return await route.fulfill(status=200, headers=cors, content_type='application/json', body=json.dumps({'data': data}))
    if u.netloc == 'api.gwent.one':
        await asyncio.sleep(0.3)
        return await route.fulfill(status=200, headers=cors, content_type='application/json', body=json.dumps(GW_DATA))
    if any(h in u.netloc for h in ['images.pokemontcg.io', 'images.scrydex.com', 'cards.scryfall.io', 'svgs.scryfall.io', 'backs.scryfall.io', 'img.yugipedia.com', 'upload.wikimedia.org', 'tcgplayer-cdn.tcgplayer.com']):
        return await route.fulfill(status=200, headers=cors, content_type='image/png', body=img_for(url))
    if u.netloc in ('images.ygoprodeck.com', 'gwent.one'):
        # no CORS header: page must fall back to direct <img>
        return await route.fulfill(status=200, content_type='image/png', body=img_for(url))
    print('UNHANDLED', url)
    return await route.abort()

# ---------------- browser and context ----------------
async def launch(p):
    if os.environ.get('CHROME_PATH'):
        return await p.chromium.launch(executable_path=os.environ['CHROME_PATH'])
    try:
        return await p.chromium.launch(channel='chrome')
    except Exception:
        return await p.chromium.launch()

# Seeded Math.random: the same packs every run, so screenshots compare cleanly against tests/baseline.
# Sparks and sounds also draw random numbers, at timing-dependent moments, so every click or key press
# reseeds from (seed, action count): a pack depends only on how many actions came before it.
SEED_JS = """(() => { const base = %d; let s = base, n = 0; Math.random = () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s);
  t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  for (const ev of ['click', 'keydown']) addEventListener(ev, () => { s = base + (++n) * 7919; }, true); })();"""
DEV_JS = 'window.__bpsDev = Object.assign(window.__bpsDev || {}, %s);'   # read by start.js
PHONE = dict(viewport={'width': 390, 'height': 844}, device_scale_factor=2, has_touch=True, is_mobile=True)

class Ctx:
    """A fresh browser context + page with the mocks routed. Ctx(b, seed=None) keeps Math.random truly random;
    any other keyword goes to new_context (viewport, reduced_motion, PHONE...)."""
    def __init__(self, b, seed=1, stack=False, preload=False, **opts):
        self.preload = preload   # False: no background preloading of sets (dev switch `nopre`), so the tests see only their own requests
        self.stack = stack   # False: single packs are dealt as the grid (dev switch `grid`); True: one card at a time, as shipped
        self.b, self.seed, self.opts, self.errors, self.calls, self.fail = b, seed, opts, [], [], {'scryfall_sets'}
        self._cdp = None
    async def __aenter__(self):
        self.c = await self.b.new_context(**({'viewport': {'width': 1280, 'height': 900}} | self.opts))
        await self.c.add_init_script(PLAIN_JS)
        if self.seed is not None: await self.c.add_init_script(SEED_JS % self.seed)
        if not self.stack: await self.c.add_init_script(DEV_JS % '{"grid": 1}')
        if not self.preload: await self.c.add_init_script(DEV_JS % '{"nopre": 1}')
        if os.environ.get('BPS_LOOK'): await self.c.add_init_script(DEV_JS % json.dumps({'look': os.environ['BPS_LOOK']}))   # py tests/run.py full --look classic
        self.p = await self.c.new_page()
        self.p.on('pageerror', lambda e: self.errors.append(f'pageerror: {e}'))
        self.p.on('console', lambda m: self.errors.append(f'console {m.type}: {m.text}') if m.type in ('error', 'warning') and not any(x in m.text for x in EXPECTED) else None)
        await self.p.route('**/*', lambda r: handle(r, self.calls, self.fail) if not r.request.url.startswith('file:') else r.continue_())
        return self
    async def go(self, init_js=None, wait='#pack', dev=None):
        """Opens the page. init_js runs before the page's own scripts; dev = dev switches set before load (see force)."""
        if init_js: await self.p.add_init_script(init_js)
        if dev: await self.p.add_init_script(DEV_JS % json.dumps(dev))
        await self.p.goto(PAGE)
        if wait: await self.p.wait_for_selector(wait, timeout=15000)
    async def force(self, o, reload=False):
        """Dev switches (src/js/dev.js): {'god': 1, 'wallet': 300, 'date': '2027-01-01', 'seed': 42}.
        reload=True sets them before the page loads instead (they stay on for later reloads of this context), then reloads."""
        if not reload: return await self.p.evaluate('o => window.__bps.force(o)', o)
        await self.p.add_init_script(DEV_JS % json.dumps(o))
        await self.p.reload(); await self.p.wait_for_selector('#pack', timeout=15000)
    async def shot(self, name, el=None, full=False):
        """Saves tests/shots/<name>.png: the page (full=True: whole page) or one element (a selector)."""
        path = str(SHOTS / f'{name}.png')
        # a dialog fading in or out, or the next pack dropping in: take the picture once it's there
        await self.p.evaluate('''() => Promise.race([new Promise(r => setTimeout(r, 900)), Promise.all(document.getAnimations()
            .filter(a => { const t = a.effect && a.effect.target; return t && a.effect.getTiming().iterations === 1 && (t.closest('.modal') || t.id === 'pack') && a.playState === 'running' })
            .map(a => a.finished.catch(() => 0)))])''')
        # queued milestone/achievement toasts arrive on their own timing: keep them out of other shots
        hide = el != '#ctoast' and await self.p.evaluate('''() => { const s = document.createElement('style'); s.id = 'shothide';
            s.textContent = '#ctoast.ach,#ctoast.ms{visibility:hidden!important}'; document.head.appendChild(s); return true }''')
        if el: await self.p.locator(el).first.screenshot(path=path)
        else: await self.p.screenshot(path=path, full_page=full)
        if hide: await self.p.evaluate('() => { const s = document.getElementById("shothide"); if (s) s.remove() }')
    async def touch(self, pts, steps=4, after=150):
        """One finger along pts (real touch events through CDP, so touch-action is honoured)."""
        if not self._cdp: self._cdp = await self.c.new_cdp_session(self.p)
        send = self._cdp.send
        await send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': pts[0][0], 'y': pts[0][1]}]})
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            for k in range(1, steps + 1):
                await send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': x0 + (x1 - x0) * k / steps, 'y': y0 + (y1 - y0) * k / steps}]})
                await self.p.wait_for_timeout(16)
        await send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
        await self.p.wait_for_timeout(after)
    async def __aexit__(self, *a):
        await self.c.close()

# ---------------- small helpers ----------------
def check(cond, msg):
    if not cond: raise AssertionError(msg)

async def st(p, expr):
    return await p.evaluate(f'(() => {{ const st = window.__bps.st; return {expr}; }})()')

async def settle(p, ms=300):
    await p.wait_for_timeout(ms)

async def game(p, g):
    await p.click(f'.gchip[data-g={g}]')
    await p.wait_for_function(f'window.__bps.st.set && window.__bps.st.set.game === "{g}" && !window.__bps.st.loading && document.querySelector("#pack")', timeout=20000)

async def reveal_all(p):
    await p.evaluate('void window.__bps.revealAll()'); await p.wait_for_selector('.sum', timeout=20000)

async def finish_open10(p):
    await p.wait_for_function('window.__bps.st.bulkDone', timeout=60000)
    await p.wait_for_timeout(2800)   # the podium finale

LS = lambda key: f'JSON.parse(localStorage.getItem("bps.{key}"))'

def fake_set(game='orig', tiers=None, rarities=None, **extra):
    """A made-up set, as a JS expression for page.evaluate code (B = window.__bps there).
    tiers={1: 60, 2: 30}: that many cards of each tier, named by TIERS. rarities=['Common', ...]: each name goes through
    the game's own tier function (GAMES[game].tier). Extra fields (date='2025-01-01') go on the set.
    Cards look like normalized ones: k = game + index, name 'c' + index."""
    if tiers is not None:
        items, rar, tier = [t for t, n in sorted(tiers.items()) for _ in range(n)], 'B.TIERS[r]', 'r'
    else:
        items, rar, tier = list(rarities), 'r', f'B.GAMES[{json.dumps(game)}].tier(r)'
    head = json.dumps({'game': game, 'id': 'x', 'name': 'x', **extra})[1:-1]
    return (f'((B, L) => ({{{head}, cards: L.map((r, i) => ({{k: {json.dumps(game)} + i, name: "c" + i, num: i, rarity: {rar}, tier: {tier}}}))}}))'
            f'(window.__bps, {json.dumps(items)})')

def days_from_today(n):
    """The local date n days from today, 'YYYY-MM-DD' (for the date dev switch)."""
    import datetime
    return (datetime.date.today() + datetime.timedelta(days=n)).isoformat()

# ---------------- shared checks ----------------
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

# ---------------- runner ----------------
def _where(e):
    """file:line of the deepest frame in a test file (the failing check), e.g. scenarios/chase.py:41."""
    runners = {'helpers.py', 'test_unit.py', 'test_mocked.py'}
    fr = [f for f in traceback.extract_tb(e.__traceback__) if Path(f.filename).resolve().is_relative_to(HERE)]
    fr = [f for f in fr if Path(f.filename).name not in runners] or fr
    return Path(fr[-1].filename).resolve().relative_to(HERE).as_posix() + f':{fr[-1].lineno}' if fr else ''

async def run_scenarios(module_globals, words=(), jobs=4, serial=()):
    """Runs every s_<name> in module_globals whose name contains one of `words` (all if none).
    Up to `jobs` at once; names in `serial` run alone afterwards (timing-sensitive). Returns the exit code."""
    scen = [(n[2:], f) for n, f in module_globals.items() if n.startswith('s_') and callable(f)]
    if words: scen = [(n, f) for n, f in scen if any(w in n for w in words)]
    results = []
    async with async_playwright() as pw:
        b = await launch(pw)
        sem = asyncio.Semaphore(max(1, jobs))
        async def one(name, fn):
            t0 = time.time()
            try:
                errs = list(await fn(b) or [])
            except Exception as e:
                errs = [f'{_where(e)}  {type(e).__name__}: {str(e)[:600]}']
            ok = not errs
            results.append((name, ok))
            print(f'{"PASS" if ok else "FAIL"}  {name}  ({time.time() - t0:.1f}s)' + ('' if ok else '\n      ' + '\n      '.join(errs[:6])), flush=True)
        async def guarded(n, f):
            async with sem: await one(n, f)
        await asyncio.gather(*(guarded(n, f) for n, f in scen if n not in serial))
        for n, f in scen:
            if n in serial: await one(n, f)
        await b.close()
    bad = [n for n, ok in results if not ok]
    print(f'\n{len(results) - len(bad)} of {len(results)} scenarios passed' + (f'; failed: {", ".join(bad)}' if bad else ''))
    return 1 if bad else 0

def load_scenarios():
    """Imports every tests/scenarios/*.py. Returns ({s_name: fn}, {u_name: fn}, SERIAL names), in file order."""
    import importlib.util
    scen, units, serial = {}, {}, set()
    for f in sorted((HERE / 'scenarios').glob('*.py')):
        if f.name.startswith('_'): continue
        spec = importlib.util.spec_from_file_location(f'scenarios.{f.stem}', f)
        m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
        serial |= set(getattr(m, 'SERIAL', ()))
        for n, fn in vars(m).items():
            if n[:2] in ('s_', 'u_') and callable(fn) and fn.__module__ == m.__name__:
                d = scen if n[0] == 's' else units
                if n in d: raise SystemExit(f'{n} is defined twice (second time in tests/scenarios/{f.name})')
                d[n] = fn
    return scen, units, serial

def cli(module_globals, serial=()):
    """`py test_x.py [words] [-j N]`: run the matching scenarios."""
    args = sys.argv[1:]; jobs = 4
    if '-j' in args:
        i = args.index('-j'); jobs = int(args[i + 1]); del args[i:i + 2]
    sys.exit(asyncio.run(run_scenarios(module_globals, args, jobs, serial)))


# Saved data for the Stats scenarios (luck, forecast, undo): 20 Noctara packs with a lucky run of hits, tracked by the luck meter for 8 of them, and a chase card
SEED_STATS = '''if (!localStorage.getItem("bps.seeded")) { localStorage.setItem("bps.seeded", "1");
  localStorage.setItem("bps.stats", JSON.stringify({packs: 20, cards: 200, cents: 7980, best: null, bestPack: null, days: {}, longest: 0, dry: {packs: 0, cents: 0},
    sets: {"orig:gloam": {packs: 20, cards: 200, cents: 7980, name: "Noctara", game: "orig", tiers: {1: 100, 2: 64, 3: 16, 4: 12, 5: 6, 6: 2},
      luck: {n: 8, mu: 4.9, v: 4.1, h: 9}}}}));
  localStorage.setItem("bps.col", JSON.stringify({"orig:gloam": {o1: 2, o2: 1, o3: 1}}));
  localStorage.setItem("bps.prefs", JSON.stringify({game: "orig", set: {}, chase: {"orig:gloam": {k: "o150", n: 4}}})); }'''

# The words on the page as written, not as a look letters them: innerText follows text-transform, and a look may set
# headings, buttons and toasts in capitals. Every Ctx page has __plain(el); text() and texts() read through it.
PLAIN_JS = """window.__plain = e => { const s = document.createElement('style'); s.textContent = '*,*::before,*::after{text-transform:none!important}';
  document.head.appendChild(s); const t = e.innerText; s.remove(); return t };"""
async def text(p, sel=None):
    """The innerText of a selector's first match on the page p (or of a locator's first match), in the words as written."""
    return await (p.locator(sel) if sel else p).first.evaluate('e => __plain(e)')
async def texts(loc):
    """The same for every match of a locator."""
    return await loc.evaluate_all('L => L.map(e => __plain(e))')

# For the toast scenarios (milestones, achievements): records every toast, in order, as text
WATCH_TOASTS = '''() => { window.toasts = []; new MutationObserver(() => { const t = document.querySelector('#ctoast');
  if (t && t.classList.contains('show')) { const s = __plain(t).replace(/\\s+/g, ' '); if (window.toasts.at(-1) !== s) window.toasts.push(s) } })
  .observe(document.body, {subtree: true, childList: true, attributes: true, attributeFilter: ['class']}) }'''
