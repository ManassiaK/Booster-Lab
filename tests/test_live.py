import argparse, asyncio, json, sys, time
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import urlparse
from playwright.async_api import async_playwright, TimeoutError as PWTimeout

"""Live check of booster-pack-simulator.html against the REAL card APIs (no mocks).

For each of Pokémon, Magic and Yu-Gi-Oh!: pick the game (it loads its default set, the newest one),
open one pack, flip every card, zoom the best card. Then report: set name, card count, distinct rarity
strings and the tier each maps to, how many card images loaded, whether they were cached as blob:
URLs (IndexedDB) or fell back to direct https URLs, every API call (status, time, CORS header),
response-shape checks, and console errors.

API usage, fresh profile: about 2-4 API calls and 15-25 image downloads per game. Run it sparingly.
YGOPRODeck bans an IP for an hour above 20 requests per second; the app's throttle keeps us far below.

  python tests/test_live.py                        # fresh browser profile, all three games
  python tests/test_live.py --games ygo            # just one game (pkmn, mtg, ygo)
  python tests/test_live.py --profile tests/.live  # persistent profile: a 2nd run should make 0 API
                                                   # calls and serve every image from IndexedDB
  python tests/test_live.py --dump DIR             # also save the raw API JSON to DIR (debug only,
                                                   # keep it out of this folder: don't redistribute it)
  python tests/test_live.py --browser msedge       # chrome (default), msedge or chromium

Output: tests/shots/live_<game>_*.png and tests/shots/live_report.json
"""
HERE = Path(__file__).resolve().parent
PAGE = (HERE.parent / 'booster-pack-simulator.html').resolve().as_uri()
OUT = HERE / 'shots'; OUT.mkdir(exist_ok=True)
API_HOSTS = {'api.pokemontcg.io', 'api.scryfall.com', 'db.ygoprodeck.com', 'api.gwent.one'}
NAMES = {'pkmn': 'Pokémon', 'mtg': 'Magic', 'ygo': 'Yu-Gi-Oh!', 'gwent': 'Gwent'}


class Net:
    """Logs every http(s) request the page makes, tagged with the game being tested."""
    def __init__(self):
        self.log, self.by, self.tasks, self.raw, self.game = [], {}, [], defaultdict(list), 'boot'
        self.cdp_url, self.cached = {}, []   # (game, host) of responses served from the browser's HTTP cache

    # Chrome DevTools events: tell which responses came from the disk/memory cache (Playwright can't)
    def cdp_sent(self, p):
        self.cdp_url[p['requestId']] = p['request']['url']

    def cdp_hit(self, url):
        u = urlparse(url)
        if u.scheme in ('http', 'https'):
            self.cached.append((self.game, u.netloc))

    def cdp_resp(self, p):
        if p['response'].get('fromDiskCache'):
            self.cdp_hit(p['response']['url'])

    def on_request(self, req):
        u = urlparse(req.url)
        if u.scheme not in ('http', 'https'):
            return
        e = {'game': self.game, 'url': req.url, 'host': u.netloc, 'type': req.resource_type,
             't0': time.monotonic(), 'status': None, 'ms': None, 'acao': None, 'fail': None}
        self.by[req] = e; self.log.append(e)

    def on_response(self, resp):
        e = self.by.get(resp.request)
        if not e:
            return
        e['status'] = resp.status; e['ms'] = round((time.monotonic() - e['t0']) * 1000)
        e['acao'] = resp.headers.get('access-control-allow-origin')
        e['retry_after'] = resp.headers.get('retry-after')
        if e['host'] in API_HOSTS and resp.status == 200:
            self.tasks.append(asyncio.ensure_future(self.grab(resp, e)))

    async def grab(self, resp, e):
        try:
            self.raw[e['game']].append({'url': e['url'], 'json': await resp.json()})
        except Exception as ex:
            e['body_err'] = str(ex)[:200]

    def on_failed(self, req):
        e = self.by.get(req)
        if e:
            e['fail'] = req.failure; e['ms'] = round((time.monotonic() - e['t0']) * 1000)

    async def settle(self):
        if self.tasks:
            await asyncio.gather(*self.tasks, return_exceptions=True); self.tasks = []


