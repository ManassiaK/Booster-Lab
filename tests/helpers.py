"""Shared test code: the mocked card sources, a browser context per scenario, and the scenario runner.

A scenario is `async def s_<name>(b)` in a test file: it opens its own context with `async with Ctx(b) as x`,
checks things with check()/assert, and returns x.errors (page errors and unexpected console errors/warnings).
run_scenarios() runs them in parallel (SERIAL ones alone, for timing checks) and prints one PASS/FAIL line each.
"""
import asyncio, json, os, struct, sys, time, traceback, zlib
from pathlib import Path
from urllib.parse import urlparse, parse_qs
from playwright.async_api import async_playwright

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PAGE = (ROOT / 'booster-pack-simulator.html').resolve().as_uri()
SHOTS = HERE / 'shots'; SHOTS.mkdir(exist_ok=True)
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
            assert data is not None, q
            return await route.fulfill(status=200, headers=cors, content_type='application/json', body=json.dumps({'data': data}))
    if any(h in u.netloc for h in ['images.pokemontcg.io', 'images.scrydex.com', 'cards.scryfall.io', 'svgs.scryfall.io', 'backs.scryfall.io']):
        return await route.fulfill(status=200, headers=cors, content_type='image/png', body=img_for(url))
    if 'images.ygoprodeck.com' in u.netloc:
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
PHONE = dict(viewport={'width': 390, 'height': 844}, device_scale_factor=2, has_touch=True, is_mobile=True)

class Ctx:
    """A fresh browser context + page with the mocks routed. Ctx(b, seed=None) keeps Math.random truly random;
    any other keyword goes to new_context (viewport, reduced_motion, PHONE...)."""
    def __init__(self, b, seed=1, **opts):
        self.b, self.seed, self.opts, self.errors, self.calls, self.fail = b, seed, opts, [], [], {'scryfall_sets'}
        self._cdp = None
    async def __aenter__(self):
        self.c = await self.b.new_context(**({'viewport': {'width': 1280, 'height': 900}} | self.opts))
        if self.seed is not None: await self.c.add_init_script(SEED_JS % self.seed)
        self.p = await self.c.new_page()
        self.p.on('pageerror', lambda e: self.errors.append(f'pageerror: {e}'))
        self.p.on('console', lambda m: self.errors.append(f'console {m.type}: {m.text}') if m.type in ('error', 'warning') and not any(x in m.text for x in EXPECTED) else None)
        await self.p.route('**/*', lambda r: handle(r, self.calls, self.fail) if not r.request.url.startswith('file:') else r.continue_())
        return self
    async def go(self, init_js=None, wait='#pack'):
        if init_js: await self.p.add_init_script(init_js)
        await self.p.goto(PAGE)
        if wait: await self.p.wait_for_selector(wait, timeout=15000)
    async def shot(self, name, el=None, full=False):
        """Saves tests/shots/<name>.png: the page (full=True: whole page) or one element (a selector)."""
        path = str(SHOTS / f'{name}.png')
        if el: await self.p.locator(el).first.screenshot(path=path)
        else: await self.p.screenshot(path=path, full_page=full)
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

# ---------------- runner ----------------
def _where(e):
    """file:line of the deepest frame inside tests/ (the failing check)."""
    fr = [f for f in traceback.extract_tb(e.__traceback__) if Path(f.filename).parent == HERE and Path(f.filename).name != 'helpers.py']         or [f for f in traceback.extract_tb(e.__traceback__) if Path(f.filename).parent == HERE]
    return f'{Path(fr[-1].filename).name}:{fr[-1].lineno}' if fr else ''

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

def cli(module_globals, serial=()):
    """`py test_x.py [words] [-j N]`: run the matching scenarios."""
    args = sys.argv[1:]; jobs = 4
    if '-j' in args:
        i = args.index('-j'); jobs = int(args[i + 1]); del args[i:i + 2]
    sys.exit(asyncio.run(run_scenarios(module_globals, args, jobs, serial)))
