"""Set completion milestones (25/50/75/100%, after the cards are shown) and the master set (every foil-able card as a foil)."""
from helpers import Ctx, WATCH_TOASTS, check, text


async def u_milestones(p):
    """msOf finds the highest milestone reached; foilTiers follows the foil slots and god packs; masterOf counts foils."""
    r = await p.evaluate('''() => { const B = window.__bps, O = B.OSET, ft = s => [...B.foilTiers(s)].sort().join('');
      const ygo = Object.assign(%s, {game: 'ygo'}), fo = {}; O.cards.slice(0, 30).forEach(c => fo[c.k] = 1);
      return {ms: [B.msOf(37, 150), B.msOf(38, 150), B.msOf(75, 150), B.msOf(149, 150), B.msOf(150, 150), B.msOf(0, 0)],
        orig: ft(O), ygo: ft(ygo), n: B.masterOf(O, 'x', {}).n, uncommons: O.cards.filter(c => c.tier > 1).length,
        got: B.masterOf(O, 'x', fo).got, want: O.cards.slice(0, 30).filter(c => c.tier > 1).length} }''' %
        __import__('helpers').fake_set(tiers={1: 40, 3: 20, 4: 10, 5: 6, 6: 4}))
    check(r['ms'] == [0, 25, 50, 75, 100, 0], r)
    check(r['orig'] == '23456' and r['ygo'] == '456', r)   # Noctara never has a foil Common; a Yu-Gi-Oh! booster only foils Super and up
    check(r['n'] == r['uncommons'] and r['got'] == r['want'], r)


async def s_milestones(b):
    """The 12-card dev set: a pack's milestone (only the highest it crossed) celebrates after its reveal, never before;
    the pack that completes the set says "complete!"; the Binder then shows the gold Complete mark and the master set line."""
    async with Ctx(b) as x:
        await x.go(); p = x.p
        await p.evaluate(WATCH_TOASTS)
        await p.evaluate('location.hash = "#dev"'); await p.wait_for_selector('#devpanel')
        await p.click('[data-act=devset][data-val=small]'); await p.wait_for_function('window.__bps.st.set.id === "dev-small"')
        async def pack(first):
            if not first: await p.click('[data-act=another]')
            await p.click('[data-act=open]'); await p.wait_for_selector('.slot'); await p.wait_for_timeout(300)
            if first: check(not await p.evaluate('window.toasts.length'), 'nothing before the cards are shown')
            await p.evaluate('window.__bps.revealAll()')
            await p.wait_for_selector('#summary .sum'); await p.wait_for_timeout(1500)
        await pack(True)
        first = await p.evaluate('window.toasts'); print('first pack:', first)
        check(len(first) == 1 and '% collected' in first[0], first)   # only the highest milestone the pack crossed
        # own everything but one Common: every pack of this set holds both Commons, so the next one completes it
        await p.evaluate('''() => { const B = window.__bps, set = B.st.set, col = B.setCol(set), c1 = set.cards.filter(c => c.tier === 1)[1];
          for (const c of set.cards) if (c !== c1) col[c.k] = col[c.k] || 1; delete col[c1.k] }''')
        await pack(False)
        await p.wait_for_function('window.toasts.some(t => t.includes("complete!"))', timeout=20000)   # queued toasts play one after another
        toasts = await p.evaluate('window.toasts'); print('toasts:', toasts)
        check(any('Test: small set complete!' in t for t in toasts), toasts)
        await x.shot('47_milestone', el='#ctoast')
        await p.click('[data-tab=binder]')
        head = await text(p, '.bt'); print('binder head:', ascii(head))
        check('Complete' in head and 'Master set:' in head, head)
        return x.errors


async def u_own_tones(p):
    """Achievements and the 25/50/75% milestones have their own simple tones, not the Epic chime (owner, 2026-12-03)."""
    r = await p.evaluate('''() => { const S = window.__bps.S, keep = [S.ok, S.tone, S.noise, S.ctx], out = {};
      S.ok = () => true; S.ctx = {currentTime: 0}; S.noise = () => {};
      for (const [k, f] of [['ach', () => S.ding('ach')], ['ms', () => S.ding('ms')], ['epic', () => S.chime(4)]]) {
        const L = []; S.tone = (t, hz) => L.push(Math.round(hz)); f(); out[k] = L.join(' ') }
      [S.ok, S.tone, S.noise, S.ctx] = keep; return out }''')
    print('tones:', r)
    check(len({r['ach'], r['ms'], r['epic']}) == 3 and r['ach'] == '784 1047' and r['ms'] == '880 1760', r)