# ---------- response-shape checks (from the responses the app already fetched) ----------
def shape(g, raw):
    out = {}
    for r in raw:
        u = urlparse(r['url']); j = r['json']
        if g == 'pkmn' and u.path == '/v2/sets':
            d = j.get('data', [])
            out['sets'] = {'top_keys': sorted(j), 'n': len(d), 'item_keys': sorted({k for s in d for k in s}),
                           'n_total_ge_60': sum((s.get('total') or 0) >= 60 for s in d),
                           'n_with_logo': sum(bool((s.get('images') or {}).get('logo')) for s in d),
                           'newest': [[s.get('id'), s.get('name'), s.get('releaseDate'), s.get('total')] for s in d[:5]]}
        elif g == 'pkmn' and u.path == '/v2/cards':
            d = j.get('data', [])
            out.setdefault('card_pages', []).append({
                'top_keys': sorted(j), 'page': j.get('page'), 'count': j.get('count'), 'totalCount': j.get('totalCount'),
                'n': len(d), 'null_rarity': sum(not c.get('rarity') for c in d),
                'no_images': sum(not c.get('images') for c in d), 'raw_rarities': dict(Counter(c.get('rarity') for c in d))})
        elif g == 'mtg' and u.path == '/sets':
            d = j.get('data', [])
            out['sets'] = {'n': len(d), 'item_keys_sample': sorted(d[0]) if d else []}
        elif g == 'mtg' and u.path == '/cards/search':
            d = j.get('data', [])
            out.setdefault('card_pages', []).append({
                'total_cards': j.get('total_cards'), 'has_more': j.get('has_more'), 'n': len(d),
                'booster_true': sum(c.get('booster') is True for c in d), 'booster_missing': sum('booster' not in c for c in d),
                'no_image_uris': sum('image_uris' not in c for c in d),
                'two_faced_imgs': sum(len(c.get('card_faces') or []) > 1 and 'image_uris' not in c for c in d),
                'basic_lands': sum('Basic Land' in (c.get('type_line') or '') for c in d),
                'basic_lands_booster': sum('Basic Land' in (c.get('type_line') or '') and c.get('booster') is True for c in d),
                'rarities': dict(Counter(c.get('rarity') for c in d)),
                'layouts': dict(Counter(c.get('layout') for c in d))})
        elif g == 'ygo' and u.path.endswith('cardsets.php'):
            d = j if isinstance(j, list) else []
            out['sets'] = {'is_list': isinstance(j, list), 'n': len(d), 'item_keys': sorted({k for s in d for k in s}),
                           'n_with_set_image': sum(bool(s.get('set_image')) for s in d),
                           'set_image_sample': next((s.get('set_image') for s in d if s.get('set_image')), None)}
        elif g == 'ygo' and u.path.endswith('cardinfo.php'):
            d = j.get('data', []) if isinstance(j, dict) else []
            multi = [c for c in d if len(c.get('card_images') or []) > 1]
            out['cards'] = {'top_keys': sorted(j) if isinstance(j, dict) else type(j).__name__, 'n': len(d),
                            'card_keys': sorted({k for c in d for k in c}),
                            'card_set_keys': sorted({k for c in d for p in c.get('card_sets') or [] for k in p}),
                            'card_image_keys': sorted({k for c in d for im in c.get('card_images') or [] for k in im}),
                            'n_multi_image': len(multi),
                            'multi_image_examples': [{'name': c['name'], 'id': c.get('id'),
                                                      'image_ids': [im.get('id') for im in c['card_images']]} for c in multi[:5]]}
        elif g == 'gwent' and u.netloc == 'api.gwent.one':
            d = list((j.get('response') or {}).values()) if isinstance(j, dict) else []
            a = [c.get('attributes') or {} for c in d]
            out['cards'] = {'request': j.get('request') if isinstance(j, dict) else None, 'n': len(d),
                            'card_keys': sorted({k for c in d for k in c}), 'attribute_keys': sorted({k for x in a for k in x}),
                            'sets': dict(Counter(x.get('set') for x in a)), 'rarities': dict(Counter(x.get('rarity') for x in a)),
                            'types': dict(Counter(x.get('type') for x in a)), 'factions': dict(Counter(x.get('faction') for x in a))}
    return out


