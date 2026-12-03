"""The core helpers: the html template, hooks and panels, the game descriptors, prices and the dev switches (unit checks)."""
from helpers import check


async def u_html(p):
    """html`` escapes every value, joins arrays, prints nothing for null/undefined/false, keeps raw(), and drops
    line breaks between tags (any other line break becomes one space)."""
    r = await p.evaluate('''() => { const {html, raw} = window.__bps;
      return [String(html`<b title="${'"x"'}">${"<i>&'"}</b>`), String(html`${[1, '<', raw('<i>'), html`<u>${'&'}</u>`]}`),
        String(html`a${null}${undefined}${false}${0}b`), String(html`
          <p>
            ${'x'}
          </p>`), String(html`<b>one
          two</b>`), typeof html``, String(html`${''}`) === ''] }''')
    check(r == ['<b title="&quot;x&quot;">&lt;i&gt;&amp;&#39;</b>', '1&lt;<i><u>&amp;</u>', 'a0b', '<p>x</p>', '<b>one two</b>', 'object', True], r)


async def u_hooks(p):
    """on/emit pass the arguments; allowed() is false when any listener says no; panels come out in order."""
    r = await p.evaluate('''() => { const B = window.__bps, got = [];
      B.on('test:ev', (a, b) => got.push(a + b)); B.emit('test:ev', 2, 3); B.emit('test:none');
      B.on('test:veto', n => n < 5); B.on('test:veto', () => true);
      B.panel('test:p', {order: 20, html: s => B.html`<i>${s}2</i>`}); B.panel('test:p', {order: 10, html: s => B.html`<b>${s}1</b>`});
      B.panel('test:p', {order: 30, html: () => ''});
      return {got, small: B.allowed('test:veto', 3), big: B.allowed('test:veto', 9), none: B.allowed('test:nobody'), panels: String(B.panels('test:p', '<'))} }''')
    check(r == {'got': [5], 'small': True, 'big': False, 'none': True, 'panels': '<b>&lt;1</b><i>&lt;2</i>'}, r)


async def u_games(p):
    """Every game has its descriptor fields, odds, a price, and a pack wrapper; the chips follow the build order."""
    r = await p.evaluate('''() => { const B = window.__bps, out = {};
      for (const [g, G] of Object.entries(B.GAMES)) {
        const miss = ['short', 'g', 'sets', 'cards', 'wrapper'].filter(k => !G[k]);
        if (G.fixed ? typeof G.local !== 'function' || !G.fixed.id : typeof G.tier !== 'function') miss.push(G.fixed ? 'local' : 'tier');
        if (!(B.TPL[g] || []).some(t => !t.pick)) miss.push('TPL');
        if (!(B.priceC(g, '') > 0)) miss.push('PRICE');
        const d = document.createElement('div'); d.innerHTML = B.packHTMLFor({game: g, id: 'x', name: 'Test', logo: '', cards: B.OSET.cards});
        if (!d.querySelector('.pbody .pf.g-' + g + ' .pname')) miss.push('wrapper markup');
        out[g] = miss }
      return {order: Object.keys(B.GAMES), miss: out} }''')
    print('games:', r)
    check(r['order'] == ['orig', 'pkmn', 'mtg', 'ygo', 'chaos'] and all(not m for m in r['miss'].values()), r)


async def u_prices(p):
    """priceC: the game's default, a game override, a set override, and a picked pack type's own price."""
    r = await p.evaluate('''() => { const B = window.__bps, P = B.prefs, keep = [P.prices, P.setPrice];
      const col = B.TPL.orig.find(t => t.pick), out = [B.priceC('orig', 'orig:gloam'), B.priceC('orig', 'orig:gloam', col)];
      P.prices = {orig: 2, 'orig-collector': 9.5}; P.setPrice = {'orig:gloam': 1.25};
      out.push(B.priceC('orig', 'orig:gloam'), B.priceC('orig', 'orig:other'), B.priceC('orig', 'orig:gloam', col));
      [P.prices, P.setPrice] = keep; if (!P.prices) delete P.prices; if (!P.setPrice) delete P.setPrice;
      return out }''')
    check(r == [399, 1199, 125, 200, 950], r)


async def u_dev_switches(p):
    """force(): god packs on demand (counted down), a pretend date, a seeded Math.random."""
    r = await p.evaluate('''() => { const B = window.__bps, S = B.OSET;
      B.force({god: 2}); const god = [B.buildPack(S).god, B.buildPack(S).god, !!B.buildPack(S).god, B.DEV.god];
      B.force({date: '2030-05-06'}); const d = B.localDate(); B.force({date: null}); const real = B.localDate();
      B.force({seed: 42}); const a = [Math.random(), Math.random()]; B.force({seed: 42}); const b = [Math.random(), Math.random()];
      return {god, d, real: /^\\d{4}-\\d\\d-\\d\\d$/.test(real) && real !== d, same: a[0] === b[0] && a[1] === b[1] && a[0] !== a[1]} }''')
    check(r == {'god': [True, True, False, 0], 'd': '2030-05-06', 'real': True, 'same': True}, r)
