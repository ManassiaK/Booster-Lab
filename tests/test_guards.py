"""Guard checks: the CLAUDE.md rules as automatic, browser-free checks (about a second).

    py tests/test_guards.py

1. The built HTML matches src/ (nobody edited the built file by hand).
2. No embedded images: no long base64 blobs, no CSS url() to a remote host (real art loads at runtime only).
3. No // comments in the JS (much of it is minified onto single lines, where // would swallow the rest).
4. Template strings don't put card/API text into HTML unescaped: ${x.name}, ${x.rarity}... must go through esc(),
   unless the template is an html`...` one (it escapes every value itself).
5. api.pokemontcg.io is only a fallback behind the file:// check (it rejects every file:// request).
6. window.__bps (the test hook), TPL (the odds) and DV (the card-data version) still exist.
7. The built file stays under the size budget.
8. Every color-mix() has a plain-color fallback before it, for older browsers.
9. Source lines stay under LINE_MAX characters (short lines make edits and diffs cheap). A line holding one long
   string literal (an inline icon) is allowed.
10. Every data-act="x" in the markup has a handler (in ACT or an act({...}) call), and every handler is used.
11. Game names ('chaos', 'ygo'...) appear only in src/js/games/: the rest of the code reads the game's descriptor.
12. A look's CSS (src/css/looks/<id>.css) can't leak into the Classic page or another look: everything in it sits inside
    body[data-look=<id>]{...}, each nested selector starting with &; outside that only its own @keyframes and @property
    (named <id>-...) and html:has(body[data-look=<id>]). Its src/js/looks/<id>.js registers that id.
"""
import re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / 'src'
HTML = ROOT / 'booster-pack-simulator.html'
BUDGET_KB = 5000   # owner: 200, then 500 (2026-12-03), then 5 MB (2026-12-04: built-in fonts, later sounds). Big optional data goes in separate files
LINE_MAX = 160
# handlers reached some other way than a data-act button (name: how)
ACT_OK = {}
# the game ids, and the files outside games/ allowed to name one (name: why)
GAME_IDS = ['orig', 'pkmn', 'mtg', 'ygo', 'gwent', 'chaos']
GAME_OK = {'config.js': 'DEFAULT_GAME', 'odds.js': "TPL: the Chaos pack type's id is 'chaos'"}
# API text fields that must be escaped when they go into HTML
RISKY = r'(?:name|rarity|type|title|series|artist|text|flavor|set_name|sub|logo)'
# ${...} uses that are fine, with the reason (file, exact expression)
ESC_OK = {
    ('state.js', 'meta.name'): 'showLoading() escapes its message',
    ('state.js', 'm.name'): 'showLoading() escapes its message',
    ('state.js', 'name'): 'loadProg writes textContent, not HTML',
    ('stats.js', 'st.set.name'): 'ask() escapes its message',
}

fails = []
def fail(msg): fails.append(msg)

def strip_strings(line):
    """Blanks out '...' and "..." string contents (keeps template literals, whose ${} we lint separately)."""
    return re.sub(r"'(?:\\.|[^'\\])*'|\"(?:\\.|[^\"\\])*\"", "''", line)

def interp_tags(text):
    """{index of each '${': True if it's inside an html`...` template}. Walks code, strings, comments and nested templates."""
    out = {}; i = 0; n = len(text); stack = [('code', 0)]   # ('code', brace depth) or ('tpl', is_html)
    while i < n:
        kind, v = stack[-1]; c = text[i]
        if kind == 'tpl':
            if c == '\\': i += 2; continue
            if c == '`': stack.pop(); i += 1; continue
            if text.startswith('${', i): out[i] = v; stack.append(('code', 0)); i += 2; continue
            i += 1; continue
        if text.startswith('/*', i): j = text.find('*/', i + 2); i = n if j < 0 else j + 2; continue
        if c in '\'"':
            j = i + 1
            while j < n and text[j] != c: j += 2 if text[j] == '\\' else 1
            i = j + 1; continue
        if c == '`': stack.append(('tpl', text[max(0, i - 4):i] == 'html')); i += 1; continue
        if c == '{': stack[-1] = ('code', v + 1)
        elif c == '}':
            if v == 0 and len(stack) > 1: stack.pop()
            else: stack[-1] = ('code', v - 1)
        i += 1
    return out

