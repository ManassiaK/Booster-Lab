"""Builds booster-pack-simulator.html from src/.

    py build.py          write the HTML
    py build.py --check  exit 1 if the HTML differs from a fresh build (someone edited the built file)

src/shell.html is the page; its marker lines are replaced by the files listed below, in order.
To add a file: create it in src/css or src/js and add its name to CSS or JS here (a game's files: 'games/<name>').
"""
import base64
import pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent
SRC = ROOT / 'src'
OUT = ROOT / 'booster-pack-simulator.html'

CSS = ['fonts', 'base', 'pack', 'games/noctara', 'games/pkmn', 'games/mtg', 'games/ygo', 'games/gwent', 'games/chaos', 'tear', 'swipetear', 'cards', 'foil', 'stack', 'depth', 'glow', 'tell', 'open10', 'box', 'chase',
       'extras', 'binder', 'stats', 'modals', 'settings', 'feel', 'devpanel', 'responsive']
LOOKS = ['zine', 'tv', 'lab', 'tele', 'shop', 'news']   # the interface's other styles (looks.js): css/looks/<id>.css and js/looks/<id>.js
CSS += ['looks/' + l for l in LOOKS]
JS = ['utils', 'hooks', 'spring', 'dev', 'config', 'storage', 'imagecache', 'lazylist', 'sound', 'haptics', 'music', 'particles', 'odds', 'sources',
      'games/noctara', 'games/pkmn', 'games/mtg', 'games/ygo', 'games/gwent', 'games/chaos', 'games/packimg', 'state',
      'views', 'foil', 'pack', 'reveal', 'swipetear', 'camera', 'stack', 'gyro', 'open10', 'box', 'chase', 'extras', 'undo', 'binder', 'collect', 'stats', 'luck', 'forecast', 'saved', 'setpicks', 'preload', 'tell', 'milestones', 'shards', 'achievements', 'modals', 'browse', 'shortcuts', 'settings', *['looks/' + l for l in LOOKS], 'looks', 'share', 'devpanel', 'a11y', 'events', 'start']
MARKERS = {'<!-- build:css -->': ('css', CSS), '<!-- build:js -->': ('js', JS)}


def read(p):
    return p.read_text(encoding='utf-8').replace('\r\n', '\n')


def font(m):
    data = base64.b64encode((SRC / 'fonts' / m.group(1)).read_bytes()).decode()
    return f'url(data:font/woff2;base64,{data})'


def build():
    out = []
    for line in read(SRC / 'shell.html').split('\n'):
        if line.strip() in MARKERS:
            sub, names = MARKERS[line.strip()]
            for n in names:
                s = read(SRC / sub / f'{n}.{sub}')
                s = re.sub(r'url\(font:([\w.-]+)\)', font, s)   # src/fonts/NAME, built in
                s = re.sub(r'(?m)^[ \t]+', '', s)   # indentation is for reading src/; the page doesn't need it (html`` drops it anyway)
                out.append(s[:-1] if s.endswith('\n') else s)   # drop only the final newline; blank lines stay
        else:
            out.append(line)
    return '\n'.join(out).replace('\n', '\r\n').encode('utf-8')


if __name__ == '__main__':
    html = build()
    if '--check' in sys.argv:
        same = OUT.exists() and OUT.read_bytes() == html
        print('build check: ' + ('OK, the HTML matches src/' if same else 'DIFFERENT: run py build.py (or move hand edits into src/)'))
        sys.exit(0 if same else 1)
    OUT.write_bytes(html)
    print(f'built {OUT.name}: {len(html) // 1024} KB')
