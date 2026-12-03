"""Code map of src/: every file with its size, and the names defined in it (with line numbers).

    py tests/map.py            all files
    py tests/map.py open10     only files whose name contains a word, or that define a matching name
    py tests/map.py -n bulk    search names only: where is anything called *bulk* defined?
"""
import pathlib, re, sys

SRC = pathlib.Path(__file__).resolve().parent.parent / 'src'
sys.path.insert(0, str(SRC.parent))
from build import CSS, JS   # noqa: E402  (build order = page order)

# top-level definitions only (column 0): function f / async function f / const A=..., B=... / let x
JS_DEF = re.compile(r'^(?:async\s+)?function\s+([A-Za-z_$][\w$]*)|^(?:const|let)\s+([A-Za-z_$][\w$]*)|^/\* -{5,} (.+?) -{3,}')
CSS_HEAD = re.compile(r'^/\*\s?(.{3,}?)\s*(?:\*/.*)?$')


def defs(path, kind):
    out = []
    for i, line in enumerate(path.read_text(encoding='utf-8').split('\n'), 1):
        if kind == 'js':
            names = [n for m in JS_DEF.finditer(line) for n in m.groups() if n]
            if names: out.append((i, ', '.join(dict.fromkeys(names))))
        else:
            m = CSS_HEAD.match(line)
            if m: out.append((i, '/* ' + m.group(1).strip()[:70]))
    return out


def main(args):
    names_only = '-n' in args
    words = [a.lower() for a in args if a != '-n']
    for sub, files in (('css', CSS), ('js', JS)):
        for n in files:
            p = SRC / sub / f'{n}.{sub}'
            text = p.read_text(encoding='utf-8')
            d = defs(p, sub)
            hit_file = not words or (not names_only and any(w in f'{n}.{sub}' for w in words))
            shown = d if hit_file else [x for x in d if any(w in x[1].lower() for w in words)]
            if not (hit_file or shown): continue
            print(f'src/{sub}/{n}.{sub}  ({text.count(chr(10))} lines, {len(text) // 1024 + 1} KB)')
            for i, name in shown:
                print(f'  {i:>4}  {name[:110]}')


if __name__ == '__main__':
    main(sys.argv[1:])
