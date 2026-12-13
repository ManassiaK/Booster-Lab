"""One command for every test. Prints only what matters; full output goes to tests/logs/<suite>.log.

    py tests/run.py                 smoke: guards + unit + 4 quick scenarios (~20 s). After every change.
    py tests/run.py unit            guards + the unit checks only (a few seconds): odds, storage, helpers.
    py tests/run.py full            guards + unit + every mocked scenario + screenshot diff. Before saying "done".
    py tests/run.py stress          the stress suite. After changes to flows, timers or saved data.
    py tests/run.py all             full + stress.
    py tests/run.py live [args]     real APIs (sparingly): passes args on, e.g. --games pkmn
    py tests/run.py full podium     only scenarios whose name contains a word (any tier)
    py tests/run.py diff            screenshot diff only (against tests/baseline/)
    py tests/run.py --accept        make the current screenshots the new baseline (after you've checked them)
    py tests/run.py full --look classic   the same tests with the page opening in another look (a look's id, or
                                    classic), not the default one; no screenshot diff, the baseline is the default look's

Before testing it rebuilds booster-pack-simulator.html from src/ if src/ is newer. If the HTML itself was edited
by hand (newer than src/ and different from a build), it stops instead of overwriting that edit.
"""
import os, shutil, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
LOGS = HERE / 'logs'; LOGS.mkdir(exist_ok=True)
SHOTS, BASE, DIFF = HERE / 'shots', HERE / 'baseline', LOGS / 'diff'
PY = sys.executable
SMOKE = ['single_pack', 'legacy_saves', 'phone_swipe', 'instant_images']   # the odds and card keys are unit checks now
PIXEL, SHARE = 48, 0.004   # a pixel "changed" if a channel moves > PIXEL; a shot "changed" if > SHARE of its pixels did
# shots taken mid-animation (tear, live reveal, podium turning): timing moves them a little every run
TIMING = ('06a_', '06b_', '06c_', '06e_', '19_m', '19a_', '02b_', '01b_', '_pack_hover'); TIMING_SHARE = 0.08
SKIP = ('01c_', '01d_', 'lab_', 'live_')   # lab shots, and the mid-tear close-ups: the pack is moving fast, never the same twice (look at them by eye)


def build():
    sys.path.insert(0, str(ROOT))
    import build as B
    html = B.build()
    if B.OUT.exists() and B.OUT.read_bytes() == html: return True
    newest_src = max(p.stat().st_mtime for p in (ROOT / 'src').rglob('*') if p.is_file())
    if B.OUT.exists() and B.OUT.stat().st_mtime > newest_src:
        print('STOP  booster-pack-simulator.html was edited by hand (newer than src/ and different from a build).\n'
              '      Move the edit into src/, or run py build.py to discard it.')
        return False
    B.OUT.write_bytes(html); print(f'built booster-pack-simulator.html from src/ ({len(html) // 1024} KB)')
    return True


def suite(name, script, args=()):
    """Runs a test script, logs everything, echoes PASS/FAIL lines and failure details. Returns ok."""
    t0 = time.time(); log = LOGS / f'{name}.log'
    with open(log, 'w', encoding='utf-8') as f:
        r = subprocess.run([PY, str(HERE / script), *args], cwd=HERE, stdout=f, stderr=subprocess.STDOUT,
                           env={**__import__('os').environ, 'PYTHONIOENCODING': 'utf-8'})
    lines = log.read_text(encoding='utf-8', errors='replace').splitlines()
    keep = [l for l in lines if l.startswith(('PASS', 'FAIL', '      ', 'guards:', 'STOP')) or 'scenarios passed' in l or 'checks passed' in l or 'Traceback' in l or 'Error' in l[:40]]
    enc = sys.stdout.encoding or 'utf-8'   # a Windows console can't print every character a failure may quote (an emoji)
    for l in keep: print(('  ' + l[:400]).encode(enc, 'replace').decode(enc))
    print(f'{"OK  " if r.returncode == 0 else "BAD "} {name} ({time.time() - t0:.0f}s, log: tests/logs/{log.name})')
    return r.returncode == 0


