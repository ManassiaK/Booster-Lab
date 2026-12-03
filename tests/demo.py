"""Records a ~80 s guided tour of Booster Lab as an MP4, to share. Uses the REAL card sources for the Pokémon part.
Needs imageio-ffmpeg (pip install imageio-ffmpeg; owner-approved 2026-12-03).

    py tests/demo.py                 record demo/booster-lab-demo.mp4
    py tests/demo.py --short         a 20 s version, demo/booster-lab-demo-20s.mp4 (Open 10 at Fast, waits cut out)
    py tests/demo.py --seed 7        a specific seed (skips the search for exciting pulls)

The recording adds a visible mouse pointer and short captions (in the video only; the app is untouched).
The browser's frames are streamed into ffmpeg at a steady 30 fps (Chrome screencast). The sound is the app's own: its
Web Audio output (S.master) is also recorded in the page, then mixed in, lined up by the page clock.
"""
import asyncio, base64, subprocess, sys, time
import imageio_ffmpeg
from pathlib import Path
from playwright.async_api import async_playwright
from helpers import PAGE, SEED_JS

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'demo'; OUT.mkdir(exist_ok=True)
W, H, FPS = 1280, 720, 30

# a drawn pointer (videos don't show the real one), a press ring, and a caption bar
OVERLAY = """addEventListener('DOMContentLoaded', () => {
  const st = document.createElement('style'); st.textContent = `
    #demo-cur{position:fixed;left:0;top:0;width:22px;height:22px;z-index:2147483647;pointer-events:none;transform:translate(-100px,-100px);filter:drop-shadow(0 2px 3px rgba(0,0,0,.6))}
    #demo-ring{position:fixed;left:0;top:0;width:34px;height:34px;margin:-17px 0 0 -17px;border:3px solid rgba(255,255,255,.85);border-radius:50%;z-index:2147483646;pointer-events:none;opacity:0;transition:opacity .15s,transform .15s}
    #demo-ring.on{opacity:1}
    #demo-cap{position:fixed;left:50%;bottom:22px;transform:translateX(-50%) translateY(10px);z-index:2147483645;pointer-events:none;opacity:0;transition:opacity .35s,transform .35s;
      background:rgba(10,14,24,.82);color:#fff;font:600 19px/1.3 Sora,system-ui,sans-serif;padding:10px 20px;border-radius:999px;border:1px solid rgba(255,255,255,.18);white-space:nowrap}
    #demo-cap.on{opacity:1;transform:translateX(-50%)}`;
  document.head.append(st);
  const cur = document.createElement('div'); cur.id = 'demo-cur';
  cur.innerHTML = '<svg viewBox="0 0 22 22" width="22" height="22"><path d="M2 1 L2 18 L6.5 13.8 L9.6 20.5 L12.6 19.2 L9.6 12.6 L15.5 12.6 Z" fill="#fff" stroke="#111" stroke-width="1.4" stroke-linejoin="round"/></svg>';
  const ring = document.createElement('div'); ring.id = 'demo-ring';
  const cap = document.createElement('div'); cap.id = 'demo-cap';
  document.body.append(cur, ring, cap);
  addEventListener('mousemove', e => { cur.style.transform = `translate(${e.clientX - 2}px,${e.clientY - 1}px)`; ring.style.left = e.clientX + 'px'; ring.style.top = e.clientY + 'px'; }, true);
  addEventListener('mousedown', () => ring.classList.add('on'), true);
  addEventListener('mouseup', () => ring.classList.remove('on'), true);
  window.__cap = t => { if (t) { cap.textContent = t; cap.classList.add('on'); } else cap.classList.remove('on'); };
});"""


