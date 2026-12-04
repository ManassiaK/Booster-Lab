"""The Binder: search and filters (rarity, duplicates, the game's own facets like Noctara's element)."""
from helpers import Ctx, check

# a few owned Noctara cards, two of them more than once
SEED_COL = '''if (!localStorage.getItem("bps.seeded")) { localStorage.setItem("bps.seeded", "1");
  localStorage.setItem("bps.col", JSON.stringify({"orig:gloam": {o1: 3, o2: 1, o14: 2, o30: 1}}));
  localStorage.setItem("bps.prefs", JSON.stringify({game: "orig", set: {}})); }'''


async def u_binder_filters(p):
    """binderCards: search by name or number, rarity, duplicates, Noctara's element facet; a stale value counts as "any"."""
    r = await p.evaluate('''() => { const B = window.__bps, S = B.OSET, st = B.st, col = {o1: 3, o2: 1, o14: 2};
      const keep = [st.bf, st.bs, st.bfl], out = {};
      const run = f => { st.bfl = Object.assign({sk: B.setKey(S), q: '', r: '', d: false, f: {}}, f); return B.binderCards(S, col) };
      st.bf = 'all'; st.bs = 'num';
      out.all = run({}).length;
      out.name = run({q: '  cinderwick '}).map(c => c.name);
      out.num = run({q: S.cards[0].num}).some(c => c.k === S.cards[0].k);
      out.rare = run({r: 'Rare'}).every(c => c.rarity === 'Rare') && run({r: 'Rare'}).length;
      out.dupes = run({d: true}).map(c => c.k).sort();
      out.ember = run({f: {el: 'Ember'}}).length;
      out.emberEpic = run({f: {el: 'Ember'}, r: 'Epic'}).length;
      out.stale = run({r: 'Mythic Rare', f: {el: 'Plasma'}}).length;
      st.bf = 'own'; out.ownDupes = run({d: true}).length; st.bf = 'miss'; out.missDupes = run({d: true}).length;
      out.facets = B.facetsOf(S).map(f => f.label + ':' + f.vals.length);
      out.rarities = B.rarities(S);
      [st.bf, st.bs, st.bfl] = keep; return out }''')
    check(r == {'all': 250, 'name': ['Cinderwick Fox'], 'num': True, 'rare': 42, 'dupes': ['o1', 'o14'], 'ember': 42,
                'emberEpic': 3, 'stale': 250, 'ownDupes': 2, 'missDupes': 0, 'facets': ['Element:6', 'Type:' + str(r['facets'][1].split(':')[1])],
                'rarities': ['Common', 'Uncommon', 'Rare', 'Epic', 'Ultra', 'Secret']}, r)


async def s_binder_search(b):
    """Typing in the Binder search narrows the grid live and keeps focus; filters stack, Clear resets them,
    and switching sets starts fresh."""
    async with Ctx(b) as x:
        await x.go(SEED_COL); p = x.p
        await p.click('[data-tab=binder]'); await p.wait_for_selector('#bq')
        check(await p.locator('#bgrid .bc').count() == 250, 'all 250 pockets')
        await p.click('#bq'); await p.keyboard.type('fox', delay=30)
        n = await p.locator('#bgrid .bc').count()
        focus = await p.evaluate('document.activeElement && document.activeElement.id')
        shown = await p.inner_text('#bshown')
        check(1 <= n < 250 and focus == 'bq' and shown == f'Showing {n} of 250', (n, focus, shown))
        await p.fill('#bq', '')
        await p.select_option('[data-bsel=el]', 'Ember'); await p.check('[data-bdup]')
        keys = await p.eval_on_selector_all('#bgrid .bc', 'els => els.map(e => e.dataset.k)')
        check(keys == ['o1'], f'Ember duplicates: {keys}')
        await x.shot('41_binder_filters', el='section')
        await p.uncheck('[data-bdup]'); await p.select_option('[data-bsel=el]', 'Tide'); await p.select_option('[data-bsel=""]', 'Secret')
        check(await p.locator('#bgrid .bc').count() == 4, 'Tide Secrets: 4')
        await p.fill('#bq', 'zzzz')
        check('No cards match' in await p.inner_text('#bgrid'), 'the empty message')
        await p.click('[data-act=bclear]')
        check(await p.locator('#bgrid .bc').count() == 250 and await p.input_value('#bq') == '', 'Clear filters resets everything')
        check(await p.is_hidden('[data-act=bclear]'), 'Clear hides again')
        await p.fill('#bq', 'fox')
        await p.evaluate('() => { const B = window.__bps; B.st.bfl.sk = "other:set"; B.renderBinder() }')   # as if the set changed
        check(await p.input_value('#bq') == '' and await p.locator('#bgrid .bc').count() == 250, 'a new set starts with no filters')
        return x.errors


async def s_big_binder(b):
    """A 600-card set draws its Binder in chunks of 120 as you scroll (images only for what's drawn); a filter that
    leaves fewer than 400 cards draws them all at once; the count still covers every card."""
    async with Ctx(b) as x:
        await x.go(SEED_COL); p = x.p
        await p.evaluate('''() => { const B = window.__bps, cards = [];
          for (let i = 0; i < 4; i++) for (const c of B.OSET.cards.slice(0, 150)) cards.push(Object.assign({}, c, {k: c.k + 'x' + i, num: String(cards.length + 1)}));
          return B.selectSet('orig', {id: 'big', name: 'Big set', cards}) }''')
        await p.click('[data-tab=binder]'); await p.wait_for_selector('#bgrid .bc')
        first = await p.evaluate('({n: document.querySelectorAll("#bgrid .bc").length, drawn: document.querySelector("#bgrid").dataset.drawn, head: document.querySelector(".bt p").innerText})')
        print('big binder at first:', first)
        check(first['n'] % 120 == 0 and first['n'] < 600 and first['drawn'] == str(first['n']) and 'of 600' in first['head'], first)
        await p.evaluate('window.scrollTo(0, document.body.scrollHeight)')
        await p.wait_for_function(f'document.querySelectorAll("#bgrid .bc").length > {first["n"]}', timeout=5000)
        n2 = await p.locator('#bgrid .bc').count(); check(first['n'] < n2 <= 600, f'scrolling draws the next chunk: {n2}')
        for _ in range(12):
            await p.evaluate('window.scrollTo(0, document.body.scrollHeight)'); await p.wait_for_timeout(250)
        check(await p.locator('#bgrid .bc').count() == 600 and await p.locator('.lazysen').count() == 0, 'all drawn at the end')
        await p.select_option('[data-bsel=""]', 'Common')
        n = await p.locator('#bgrid .bc').count(); shown = await p.inner_text('#bshown')
        check(n == 208 and shown == 'Showing 208 of 600' and await p.locator('.lazysen').count() == 0, (n, shown))   # 52 Commons in the first 150 cards, x4: under 400, so drawn at once
        await p.select_option('[data-bsel=""]', '')
        check(await p.locator('#bgrid .bc').count() < 600, 'back to chunks when the filter is cleared')
        return x.errors