def skip_literal(text, i):
    """Index just past the string, template or comment starting at i (templates may nest ${...})."""
    c = text[i]
    if text.startswith('/*', i): j = text.find('*/', i + 2); return len(text) if j < 0 else j + 2
    if c in '\'"':
        j = i + 1
        while j < len(text) and text[j] != c: j += 2 if text[j] == '\\' else 1
        return j + 1
    j = i + 1   # template
    while j < len(text) and text[j] != '`':
        if text[j] == '\\': j += 2; continue
        if text.startswith('${', j):
            d = 1; j += 2
            while j < len(text) and d:
                if text[j] in '\'"`' or text.startswith('/*', j): j = skip_literal(text, j); continue
                d += {'{': 1, '}': -1}.get(text[j], 0); j += 1
            continue
        j += 1
    return j + 1

def object_keys(text, i):
    """Top-level keys of the object literal whose '{' is at index i."""
    keys = []; d = 0; j = i; expect = False
    while j < len(text):
        c = text[j]
        if c in '\'"`' or text.startswith('/*', j): j = skip_literal(text, j); continue
        if c in '{([': d += 1; expect = (d == 1 and c == '{'); j += 1; continue
        if c in '})]':
            d -= 1
            if d == 0: break
            j += 1; continue
        if d == 1 and c == ',': expect = True; j += 1; continue
        if d == 1 and expect and not c.isspace():
            m = re.match(r'(?:async\s+)?([A-Za-z_$][\w$]*)\s*(?=[(:,}])', text[j:])
            if m: keys.append(m.group(1))
            expect = False
        j += 1
    return keys

def look_leaks(lid, text):
    """What in a look's CSS could reach beyond the look (check 12): a list of messages."""
    text = re.sub(r'/\*.*?\*/', lambda m: re.sub(r'[^\n]', ' ', m.group(0)), text, flags=re.S)
    text = re.sub(r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'', lambda m: '"' + ' ' * (len(m.group(0)) - 2) + '"', text)   # strings may hold braces
    out = []; body = f'body[data-look={lid}]'
    def parts(sel):   # split on the commas that are not inside brackets
        d = 0; cur = ''; res = []
        for c in sel:
            if c in '([': d += 1
            elif c in ')]': d -= 1
            if c == ',' and d == 0: res.append(cur.strip()); cur = ''
            else: cur += c
        return res + [cur.strip()]
    def walk(i, depth, amp):
        """Reads from i to the end of the block it is in; returns the index after its closing brace."""
        start = i
        while i < len(text):
            c = text[i]
            if c == ';': start = i + 1
            elif c == '}': return i + 1
            elif c == '{':
                pre = ' '.join(text[start:i].split()); ln = text.count('\n', 0, i) + 1; inner = amp
                if depth == 0:
                    inner = pre == body
                    if not (inner or pre == f'html:has({body})' or re.fullmatch(rf'@keyframes {lid}-[\w-]+|@property --{lid}-[\w-]+', pre)):
                        out.append(f'line {ln}: "{pre[:60]}" is outside {body} (allowed at the top: that block, html:has({body}), '
                                   f'@keyframes {lid}-..., @property --{lid}-...)')
                elif amp and not pre.startswith('@'):
                    for sel in parts(pre):
                        if not sel.startswith('&'): out.append(f'line {ln}: the nested selector "{sel[:60]}" must start with &')
                i = walk(i + 1, depth + 1, inner); start = i; continue
            i += 1
        return i
    walk(0, 0, False)
    return out

