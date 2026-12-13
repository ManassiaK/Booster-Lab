# Claude's workflow notes

How Claude works on this project quickly and without surprises. This is the "how I work" file: app facts are in `DEV-GUIDE.md` and decisions are in `HISTORY.md`.

## 1. Start of a session (or after a summary)

1. `CLAUDE.md` loads automatically. Skim `DEV-GUIDE.md` section 1 (Status) and the decisions table at the top of `HISTORY.md`.
2. `git log --oneline | head` shows what changed recently. `git status` shows uncommitted work.
3. If the request touches something on the HISTORY "ask before building" list, ask first. If the owner asks for it outright, that counts as the go-ahead; record it in HISTORY.

## 2. Finding code

```bash
py tests/map.py open10        # files whose name matches, with every top-level name and its line
py tests/map.py -n bulk       # where anything named *bulk* is defined
py tests/map.py               # the whole map (~180 lines)
```
- **Then read the one file** you need with the Read tool. Every file in `src/` is under 14 KB.
- **CSS:** one file per area. The reduced-motion list and the phone rules are in `src/css/responsive.css`.
- **A game's own code and look** are in `src/js/games/<id>.js` and `src/css/games/<id>.css`. The rest of the code never names a game: it reads the game's `GAMES` fields (listed above `GAMES` in `sources.js`).
- **Inside a long line:** `grep -o '.\{0,80\}podAnim.\{0,120\}' src/js/open10.js`.

## 3. Editing

- **Edit `src/`**, never `booster-pack-simulator.html`. The test runner rebuilds it; `py build.py` does it by hand.
- **Undo:** use git (`git diff`, `git checkout -- <file>`), not scratch copies. Commit after each finished change that the owner has seen or approved. Commit messages end with the Co-Authored-By line.
- **Use the Edit tool** on `src/` files. They're small, so the snippets stay short and unique.
- **Long lines:** many lines are still minified. Reflow a line into short ones when you change it. Reformatting everything at once was skipped: little gain for a huge diff.
- **For several replacements at once,** write a Python script with the Write tool (not a bash heredoc, which can trip a false safety block), using an assert-once `rep(old, new)`. Write files with `newline='\n'`: Windows text mode writes CRLF, which makes git diffs show every line changed.
- **Backslashes:**
  - Use raw strings (`r"""…"""`) for JS that contains regex backslashes.
  - In the tests, JS inside a Python string needs `\\b` and `\\d`.
