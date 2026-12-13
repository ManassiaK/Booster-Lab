"""Keyboard and screen readers, long set names."""
from helpers import Ctx, check, reveal_all


async def s_keyboard_a11y(b):
    """P2: zoom keeps focus inside and gives it back; arrow keys move between cards; pulls are announced; long set names fit."""
    async with Ctx(b) as x:
        await x.go(); p = x.p
        await p.click('[data-act=open]'); await p.wait_for_selector('.slot'); await reveal_all(p)
        await p.focus('.slot[data-i="0"]'); await p.keyboard.press('ArrowRight')
        a = await p.evaluate('document.activeElement.dataset.i'); await p.keyboard.press('ArrowDown')
        b_ = await p.evaluate('document.activeElement.dataset.i'); await p.keyboard.press('ArrowUp'); await p.keyboard.press('ArrowLeft')
        c = await p.evaluate('document.activeElement.dataset.i')
        print('arrows:', a, b_, c); check((a, b_, c) == ('1', '5', '0'), (a, b_, c))   # rows of 4
        await p.keyboard.press('Enter'); await p.wait_for_selector('#zoom:not([hidden])')
        # focus moves in on the next frame; GitHub's runners draw frames slowly, so wait for it instead of a fixed 100 ms
        try: await p.wait_for_function('document.querySelector("#zoom").contains(document.activeElement)', timeout=5000)
        except Exception: pass
        inside = await p.evaluate('document.querySelector("#zoom").contains(document.activeElement)')
        n = await p.evaluate('document.querySelectorAll("#zoom button").length')
        for _ in range(n + 1): await p.keyboard.press('Tab')
        still = await p.evaluate('document.querySelector("#zoom").contains(document.activeElement)')
        await p.keyboard.press('Shift+Tab'); still2 = await p.evaluate('document.querySelector("#zoom").contains(document.activeElement)')
        await p.keyboard.press('Escape')
        try: await p.wait_for_function('document.activeElement.matches(".slot")', timeout=5000)
        except Exception: pass
        back = await p.evaluate('document.activeElement.matches(".slot") && document.activeElement.dataset.i')
        print('focus:', inside, still, still2, back); check(inside and still and still2 and back == '0', (inside, still, still2, back))
        try: await p.wait_for_function('document.querySelector("#live").textContent.startsWith("Pack done:")', timeout=5000)   # it is written a moment later
        except Exception: pass
        role = await p.evaluate('[document.querySelector("#live").getAttribute("aria-live"), document.querySelector("#live").textContent]')
        print('live region:', role); check(role[0] == 'polite' and role[1].startswith('Pack done:'), role)
        # binder arrows
        await p.click('[data-tab=binder]'); await p.focus('.bc[data-k]'); await p.keyboard.press('ArrowRight')
        check(await p.evaluate('document.activeElement.matches(".bc[data-k]") && document.activeElement !== document.querySelector(".bc[data-k]")'), 'arrows in the binder')
        # the confirm dialog: focus starts on Cancel and comes back to the button
        await p.click('[data-tab=stats]'); await p.focus('[data-act=resetall]'); await p.keyboard.press('Enter'); await p.wait_for_timeout(150)
        f = await p.evaluate('document.activeElement.dataset.r'); await p.keyboard.press('Escape'); await p.wait_for_timeout(150)
        check(f == '0' and await p.evaluate('document.activeElement.dataset.act') == 'resetall', 'confirm dialog focus')
        # long set names: smaller type, at most 3 lines, inside the wrapper, for every game
        await p.click('[data-tab=open]')
        L = await p.evaluate('''() => { const B = window.__bps, name = 'The Lord of the Rings: Tales of Middle-earth Remastered', out = {};
          for (const g of ['orig', 'pkmn', 'mtg', 'ygo', 'gwent', 'chaos']) { const d = document.createElement('div'); d.style.cssText = 'position:fixed;left:0;top:0;width:240px;height:420px';
            document.body.appendChild(d); d.innerHTML = B.packHTMLFor({game: g, id: 'x', name, logo: '', cards: B.OSET.cards});
            const pf = d.querySelector('.pbody .pf'), n = pf.querySelector('.pname'), a = pf.getBoundingClientRect(), r = n.getBoundingClientRect();
            out[g] = {cls: pf.classList.contains('nm-xl'), fits: r.left >= a.left - 1 && r.right <= a.right + 1 && n.scrollHeight <= n.clientHeight + 2, lines: Math.round(r.height / parseFloat(getComputedStyle(n).lineHeight))}; d.remove() }
          return out }''')
        print('long names:', L)
        check(all(v['cls'] and v['fits'] and v['lines'] <= 3 for k, v in L.items()), L)
        t = await p.evaluate('document.querySelector("#setbtn").title'); check(t == 'Noctara', t)
        return x.errors
