"""Rebuilds src/js/games/packimg.js: which real booster-pack photo belongs to each Pokémon and Magic set.

    py packart.py        then  py build.py  (or any  py tests/run.py)

The photos are TCGplayer's product images. Their catalog is read from tcgcsv.com (a free daily copy of it), which a
web page can't read itself (no CORS headers), so this script does it ahead of time and stores only the product
numbers. The app then loads each photo at runtime from TCGplayer's image host; nothing real is embedded.
Run it again when new sets come out. It makes about 800 small requests, a few per second, and needs Pillow
(it looks at each photo once to find the margin around the pack).
"""
import io, json, re, sys, time, urllib.request
from pathlib import Path

UA = {'User-Agent': 'BoosterLab-packart/1.0', 'Accept': 'application/json'}
CSV = 'https://tcgcsv.com/tcgplayer/'
CDN = 'https://tcgplayer-cdn.tcgplayer.com/product/'
OUT = Path(__file__).parent / 'src' / 'js' / 'games' / 'packimg.js'
SKIP = re.compile(r'sleeved|bundle|code card|case|box|blister|set of|display|sample|jumpstart|theme|omega|japanese|chinese|korean|'
                  r'russian|german|french|italian|spanish|portuguese', re.I)


def get(url):
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r:
                return json.load(r)
        except Exception as e:
            if attempt == 2: raise
            time.sleep(2)


def photo(pid):
    """A product number, or [number, left, top, right, bottom] when its photo has a plain margin around the pack
    (the box of the pack itself, in % of the photo). 0 when the photo can't be read."""
    if not pid: return 0
    from PIL import Image
    time.sleep(.1)
    try:
        with urllib.request.urlopen(urllib.request.Request(f'{CDN}{pid}_200w.jpg', headers=UA), timeout=40) as r:
            im = Image.open(io.BytesIO(r.read())).convert('RGB')
    except Exception as e:
        print('  no photo for product', pid, e); return 0
    W, H = im.size; bg = im.getpixel((1, 1)); px = im.load()
    far = lambda x, y: max(abs(px[x, y][i] - bg[i]) for i in range(3)) > 24
    cols = [x for x in range(W) if sum(far(x, y) for y in range(0, H, 2)) > H * .08]
    rows = [y for y in range(H) if sum(far(x, y) for x in range(0, W, 2)) > W * .08]
    if not cols or not rows: return pid
    l, r, t, b = cols[0] / W, (cols[-1] + 1) / W, rows[0] / H, (rows[-1] + 1) / H
    if r - l > .96 and b - t > .96: return pid   # already cropped to the pack
    return [pid] + [round(v * 100, 1) for v in (l + .004, t + .003, r - .004, b - .003)]


def products(cat, group):
    time.sleep(.15)
    try: return get(f'{CSV}{cat}/{group}/products')['results']
    except Exception as e:
        print('  no products for group', group, e); return []


def norm(s): return re.sub(r'[^a-z0-9]', '', s.lower().replace('&', 'and'))


def pick(prods, *patterns):
    """The first product whose name matches the earliest pattern; shortest name wins (the plain pack, not a variant)."""
    for pat in patterns:
        hit = sorted((p for p in prods if re.search(pat, p['name'], re.I) and not SKIP.search(p['name'])), key=lambda p: len(p['name']))
        if hit: return hit[0]['productId']
    return 0


def pokemon():
    sets = get('https://raw.githubusercontent.com/PokemonTCG/pokemon-tcg-data/master/sets/en.json')
    sets = [s for s in sets if s.get('total', 0) >= 60 and not re.search('promo', s['name'], re.I)]
    groups = get(CSV + '3/groups')['results']
    by_name, by_code = {}, {}
    for g in groups:
        by_name.setdefault(norm(re.sub(r'^[A-Za-z0-9 ]+(: | - )', '', g['name'])), g)   # 'SV01: Name', 'SM - Name'
        by_name.setdefault(norm(g['name']), g)
        if g.get('abbreviation'): by_code.setdefault(g['abbreviation'].upper(), g)
    out = {}
    for s in sets:
        g = by_name.get(norm(s['name'])) or by_name.get(norm(s['name'] + ' base set')) or by_code.get((s.get('ptcgoCode') or '?').upper())
        if not g: print('  pkmn: no group for', s['id'], s['name']); continue
        pid = pick(products(3, g['groupId']), r'booster pack$', r'booster pack')
        pid = photo(pid)
        if pid: out[s['id']] = pid
        else: print('  pkmn: no pack photo for', s['id'], s['name'])
    return out


def magic():
    types = ('expansion', 'core', 'masters', 'draft_innovation')
    sets = [s for s in get('https://api.scryfall.com/sets')['data']
            if not s.get('digital') and s['set_type'] in types and s.get('card_count', 0) >= 80 and s.get('tcgplayer_id')]
    out = {}
    for s in sets:
        P = products(1, s['tcgplayer_id'])
        main = pick(P, r'- play booster pack$', r'- draft booster pack$', r'^(?!.*(collector|set booster)).*booster pack$')
        col = pick(P, r'- collector booster pack$')
        main, col = photo(main), photo(col)
        if main or col: out[s['code']] = [main, col]
        else: print('  mtg: no pack photo for', s['code'], s['name'])
    return out


def wrap(text, width=150):
    """Breaks the one-line JSON before a key, so no line passes the guards' 160 characters."""
    out, line = [], ''
    for part in re.split(r'(?<=,)(?=")', text):
        if line and len(line) + len(part) > width: out.append(line); line = '  '
        line += part
    return '\n'.join(out + [line])


def main():
    data = {'pkmn': pokemon(), 'mtg': magic()}
    js = ('/* ---------- real pack photos: generated by `py packart.py`, do not edit ----------\n'
          '   TCGplayer product numbers of each set\'s booster pack; [number, left, top, right, bottom] when the photo has a\n'
          '   margin to crop away (% of the photo). Magic: [Play or Draft, Collector], 0 where there is none.\n'
          '   packImg() in pack.js turns one into the photo\'s address; the photo itself loads at runtime. */\n'
          'const PACKIMG=' + wrap(json.dumps(data, separators=(',', ':'))) + ';\n')
    OUT.write_text(js, encoding='utf-8', newline='\n')
    print(f'wrote {OUT.name}: {len(data["pkmn"])} Pokémon sets, {len(data["mtg"])} Magic sets')


if __name__ == '__main__':
    sys.exit(main())
