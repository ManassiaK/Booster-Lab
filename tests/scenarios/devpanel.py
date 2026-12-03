"""The hidden dev panel (#dev): god pack on demand, wallet, pretend date, seed, test sets."""
from helpers import Ctx, LS, check, days_from_today

KEYS = '[...document.querySelectorAll(".slot")].map(s => s.dataset.k)'


async def s_dev_panel(b):
    """Hidden without #dev; with it, each control drives its dev switch, and the test sets load and open."""
    async with Ctx(b) as x:
        await x.go(); p = x.p
        check(await p.locator('#devpanel').count() == 0, 'no dev panel without #dev')
        await p.evaluate('location.hash = "#dev"'); await p.wait_for_selector('#devpanel')
        await x.shot('38_dev_panel', el='#devpanel')
        # a god pack next
        await p.click('[data-act=devgod]'); await p.click('[data-act=devgod]')
        check('2 queued' in await p.inner_text('#devpanel'), await p.inner_text('#devpanel'))
        await p.click('[data-act=open]'); await p.wait_for_selector('.godban', timeout=4000)
        check('1 queued' in await p.inner_text('#devpanel') and await p.evaluate('window.__bps.st.pack.god'), 'the god pack was used')
        await p.click('[data-act=another]'); await p.wait_for_selector('#pack')
        # wallet: set $1.00 (opening is blocked), then a day later the allowance arrives, then back to the real date
        i = p.locator('[data-dev=wallet]'); await i.fill('1'); await i.dispatch_event('change'); await p.wait_for_timeout(100)
        w = (await p.evaluate(LS('prefs')))['wallet']
        check(w['bal'] == 100 and await p.evaluate('document.querySelector("[data-act=open]").disabled'), w)
        await p.click('[data-act=devday]')
        t = await p.inner_text('#devpanel')
        check(days_from_today(1) + ' (pretend)' in t and (await p.evaluate(LS('prefs')))['wallet']['bal'] == 100 + w['daily'], t)
        await p.click('[data-act=devrealdate]'); check(days_from_today(0) in await p.inner_text('#devpanel'), 'real date again')
        await p.click('[data-act=devwalletoff]'); check('wallet' not in await p.evaluate(LS('prefs')), 'wallet off')
        # seed: the same seed gives the same pack
        packs = []
        for _ in range(2):
            s = p.locator('[data-dev=seed]'); await s.fill('7'); await s.dispatch_event('change')
            await p.click('[data-act=open]'); await p.wait_for_selector('.slot'); packs.append(await p.evaluate(KEYS))
            await p.click('[data-act=another]'); await p.wait_for_selector('#pack')
        check(packs[0] == packs[1] and len(packs[0]) == 10 and 'packs repeat' in await p.inner_text('#devpanel'), packs)
        # test sets: small (2 cards per tier) and hits only; their pulls count in their own set
        await p.click('[data-act=devset][data-val=small]'); await p.wait_for_function('window.__bps.st.set.id === "dev-small"')
        await p.click('[data-act=open]'); await p.wait_for_selector('.slot')
        sm = await p.evaluate('({n: window.__bps.st.set.cards.length, name: window.__bps.st.set.name, pack: window.__bps.st.pack.length, '
                              'uniq: new Set(window.__bps.st.pack.map(e => e.c.k)).size})')
        # only 2 Commons for 5 Common slots: the tier runs out, so cards repeat (as buildPack allows)
        check(sm['n'] == 12 and sm['name'] == 'Test: small set' and sm['pack'] == 10 and sm['uniq'] < 10, sm)
        check('orig:dev-small' in await p.evaluate(LS('col')), 'the test set keeps its own collection')
        await p.click('[data-act=another]'); await p.click('[data-act=devset][data-val=hits]')
        await p.wait_for_function('window.__bps.st.set.id === "dev-hits"'); await p.click('[data-act=open]'); await p.wait_for_selector('.slot')
        check(await p.evaluate('window.__bps.st.pack.every(e => e.t >= 4)'), 'hits only')
        await p.click('[data-act=another]'); await p.click('[data-act=devback]')
        await p.wait_for_function('window.__bps.st.set.id === "gloam"')
        # close: the panel goes, and so does #dev
        await p.click('[data-act=devclose]'); await p.wait_for_timeout(100)
        check(await p.locator('#devpanel').count() == 0 and await p.evaluate('location.hash') == '', 'closed')
        return x.errors
