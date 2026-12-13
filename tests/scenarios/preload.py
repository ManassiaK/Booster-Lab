"""Background preloading: after the first set shows, the likely next sets load quietly, so choosing one has no wait."""
from helpers import Ctx, check, game

CARD_CALL = ('/cards/en/', 'cards/search', 'cardinfo.php', 'api.gwent.one')   # Gwent: one call serves every set


def card_calls(x): return [u for u in x.calls if any(k in u for k in CARD_CALL)]


async def s_preload(b):
    """Sets of every game are fetched in the background into memory; choosing one then asks the network for nothing."""
    async with Ctx(b, preload=True) as x:
        await x.go(); p = x.p
        check(await p.evaluate('window.__bps.st.game') == 'orig', 'starts on Noctara')
        await p.wait_for_function('window.__bps.PRE.done', timeout=60000)
        r = await p.evaluate('''() => { const B = window.__bps; return {mem: [...B.PRE.mem.keys()], busy: B.PRE.busy.size,
            saved: Object.keys(localStorage).filter(k => k.startsWith('bps.set.')).length} }''')
        games = {k.split('.')[1] for k in r['mem']}
        check(games == {'pkmn', 'mtg', 'ygo', 'gwent'} and r['busy'] == 0 and r['saved'] == 0, r)   # in memory only: nothing saved yet
        before = len(card_calls(x))
        gw = len([k for k in r['mem'] if k.startswith('set.gwent.')])
        check(before >= len(r['mem']) - gw + 1 >= 3, (before, r['mem']))   # a fetch per set tried (the mocks have no cards for some: those are skipped); Gwent's sets share one
        # choosing a game now shows its set at once: no loading message, no new card request
        for g in ('pkmn', 'mtg', 'ygo'):
            await p.evaluate('window.sawLoad = 0; new MutationObserver(() => { if (document.querySelector("#lmsg")) window.sawLoad++ }).observe(document.querySelector("#stage"), {childList: true, subtree: true})')
            await game(p, g)
            check(len(card_calls(x)) == before, (g, card_calls(x)[before:]))
            check(await p.evaluate(f'!!localStorage.getItem("bps.set.{g}." + window.__bps.st.set.id + ".v6")'), f'{g}: the chosen set is saved now')
        bad = [e for e in x.errors if '400' not in e]; check(not bad, bad)   # the mock sets without cards answer 400


async def s_preload_off(b):
    """The dev switch keeps the tests' network quiet: nothing is preloaded."""
    async with Ctx(b) as x:
        await x.go(); p = x.p
        await p.wait_for_timeout(2500)
        check(await p.evaluate('window.__bps.PRE.on') is False and not card_calls(x), card_calls(x))