JS_SET = '''() => { const s = window.__bps.st.set, r = {};
  for (const c of s.cards) { (r[c.rarity] = r[c.rarity] || {tier: c.tier, n: 0}).n++ }
  return {id: s.id, name: s.name, logo: s.logo, n: s.cards.length, rarities: r, noImg: s.cards.filter(c => !c.img).length} }'''
JS_IMGS = '''(sel) => { const im = [...document.querySelectorAll(sel + ' img.ci')];
  return {imgs: im.length, pending: im.filter(i => !i.src || !i.complete).length, loaded: im.filter(i => i.naturalWidth > 0).length,
          blob: im.filter(i => i.src.startsWith('blob:')).length, https: im.filter(i => i.src.startsWith('http')).length,
          fallbacks: document.querySelectorAll(sel + ' .ci.fb').length} }'''
JS_IDB = '''async () => { const db = await new Promise(res => { try { const r = indexedDB.open('bps-img', 1);
    r.onupgradeneeded = () => r.result.createObjectStore('i'); r.onsuccess = () => res(r.result); r.onerror = () => res(null) } catch { res(null) } });
  if (!db) return 'unavailable';
  const keys = await new Promise(res => { try { const q = db.transaction('i').objectStore('i').getAllKeys(); q.onsuccess = () => res(q.result); q.onerror = () => res([]) } catch { res([]) } });
  db.close(); const by = {}; for (const k of keys) { let h = '?'; try { h = new URL(k).host } catch {} by[h] = (by[h] || 0) + 1 } return by }'''


async def wait_imgs(page, sel, secs=45):
    end = time.monotonic() + secs
    while True:
        r = await page.evaluate(JS_IMGS, sel)
        if r['pending'] == 0 or time.monotonic() > end:
            return r
        await page.wait_for_timeout(500)


async def run_game(page, net, g, console):
    res = {'game': g}
    net.game = g
    if await page.evaluate('window.__bps.st.game') == g:   # persistent profile may start on this game
        await page.click('.gchip[data-g=orig]'); await page.wait_for_selector('#pack')
    t0 = time.monotonic()
    await page.click(f'.gchip[data-g={g}]')
    try:
        await page.wait_for_selector('#pack, #stage .err', timeout=180000)
    except PWTimeout:
        res['error'] = 'timed out after 180 s waiting for the pack'
    res['load_s'] = round(time.monotonic() - t0, 1)
    err = await page.query_selector('#stage .err')
    if err:
        res['error'] = await err.inner_text()
    if 'error' in res:
        await page.screenshot(path=str(OUT / f'live_{g}_error.png'))
        return res
    res['set'] = await page.evaluate(JS_SET)
    await page.wait_for_timeout(3000)  # let the pack art, logo and set symbol load
    # the pack front (one copy: the body piece): each image, whether it loaded, and the Magic set-symbol mask
    res['pack_art'] = await page.evaluate('''() => { const f = document.querySelector('.pbody .pf'); if (!f) return 'none';
      return {imgs: [...f.querySelectorAll('img')].map(i => ({cls: i.parentNode.className, src: i.src.slice(0, 70), loaded: i.naturalWidth > 0})),
              icon: (m => m ? (m.classList.contains('on') ? 'shown' : 'not loaded') : 'none')(f.querySelector('.picon')),
              printed: f.classList.contains('printed')} }''')
    await page.locator('.packbox').screenshot(path=str(OUT / f'live_{g}_pack_close.png'))
    bb = await page.locator('#pack').bounding_box()
    await page.mouse.move(bb['x'] + bb['width'] * .75, bb['y'] + bb['height'] * .3, steps=6); await page.wait_for_timeout(500)
    await page.locator('.packbox').screenshot(path=str(OUT / f'live_{g}_pack_hover.png'))
    await page.mouse.move(5, 5); await page.wait_for_timeout(400)
    await page.screenshot(path=str(OUT / f'live_{g}_pack.png'))

    await page.click('[data-act=open]')
    await page.wait_for_selector('.slot', timeout=10000); await page.wait_for_timeout(1400)
    res['real_back'] = await page.evaluate('document.body.classList.contains("realback")')
    await page.screenshot(path=str(OUT / f'live_{g}_dealt.png'))   # face-down cards: shows the card back
    await page.evaluate('void window.__bps.revealAll()')   # the button is gone (owner, 2026-12-03); same flips
    await page.wait_for_selector('.sum', timeout=60000)
    res['images'] = await wait_imgs(page, '.slot')
    res['thumbs'] = await wait_imgs(page, '.sum', 15)
    res['pack'] = await page.evaluate('window.__bps.st.pack.map(e => [e.c.name, e.c.rarity, e.t, e.foil])')
    await page.wait_for_timeout(600)
    await page.screenshot(path=str(OUT / f'live_{g}_revealed.png'), full_page=True)

    if await page.locator('.grid.stack').count():          # the pile (since 2026-12-04): a tap on its last card shows the whole pack
        await page.click('.slot.cur', force=True); await page.wait_for_selector('.grid:not(.stack)')
    await page.locator('.slot').last.click()               # best card, zoomed (loads the large image)
    await page.wait_for_selector('#zoom:not([hidden])')
    res['zoom'] = await wait_imgs(page, '#zoom', 20)
    await page.wait_for_timeout(400)
    await page.screenshot(path=str(OUT / f'live_{g}_zoom.png'))
    await page.keyboard.press('Escape')
    # binder: owned cards from this and earlier runs (with --profile, shows whether old images come from cache)
    await page.click('[data-tab=binder]')
    await page.wait_for_selector('.binder')
    res['binder'] = await wait_imgs(page, '.binder', 30)
    await page.screenshot(path=str(OUT / f'live_{g}_binder.png'))
    await page.click('[data-tab=open]')
    res['idb'] = await page.evaluate(JS_IDB)
    return res