class Recorder:
    """Chrome sends a JPEG whenever the page changes; a steady clock writes the latest one to ffmpeg 30 times a second."""
    def __init__(self, page, ctx, dest):
        self.page, self.ctx, self.dest, self.frame, self.n, self.paused = page, ctx, dest, None, 0, False
        self.silent, self.audio = dest.with_suffix('.video.mp4'), dest.with_suffix('.audio.webm')
    async def start(self):
        # the app's sound: everything it plays goes through S.master; a copy goes to a MediaRecorder
        await self.page.evaluate("""async () => { const S = window.__bps.S; S.init(); await S.ctx.resume();
          const md = S.ctx.createMediaStreamDestination(); S.master.connect(md);
          const mr = new MediaRecorder(md.stream, {mimeType: 'audio/webm;codecs=opus', audioBitsPerSecond: 192000}), chunks = [];
          mr.ondataavailable = e => chunks.push(e.data); window.__arec = {mr, chunks}; mr.start(); window.__aT0 = performance.now() }""")
        self.ff = await asyncio.create_subprocess_exec(imageio_ffmpeg.get_ffmpeg_exe(), '-y', '-loglevel', 'error',
            '-f', 'image2pipe', '-framerate', str(FPS), '-c:v', 'mjpeg', '-i', '-',
            '-vf', f'scale={W}:{H}:flags=lanczos:out_range=tv,format=yuv420p', '-color_range', 'tv', '-c:v', 'libx264', '-preset', 'slow', '-crf', '20',
            str(self.silent), stdin=asyncio.subprocess.PIPE)
        self.cdp = await self.ctx.new_cdp_session(self.page)
        self.cdp.on('Page.screencastFrame', self.on_frame)
        await self.cdp.send('Page.startScreencast', {'format': 'jpeg', 'quality': 92, 'maxWidth': W, 'maxHeight': H, 'everyNthFrame': 1})
        while self.frame is None: await asyncio.sleep(.02)
        self.task = asyncio.create_task(self.pump())
    def on_frame(self, e):
        self.frame = base64.b64decode(e['data'])
        asyncio.create_task(self.cdp.send('Page.screencastFrameAck', {'sessionId': e['sessionId']}))
    async def pump(self):
        self.vT0 = await self.page.evaluate('performance.now()')   # the page time of the first video frame
        self.t0 = time.perf_counter()
        while True:
            if self.paused: await asyncio.sleep(.005); continue
            self.ff.stdin.write(self.frame); self.n += 1
            await self.ff.stdin.drain()
            await asyncio.sleep(max(0, self.t0 + self.n / FPS - time.perf_counter()))
    async def pause(self):
        """Stops picture and sound together (a jump cut over a wait)."""
        self.paused = True; await self.page.evaluate('window.__arec.mr.pause()')
    async def resume(self):
        await self.page.evaluate('window.__arec.mr.resume()')
        self.t0 = time.perf_counter() - self.n / FPS; self.paused = False
    async def stop(self):
        self.task.cancel()
        await self.cdp.send('Page.stopScreencast'); self.ff.stdin.close(); await self.ff.wait()
        a = await self.page.evaluate("""() => new Promise(ok => { const {mr, chunks} = window.__arec;
          mr.onstop = () => { const f = new FileReader(); f.onload = () => ok({b64: f.result.split(',')[1], t0: window.__aT0}); f.readAsDataURL(new Blob(chunks)) }; mr.stop() })""")
        self.audio.write_bytes(base64.b64decode(a['b64']))
        skip = max(0, (self.vT0 - a['t0']) / 1000)   # the audio began first: drop the part before the first frame
        subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-y', '-loglevel', 'error', '-i', str(self.silent), '-ss', f'{skip:.3f}', '-i', str(self.audio),
            '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', 'aresample=48000,volume=9dB,alimiter=limit=0.9', '-c:a', 'aac', '-b:a', '192k',
            '-shortest', '-movflags', '+faststart', str(self.dest)], check=True)
        self.silent.unlink(); self.audio.unlink()
        return self.n / FPS


