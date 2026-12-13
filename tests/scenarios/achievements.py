"""Achievements: the registry, quiet unlocks from older saves, the announcement after a pack, and the wall on Stats."""
from helpers import Ctx, LS, WATCH_TOASTS, check, text

SEED_99 = '''if (!localStorage.getItem("bps.seeded")) { localStorage.setItem("bps.seeded", "1");
  localStorage.setItem("bps.stats", JSON.stringify({packs: 99, cards: 990, cents: 39501, best: null, bestPack: null, days: {}, longest: 0,
    dry: {packs: 0, cents: 0}, sets: {"orig:gloam": {packs: 99, cards: 990, cents: 39501, name: "Noctara", game: "orig",
    tiers: {1: 495, 2: 297, 3: 100, 4: 60, 5: 30, 6: 8}}}}));
  localStorage.setItem("bps.prefs", JSON.stringify({game: "orig", set: {}})); }'''


async def u_achievements(p):
    """Every badge has a unique id, a known group, an icon, a name and a description; a few tests on made-up numbers."""
    r = await p.evaluate('''() => { const B = window.__bps, A = B.ACHS, G = ['Packs','Pulls','Collection','Games','Money','Time','Fun'];
      const t = id => A.find(a => a.id === id).test, X = o => Object.assign({S: {packs: 0, sets: {}}, E: null, tier: () => 0, pcts: [],
        runs: {n: 0, best: 0, top: 0}, sets: []}, o);
      return {n: A.length, ids: new Set(A.map(a => a.id)).size, ok: A.every(a => G.includes(a.g) && a.icon && a.name && a.desc && a.test),
        double: [t('double')(X({E: [{t: 6}, {t: 6}, {t: 1}]})), !!t('double')(X({E: [{t: 6}, {t: 5}]})), !!t('double')(X({}))],
        p100: [t('p100')(X({S: {packs: 99}})), t('p100')(X({S: {packs: 100}}))],
        c100: [t('c100')(X({pcts: [.4, .99]})), t('c100')(X({pcts: [1]}))], streak: t('streak7')(X({runs: {best: 7}}))} }''')
    check(r['n'] >= 30 and r['ids'] == r['n'] and r['ok'], r)
    check(r['double'] == [True, False, False] and r['p100'] == [False, True] and r['c100'] == [False, True] and r['streak'], r)


async def s_achievements(b):
    """Older progress unlocks quietly at load (no date); pack 100 announces Centurion only after its cards are shown;
    the wall lists it with today's date."""
    async with Ctx(b) as x:
        await x.go(SEED_99); p = x.p
        ach = (await p.evaluate(LS('stats'))).get('ach', {})
        check(all(ach.get(k) == '' for k in ['p1', 'p10', 'epic', 'ultra', 'secret']) and 'p100' not in ach, ach)
        await p.evaluate(WATCH_TOASTS)
        await p.click('[data-act=open]'); await p.wait_for_selector('.slot'); await p.wait_for_timeout(500)
        check(not await p.evaluate('window.toasts.length'), 'nothing before the cards are shown')
        await p.evaluate('window.__bps.revealAll()'); await p.wait_for_selector('#summary .sum'); await p.wait_for_timeout(1500)
        toasts = await p.evaluate('window.toasts'); print('toasts:', toasts)
        check(any('Centurion' in t for t in toasts), toasts)
        today = await p.evaluate('window.__bps.localDate()')
        check((await p.evaluate(LS('stats')))['ach']['p100'] == today, 'dated today')
        await p.click('[data-tab=stats]'); await p.wait_for_selector('#ach')
        await p.click('#ach summary')
        wall = await text(p, '#ach'); print('wall:', ascii(wall[:200]))
        check('Centurion' in wall and today in wall and 'earned earlier' in wall, wall[:300])
        await x.shot('48_achievements', el='#ach')
        return x.errors