def summarize_net(entries):
    api, imgs = [], defaultdict(lambda: {'n': 0, 'types': Counter(), 'status': Counter(), 'acao': Counter(), 'fail': Counter(), 'ms': []})
    for e in entries:
        if e['host'] in API_HOSTS:
            u = urlparse(e['url'])
            api.append({'req': (u.path + ('?' + u.query if u.query else ''))[:110], 'status': e['status'], 'ms': e['ms'],
                        'acao': e['acao'], 'fail': e['fail'], 'retry_after': e.get('retry_after')})
        elif 'font' not in e['host']:
            h = imgs[e['host']]; h['n'] += 1; h['types'][e['type']] += 1; h['status'][str(e['status'])] += 1
            h['acao'][str(e['acao'])] += 1
            if e['fail']: h['fail'][e['fail']] += 1
            if e['ms'] is not None: h['ms'].append(e['ms'])
    out = {}
    for host, h in imgs.items():
        ms = sorted(h.pop('ms'))
        out[host] = {k: (dict(v) if isinstance(v, Counter) else v) for k, v in h.items()}
        if ms: out[host]['median_ms'] = ms[len(ms) // 2]
    return api, out


def print_game(r):
    g = r['game']
    print(f"\n=== {NAMES[g]} ({g}) ===  load {r.get('load_s')} s")
    if 'error' in r:
        print('  ERROR:', r['error'])
    if 'set' in r:
        s = r['set']
        print(f"  set: {s['name']}  (id {s['id']})  cards: {s['n']}  cards without image: {s['noImg']}")
        print(f"  pack art: {r['pack_art']}  | real card back: {r.get('real_back')}")
        print('  rarity -> tier (count):')
        for k, v in sorted(s['rarities'].items(), key=lambda kv: (kv[1]['tier'], kv[0])):
            print(f"     T{v['tier']}  {k}  ({v['n']})")
        im = r['images']
        print(f"  pack images: {im['loaded']}/{im['imgs']} loaded | blob: {im['blob']}  https: {im['https']}  "
              f"fallbacks: {im['fallbacks']}  still pending: {im['pending']}")
        print(f"  summary thumbs: {r['thumbs']['loaded']}/{r['thumbs']['imgs']} | zoom: {r['zoom']}")
        b = r['binder']
        print(f"  binder (owned cards): {b['loaded']}/{b['imgs']} loaded | blob: {b['blob']}  https: {b['https']}  fallbacks: {b['fallbacks']}")
        print(f"  served from browser HTTP cache: {r.get('http_cache') or 'none'}")
        print('  pack:', '; '.join(f'{n} [{ra}, T{t}{" foil" if f else ""}]' for n, ra, t, f in r['pack']))
        print('  IndexedDB images by host:', r['idb'])
    print('  API calls:')
    for a in r.get('api', []):
        print(f"     {a['status']}  {a['ms']} ms  ACAO={a['acao']}  {a['req']}" + (f"  FAIL={a['fail']}" if a['fail'] else ''))
    print('  other hosts:')
    for host, h in r.get('hosts', {}).items():
        print(f"     {host}: {h}")
    if r.get('shape'):
        print('  response shape:', json.dumps(r['shape'], ensure_ascii=False)[:2500])
    print('  console errors/warnings:', r.get('console') or 'none')


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--games', default='pkmn,mtg,ygo,gwent')
    ap.add_argument('--profile', help='persistent browser profile dir (to test caching across runs)')
    ap.add_argument('--dump', help='save raw API JSON here (debug only)')
    ap.add_argument('--browser', default='chrome', choices=['chrome', 'msedge', 'chromium'])
    ap.add_argument('--headed', action='store_true')
    a = ap.parse_args()
    games = [g for g in a.games.split(',') if g in NAMES]
    net, console, report = Net(), [], {'page': PAGE, 'browser': a.browser, 'profile': a.profile, 'games': []}

    async with async_playwright() as p:
        opts = dict(headless=not a.headed)
        if a.browser != 'chromium':
            opts['channel'] = a.browser
        if a.profile:
            ctx = await p.chromium.launch_persistent_context(str(Path(a.profile).resolve()), viewport={'width': 1280, 'height': 900}, **opts)
            browser = None
        else:
            browser = await p.chromium.launch(**opts)
            ctx = await browser.new_context(viewport={'width': 1280, 'height': 900})
        page = ctx.pages[0] if ctx.pages else await ctx.new_page()
        page.on('console', lambda m: console.append((net.game, f'[{m.type}] {m.text}')) if m.type in ('error', 'warning') else None)
        page.on('pageerror', lambda e: console.append((net.game, f'[pageerror] {e}')))
        page.on('request', net.on_request)
        page.on('response', net.on_response)
        page.on('requestfailed', net.on_failed)
        cdp = await ctx.new_cdp_session(page)
        await cdp.send('Network.enable')
        cdp.on('Network.requestWillBeSent', net.cdp_sent)
        cdp.on('Network.responseReceived', net.cdp_resp)
        cdp.on('Network.requestServedFromCache', lambda p: net.cdp_hit(net.cdp_url.get(p['requestId'], '')))
        await page.goto(PAGE)
        await page.wait_for_selector('#pack, #stage .err', timeout=180000)

        for g in games:
            try:
                r = await run_game(page, net, g, console)
            except Exception as ex:
                r = {'game': g, 'error': f'test step failed: {type(ex).__name__}: {str(ex)[:300]}'}
                await page.screenshot(path=str(OUT / f'live_{g}_error.png'))
            await page.wait_for_timeout(1500)
            await net.settle()
            r['api'], r['hosts'] = summarize_net([e for e in net.log if e['game'] == g])
            r['shape'] = shape(g, net.raw[g])
            r['console'] = [m for gg, m in console if gg == g]
            r['http_cache'] = dict(Counter(h for gg, h in net.cached if gg == g))
            report['games'].append(r)
            print_game(r)
        report['console_other'] = [m for gg, m in console if gg not in games]
        # rarity names the app didn't recognize (they got a fallback tier): map them in odds.js on purpose
        report['unknown_rarities'] = await page.evaluate('window.__bps.UNK')
        print('\nunknown rarity names (fallback tier used):', report['unknown_rarities'] or 'none')
        await ctx.close()
        if browser:
            await browser.close()

    if a.dump:
        d = Path(a.dump); d.mkdir(parents=True, exist_ok=True)
        for g, raw in net.raw.items():
            (d / f'{g}.json').write_text(json.dumps(raw), encoding='utf-8')
        print('\nraw API JSON saved to', d)
    (OUT / 'live_report.json').write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding='utf-8')
    print('\nother console messages:', report['console_other'] or 'none')
    print('report: tests/shots/live_report.json')


if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    asyncio.run(main())