class Tour:
    def __init__(self, p, dry=False):
        self.p, self.dry, self.x, self.y = p, dry, W / 2, H / 2
    async def wait(self, ms):
        await self.p.wait_for_timeout(ms // 8 if self.dry else ms)
    async def cap(self, text):
        await self.p.evaluate('t => window.__cap && window.__cap(t)', text)
    async def glide(self, x, y, ms=600):
        """Moves the pointer smoothly, like a hand."""
        n = max(4, ms // 25)
        for i in range(1, n + 1):
            k = i / n; k = k * k * (3 - 2 * k)
            await self.p.mouse.move(self.x + (x - self.x) * k, self.y + (y - self.y) * k)
            if not self.dry: await self.p.wait_for_timeout(ms / n)
        self.x, self.y = x, y
    async def box(self, sel, fx=.5, fy=.5):
        el = self.p.locator(sel).first; b = await el.bounding_box()
        if b['y'] < 0 or b['y'] + b['height'] > H:   # off screen: scroll it into view smoothly, as a person would
            await el.evaluate('e => e.scrollIntoView({block: "center", behavior: "smooth"})'); await self.p.wait_for_timeout(700)
            b = await el.bounding_box()
        return b['x'] + b['width'] * fx, b['y'] + b['height'] * fy
    async def click(self, sel, fx=.5, fy=.5, ms=600):
        await self.glide(*(await self.box(sel, fx, fy)), ms)
        await self.p.mouse.down(); await self.wait(90); await self.p.mouse.up()
    async def drag_over(self, points, ms_each=110):
        await self.glide(*points[0], 500); await self.p.mouse.down()
        for pt in points[1:]: await self.glide(*pt, ms_each)
        await self.p.mouse.up()
    async def settle(self):
        """Waits until the dealt cards stop moving (their positions are measured next)."""
        await self.p.wait_for_function('[...document.querySelectorAll(".slot")].length && document.getAnimations().every(a => !a.effect || !a.effect.target || !a.effect.target.closest || !a.effect.target.closest(".slot") || a.playState !== "running" || a.effect.getTiming().iterations === Infinity)', timeout=8000)
    async def flip_all(self, ms_each=110):
        """Drags across both rows, then clicks any card the drag missed."""
        await self.settle()
        # the page may scroll so both rows fit: wait for it to stop, then aim at the visible part of each card
        await self.p.wait_for_function("""() => { const y = scrollY, t = performance.now(), w = window.__sy || (window.__sy = {y, t});
          if (w.y !== y) { w.y = y; w.t = t } return t - w.t > 250 }""", polling=50, timeout=5000)
        await self.p.evaluate('delete window.__sy')
        c = []
        for i in range(10):
            b = await self.p.locator(f'.slot >> nth={i}').bounding_box()
            top, bot = max(b['y'], 8), min(b['y'] + b['height'], H - 8)
            c.append((b['x'] + b['width'] / 2, top + (bot - top) * .45))
        await self.drag_over(c[:5] + c[5:][::-1], ms_each)
        for i in range(10):
            if await self.p.locator(f'.slot >> nth={i}').get_attribute('data-state') == 'down':
                await self.click(f'.slot >> nth={i}', ms=350)
        await self.p.wait_for_selector('.sum', timeout=25000)
    async def scroll(self, dy, ms=1200):
        n = 24
        for _ in range(n):
            await self.p.mouse.wheel(0, dy / n)
            if not self.dry: await self.p.wait_for_timeout(ms / n)


async def gloamreach(t):
    """Single pack + Open 10 on the original set. Returns the best tiers pulled (to pick an exciting seed)."""
    p = t.p
    await p.wait_for_selector('#pack'); await t.wait(800)
    await t.cap('Booster Lab: a booster pack opening simulator'); await t.wait(1800)
    await t.cap('Hover a pack: it tilts toward you')
    for fx, fy in [(.75, .3), (.25, .35), (.7, .7), (.4, .25)]:
        await t.glide(*(await t.box('#pack', fx, fy)), 650)
    await t.cap('Click to tear it open'); await t.wait(500)
    await t.click('#pack', .5, .45, 300); await p.wait_for_selector('.slot', timeout=5000); await t.wait(1700)
    await t.cap('Drag across the cards to flip them')
    await t.flip_all(); await t.wait(1200)
    single = await p.evaluate('Math.max(...window.__bps.st.pack.map(e => e.t))')
    await t.cap('Rarer cards glow, shimmer and build suspense')
    best = await p.evaluate('(() => { const s = [...document.querySelectorAll(".slot")]; let b = 0; s.forEach((x, i) => { if (+x.className.match(/\\bt(\\d)/)[1] >= +s[b].className.match(/\\bt(\\d)/)[1]) b = i }); return b })()')
    await t.glide(*(await t.box(f'.slot >> nth={best}', .7, .3)), 700); await t.wait(1200)
    await t.cap('Click any card for a closer look')
    await t.click(f'.slot >> nth={best}', .5, .5, 300); await p.wait_for_selector('#zoom:not([hidden])'); await t.wait(600)
    zb = await p.locator('#zoom .zface, #zoom .zcard, #zoom img').first.bounding_box() if not t.dry else None
    if zb:
        for fx, fy in [(.8, .2), (.2, .3), (.7, .8), (.5, .5)]:
            await t.glide(zb['x'] + zb['width'] * fx, zb['y'] + zb['height'] * fy, 500)
    await p.keyboard.press('Escape'); await t.wait(400)
    await t.cap('Or open 10 packs at once'); await t.wait(400)
    await t.click('[data-act=open10]', ms=700)
    await t.glide(W * .5, H * .2, 900); await t.wait(1500)
    await t.cap('All ten tear, then they reveal pack by pack'); await t.wait(5500)
    await t.cap(''); await p.wait_for_function('window.__bps.st.bulkDone', timeout=60000)
    await p.evaluate('scrollTo({top: 0, behavior: "smooth"})')
    await t.cap('The finale: your top three pulls on a podium'); await t.wait(3800)
    o10 = await p.evaluate('Math.max(...window.__bps.st.bulk.flat().map(e => e.t))')
    return single, o10


async def rest(t):
    p = t.p
    await t.cap('Every card goes into your Binder')
    await t.click('[data-tab=binder]', ms=700); await t.wait(900); await t.glide(W * .5, H * .6, 400)
    await t.scroll(900, 1800); await t.wait(500)
    await t.cap('Stats: your luck vs the real odds, money "spent", fun facts')
    await t.click('[data-tab=stats]', ms=700); await t.wait(1000); await t.glide(W * .5, H * .6, 400)
    await t.scroll(1300, 3000); await t.wait(900); await t.scroll(-2600, 900)
    await t.cap('Real card games too: Pokémon, Magic and Yu-Gi-Oh!')
    await t.click('[data-tab=open]', ms=600); await t.wait(300)
    await t.click('.gchip[data-g=pkmn]', ms=700)
    await p.wait_for_function('window.__bps.st.set && window.__bps.st.set.game === "pkmn" && !window.__bps.st.loading && document.querySelector("#pack")', timeout=90000)
    await t.wait(1500)
    await t.cap('Real sets and card art, loaded live')
    for fx, fy in [(.7, .3), (.3, .6)]:
        await t.glide(*(await t.box('#pack', fx, fy)), 600)
    await t.click('#pack', .5, .45, 300); await p.wait_for_selector('.slot', timeout=8000); await t.wait(1800)
    await t.cap(''); await t.flip_all(); await t.wait(1500)
    await t.glide(*(await t.box('.slot >> nth=9', .7, .3)), 700); await t.wait(1200)
    await t.click('.slot >> nth=9', ms=300); await p.wait_for_selector('#zoom:not([hidden])'); await t.wait(2200)
    await p.keyboard.press('Escape'); await t.wait(500)
    await t.cap('Booster Lab: one file, opens in your browser'); await t.wait(2600)


async def short(t, rec=None):
    """The 20-second version: one pack, a zoom, Open 10 (Fast) to the podium, then a live Pokémon pack. Waits are cut."""
    p = t.p
    async def cut(wait):
        if rec: await rec.pause()
        await wait()
        if rec: await rec.resume()
    await p.wait_for_selector('#pack')
    await t.cap('Booster Lab: open booster packs in your browser')
    for fx, fy in [(.75, .3), (.3, .55)]:
        await t.glide(*(await t.box('#pack', fx, fy)), 380)
    await t.click('#pack', .5, .45, 250); await p.wait_for_selector('.slot', timeout=5000)
    await t.cap('Drag to flip. Rare cards build suspense')
    await t.flip_all(80); await t.wait(400)
    single = await p.evaluate('Math.max(...window.__bps.st.pack.map(e => e.t))')
    best = await p.evaluate('window.__bps.st.pack.reduce((b, e, i, a) => e.t >= a[b].t ? i : b, 0)')
    await t.click(f'.slot >> nth={best}', ms=450); await p.wait_for_selector('#zoom:not([hidden])'); await t.wait(700)
    await p.keyboard.press('Escape'); await t.wait(150)
    await t.cap('Open 10 packs at once')
    await t.click('[data-act=open10]', ms=450); await t.glide(W * .5, H * .15, 400); await t.wait(2200)
    async def podium():
        await p.wait_for_function('window.__bps.st.bulkDone', timeout=60000)
        await p.evaluate('scrollTo(0, 0)'); await p.wait_for_timeout(250)
    await cut(podium)
    await t.cap('Your best pulls take the podium'); await t.wait(1300)
    o10 = await p.evaluate('Math.max(...window.__bps.st.bulk.flat().map(e => e.t))')
    await t.cap('Plus real Pokémon, Magic and Yu-Gi-Oh! sets')
    await t.click('.gchip[data-g=pkmn]', ms=350)
    async def loaded():
        await p.wait_for_function('window.__bps.st.set && window.__bps.st.set.game === "pkmn" && !window.__bps.st.loading && document.querySelector("#pack")', timeout=90000)
        await p.wait_for_timeout(300)
    await cut(loaded)
    await t.click('#pack', .5, .45, 250); await p.wait_for_selector('.slot', timeout=8000)
    await t.flip_all(80)
    await t.cap('Booster Lab'); await t.wait(800)
    return single, o10


async def context(b, seed, o10='normal'):
    opts = dict(viewport={'width': W, 'height': H}, device_scale_factor=1)
    c = await b.new_context(**opts)
    await c.add_init_script(SEED_JS % seed); await c.add_init_script(OVERLAY)
    await c.add_init_script('localStorage.setItem("bps.prefs", JSON.stringify({muted: false, game: "orig", o10: "%s"}))' % o10)
    return c


async def launch(pw):
    """Chrome that may play sound without a click first (the recorder starts the audio before the tour does)."""
    args = ['--autoplay-policy=no-user-gesture-required']
    try: return await pw.chromium.launch(channel='chrome', args=args)
    except Exception: return await pw.chromium.launch(args=args)


async def main(args):
    seed = int(args[args.index('--seed') + 1]) if '--seed' in args else None
    sh = '--short' in args; o10 = 'fast' if sh else 'normal'
    first = (lambda t: short(t)) if sh else gloamreach
    async with async_playwright() as pw:
        b = await launch(pw)
        if seed is None:   # find a seed whose Gloamreach pulls are exciting: an Ultra+ in the single pack, a Secret in Open 10
            for s in range(1, 40):
                c = await context(b, s, o10); p = await c.new_page(); await p.goto(PAGE)
                try: single, best10 = await first(Tour(p, dry=True))
                except Exception as e: print(f'seed {s}: dry run failed ({str(e)[:80]})'); await c.close(); continue
                await c.close()
                print(f'seed {s}: single pack best tier {single}, Open 10 best tier {best10}')
                if single >= 5 and best10 >= 6: seed = s; break
            seed = seed or 1
        print('recording with seed', seed)
        c = await context(b, seed, o10); p = await c.new_page()
        errors = []; p.on('pageerror', lambda e: errors.append(str(e)))
        await p.goto(PAGE); await p.wait_for_selector('#pack')
        dest = OUT / ('booster-lab-demo-20s.mp4' if sh else 'booster-lab-demo.mp4'); rec = Recorder(p, c, dest); await rec.start()
        t = Tour(p)
        if sh: print('pulls:', await short(t, rec))
        else: print('pulls:', await gloamreach(t)); await rest(t)
        secs = await rec.stop(); await c.close(); await b.close()
    print('saved', dest, f'({dest.stat().st_size // 1024} KB, {secs:.0f} s)')
    if errors: print('page errors:', errors)


if __name__ == '__main__':
    asyncio.run(main(sys.argv[1:]))