def diff_shots():
    """Compares tests/shots/*.png with tests/baseline/; writes crops of what changed to tests/logs/diff/."""
    try:
        from PIL import Image, ImageChops
    except ImportError:
        print('diff  skipped: Pillow is missing (py -m pip install pillow)'); return True
    if not BASE.exists():
        print('diff  no baseline yet: check the shots, then run py tests/run.py --accept'); return True
    shutil.rmtree(DIFF, ignore_errors=True); DIFF.mkdir(parents=True)
    changed, new, same = [], [], 0
    for shot in sorted(p for p in SHOTS.glob('*.png') if not p.name.startswith(SKIP)):
        base = BASE / shot.name
        if not base.exists(): new.append(shot.name); continue
        a, b = Image.open(base).convert('RGB'), Image.open(shot).convert('RGB')
        if a.size != b.size:
            changed.append((shot.name, f'size {a.size[0]}x{a.size[1]} -> {b.size[0]}x{b.size[1]}', None)); continue
        mask = ImageChops.difference(a, b).convert('L').point(lambda v: 255 if v > PIXEL else 0)
        share = sum(mask.histogram()[255:]) / (a.size[0] * a.size[1])
        if share <= (TIMING_SHARE if any(t in shot.name for t in TIMING) else SHARE): same += 1; continue
        box = mask.getbbox()
        l, t, r, btm = box; pad = 12
        box = (max(0, l - pad), max(0, t - pad), min(a.size[0], r + pad), min(a.size[1], btm + pad))
        ca, cb = a.crop(box), b.crop(box)
        w, h = ca.size; out = Image.new('RGB', (w * 2 + 8, h), (255, 0, 255))
        out.paste(ca, (0, 0)); out.paste(cb, (w + 8, 0))
        if out.width > 1600: out = out.resize((1600, max(1, int(out.height * 1600 / out.width))))
        out.save(DIFF / shot.name)
        changed.append((shot.name, f'{share * 100:.1f}% of pixels, area {box}', DIFF / shot.name))
    for name, why, crop in changed:
        print(f'  CHANGED  {name}: {why}' + (f'  -> tests/logs/diff/{name} (left = baseline, right = now)' if crop else ''))
    for name in new: print(f'  NEW      {name} (no baseline)')
    print(f'diff  {same} unchanged, {len(changed)} changed, {len(new)} new' + ('' if not (changed or new) else '. Look at the changed crops; if they are intended, run py tests/run.py --accept'))
    return True   # a changed shot is information, not a failure


def accept():
    BASE.mkdir(exist_ok=True)
    n = 0
    for shot in SHOTS.glob('*.png'):
        shutil.copy2(shot, BASE / shot.name); n += 1
    print(f'accepted {n} screenshots as the new baseline (tests/baseline/)')


def main(args):
    if '--accept' in args: accept(); return 0
    look = ''
    if '--look' in args:
        i = args.index('--look'); look = args[i + 1] if i + 1 < len(args) else ''; args = args[:i] + args[i + 2:]
        if not look: print('--look needs a look: its id (src/css/looks/<id>.css) or classic'); return 1
        os.environ['BPS_LOOK'] = look; print(f'look: {look}')
    tier = args[0] if args and args[0] in ('smoke', 'unit', 'full', 'stress', 'all', 'live', 'diff') else 'smoke'
    words = [a for a in args if a != tier]
    if tier == 'diff': diff_shots(); return 0
    if not build(): return 1
    if tier == 'live': return 0 if suite('live', 'test_live.py', words) else 1
    ok = suite('guards', 'test_guards.py')
    if tier in ('smoke', 'unit', 'full', 'all'):
        ok &= suite('unit', 'test_unit.py', words)
    if tier in ('smoke', 'full', 'all'):
        ok &= suite('mocked', 'test_mocked.py', words or (SMOKE if tier == 'smoke' else []))
    if tier in ('stress', 'all'):
        ok &= suite('stress', 'test_stress.py', words)
    if tier in ('full', 'all') and not words and not look: diff_shots()
    print('ALL PASS' if ok else 'SOMETHING FAILED (details above and in tests/logs/)')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
