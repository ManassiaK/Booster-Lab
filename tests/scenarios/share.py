"""Share links (share.js): a link to a set, a link that shows a pull, and the Share buttons."""
import json
from urllib.parse import parse_qs, urlparse
from helpers import PAGE, Ctx, LS, check, game, reveal_all

SITE = 'https://manassiak.github.io/Booster-Lab/booster-pack-simulator.html'
GRAB = '''() => { window.__copied = []; navigator.clipboard.writeText = async t => { window.__copied.push(t) } }'''


async def s_share_links(b):
    """Share this pull and Copy link to this set make website links; opening one shows the set or the pull, and a
    shared pull changes no saved data."""
    async with Ctx(b) as x:
        await x.go(); p = x.p
        await p.evaluate(GRAB)
        await p.click('#pack', force=True); await p.wait_for_selector('.slot'); await reveal_all(p)
        pack = await p.evaluate('window.__bps.st.pack.map(e => e.c.k + (e.foil ? "*" : ""))')
        await p.click('[data-act=sharepull]'); await p.wait_for_timeout(200)
        url = (await p.evaluate('window.__copied'))[-1]; q = parse_qs(urlparse(url).query)
        print('pull link:', url)
        check(url.startswith(SITE + '?') and q['g'] == ['orig'] and 's' not in q and q['p'][0].split('|') == pack, url)
        check('Link copied' in await p.inner_text('#ctoast'), 'a toast confirms the copy')
        await x.shot('55_share_button', el='#summary')
        before = await p.evaluate('[localStorage.getItem("bps.col"), localStorage.getItem("bps.stats")]')
        # opening the link: the pull is shown, nothing is saved, and the address is cleaned
        await p.goto(PAGE + '?' + urlparse(url).query); await p.wait_for_selector('.sum.shared')
        s = await p.evaluate('({n: document.querySelectorAll(".sum.shared .th").length, ks: [...document.querySelectorAll(".sum.shared .th")].map(t => t.dataset.k + (t.dataset.foil ? "*" : "")),'
                             ' text: document.querySelector(".sum.shared p").textContent, search: location.search})')
        print('shared pull:', s['n'], s['text'])
        check(s['n'] == 10 and s['ks'] == pack and 'Noctara' in s['text'] and s['search'] == '', s)
        check(await p.evaluate('[localStorage.getItem("bps.col"), localStorage.getItem("bps.stats")]') == before, 'a shared pull saves nothing')
        await p.wait_for_timeout(700); await x.shot('56_shared_pull')
        await p.click('.sum.shared .th'); await p.wait_for_selector('#zoom .zcard')
        check(await p.locator('#zoom .zmiss').count() == 0, 'shared cards zoom in color, owned or not')
        await p.keyboard.press('Escape')
        await p.click('[data-act=another]'); await p.wait_for_selector('#pack')
        # a set link for a real game: opens that set (hand-picked), with no pull
        await p.goto(PAGE + '?g=pkmn&s=sv9'); await p.wait_for_selector('#pack', timeout=15000)
        r = await p.evaluate('({g: window.__bps.st.set.game, id: window.__bps.st.set.id, pick: JSON.parse(localStorage.getItem("bps.prefs")).set.pkmn.pick})')
        check(r == {'g': 'pkmn', 'id': 'sv9', 'pick': 'hand'}, r)
        await p.evaluate(GRAB)
        await p.click('[data-act=settings]'); await p.click('[data-act=shareset]'); await p.wait_for_timeout(200)
        url = (await p.evaluate('window.__copied'))[-1]
        check(url == SITE + '?g=pkmn&s=sv9', url)
        # junk in a link is ignored: an unknown game starts normally, unknown cards are dropped
        await p.goto(PAGE + '?g=nope&p=x'); await p.wait_for_selector('#pack', timeout=15000)
        check(await p.evaluate('window.__bps.st.set.game') == 'pkmn' and await p.locator('.sum.shared').count() == 0, 'unknown game: normal start')
        await p.goto(PAGE + '?g=orig&p=o1|zzz|o250*|<b>'); await p.wait_for_selector('.sum.shared')
        check(await p.evaluate('[...document.querySelectorAll(".sum.shared .th")].map(t => t.dataset.k + (t.dataset.foil ? "*" : ""))') == ['o1', 'o250*'], 'unknown keys dropped')
        return x.errors


async def u_web_files(p):
    """The website's extra files are in place and agree with each other: the manifest's icons exist, and sw.js keeps the page."""
    import pathlib
    root = pathlib.Path(__file__).resolve().parents[2]
    m = json.loads((root / 'manifest.webmanifest').read_text(encoding='utf-8'))
    check(m['start_url'] == './booster-pack-simulator.html' and m['display'] == 'standalone', m)
    for i in m['icons']: check((root / i['src']).exists(), i)
    sw = (root / 'sw.js').read_text(encoding='utf-8')
    check("'booster-pack-simulator.html'" in sw and all((root / f).exists() for f in ('index.html', 'web/preview.png', 'web/icon-180.png')), 'sw.js and the files')
    # the home page and the changelog it reads: versions newest first, each with a date and at least one line
    import re
    log = (root / 'CHANGELOG.md').read_text(encoding='utf-8')
    vs = re.findall(r'(?m)^## (v[\d.]+) \((\d{4}-\d\d-\d\d)\)$', log)
    key = lambda v: [int(n) for n in v[0][1:].split('.')]
    check(vs and vs == sorted(vs, key=key, reverse=True) and len(vs) == len(re.findall(r'(?m)^## ', log)), f'CHANGELOG.md headings: {vs}')
    check(all(re.search(r'(?m)^- ', sec) for sec in re.split(r'(?m)^## .*$', log)[1:]), 'every version has lines')
    home = (root / 'index.html').read_text(encoding='utf-8')
    check("fetch('CHANGELOG.md'" in home and 'releases/latest/download/booster-pack-simulator.html' in home and "location.replace('booster-pack-simulator.html'+location.search)" in home, 'the home page')
    h = (root / 'booster-pack-simulator.html').read_text(encoding='utf-8')
    check('rel="manifest"' in h and 'og:image' in h and "register('sw.js')" in h, 'the page links them')
