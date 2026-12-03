"""Unit tier: the pure logic, in ONE page load and with no clicking (a few seconds).

Runs every u_<name>(p) in tests/scenarios/<feature>.py, in file order, on one loaded page (Noctara open, the mocks
routed, Math.random seeded). Odds, pack sizes, rarity tiers, saved-data checks and migrations, the html helper, the
hooks, the game descriptors and the dev switches are checked here; check odds and storage changes here first.

Run:  py tests/test_unit.py          all unit checks
      py tests/test_unit.py odds     only those whose name contains a word
Pass: every check PASS (one fails on an exception, or a page error or console warning while it ran).
"""
import asyncio, sys, time
from playwright.async_api import async_playwright
from helpers import Ctx, launch, load_scenarios, _where


async def main(words):
    _, units, _ = load_scenarios()
    if words: units = {n: f for n, f in units.items() if any(w in n[2:] for w in words)}
    if not units:
        print('0 of 0 unit checks passed (none match)'); return 0
    bad = []
    async with async_playwright() as pw:
        b = await launch(pw)
        async with Ctx(b) as x:
            await x.go()
            for n, fn in units.items():
                t0, seen = time.time(), len(x.errors)
                try:
                    await fn(x.p); errs = x.errors[seen:]
                except Exception as e:
                    errs = [f'{_where(e)}  {type(e).__name__}: {str(e)[:600]}']
                if errs: bad.append(n[2:])
                print(f'{"FAIL" if errs else "PASS"}  {n[2:]}  ({time.time() - t0:.1f}s)' + ('\n      ' + '\n      '.join(errs[:6]) if errs else ''), flush=True)
        await b.close()
    print(f'\n{len(units) - len(bad)} of {len(units)} unit checks passed' + (f'; failed: {", ".join(bad)}' if bad else ''))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(asyncio.run(main(sys.argv[1:])))
