"""Guard checks: the CLAUDE.md rules as automatic, browser-free checks (about a second).

    py tests/test_guards.py

1. The built HTML matches src/ (nobody edited the built file by hand).
2. No embedded images: no long base64 blobs, no CSS url() to a remote host (real art loads at runtime only).
3. No // comments in the JS (much of it is minified onto single lines, where // would swallow the rest).
4. Template strings don't put card/API text into HTML unescaped: ${x.name}, ${x.rarity}... must go through esc().
5. api.pokemontcg.io is only a fallback behind the file:// check (it rejects every file:// request).
6. window.__bps (the test hook), TPL (the odds) and DV (the card-data version) still exist.
7. The built file stays under the size budget.
8. Every color-mix() has a plain-color fallback before it, for older browsers.
"""
import re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / 'src'
HTML = ROOT / 'booster-pack-simulator.html'
BUDGET_KB = 200
# API text fields that must be escaped when they go into HTML
RISKY = r'(?:name|rarity|type|title|series|artist|text|flavor|set_name|sub|logo)'
# ${...} uses that are fine, with the reason (file, exact expression)
ESC_OK = {
    ('state.js', 'meta.name'): 'showLoading() escapes its message',
    ('state.js', 'm.name'): 'showLoading() escapes its message',
    ('state.js', 'name'): 'loadProg writes textContent, not HTML',
    ('events.js', 'st.set.name'): 'ask() escapes its message',
}

fails = []
def fail(msg): fails.append(msg)

def strip_strings(line):
    """Blanks out '...' and "..." string contents (keeps template literals, whose ${} we lint separately)."""
    return re.sub(r"'(?:\\.|[^'\\])*'|\"(?:\\.|[^\"\\])*\"", "''", line)

def main():
    js = {p.name: p.read_text(encoding='utf-8') for p in sorted((SRC / 'js').glob('*.js'))}
    css = {p.name: p.read_text(encoding='utf-8') for p in sorted((SRC / 'css').glob('*.css'))}

    # 1. build matches
    r = subprocess.run([sys.executable, str(ROOT / 'build.py'), '--check'], capture_output=True, text=True)
    if r.returncode: fail('booster-pack-simulator.html differs from a fresh build of src/: run py build.py (or move hand edits into src/)')

    # 2. no embedded images
    for name, text in {**js, **css, 'shell.html': (SRC / 'shell.html').read_text(encoding='utf-8')}.items():
        if re.search(r'base64,[A-Za-z0-9+/=]{200,}', text): fail(f'{name}: an embedded base64 blob (images must load at runtime)')
    for name, text in css.items():
        for m in re.finditer(r'url\(\s*[\'"]?https?:', text): fail(f'{name}: CSS url() to a remote host: {text[m.start():m.start() + 60]}')

    # 3. no // comments (outside strings, URLs and regex literals)
    for name, text in js.items():
        for i, line in enumerate(text.split('\n'), 1):
            s = strip_strings(line)
            s = re.sub(r'`(?:\\.|[^`\\])*`', '``', s)           # one-line template literals
            s = re.sub(r'/\*.*?\*/', '', s)                      # block comments
            for m in re.finditer(r'(?<![:\\/*])//', s):
                fail(f'src/js/{name}:{i}: a // comment (use /* */): {line.strip()[:90]}')
                break

    # 4. esc() lint
    for name, text in js.items():
        for i, line in enumerate(text.split('\n'), 1):
            for m in re.finditer(r'\$\{([^{}]*)\}', line):
                expr = m.group(1).strip()
                if 'esc(' in expr or (name, expr) in ESC_OK: continue
                if re.search(r'(?:^|\.)' + RISKY + r'$', expr) and not re.search(r'\.(?:length|toFixed)\b', expr):
                    fail(f'src/js/{name}:{i}: ${{{expr}}} goes into a template unescaped: wrap it in esc(), or add it to ESC_OK in test_guards.py with the reason')

    # 5. the Pokémon API only as a fallback when the page is NOT opened from file:// (it rejects those requests)
    for name, text in js.items():
        if 'api.pokemontcg.io' in text and "location.protocol==='file:'" not in text:
            fail(f'src/js/{name}: uses api.pokemontcg.io without the file:// guard (it rejects every file:// request)')

    # 6. hooks that tests and rules depend on
    alljs = '\n'.join(js.values())
    for needle, why in [('window.__bps', 'the test hook'), ('const TPL', 'the odds table'), ("const DV='", 'the card-data version')]:
        if needle not in alljs: fail(f'{needle} is missing ({why})')

    # 8. older browsers (Safari < 16.2): every color-mix() declaration follows a plain fallback of the same property
    for name, text in css.items():
        for m in re.finditer(r'([;{]\s*)([a-z-]+):[^;{}]*color-mix\(', text):
            prop, before = m.group(2), text[:m.start() + 1]
            prev = re.search(r'([a-z-]+):((?:[^;{}()]|\([^()]*(?:\([^()]*\)[^()]*)*\))*);\s*$', before)
            if not (prev and prev.group(1) == prop and 'color-mix(' not in prev.group(2)):
                fail(f'src/css/{name}: "{prop}" uses color-mix() without a plain {prop} fallback before it (older browsers would show nothing)')

    # 7. size budget
    kb = HTML.stat().st_size / 1024
    if kb > BUDGET_KB: fail(f'the built file is {kb:.0f} KB, over the {BUDGET_KB} KB budget')

    for f in fails: print('FAIL ', f)
    print(f'guards: {"all OK" if not fails else str(len(fails)) + " problem(s)"} ({kb:.0f} KB of {BUDGET_KB} KB)')
    return 1 if fails else 0

if __name__ == '__main__':
    sys.exit(main())
