"""Background music: a generated ambient loop, on by default from the first click, its own volume, off in Settings, silent
when muted, and a dip under big pulls."""
from helpers import Ctx, LS, check

async def u_music_render(p):
    """Four seconds of the loop rendered offline: it makes sound (RMS) without clipping (peak), at the default volume (10%)."""
    r = await p.evaluate('''async () => { const B = window.__bps, S = B.S, MU = B.MU, keep = [S.ctx, MU.bus, MU.tone, MU.air, S._nb];
      const c = new OfflineAudioContext(1, 44100 * 4, 44100); S.ctx = c; S._nb = null; MU.bus = null; B.muBus(); MU.bus.gain.value = B.MUSIC.level * B.MUSIC.vol;
      let t = 0.05, half = 60 / B.MUSIC.bpm / 2; for (let i = 0; t < 3.8; i++) { B.muStep(i % 32, t); t += (i % 2 ? 2 - 2 * B.MUSIC.swing : 2 * B.MUSIC.swing) * half }
      const d = (await c.startRendering()).getChannelData(0); let peak = 0, sum = 0; for (const v of d) { peak = Math.max(peak, Math.abs(v)); sum += v * v }
      [S.ctx, MU.bus, MU.tone, MU.air, S._nb] = keep; return {peak: +peak.toFixed(3), rms: +Math.sqrt(sum / d.length).toFixed(4)} }''')
    print('music render:', r)
    check(0.008 < r['peak'] < 0.9 and r['rms'] > 0.002, r)   # at the 10% default


MU = '({on: window.__bps.MU.on, notes: window.__bps.MU.notes, step: window.__bps.MU.step, level: window.__bps.muLevel()})'


async def s_music(b):
    """Silent until the first click (browsers need one), then it plays; Settings turns it off and on and sets its own
    volume (saved); Mute stops it; an Ultra or Secret ducks it."""
    async with Ctx(b) as x:
        await x.go(); p = x.p
        check(not (await p.evaluate(MU))['on'], 'nothing before a click')
        await p.click('#setsbtn'); await p.wait_for_selector('#settings'); await p.wait_for_timeout(1200)
        m = await p.evaluate(MU); print('music after a click:', m)
        check(m['on'] and m['notes'] > 4 and abs(m['level'] - 0.6 * 0.1) < 1e-9, m)   # 10% by default
        check(await p.input_value('[data-mvol]') == '10', 'the slider starts at 10%')
        await x.shot('52_settings_music', el='#settings')
        await p.uncheck('[data-music]'); await p.wait_for_timeout(200)
        check(not (await p.evaluate(MU))['on'] and (await p.evaluate(LS('prefs'))).get('music') is False, 'off in Settings, saved')
        await p.check('[data-music]'); await p.wait_for_timeout(300)
        check((await p.evaluate(MU))['on'] and 'music' not in await p.evaluate(LS('prefs')), 'back on (the default is not saved)')
        await p.fill('[data-mvol]', '80'); await p.dispatch_event('[data-mvol]', 'change'); await p.wait_for_timeout(100)
        m = await p.evaluate(MU)
        check((await p.evaluate(LS('prefs')))['mvol'] == 0.8 and abs(m['level'] - 0.6 * 0.8) < 1e-9, m)
        await p.keyboard.press('Escape')
        await p.click('#mute'); await p.wait_for_timeout(200)
        check(not (await p.evaluate(MU))['on'], 'Mute stops the music')
        await p.click('#mute'); await p.wait_for_timeout(300)
        check((await p.evaluate(MU))['on'], 'unmuting brings it back')
        d = await p.evaluate('''() => { const B = window.__bps; B.emit('card:revealed', null, {t: 3}); const a = B.MU.duckUntil || 0;
          B.emit('card:revealed', null, {t: 6}); return {rare: a, secret: B.MU.duckUntil - performance.now()} }''')
        check(not d['rare'] and 2000 < d['secret'] <= 2600, f'a Secret ducks the music, a Rare does not: {d}')
        return x.errors
