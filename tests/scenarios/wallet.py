"""The play-money wallet."""
from helpers import Ctx, LS, check, days_from_today


async def s_wallet(b):
    """Play-money wallet: off by default; start, pay per pack, daily allowance, too little money blocks opening, top up, turn off."""
    async with Ctx(b) as x:
        await x.go(); p = x.p
        check(await p.locator('.wallet').count() == 0, 'no wallet until it is turned on')
        await p.click('[data-tab=stats]'); await p.evaluate('document.querySelector("details.wallet").open = true')
        await p.click('[data-act=walleton]'); await p.wait_for_timeout(100)
        w = (await p.evaluate(LS('prefs')))['wallet']; check(w['bal'] == 5000 and w['daily'] == 1000 and w['last'], w)
        await x.shot('36_wallet_stats', el='#money')
        await p.click('[data-tab=open]'); await p.wait_for_selector('.wallet')
        check('$50.00' in await p.inner_text('.wallet') and '12 packs left' in await p.inner_text('.wallet'), await p.inner_text('.wallet'))
        await p.click('[data-act=open]'); await p.wait_for_selector('.slot')
        check((await p.evaluate(LS('prefs')))['wallet']['bal'] == 5000 - 399, 'a pack costs its price')
        # 3 days later (the date dev switch, set before the page loads): +$30
        await x.force({'date': days_from_today(3)}, reload=True)
        check((await p.evaluate(LS('prefs')))['wallet']['bal'] == 5000 - 399 + 3000, 'three days of allowance')
        # nearly empty (the wallet dev switch): the buttons are disabled and the pack can't be torn
        await x.force({'wallet': 300}); await p.wait_for_selector('#pack')
        d = await p.evaluate('({open: document.querySelector("[data-act=open]").disabled, ten: document.querySelector("[data-act=open10]").disabled, cls: document.querySelector(".wallet").className})')
        check(d == {'open': True, 'ten': True, 'cls': 'wallet empty'}, d)
        n0 = (await p.evaluate(LS('stats')))['packs']; await p.evaluate('document.querySelector("#pack").click()'); await p.wait_for_selector('#ctoast.show.warn', timeout=2000)
        check('Not enough play money' in await p.inner_text('#ctoast') and (await p.evaluate(LS('stats')))['packs'] == n0 and await p.locator('#pack').count() == 1, 'blocked without money')
        await x.shot('37_wallet_empty')
        await p.click('[data-tab=stats]'); await p.evaluate('document.querySelector("details.wallet").open = true')
        i = p.locator('[data-wallet=daily]'); await i.fill('5'); await i.dispatch_event('change')
        await p.click('[data-act=walletadd]'); w = (await p.evaluate(LS('prefs')))['wallet']
        check(w['bal'] == 2300 and w['daily'] == 500, w)
        await p.click('[data-act=walletoff]'); check('wallet' not in await p.evaluate(LS('prefs')), 'turned off')
        await p.click('[data-tab=open]'); check(not await p.evaluate('document.querySelector("[data-act=open]").disabled'), 'opening works again')
        return x.errors