- **A new feature** usually needs no core edits (DEV-GUIDE section 4, *Hooks*): put it in its own file, listen with `on('pack:recorded', …)` and friends, add markup with `panel('stats', {order, html})`, buttons with `act({...})`, inputs with `onInput`, keys with `shortcut()`, saved prefs with `savedPref()`, a Settings row with `panel('settings', …)` and `setRow()`, badges with `achievement()`, spoiler-prone toasts with `toastLater()`, test names with `expose()`, and write markup with `html` templates. A game-specific option goes in the game's descriptor (like `facets`), never as a game-name check. Numbers to tweak go in `config.js`.
- **New source file:** add its name to `CSS` or `JS` in `build.py`, in page order (a game's: `'games/<id>'`). A top-level `const` must come before any code that uses it at load time; functions hoist.
- **The guards catch these** (`tests/test_guards.py`): `//` comments, unescaped `${x.name}`-style API text in plain templates, embedded base64 images, CSS `url()` to a remote host, a missing hook, the size budget, lines over 160 characters, a `data-act` without a handler (or a handler without a button), and a game name outside `games/`. If a flagged `${…}` is really safe, add it to `ESC_OK` with the reason.
- **When card normalization changes,** bump `DV`. The `card_keys` scenario fails if a key changes.
- **When the saved-data shape changes,** bump `SCHEMA` and add a `STEPS[n]` in `storage.js`, plus an old-save fixture in the tests.
- **A new color-mix** needs a plain fallback of the same property right before it (the guards check).
- **Names are global** across the whole page: grep `src/` before naming a top-level function or a CSS class. A duplicate function stops the page loading ("Identifier already declared"); a duplicate class quietly mixes styles (`.srow` is the Settings row, so Your sets uses `.setr`).
- **When the page won't load in the tests** (every scenario times out on `#pack`), print its errors: launch Chrome with `channel='chrome'`, listen to `pageerror`, open the built file.

## 4. Testing

```bash
py tests/run.py                 # smoke: after every edit (~20 s)
py tests/run.py unit            # odds, storage, helpers only (~3 s): try odds and saved-data changes here first
py tests/run.py full            # before saying "done": unit + every scenario + screenshot diff (~2 min)
py tests/run.py stress          # flows, timers, saved data (~1 min)
py tests/run.py full podium     # only matching scenarios (any tier)
py tests/run.py --accept        # after checking changed shots: make them the baseline
```
- **What it prints:** one line per scenario, the failure with its `file:line`, then `ALL PASS` or `SOMETHING FAILED`. Full output is in `tests/logs/<suite>.log`; read it only on a failure.
- **Give the Bash call `timeout: 600000`** for `full`, `stress` or `all`.
- **The screenshot diff** lists only changed shots, with a crop at `tests/logs/diff/<name>.png` (left = baseline, right = now). Look at those crops, not every shot.
  - Changes you meant to make: run `--accept`.
  - Mid-animation shots have a looser threshold. The two mid-tear close-ups (`01c`, `01d`) aren't compared.
- **The dev panel** (open the file with `#dev` at the end of the address) forces a god pack, sets the wallet or date, fixes the seed and loads test sets: the quick way to see a rare state by hand.
- **The visual lab** shows one state without a test run: `py tests/lab.py rarities | zoom 6 | pack mtg | open10-live | podium | binder | stats` (add `--phone`). It writes `tests/shots/lab_*.png`.
- **The look lab** shows one look's screens: `py tests/looks.py zine pack cards stats` (`--phone`, `--all`; `--sheet` for every look side by side). It writes `tests/shots/looks/<look>/`.

**Writing tests** (helpers in `tests/helpers.py`):
- **Where tests live:** `tests/scenarios/<feature>.py`, found automatically. A new feature gets its own file; nothing to register.
- **A unit check** is `async def u_<name>(p)`: pure logic on the one shared page (`window.__bps` holds the functions), checked with `check()`. Use it whenever no clicking is needed: it costs milliseconds instead of seconds. Leave the page as you found it (undo pref changes).
- **Reading the page's words in a test:** `await text(p, '#ctoast')` or `await texts(p.locator('.pkn'))` (from `helpers.py`), not `inner_text`. A look may letter a heading, a button or a toast in capitals, and `innerText` follows that; `text()` gives the words as written, whatever the look.
- **Made-up sets:** `fake_set('pkmn', rarities=PK_RAR)` or `fake_set(tiers={1: 60, 2: 30, 6: 5})` gives a JS expression for a set to use inside `p.evaluate`.
- **Dev switches:** `await x.force({'god': 1})` (the next pack is a god pack), `{'wallet': 300}` (cents), `{'date': days_from_today(3)}`, `{'seed': 42}`. `reload=True` sets them before the page loads (needed for the date, which the wallet reads at startup). `x.go(dev={...})` does the same on the first load.
- **A scenario** is `async def s_<name>(b)` that opens `async with Ctx(b) as x`, then `await x.go()`, checks things, and returns `x.errors`. The runner picks it up automatically.
- **Timing-sensitive scenarios** go in their file's `SERIAL` set, so they run alone and not alongside the parallel ones.
- **`x.calls`** is that context's request log. Use it, not the global `CALLS`. Each context gets its own one-time Scryfall 503.
- **Seeded packs:** the mocked tests seed `Math.random`, and every click or key press reseeds it, so packs repeat run to run. The stress tests use `seed=None`, so their packs are random.
- **Fake time:** `await p.clock.install()` before `x.go()`, then `await p.clock.run_for(ms)` to skip waits (see `s_many_packs`). Only use it where the timing isn't what's being tested, because CSS animations still run in real time.
- **Helpers:** `game(p, 'pkmn')` waits for the set, not `#pack`. Also `reveal_all(p)`, `finish_open10(p)`, `LS('stats')`, `x.shot(name, el=, full=)` and `x.touch(points)` (real touch events through CDP).
- **Clicking the pack:** use `page.click('#pack', force=True)`, because it floats.
- **Motion:** headless Chrome runs rAF at ~270 fps, so measure motion per millisecond over ≥16 ms windows.
- **Touch:**
  - Never start a swipe near the screen edge: emulated Chrome treats it as the back gesture.
  - Only cards on screen can be hit.
- **Sound:** render it with an `OfflineAudioContext` (see `s_pack_hover`). `RIP` must have 21 keys. To count sounds, wrap `__bps.S` methods; end that `p.evaluate` string with `0`, because Playwright calls a string whose value is a function.
- **`<details>` filled on open** (Your sets rows): the `toggle` event comes after the click, so wait for the content (`.setr .sbody > *`), not a fixed time.

## 5. After every change

1. Run `py tests/run.py` while working, and `py tests/run.py full` at the end (plus `stress` if flows, timers or saved data changed). Look at the changed-shot crops.
2. Update `DEV-GUIDE.md` only if behavior, a gotcha, the backlog or the status changed.
3. Add a line to `HISTORY.md` only for an owner decision or a notable change. Git keeps the rest.
4. Commit.
5. Tell the owner in a few lines what changed and **what to try**. Mention anything not verified. Offer to send the file.

## 6. Working with the owner

- **Who they are:** the owner plays for fun, isn't reading code, and wants short, plain answers. They check the feel and sound by hand, so say what to look or listen for.
- **One session:** they keep everything in this one session. Never suggest a new chat or session.
- **How they open the app:** on Windows, by double-clicking the file. Sometimes they use the Claude iOS app remotely:
  - To let them try a build, send `booster-pack-simulator.html` with SendUserFile (display `render`).
  - In that preview only Noctara works, because network loads are blocked.
- **Pausing:** if they say pause or stop, stop at once (end background tasks too) and resume when they say continue.
- **Taste so far:** clean over flashy ("keep it clean without changing too much"), hand-flipping over automation, and big readable Open 10 cards. They're sensitive to sound that's too loud or too regular.
- **Before the tests ran,** say so. Never call something done while a test is failing.

## 7. GitHub (since 2026-12-04)

The project lives at `github.com/ManassiaK/Booster-Lab` (public). GitHub Pages serves `main`, so **every push to `main` updates the live game** at `manassiak.github.io/Booster-Lab/booster-pack-simulator.html`.

- **Push after every commit** (owner's standing rule). Commits use the GitHub noreply email set in this repo's git config; the account rejects pushes that expose the real one.
- **Automatic tests** (`.github/workflows/tests.yml`): every push and pull request runs `python tests/run.py full` on GitHub. There is no screenshot baseline there (`tests/baseline/` is not committed), so it checks behavior, not looks. GitHub's machines are slow, so a failed run is tried once more (`legacy_saves` failed once there and passed on the next run), and the two mid-tear shots are skipped if the tear has already finished. A run that still fails lists the failing lines as annotations (readable without signing in: `/check-runs/<job id>/annotations`) and keeps `tests/logs/` and `tests/shots/` as a downloadable artifact. Check the result at `/actions`, or without signing in: `curl -s https://api.github.com/repos/ManassiaK/Booster-Lab/actions/runs?per_page=3`.
- **No feature branches** (owner, 2026-12-04: "it make testing it on my phone a lot more annoying"). Everything goes straight to `main`, so the owner can try it on the live site from their phone. Don't suggest `try/` branches.
- **Website files:** `manifest.webmanifest`, `sw.js`, `index.html` and `web/` are hand-written (not built). After changing `sw.js`'s `SHELL` list, bump `CACHE`. After a push, the live page updates within a minute or two; an installed app shows it on its next start while online.
- **Home page:** `index.html` (hand-written) is what people are pointed at: play, install steps, what's new, every version to download, questions. Its version list is read from `CHANGELOG.md` in the browser, and each version's download button points at that release's file, so a version in the changelog must also be tagged. Its pictures are in `web/` (`py tests/webassets.py`). A share link sent to the short address is forwarded to the game.
- **Releases** (`.github/workflows/release.yml`): first add a `## vX.Y (YYYY-MM-DD)` section at the top of `CHANGELOG.md` (plain lines for players), commit and push, then `git tag vX.Y && git push origin vX.Y`. That makes a GitHub release with the game file attached and that section as its notes; it fails if the section is missing. Old releases keep their files, which is the way back if a version turns out bad. Tag only when the owner asks for a release, on a commit where `full` passes.
- **Issues:** the owner logs ideas and bugs at `/issues` (templates: Idea, Bug). Read them with `curl -s "https://api.github.com/repos/ManassiaK/Booster-Lab/issues?state=open"` (public, no sign-in). Put `Fixes #12` in the commit message to close one on push. Commenting on issues needs the `gh` tool, which isn't installed here.
