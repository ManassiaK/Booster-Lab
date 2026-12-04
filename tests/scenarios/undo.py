"""Undo for Reset this set and Reset everything (a toast with an Undo button for 15 seconds)."""
from helpers import Ctx, LS, SEED_STATS, check


async def reset(p, which):
    await p.click('[data-tab=stats]')
    if which == 'resetset' and not await p.locator('.setr[open]').count(): await p.click('.setr summary')   # in the set's row
    await p.click(f'[data-act={which}]')
    await p.click('#confirm [data-r="1"]'); await p.wait_for_selector('#ctoast.undo.show [data-act=undo]')


async def s_undo_reset(b):
    """Undo brings back a reset set; U undoes Reset everything; opening a pack after a reset ends the chance to undo."""
    async with Ctx(b) as x:
        await x.go(SEED_STATS); p = x.p
        await reset(p, 'resetset')
        check('orig:gloam' not in await p.evaluate(LS('col')), 'the set was reset')
        check('Noctara was reset' in await p.inner_text('#ctoast'), 'the toast names it')
        await x.shot('44_undo_toast', el='#ctoast')
        await p.click('#ctoast [data-act=undo]')
        col, stats = await p.evaluate(LS('col')), await p.evaluate(LS('stats'))
        check(col.get('orig:gloam') == {'o1': 2, 'o2': 1, 'o3': 1} and stats['packs'] == 20 and stats['sets']['orig:gloam']['luck']['n'] == 8,
              (col, stats['packs']))
        check('Restored' in await p.inner_text('#ctoast'), 'Restored toast')
        check('in 8 packs' in await p.inner_text('#luck'), 'Stats redrawn with the restored data')
        await reset(p, 'resetall')
        check(await p.evaluate(LS('col')) == {} and (await p.evaluate(LS('stats')))['packs'] == 0, 'everything reset')
        await p.evaluate('document.activeElement && document.activeElement.blur()')
        await p.keyboard.press('u')
        check((await p.evaluate(LS('stats')))['packs'] == 20, 'U: undo')
        await reset(p, 'resetall')
        await p.click('[data-tab=open]'); await p.click('[data-act=open]'); await p.wait_for_selector('.slot')
        await p.wait_for_function('!document.querySelector("#ctoast.undo.show")')
        await p.keyboard.press('u')
        check((await p.evaluate(LS('stats')))['packs'] == 1, 'a pack after the reset: no undo')
        return x.errors
