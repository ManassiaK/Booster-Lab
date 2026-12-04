"""The set picker extras: completion per set, favorites, recent sets."""
from helpers import Ctx, LS, check, game


async def u_setpicks_prefs(p):
    """prefs.fav / recent / sizes survive a backup restore cleaned; bad entries go. setPct uses the saved size."""
    r = await p.evaluate('''() => { const B = window.__bps;
      const d = B.cleanData({v: 1, prefs: {fav: ['mtg:a', 3, 'mtg:a', 'pkmn:b'], recent: Array.from({length: 20}, (_, i) => 'mtg:s' + i),
        sizes: {'mtg:a': 200, 'mtg:b': -1, 'mtg:c': 'x'}}}).prefs;
      const bad = B.cleanData({v: 1, prefs: {fav: 'nope', recent: {}, sizes: []}}).prefs;
      const keep = B.prefs.sizes, col = {a: 1, b: 2, c: 1}; B.prefs.sizes = {'mtg:zz': 12};
      const pct = [B.setPct('mtg', {id: 'zz', total: 300}, col), B.setPct('mtg', {id: 'none', total: 300}, {}), B.setPct('mtg', {id: 'yy', total: 0}, col)];
      B.prefs.sizes = keep;
      const sets = B.setsFor(['mtg:b', 'mtg:gone', 'mtg:a'], [{id: 'a'}, {id: 'b'}], 'mtg').map(s => s.id);
      return {fav: d.fav, recent: d.recent.length, sizes: d.sizes, bad: ['fav', 'recent', 'sizes'].filter(k => k in bad), pct, sets} }''')
    check(r == {'fav': ['mtg:a', 'pkmn:b'], 'recent': 15, 'sizes': {'mtg:a': 200}, 'bad': [], 'pct': [25, None, None], 'sets': ['b', 'a']}, r)


async def s_set_picker(b):
    """Magic's picker: completion after a pack, a star makes a Favorites section (saved), Recent lists the sets opened,
    newest first, and searching hides the sections."""
    async with Ctx(b) as x:
        await x.go(); p = x.p
        await game(p, 'mtg'); first = await p.evaluate('window.__bps.st.set.name')
        await p.click('[data-act=open]'); await p.wait_for_selector('.slot')
        await p.click('#setbtn'); await p.wait_for_selector('.pki'); await p.wait_for_timeout(150)
        heads = await p.locator('.pks').all_text_contents()
        check(heads == ['Recent', 'All sets'], heads)
        pct = await p.locator(f'.pkr:has(.pkn:text-is("{first}")) .pkpct').first.inner_text()
        check(pct.endswith('%') and 0 < int(pct[:-1]) <= 100, pct)
        await p.click('.pkr:has(.pkn:text-is("Crossover Test")) [data-act=favset]')
        heads = await p.locator('.pks').all_text_contents()
        check(heads == ['Favorites', 'Recent', 'All sets'], heads)
        check(await p.locator('.pkn').first.inner_text() == 'Crossover Test', 'favorite on top')
        check((await p.evaluate(LS('prefs')))['fav'] == ['mtg:ubx'], 'saved')
        await x.shot('42_picker_extras', el='.pk')
        await p.fill('#pkq', 'cross')
        check(await p.locator('.pks').count() == 0 and await p.locator('.pki').count() == 1, 'search: a flat list')
        await p.fill('#pkq', '')
        await p.click('.pki >> text=No Booster Data')
        await p.wait_for_function('window.__bps.st.set && window.__bps.st.set.name === "No Booster Data" && !window.__bps.st.loading')
        await p.click('#setbtn'); await p.wait_for_selector('.pks'); await p.wait_for_timeout(150)
        recent = await p.evaluate('''() => { const h = [...document.querySelectorAll('.pks')].find(e => e.textContent === 'Recent'), out = [];
          for (let e = h.nextElementSibling; e && e.classList.contains('pkr'); e = e.nextElementSibling) out.push(e.querySelector('.pkn').textContent);
          return out }''')
        check(recent == ['No Booster Data', first], recent)
        await p.click('.pkr:has(.pkn:text-is("Crossover Test")) [data-act=favset] >> nth=0')
        check(await p.locator('.pks').all_text_contents() == ['Recent', 'All sets'], 'unstarred')
        return x.errors
