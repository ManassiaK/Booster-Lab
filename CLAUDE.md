# Booster Lab

A personal booster pack opening simulator: Pokémon, Magic, Yu-Gi-Oh!, Gwent and an original set called Noctara (named Gloamreach until 2026-12-03).
The owner opens **`booster-pack-simulator.html`** by double-clicking it (so it runs from `file://`). It's one self-contained file of vanilla HTML/CSS/JS, **built from `src/` by `py build.py`**.

## Docs
- **`DEV-GUIDE.md`:** how the app works. It has the status, files and tests, features, code map, data sources and limits, rarity tiers, odds, storage, backlog and gotchas.
- **`HISTORY.md`:** what was built when, and the **owner's decisions**. Check them before changing or re-adding anything.
- **`CLAUDE-WORKFLOW.md`:** how to find, edit and test code here quickly, and how to report to the owner, and how GitHub is used (section 7: push after every commit, CI, branches, releases, issues).
- **`PLAN-faster-development.md`:** the development-tooling plan. Phases A–D are built.
- **`PLAN-modular-and-features.md`:** the modular-code plan and the ideas list. M1–M3 are built.

## Rules
- **Edit `src/`, never the built HTML.**
  - `src/shell.html` is the page. `src/css/*.css` and `src/js/*.js` are listed in page order in `build.py`.
  - Each game's own code and look live in `src/js/games/` and `src/css/games/`. Features plug in through the hooks in `hooks.js` (DEV-GUIDE section 4).
  - Each look (the whole interface in another style: Settings > Look, or the L key) lives in `src/css/looks/<id>.css` and `src/js/looks/<id>.js`, listed in `LOOKS` in `build.py`. Its CSS stays under `body[data-look=<id>]`, so it can't change Classic (the guards check). The owner kept all six (2026-12-13), so none may be removed or weakened. **Cut & Paste (`zine`) is the default** (owner, 2026-12-13); Classic is one of the choices in Settings, and the tests run in the default look.
  - `py tests/run.py` rebuilds before testing. The guards fail if the HTML and `src/` differ.
- **The deliverable stays one file.** No frameworks, npm or server. `build.py` is the only build step (owner-approved, 2026-12-03).
  - **Size:** the file may be up to 5 MB (owner, 2026-12-04; the guards check it). Small things that make it complete go in the file: the two fonts (`src/fonts/`, built in by `build.py`), later sounds. **Big optional data** (card lists, artwork) goes in separate files next to it, which the game must work without.
  - The website adds a few small hand-written files next to it (owner-approved, 2026-12-04): `manifest.webmanifest`, `sw.js`, `index.html` (the home page), `CHANGELOG.md` and the pictures in `web/`. The HTML must keep working alone from `file://`; nothing in the game may depend on those files.
- **Don't remove or weaken any feature** in DEV-GUIDE section 3. The owner wants all of them.
- **Never embed real card art, logos or card backs in the file.** They load only at runtime from the card sources (the Magic back comes from Scryfall; the three games' logos on their packs come from Wikimedia Commons; Gwent's keg just letters the name, as Commons has no Gwent logo and the real pack photos from TCGplayer's image host, owner-approved 2026-12-04; `py packart.py` rebuilds the list of photos in `src/js/games/packimg.js` when new sets come out). Pack art, Noctara, and the Pokémon, Yu-Gi-Oh! and default backs are original CSS designs. Real logos are loaded as images, never redrawn in CSS or SVG.
- **Pokémon data** comes from the pokemontcg.io team's GitHub data files. Never call `api.pokemontcg.io` from `file://`: it rejects every such request.
- **Gwent data** comes from gwent.one's API (key `data`, "no limits, please cache"): one 1.5 MB answer per visit, never one per set. Its images have no CORS, so they load as plain `<img>`.
- **APIs:**
  - Escape every API string with `esc()`, or write the markup as an `html` template, which escapes for you.
  - Respect the limits: YGOPRODeck bans your IP for an hour above 20 requests/second, and Scryfall allows 2 searches/second.
- **Code:**
  - Odds live in `TPL`.
  - Keep the `window.__bps` test hook and the dev switches (`dev.js`, `__bps.force`).
  - Bump `DV` when card normalization changes. Never change how card keys `k` are built.
  - Use `/* */` comments in the JS, not `//`.
- **Ask the owner** before building anything on the "ask before building" list in `HISTORY.md`.
- **One session:** the owner keeps all work in this one session. Never suggest new chats or sessions.

## Test
```bash
py tests/run.py               # smoke (~20 s): guards + unit + 4 quick scenarios. After every change.
py tests/run.py unit          # unit checks only (~3 s): odds, saved data, helpers. Try these first.
py tests/run.py full          # unit + all mocked scenarios + screenshot diff (~2 min). Before saying "done".
py tests/run.py stress        # after changes to flows, timers or saved data (~1 min)
py tests/run.py full podium   # only the scenarios whose name matches (tests are in tests/scenarios/<feature>.py)
py tests/run.py full --look classic   # the same tests with the page opening in another look (after changes to shared CSS or to a look)
py tests/run.py live          # real APIs, sparingly (--games pkmn|mtg|ygo, --profile <dir>)
```
Pass means `ALL PASS`. After each change, follow `CLAUDE-WORKFLOW.md` section 5: tests, changed screenshots only, docs if behavior changed, and a short "what to try" for the owner.