def main():
    # names relative to src/js or src/css: 'state.js', 'games/pkmn.js'
    js = {p.relative_to(SRC / 'js').as_posix(): p.read_text(encoding='utf-8') for p in sorted((SRC / 'js').rglob('*.js'))}
    css = {p.relative_to(SRC / 'css').as_posix(): p.read_text(encoding='utf-8') for p in sorted((SRC / 'css').rglob('*.css'))}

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
        text = re.sub(r'/\*.*?\*/', lambda m: re.sub(r'[^\n]', ' ', m.group(0)), text, flags=re.S)   # examples in comments don't count
        tags = interp_tags(text)
        for m in re.finditer(r'\$\{([^{}]*)\}', text):
            expr = m.group(1).strip(); i = text.count('\n', 0, m.start()) + 1
            if tags.get(m.start()) or 'esc(' in expr or (name, expr) in ESC_OK: continue
            if True:
                if re.search(r'(?:^|\.)' + RISKY + r'$', expr) and not re.search(r'\.(?:length|toFixed)\b', expr):
                    fail(f'src/js/{name}:{i}: ${{{expr}}} goes into a template unescaped: wrap it in esc(), or add it to ESC_OK in test_guards.py with the reason')

    # 5. the Pokémon API only as a fallback when the page is NOT opened from file:// (it rejects those requests)
    #    (the addresses live in sources.js's API table; the file that calls them must hold the check)
    for name, text in js.items():
        calls = 'API.pkApi' in text or ('api.pokemontcg.io' in text and name != 'sources.js')
        if calls and "location.protocol==='file:'" not in text:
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

    # 9. short lines
    for name, text in {**{'js/' + k: v for k, v in js.items()}, **{'css/' + k: v for k, v in css.items()}}.items():
        for i, line in enumerate(text.split('\n'), 1):
            if len(line) <= LINE_MAX: continue
            if re.search(r'"[^"]{100,}"|\'[^\']{100,}\'', line): continue   # one long literal (an inline icon)
            fail(f'src/{name}:{i}: {len(line)} characters (max {LINE_MAX}): break it up (one statement or one element per line)')

    # 10. every button action has a handler, and every handler is used
    shell = (SRC / 'shell.html').read_text(encoding='utf-8')
    used = set(re.findall(r'data-act="([\w$]+)"', alljs + shell))
    handlers = set()
    for name, text in js.items():
        for m in re.finditer(r'const ACT=\{|\bact\(\{', text):
            handlers.update(object_keys(text, m.end() - 1))
    for a in sorted(used - handlers): fail(f'data-act="{a}" has no handler (add it to ACT or an act({{...}}) call)')
    for a in sorted(handlers - used - set(ACT_OK)): fail(f'the action "{a}" is never used by a data-act button (remove it, or add it to ACT_OK with the reason)')

    # 11. game names only in games/: core code asks the game's descriptor (GAMES[g].fixed...) instead of g==='chaos'
    for name, text in js.items():
        if name.startswith('games/') or name in GAME_OK: continue
        text = re.sub(r'/\*.*?\*/', lambda m: re.sub(r'[^\n]', ' ', m.group(0)), text, flags=re.S)   # comments may name games
        for m in re.finditer(r"['\"](?:" + '|'.join(GAME_IDS) + r")['\"]", text):
            i = text.count('\n', 0, m.start()) + 1
            fail(f'src/js/{name}:{i}: the game name {m.group(0)} outside games/: give the game a descriptor field (sources.js lists them)')
    for name, text in css.items():   # .g-ygo, body[data-game=ygo]: a game's look goes in src/css/games/<name>.css
        if name.startswith('games/'): continue
        for m in re.finditer(r'\.g-(?:' + '|'.join(GAME_IDS) + r')\b|data-game=', text):
            fail(f'src/css/{name}:{text.count(chr(10), 0, m.start()) + 1}: {m.group(0)} outside games/: move the rule to src/css/games/')

    # 12. looks can't leak, and each has its two files
    looks = sorted(n[6:-4] for n in css if n.startswith('looks/'))
    for lid in looks:
        for msg in look_leaks(lid, css[f'looks/{lid}.css']): fail(f'src/css/looks/{lid}.css: {msg}')
        if not re.search(r"\blook\(\{id:'" + re.escape(lid) + "'", js.get(f'looks/{lid}.js', '')):
            fail(f"src/js/looks/{lid}.js must register the look: look({{id:'{lid}',name:...,bar:...}})")
    for name in js:
        if name.startswith('looks/') and name[6:-3] not in looks: fail(f'src/js/{name} has no src/css/looks/{name[6:-3]}.css')

    # 7. size budget
    kb = HTML.stat().st_size / 1024
    if kb > BUDGET_KB: fail(f'the built file is {kb:.0f} KB, over the {BUDGET_KB} KB budget')

    for f in fails: print('FAIL ', f)
    print(f'guards: {"all OK" if not fails else str(len(fails)) + " problem(s)"} ({kb:.0f} KB of {BUDGET_KB} KB)')
    return 1 if fails else 0

if __name__ == '__main__':
    sys.exit(main())
