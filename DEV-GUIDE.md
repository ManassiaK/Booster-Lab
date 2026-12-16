# Booster Lab: developer guide

The reference for how the app works. The rules are in `CLAUDE.md`, the past changes and the owner's decisions are in `HISTORY.md`, and Claude's working method is in `CLAUDE-WORKFLOW.md`.
**Keep sections 1 (Status) and 9 (Backlog) current after every change.**

---

## 1. Status

- **The app:** `booster-pack-simulator.html`, one self-contained file of vanilla HTML/CSS/JS (~710 KB of the 5 MB budget, about 230 KB of it the six looks; the two fonts in `src/fonts/` are built in as data: addresses by `build.py`, see `src/css/fonts.css`). The owner opens it by double-clicking, so it runs from `file://`.
- **The source:** it's built from `src/` (34 CSS and 63 JS files, each game's own in `games/` and each look's own in `looks/`, plus `shell.html`) by `py build.py`. Edit `src/`, never the built file.
- **Games:** Pokémon (the pokemontcg.io team's data files on GitHub), Magic (Scryfall), Yu-Gi-Oh! (YGOPRODeck), **Gwent** (gwent.one's API, since 2026-12-12: kegs of 5, the card frames drawn in code over the bare art), and **Noctara**, an original 250-card set drawn in code (Ember, Tide, Grove and Storm have 42: 13 Common, 10 Uncommon, 7 Rare, 3 Epic, 5 Ultra, 4 Secret; Umbra and Lumen have 41, with 3 Secrets; numbered /228 with the 22 Secrets as 229–250).
- **Looks** (2026-12-13): the whole interface in another style, picked in Settings or with the L key. There are six: Cut & Paste (a photocopied zine), Shopping Channel, Specimen Lab (a blueprint), Teletext, The Counter (a card shop's counter) and The Daily Pull (a newspaper). **The owner kept all six** ("Keep all six", 2026-12-13), so they are features like any other: don't remove or weaken one. **Cut & Paste is the default** ("make cut & paste the default", 2026-12-13): the page opens in it until a look is picked. **Classic** (the first design, unchanged) is one of the choices in Settings. They use the fonts already on the device; a built-in font for a look is a download, so ask first.
- **Final touches** (2026-12-14): the pile spreads out into the grid, dialogs and packs move in, a zoomed card leads to the next one, new cards are marked in the Binder, and phones feel it (section 3, *The feel of the page*).
- **Swipe to tear** (2026-12-15): tear the pack yourself with a swipe across its top, modelled on Pokémon TCG Pocket (section 3, *Opening*).
- **v2 is complete** (2026-12-03), plus owner extras since then. The latest are the **Open 10 top-3 podium finale**, **touch swipe-to-flip**, and a **stress-test pass**, which fixed 7 bugs (see `HISTORY.md`). Development tooling is also done: the code split, the test runner with tiers and screenshot diff, guard checks, the visual lab and the code map (PLAN phases A–C). **Phase D** (2026-12-03) added backup files, versioned saved data, unknown-rarity reporting, older-browser color fallbacks and a frame-time budget. Since then: **pack types** (Pokémon era layouts, Yu-Gi-Oh! premium packs, Collector packs for Magic and Noctara) the **chase card**, the P3 extras (**god packs**, a **play-money wallet**, **chaos packs**) and the P2 polish (keyboard and screen-reader support, long set names). Then the **modular refactor M1–M3** (`PLAN-modular-and-features.md`): `html` templates, config in one file, feature hooks and panels, and one file per game. It changed nothing visible (zero screenshot changes). Then **M5**: tests split per feature, a 3-second unit tier, `fake_set`, and dev switches (`__bps.force`), with a hidden **dev panel** (add `#dev` to the address). Then the **first Part 2 batch** (owner-approved): the **luck meter**, the **completion forecast**, **Binder search and filters**, the **set picker** extras (completion %, favorites, recent sets), **keyboard shortcuts** and **undo for resets**, with **M4** (each feature declares its own saved prefs, `savedPref`) done alongside. Then the **second batch** (owner-picked): the **settings panel**, **the rare tell**, **set completion milestones** with the **master set**, and the **achievements wall**. Nothing is in progress.
- **Last live checks** (Chrome on Windows 11, from `file://`):
  - **Full run, 2026-12-02:** all four games load, open, reveal, zoom and save, with no console errors. A second session makes no API calls. Fresh-profile defaults: Pokémon *Delta Reign*, Magic *Reality Fracture*, Yu-Gi-Oh! *Beyond the Brave*.
  - **Pack art, 2026-12-03:** all three real games load their pack art, with no console errors.
  - Changes since then were checked with the mocked and stress tests only.
- **Not checked yet:**
  - Microsoft Edge.
  - Firefox (it may block IndexedDB on `file://`; the code degrades gracefully).
  - **Vibration** on a real phone (`haptics.js`): the tests only count the ticks (dev switch `haptic`). That an iPhone ticks *during* a swipe is the least sure part.
  - **Swipe to tear** with a real finger: checked with simulated touch, and by eye on filmed swipes.
  - A real iPhone. The owner has opened the file in the iOS Claude app's preview: Noctara works there, but the real-card games can't load (the preview blocks network requests).
- **Minimum browsers:** Chrome/Edge 111+, Safari/iOS 16.2+, Firefox 113+ (container units `cqw`, mask compositing, `color-mix`).
  - Older browsers: every `color-mix` has a plain-color fallback, so they show flatter colors instead of blank areas.
  - Container units have no fallback: Noctara card text would be mis-sized there.

---

## 2. Files and testing

| File | What it is |
|---|---|
| `booster-pack-simulator.html` | The whole app, **built** from `src/`. It starts with a "built file" comment. Don't edit it. |
| `src/shell.html` | The page: head, the HTML body, and two marker lines where the CSS and JS go. |
| `src/css/*.css`, `src/js/*.js` | The source, one file per area (see section 4); each game's own code and look are in `src/js/games/` and `src/css/games/`. All the JS shares one `{ … }` block scope, in the order listed in `build.py`. |
| `build.py` | Stitches `src/` into the HTML. `py build.py --check` exits 1 if they differ. |
| `CLAUDE.md` | Rules. Claude Code loads it every session; the name can't change. |
| `DEV-GUIDE.md` | This guide. |
| `HISTORY.md` | What was built when, the owner's decisions, and the ideas that were declined. |
| `CLAUDE-WORKFLOW.md` | Claude's own notes: how to edit, test and report on this project quickly. |
| `PLAN-faster-development.md` | The development-tooling plan (phases A–D, all built). |
| `PLAN-modular-and-features.md` | The modular-code plan (M1–M3 built, M4–M6 open) and the ideas list (Part 2). |
| `tests/run.py` | **The one command.** Rebuilds if needed, runs a tier, prints PASS/FAIL lines, writes logs to `tests/logs/` and diffs screenshots against `tests/baseline/` (local only, not in git). |
| `tests/helpers.py` | Shared test code: the mock data for every source plus generated PNGs, `Ctx` (a fresh browser context per scenario), seeded packs, and the parallel scenario runner. |
| `tests/scenarios/<feature>.py` | **The tests, one file per feature**, found automatically: `odds`, `core` (html, hooks, game descriptors, prices, dev switches), `games`, `opening`, `open10`, `saves`, `pack_types`, `chase`, `god`, `wallet`, `chaos`, `a11y`, `devpanel`, `luck` (luck meter and forecast), `stats` (Your sets), `binder` (filters and big binders), `box`, `music`, `shards`, `setpicks`, `shortcuts`, `undo`, `settings`, `tell`, `milestones`, `achievements`, `feel` (moving between zoomed cards, new cards, tabs, the fan-out, vibration, phone width), `swipetear`. Shared save data for the Stats scenarios is `SEED_STATS` in `helpers.py`, and `WATCH_TOASTS` records every toast. **Read the page's words with `text(p, selector)` and `texts(locator)`** (or `__plain(el)` inside page code), never `inner_text`: `innerText` follows the look's lettering, and a look may set a heading, a button or a toast in capitals. `shot()` hides queued milestone and achievement toasts (their timing varies) unless the shot is of `#ctoast`. A file holds browser scenarios `s_<name>(b)` and unit checks `u_<name>(p)`, plus an optional `SERIAL` set. |
| `tests/test_mocked.py` | Runs the 58 browser scenarios with no real network: pack hover and sound, the single-pack flow, **swipe to tear**, Open 10 with the podium plus Binder and Stats, each real game, Skip's image waiting, old saves, backup, the Collector switch, the **chase card**, **god packs**, the **wallet**, **chaos packs**, **keyboard and screen readers**, the **dev panel**, the **luck meter and forecast**, **Stats across every set**, **Binder search** and **big binders**, **booster boxes**, **music**, **shards**, the **set picker** extras, **keyboard shortcuts**, **undo for resets**, **Settings**, **the rare tell**, **milestones** and **achievements**, and phone swipe and Open 10. Screenshots go to `tests/shots/NN_*.png`. |
| `tests/test_unit.py` | **The unit tier** (~3 s): the 30 `u_` checks in one page load, no clicking. The odds simulation (10,000 packs per game) and every pack type's odds, odds that add up, rarity tiers, card keys, god packs, the Noctara set, saved-data cleaning and migrations, the html helper, hooks and panels, the game descriptors, prices and the dev switches; the luck and forecast math, the Binder filters, the picker's saved prefs, the shortcut list, the settings prefs, milestones and the master set's foil rarities, and the achievement list. |
| `tests/test_stress.py` | 26 hostile-input scenarios, each in a fresh browser with truly random packs: switching game, tab or mode mid-animation, double-clicks, Space spam, speed changes, chained Open 10s, a hidden window, resizing, reduced motion, keyboard, corrupted or full storage, no IndexedDB, failing images, mixed touch, and phone widths. Any page error or console warning fails a scenario. |
| `tests/test_guards.py` | Browser-free rule checks (~1 s): the build matches `src/`, no embedded images or remote CSS `url()`, no `//` comments, an `esc()` lint (`html` templates escape by themselves), the Pokémon API only behind the `file://` check, the hooks exist, the size budget (5 MB), color-mix fallbacks, lines ≤160 characters, every `data-act` has a handler (and every handler a button), game names only in `games/`, and **looks that can't leak**: every rule of `src/css/looks/<id>.css` sits under `body[data-look=<id>]` (its keyframes and `@property` names start with `<id>-`), and each look has both its files. |
| `tests/test_live.py` | Checks the real sources. Per game it opens the default set and one pack, flips all the cards, zooms and opens the Binder. It reports the rarity → tier mapping, images (`blob:` vs `https:`), API calls with their CORS headers, cache hits and console errors. It writes `tests/shots/live_*.png` and `live_report.json`. |
| `tests/demo.py` | Records the shareable demo video `demo/booster-lab-demo.mp4` with the app's sound (~2 min, live Pokémon data; needs `imageio-ffmpeg`). It first tries seeds until the Noctara pulls are exciting; `--seed N` skips that. `--short` records the 20-second version `demo/booster-lab-demo-20s.mp4`. `demo/` is gitignored. |
| `tests/lab.py`, `tests/map.py` | The visual lab (renders a named state to `tests/shots/lab_*.png`) and the code map of `src/`. |
| `tests/looks.py` | **The look lab:** `py tests/looks.py <look or classic> [states] [--phone or --all]` renders that look's screens (pack, dealt, cards, pile, zoom, Open 10, Binder, Stats, Settings, the dialogs, a god pack) to `tests/shots/looks/<look>/`, from a private build that holds only that look, so several can be worked on at once. `--sheet` puts every look side by side in `tests/shots/looks/sheet.png`. |

**Setup:**
- Python 3.13 with `pip install playwright pillow`.
- The tests use the installed Chrome (`channel="chrome"`), so `playwright install` is only needed on a PC without Chrome. Set `CHROME_PATH` to use a specific browser.
- Use `py` if `python` isn't found.

```bash
py tests/run.py                            # smoke (~20 s): guards + unit + 4 quick scenarios
py tests/run.py unit                       # guards + the unit checks only (~3 s): odds, storage, helpers
py tests/run.py full                       # unit + every mocked scenario + screenshot diff (~3 min)
py tests/run.py stress                     # the stress suite (~1 min); `all` = full + stress
py tests/run.py full podium phone          # only scenarios and unit checks whose name contains a word
py tests/run.py full --look classic        # the same tests with the page opening in another look (an id, or classic); no screenshot diff
py tests/run.py --accept                   # make the current screenshots the baseline
py tests/test_mocked.py -j 1               # a suite directly, one scenario at a time
py tests/run.py live                       # sparingly: ~2-4 API calls + ~15-25 images per game
py tests/run.py live --games ygo           # one game: pkmn, mtg or ygo
py tests/test_live.py --profile <dir>      # persistent profile: a second run should make 0 API calls
py tests/test_live.py --dump <dir>         # also save raw API JSON (outside this folder; don't redistribute)
py tests/test_live.py --browser msedge     # chrome (default), msedge, chromium
```

**Expected result:**
- `ALL PASS`, with every scenario `PASS`. Fonts are blocked on purpose (`ERR_FAILED`), and each context's first Scryfall `/sets` call answers 503, which the app must retry by itself. Both are filtered as expected.
- The screenshot diff lists only the shots that changed. Look at their crops in `tests/logs/diff/`.
- Playwright's mocked "no CORS" responses don't really block a fetch, so only the live test tells the truth about CORS.

---

## 3. Features (all must stay)

**Pack screen**
- **The pack:**
  - **Floating pack:** a tiny, slow idle float (±0.4°, 3 px, 4.6 s) that fades to nothing on hover.
  - **Hover:** the pack **lifts and tilts toward the cursor**, with a glare, eased every frame so rapid hovering can't make it jump.
- **Foil wrapper:**
  - Real-pack proportions, crimped seals, pillow shading, seeded wrinkles, a crinkle texture, and a tear notch with perforation.
  - Card-count badge, small print, a highlight that follows the cursor, and a contact shadow.
- **A different face per game:**
  - **Pokémon:** a glossy burst, a featured card's art and the set logo.
  - **Magic:** a full art crop, a bronze frame, and a gold-foil set symbol in a medallion.
  - **Yu-Gi-Oh!:** YGOPRODeck's photo of the real pack front, or framed card art if there's no photo.
  - **Noctara:** matte charcoal and teal, with a foil sigil and stars.
- **Pack art:** 4 pack arts per set rotate with each opening. If an image fails, the wrapper and set name stay.
- **Rarity notice:** shown when ≥10% of a set's cards have no rarity data.
- **Pack types** (section 7):
  - **Automatic layouts:** Pokémon sets use their era's pack (vintage 11 cards, EX 9, later eras 10), picked by release date. A Yu-Gi-Oh! set with no Commons opens 5-card premium packs.
  - **Collector packs:** Magic only (Collector Booster, 15 cards, $24.99). A switch under the Open buttons shows each type's price, remembered per game. The wrapper gets a gold COLLECTOR tag and gold-flecked foil. Noctara's Collector pack was removed on 2026-12-03 (owner); packs already opened with it still count at its own odds.
  - A line under the switch says the layout and card count ("Scarlet & Violet era pack · 10 cards per pack").
- **Chase card** (one per set):
  - **Pick it** from zoom: any card, including a **missing binder card** (it opens in grey). Zoom shows every card's odds for the pack type in use ("1 in 48 packs").
  - **The pack screen** shows it with its odds, "50% chance within N packs", and the packs opened since it was picked. The Binder marks it with a gold ring.
  - **When it's pulled:** the card gets a pulsing gold ring when it turns face-up, with a big burst, a chime and a "Chase card pulled! · after N packs" toast (also after Skip). The pin then says "Pulled after N packs!" with **Pick another**.

**Opening and flipping**
- **Opening:**
  - **Swipe to tear** (`swipetear.js`, 2026-12-15; from Pokémon TCG Pocket, measured frame by frame): a thin line with a glint marks the top of the pack. Press there and swipe across: the lights drop, a thick trail of light follows the finger, the strip curls up behind it, and it crackles and ticks quietly. Let go past 60% of the way (or flick, or run off the far edge) and it bursts: a flash, the loud rip, a stronger buzz, and the strip spins away; the cards are out about a second later. Let go sooner and it heals shut, with nothing opened or paid. It works in both directions, and the cut keeps the path the finger took. A sideways swipe lower on the pack opens nothing and lights the line up instead. A god pack holds at the end of the swipe and the trail turns gold.
  - **A tap or click, the Open pack button and the keys** still open the pack by themselves, with the staged tear.
  - **Staged tear:** pinch, then a jagged rip runs left to right as the strip curls off. The card tops peek out, the body drops, and a white flash plays.
  - **Deal:** the cards **deal in face down** with a stagger.
- **Noctara card frames climb with rarity:**
  - **Common:** matte and muted, with a thin line.
  - **Uncommon:** full color with a silver frame and name bar.
  - **Rare:** a blue-steel double frame with a sheen.
  - **Epic:** violet rings on a woven foil, with a glowing name.
  - **Ultra:** a thick gold frame with a gold name bar.
  - **Secret:** full art with a rainbow frame and a rainbow tint.
  - The footer rarity symbol takes the rarity color. Under revealed cards, the Epic, Ultra and Secret labels are bold, glowing capitals.
- **Card backs:**
  - Magic, Pokémon and Yu-Gi-Oh! show their real backs, loaded at runtime and never embedded (each game's `back`):
    - Magic from Scryfall.
    - Pokémon from `images.pokemontcg.io/back.png`, 640×892. The card image host serves its back for any image it doesn't have, with a 404 status that the `<img>` still shows. Bulbagarden's 745×1040 scan refuses requests from other pages.
    - Yu-Gi-Oh! from Yugipedia (`img.yugipedia.com/e/e5/Back-EN.png`, 927×1353; YGOPRODeck's back is blurry).
  - Pokémon and Yu-Gi-Oh! keep original CSS backs in their colors, which show until the real back loads, or offline.
    `body.realback[data-game] .back` outranks them.
  - Noctara uses the default back.
- **Flipping:**
  - **Click or tap to flip** (3D).
  - Rarer cards get a **suspense pause** first: the card shakes and its back glows (Epic 350 ms, Ultra 800 ms, Secret 1300 ms).
- **Hold and drag to flip** (mouse, pen or finger):
  - Every face-down card under the pointer flips, **turning in the drag direction**, with a sparkle trail. Quick sweeps don't skip cards, and releasing never opens zoom.
  - **On touch,** a swipe only starts from a face-down card, so the page still scrolls from face-up cards and the gaps.
  - A tip line says "hold and drag" (mouse) or "swipe" (touch).
- **Rarity effects:**
  - **Rarity glow** on Rare and above; Secret gets an animated rainbow.
  - A **particle burst** on Rare and above. A Secret adds **screen shake** and a bass boom.
- **Holo foil and tilt:**
  - A rainbow sheen follows the pointer on foil-slot cards and every Epic-or-better card.
  - **3D tilt** on hover for revealed cards and for face-down backs, with a table shadow that spreads as the card lifts.
  - A slow idle shimmer on touch devices.
- **Sound:** all generated with Web Audio, nothing embedded.
  - The randomized **pack tear** follows the animation: crackle, rip, snap, thump and flutter, then a rub as the cards peek out, with a small room reverb.
  - Also a paper slide, a card-snap flip, a rising charge, rarity chimes and a boom.
  - **Mute button**, remembered.
- **Pack order:** sorted common → best, with foils last within a tier.
- **Pack summary:** new-card count, best pull, and thumbnails with **NEW badges**.
- **Reveal buttons:** **Open another** (gold) and **Open 10**. There is deliberately no Reveal all button (see `HISTORY.md`).
- **Zoom:** any revealed card, thumbnail, binder card or best pull opens a large view with tilt, holo, rarity, set, number and owned count. Double-faced Magic cards get a **Flip card** button.

**Open 10** (uses the pack type in use)
1. **All ten packs float in and tear at once,** each with its own art and tear line. A click skips the scene; reduced motion skips it too.
2. **The reveal goes pack by pack** in nearly full-width rows of big cards. Each row has "Pack N" and its summary, and phones get two lines per pack.
   - Cards flip left to right. Hits pause with a glow, then a small burst and chime.
   - Each finished row says "N new · best: X".
3. **The sticky bar** shows progress and a live rarity tally. It also has a **speed control** (Normal ≈ 19 s / Fast / **Turbo**, twice as fast as Fast, which replaced Instant on 2026-12-03 (a saved Instant default becomes Turbo; it has its own sounds, `O10.turbo.quick`: a light paper flick per card with no thud (`S.flick`), a soft riffle under each pack (`S.riffle`), and full chimes that play at once on their card, each fading out the one before in 60 ms (`S.chimeT`)); it starts each visit at the Settings speed, Normal by default, and a change here lasts for the visit) and **Skip** (also Space). Normal is 125 ms per card, 366 ms between packs, pauses of 209/418/732 ms (made 10% slower, then 5% faster, on 2026-12-03).
4. **Skip and Space wait for every image** to download and decode first ("Getting your cards ready… n of N images", up to 10 s).
5. **No spoilers:**
   - Face-down cards have no tooltip and no zoom.
   - The summary and chips appear only at the end.
6. **Top-3 podium finale:**
   - The three best distinct cards, with the best in the middle: bigger, with a "Best pull" tag and a pulsing glow. Each card shows its rarity and name.
   - The podium starts face-down and turns #3, then #2, then the best one after a charge, with burst, chime, and shake + boom for a Secret.
   - It's already face-up when you return to the tab, after a hidden-window finish, and with reduced motion.
7. Leaving the tab or hiding the window mid-reveal finishes the reveal.

**Extras**
- **Booster box** (**Open a box** next to Open 10, or X): a whole box of the pack type in use. 36 packs for Pokémon boosters and Magic Play Boosters, 12 for Magic Collector Boosters, 24 otherwise (TPL `box`, else `BOX.size`).
  - Costs 85% of the packs bought one by one (`BOX.discount`); the button shows the count and price. The wallet checks the box total.
  - **Guarantee**, like real boxes: at least 75% (`BOX.guar`) of the Ultra-or-better cards expected in the box. While a box is short, a pack without one is drawn again, before anything is recorded.
  - **Every pack tears at the start** (owner, 2026-12-03), like Open 10's tear scene: all 12, 24 or 36 on screen at once (`fitR10` picks the columns that give the biggest packs that all fit, preferring a full last row: 36 is 12×3 on a laptop, 9×4 on a phone). The float-in and the tearing are squeezed (`R10.spread`, 720 ms) so the scene lasts about 2.3 s; about 3 packs make the sound. Click skips it.
  - Then it runs on the Open 10 engine at Fast speed; the bar's speed buttons change it for that box only. The podium still shows the top 3, and a **box summary** adds the cost and saving, the guarantee ("at least 3 · you got 5"), and the box's top 10 cards (zoomable). **Open another box** repeats it. Badge: Box breaker.
- **Noctara's pack** has 8 cards since 2026-12-04 (`TPL.orig[0]`: 4 Common, 2 Uncommon, a foil slot, a rare slot; it had 5 and 3). `renderReveal` deals 8 cards as two rows of 4. The old 10-card template stays as `booster10` (`pick:1, gone:1`): migration `STEPS[4]` (SCHEMA 4) files the Noctara packs already opened under it in `ss.pt`, so Stats' "expected" keeps their odds; it isn't a pick, so the High roller badge ignores it. Open 10 is then 80 cards and a box 192.
- **One card at a time** (`stack.js`, `stack.css`; on by default, `prefs.stack = false` turns it off in Settings): a single pack is dealt as a pile (`.grid.stack`) instead of the grid. It reuses the grid's `.slot` cards and `flipSlot`, so suspense, sounds, the rare tell, chase, god packs and the summary work unchanged. `stackTap` flips the top card (`.cur`), or sends a face-up one away (`.gone`) and flips the next; after the last card it calls `renderReveal(true)`, which draws the grid because every card is up. `fitStack` sizes the card by the width (phones) or the height above the buttons (computers), `STACK` holds the numbers. Coming back to a half-turned pack restores the pile at the same card. The dev switch `grid` forces the grid: `Ctx` sets it unless a test asks for `Ctx(b, stack=True)` (`tests/scenarios/stack.py`).
- **Real-pack wrappers** (2026-12-04): a game with `flat:1` in its descriptor (all five now; Noctara and Chaos since the same day) gets `packCut(seed, true)`: straight-cut crimps 6.6% tall, with the body pinched in 1.3% under them, and `.pf.flat` styles (ridged `.pseal`, no fine print). Each front is the game's `wrapper()` plus `games/<game>.css`, laid out like a real pack: Pokémon `.psw` corner bands, `.parch`, `.plogo`/`.pname`, `.pband`; Magic `.tint` (the art enlarged 8x as the wrapper color), `.pbadge` as the count, `.pmed`/`.picon` set symbol, `.ptype` band (gold for Collector, which hides the shared `.pcol` tag); Yu-Gi-Oh! silver `.pseal`, `.ped`, `.p1st`, `.pper` under the `.print` image. Each game's logo (`brand` in its descriptor, a Wikimedia Commons address; `brandImg(g)` in `pack.js`, `.pbrand`) loads at runtime and is dropped if it can't; Magic's dark logo is inverted to white with a CSS filter. Yu-Gi-Oh!'s shows only when the set has no pack image of its own (that image has the logo already).
- **Real pack photos** (2026-12-04): `packImg(set, T)` in `pack.js` puts the set's real booster pack over the drawn wrapper in `.pphoto` (the drawn one stays underneath as the fallback: no photo for the set, or the image can't load). The photo is TCGplayer's product image (`tcgplayer-cdn.tcgplayer.com/product/<number>_in_1000x1000.jpg`). `src/js/games/packimg.js` (`PACKIMG`) lists the product number per set, with a crop box when the photo has a white margin (most Magic ones are square); a game with `photo2` in its descriptor (Magic) has two per set, the second for the picked pack type (Collector). **That file is generated: `py packart.py` rebuilds it** from tcgcsv.com (a daily copy of TCGplayer's catalog, which has no CORS headers, so the page can't read it itself), Scryfall's set list (`tcgplayer_id`) and the Pokémon data files; it needs Pillow and makes about 800 small requests. Run it when new sets come out. Yu-Gi-Oh! keeps YGOPRODeck's `set_image`.
- **Background preloading** (`preload.js`): on the first `set:selected`, after `PRE.start` ms, `preload()` reads every picker game's set list, then fetches each game's likely sets round-robin (`preWanted`: remembered, favorites, recent, the `PRE.newest` newest with the game's `prefer` first; at most `PRE.perGame`), one at a time, each after `requestIdleCallback`, pausing while `st.loading` and `PRE.gap` ms between sets. The cards go to `PRE.mem` (memory only, so they don't push opened sets out of the 18 saved ones); `selectSet` and `autoPick` read `preGet(ck)` after the saved copy, await `PRE.busy` instead of fetching twice, and `selectSet` saves the set once chosen. `hostTurn` in `sources.js` spaces all calls to Scryfall 520 ms apart, so a preload and a chosen set together stay under its limit. Skipped when `navigator.connection.saveData`, offline, or with the dev switch `nopre`, which `Ctx` sets unless a test asks for `Ctx(b, preload=True)` (`tests/scenarios/preload.py`).
- **Foils** (`foil.js`, `foil.css`): every foil is drawn by `foilHTML(c,on,t)` (reveal, Open 10, podium, zoom, Binder). It asks the card's game (`foilGame`: the set key's game for a Chaos card, else the open set's) for the kind, `GAMES[g].foil(c,t)`, and writes `<div class="holo h-KIND">` with the picture's place from `GAMES[g].box` (`[left,top,right,bottom]` in % of the card) as `--l/--t/--r/--b`. Kinds: `sheen` (whole card), `art` (picture only), `cosmos` (bubbles and rings in the picture), `reverse` (all but the picture, smooth), `lines` (etched lines lit by a band of light), `prism` (cross-hatch in the picture), `stars` (glints), `rainbow` (pastel wash, `overlay`), `gold` (`color`). A game with no `foil` gets `sheen`; a kind that needs the picture falls back to `sheen` when the game has no `box`. `.holo` blends as `hard-light` so it shows on pale and dark print; `::before` is the rainbow seen through the kind's mask `--m`, `::after` the glare. The light's place is `--hx/--hy` (registered with `@property` so they can animate): they drift on a 6 s loop and take `--mx/--my` while the card is tilted (`.hov`). To add a kind: a `.h-NAME` rule in `foil.css`, and add it to `FOILBOX` if it needs the picture's place.
- **Texture** (`foil.js`, drawn in `depth.css`): `GAMES[g].tex(c,t)` names a texture (`swirl`, `weave`): an `i.tex` over the foil with light-and-dark ridge lines (`overlay`), strongest near `--mx/--my`. The "window" (art sliding against the frame) was built and removed the same day: see HISTORY.
- **Physics** (`spring.js`): `spring(draw,k,d)` is a damped spring over named numbers (`to`, `snap`, `kick`, `stop`, `done`), all run by one frame loop (`SPR`). **Tilt** (`bindTilt`, `TILT`): the lean toward the pointer goes through a spring (`el._lean(rx,ry,scale%)`, `el._flat()`, also used by `gyro.js`); `hov` and the inline transform are cleared when the spring comes to rest, so the pile's sway resumes without a jump. **Slow roll** (`stackSwipe`, the pile's face-down top card): a sideways drag turns `.inner` by hand (`rotateY`, a spring with `STACK.rk/rd`; `STACK.turn` of the card's width is a full turn); released at `STACK.over` degrees or more it springs to 180 and `flipSlot(c,e,'roll')` reveals it (mode `roll`: no suspense pause; `card:revealed` says `click`), else it springs back. (Peek, hold to lift the card, was removed: HISTORY, 2026-12-05.) The slot has class `rolling` meanwhile and the click that ends it is swallowed. Not with reduced motion. Test: `stack_roll`. Dragging and flicking a face-up card was built and removed (HISTORY, 2026-12-05).
- **Pack hitbox**: `#pack::before` extends the pack's hover and click area beyond its edges (`pack.css`), and `bindPackTilt` spreads the tilt over the pack plus `PACKPAD`; the glare still follows the pointer on the pack itself. Cards: `.slot::after` adds a small margin (less than half the grid gap; larger on the pile), behind the card's own parts.
- **Glow** (`glow.css`): **rays**: `slotHTML` adds `i.aura` to Ultra and Secret cards, behind the card; face-up, `::after` is slowly turning rays (the bloom, a blurred glow in `::before`, was removed: HISTORY, 2026-12-05); `rayin` bursts them out as the card turns (not on a restored card, `nodeal`); on the pile only the top card shines. **The gleam**: `foilHTML` adds `i.gleam` for tier 5 and up, a ring masked to the card's edge with a conic light whose angle `--ga` (`@property`) turns; hidden on `.bface` and `.mini`. **God pack**: `openPack` asks `godPrelude(pack)` (extras.js) for a wait before the tear (`GODFX.pre` ms): `#godveil` darkens the page, `.packbox.godglow` pulses gold, a charge sounds; `pack:shown` lifts the veil (`godVeilOff`, also on a timer) and gold sparkles rise for `GODFX.rise` ms (`FX.rise(el,tier,ms)`); `.grid.godpack` deals slower, on a gold mat with rays (`::after`). Single packs only, none with reduced motion.
- **Fast clicks** (`reveal.js`, `stack.js`): `openPack` called while a tear plays (the button, a key, or a click on the pack itself) runs `st.skipTear` (the reveal, at once; the timer is cleared). `flipSlot` races its suspense pause against `slot._skip`, which a click on the charging card calls (`events.js`; on the pile, `stackTap`). On the pile a click on a turning card also sets `slot._on`, and `card:revealed` then sends it on. `STACK.quiet` swallows slot clicks for 600 ms after the pile lays the pack out, when the clicks came less than 400 ms apart (`STACK.last`). Test: `stack_fast`.
- **Flip smoothness** (`depth.css` part 7, `particles.js`): foil animations (`.holo`, `.gleam`: registered custom properties, so each one is a style and paint pass per frame) run only on `.up` cards and pause while `data-state=busy`; on the pile, non-top cards have no `.holo/.gleam/.tex/.lit/.aura` and no paper layers; the aura starts 0.3 s after `.up`; `.inner` and the camera's `.grid` have `will-change:transform`. Sparks are sprites (`FX.sprite(color,star)`, one `drawImage` each; Secret hues in 12 steps so there are few sprites) on a canvas capped at 2x pixel density. Don't add a per-frame custom-property or `background-position` animation to face-down or hidden cards.
- **Camera** (`camera.js`): on `card:charging` for Epic or better, `.grid` scales up slowly about the card (`CAM.in` by tier) and `#camvig` darkens the screen's edges (`CAM.dark`); on `card:revealed` it jumps to `CAM.punch` and settles back in `CAM.out` ms. Web Animations on `.grid` only; nothing with reduced motion; a timer lets go if the card never turns.
- **Curl** (`depth.css`): a foil single-pack card has the class `curl` (`slotHTML`): light on its two long edges, shade along the middle (`.front::after`) and a wider, softer table shadow. Shading only; the outline stays straight.
- **Particles** (`particles.js`, the `#fx` canvas): every spark has a soft glow under it; `FX.burst` on Ultra or better (`FX.ring`, at scale 0.8 or more) also sends out a ring of light; `FX.rise(el,tier)` makes sparkles keep rising off a single-pack Ultra or Secret card for `FX.motes.ms` after it turns (an emitter in `FX.em`, measured each frame so it follows the card; gone when the card leaves the page). None of the two with reduced motion.
- **Tilt by moving the phone** (`gyro.js`): Settings switch (shown on touch devices, pref `gyro`, off by default). `gyroOn()` asks for motion permission where the browser has `DeviceOrientationEvent.requestPermission` (iPhone: only after a tap, so a saved "on" asks again on the first tap of a visit) and listens to `deviceorientation`; `gyroMove` turns beta/gamma, relative to a slowly following "level" (`GYRO.ease`), into the same tilt, `--mx/--my`, `--tx/--ty` and `hov` that `bindTilt` sets, once per frame, on the zoomed card or else the face-up single-pack cards (the pile's top card). Nothing with reduced motion. Dev switch `gyro` offers it without a touch screen.
- **Depth** (`depth.css`; single-pack `.slot` cards only, all plain page elements): **thickness** `--ct` (1.4% of the card's width): `.back` and `.front` sit half of it apart (`translateZ`) with two paper-colored layers between (`.inner::before/::after`); **light**: an `i.lit` on each face (added in `slotHTML`) shows a highlight and a shade placed by `--mx/--my`, the table shadow slides by `--tx/--ty` (all set in `bindTilt`), and `.lit::after` sweeps once when a card flips; **the pile** (`stack.css`): every card under the top one is 2.5 px lower (`--d`, up to `STACK.pile`) and lies askew (`--sr`, `--sx`, set per card in `stackDraw`), the whole pile stands `--rem` steps high and the label keeps its place; its top card sways (`sway`, off with `body.reduce`, on hover and while charging); **the table**: `.grid::before` is a playmat tinted with the game's colors, behind the cards (`.grid` has `isolation:isolate`), taking no room.
- **Card shape**: every card frame's CSS is `aspect-ratio:var(--ar,63/88)`. `state.js` sets `--ar` on the body from the game's descriptor field `ar` (only Yu-Gi-Oh! has one: `'59/86'`, the narrower Japanese size, so its images aren't cropped). `arNum()` is the same as a number (for `fitStack`); `arOf(c)` gives a Chaos card the shape of the game it comes from, in the single-pack cards and the zoom (Chaos's Open 10 and summary thumbnails use 63/88).
- **Phone layout** (≤600 px wide, `responsive.css`): opening a pack needs no scrolling. The header is one row (the logo without its name), the game chips one row (no color dots), and the pack's height is `100dvh - 384px` (190–520 px). `fitGrid()` in `reveal.js` sizes the dealt cards: it tries 2–6 columns and keeps the widest card whose rows fit between the header and the buttons (`FIT`; never under 62 px wide, so a 15-card pack on a very short screen scrolls a little). When the width limits the cards and height is left over (an iPhone 16 Pro Max, 440 px wide, most of all as an installed app), the rows spread into it (row gap up to `FIT.gyMax`), and the rarity labels and NEW badges scale with the card. While the cards are dealt (`body:has(#stage>.grid)`), the header row is hidden and the game and set buttons shrink to 30 px, which gives the cards about 80 px more; they return with Open another. A card can be up to 34% of the width. It runs when the cards are dealt and when the width changes, not on height changes, because iPhone Safari's toolbar resizes the page while you scroll. The installed app uses a black status bar, so the header sits below it.
- **Website extras** (since 2026-12-04 the game is also at `manassiak.github.io/Booster-Lab/`; `share.js`):
  - **Share links:** `?g=<game>&s=<set id>` opens that set (saved as hand-picked); adding `&p=<card keys joined by |, * after a foil>` shows that pull as "A shared pull", face up, tap to zoom, and saves nothing. **Share this pull** sits in the pack summary (not in Chaos: `share:false`), **Copy link to this set** in Settings. A phone gets its share sheet; elsewhere the link is copied. Opened from a file, links still point at the website (`SHARE.site`). The address is cleaned after a link is read; unknown games, sets and cards are ignored.
  - **Link previews:** `og:` tags in `shell.html` and `index.html`, with `web/preview.png` (a Noctara pack; redraw with `py tests/webassets.py`, which also draws the icons). The preview and the home page's three pictures show the page as a new visitor sees it, in the default look (Cut & Paste since 2026-12-13); `py tests/webassets.py pictures` redraws only those four, not the icons. They are saved in 256 dithered colours, which keeps the preview under 300 KB (some chat apps skip a heavier one). The home page itself, the icons and the installed app's start-up colour keep the first design's dark colours.
  - **Install and offline:** `manifest.webmanifest` and `sw.js` (registered only on https). The service worker serves the page network-first, so a push shows at once, and from its saved copy offline; the two web fonts cache-first. It doesn't touch card data or images: the page already saves those. `index.html` forwards the short address to the game and keeps the `?…` part.
  - Tests: `s_share_links`, `u_web_files`. The service worker can't run from `file://`, so check it on the live site.
- **Background music:** a generated ambient loop (slow-swelling pads over Fmaj7 Em7 Dm7 Cmaj7 that overlap bar to bar, a low drone, now and then a far-off bell; no drums), through a warm low-pass, a long feedback echo (`MUSIC.echo`, `MUSIC.fb`) and a gentle saturation. On by default at **10% volume** (`MUSIC.vol`); it starts at the first click or key (browsers need one) and fades in. Its own volume and an off switch in Settings; Mute silences it; it dips under an Ultra (1.6 s) or a Secret (2.6 s); it pauses while the page is hidden.
- **Shards** (opt-in, Settings): every duplicate you pull breaks into shards (Common 1, Uncommon 2, Rare 5, Epic 10, Ultra 25, Secret 50), and shards make a missing card (8× that: 8, 16, 40, 80, 200, 400). Tap a missing card in the Binder, then **Make it** (greyed out when you're short). One pool for every game; the pack summary, Open 10 and box summaries say how many a pack gave, and the Binder shows the total. Made cards count in the collection, not in the pack stats. Badge: Shard smith.
- **The rare tell:** in a single pack, a face-down Ultra or Secret shows a faint band of light rising up its back, and hums low when you point at it or focus it. Flipping it ends the tell. On by default; Settings turns it off. With less motion it's a still glow. Open 10 has none.
- **God pack:** about 1 pack in 500 (any game, single or Open 10) has nothing below Epic, all foil. Only in sets with a full pack's worth of Epic-or-better cards.
  - **Single pack:** a gold flash at the tear, a "God pack! Every card is Epic or better" banner, gold-glowing backs, a charge and a chime.
  - **Open 10:** the row turns gold with a God pack tag when its turn comes (no spoilers), and the finished summary has a God pack chip.
  - Counted in Stats (a fun fact). The odds, Expected and card chances all include it.
- **Play-money wallet** (opt-in, Stats → Money → Play-money wallet):
  - Starts with $50 and adds a daily allowance ($10 by default, editable) for each day since the last visit, up to 30 days.
  - Each pack costs its price. The pack screen shows the balance and how many packs it buys.
  - With too little money the Open buttons are disabled, and tearing the pack shows "Not enough play money". Add $20 and Turn off are in Stats.
- **Chaos pack** (the fifth game chip):
  - Mixes Noctara with the remembered set of each real game whose cards are already saved in this browser. It never downloads anything; a line says what's in the mix.
  - 10 cards: 5 Common, 3 Uncommon, a foil (U30/R45/Epic25) and a rare slot (R55/Epic25/Ultra15/Secret5). Drawn from all the mixed cards at once, so bigger sets turn up more. $4.99.
  - Its own wrapper (a swirl of the games' colors behind a gold question mark) and the default card back.
  - Each card goes into **its own set's collection**. The chaos set keeps only its own stats.
  - **No Binder tab** (owner, 2026-12-03): the tab is hidden while Chaos is picked, since each card already shows in its own set's binder. B and / do nothing there, and there's no "Pick a chase card" button (it opens the Binder). `binder: false` on the game; `hasBinder()` in `views.js`.

**Collection and stats**
- **Binder** per set:
  - Owned cards with ×count, and missing cards as dark placeholders.
  - **Big sets** (400+ cards after the filters) draw 120 pockets at a time as you scroll, and only load images for what's drawn; smaller ones draw at once.
  - A completion bar, filters (All, Owned, Missing) and sorting (number, rarity).
  - **Milestones:** owning 25, 50, 75 and 100% of a set is celebrated (a toast, a burst and a sound: one bell note of its own for 25, 50 and 75%, the Secret chime for 100%) once the pack's cards are all shown; a pack that crosses several shows the highest. A complete set gets a gold **★ Complete** mark here and **★ 100%** in the picker.
  - **Master set:** "✦ Master set: n of N as foils", where N counts the cards whose rarity can come as a foil in that set's packs (god packs included: a Yu-Gi-Oh! booster only foils Super Rare and up, Noctara never has a foil Common). Foils count from 2026-12-03; zoom says "✦ Pulled as a foil". Finishing it is celebrated too.
  - **Search and filters:** search by name or number (it narrows as you type), any rarity the set has, duplicates only, and the game's own filters: Noctara's element and type. "Showing n of N" and **Clear filters** appear while one is on. They reset when the set changes.
- **Stats** covers every set at once (since 2026-12-03; it no longer follows the set picked on the Open tab):
  - Packs, cards, unique cards owned, and sets opened (and how many are complete).
  - **Your sets:** one row per set opened, most packs first: packs, owned of the set's size with a bar, Epic+ pulls, spend and luck. The set in use says "open now". A row opens to that set's own detail: its luck, most-pulled card and what's still missing, the **forecast**, its expected vs actual table, its own price, and **Reset <set>**. The detail is built when the row opens. A set whose cards are no longer saved in this browser still has its row (it says so, and can be reset).
  - **Fun facts** (every set): best pack ever, % new, foils, duplicates, most-pulled card (and its set), longest Secret drought, Rare-or-better cards still missing in your sets by rarity, packs today, days opening, and streak.
  - **Luck meter:** your Epic-or-better pulls against chance, as a percentile ("luckier than 78% of openers") with a bar. Overall (packs opened since the meter arrived, 2026-12-03, which it says), plus your luckiest and unluckiest set with 2+ sets. Each set's own luck (every pack opened there, from its rarity counts and the pack types opened) is in its row. It needs 5 packs.
  - **Forecast** (in a set's row): for the pack type in use, about how many packs (and dollars) for an even chance to finish the set, and the 90% mark; the same for the chase card ("Pulled!" once it's yours); and the chance the next pack has a card you don't own.
  - **Achievements wall:** 36 badges in 7 groups (packs, pulls, collection, games, money, time, fun), with how many are earned, the 3 latest, and the full list (locked ones show how to earn them). A new badge is announced after the pack's cards are shown, with a sound of its own (two soft notes going up); progress from before achievements arrived counts quietly ("earned earlier").
  - **Best pull ever** (zoomable).
  - **All sets:** expected vs actual pulls per pack, with how many of each rarity you own, every set added together (expected weighted by each set's packs; a set whose cards aren't saved is left out, which it says). Each set's own table is in its row; expected there is averaged over the pack types actually opened.
- **Money spent (for fun):**
  - What the packs would have cost: the total, per game, per Ultra-or-better, per Secret, and the current drought since the last Secret. Each set's spend is in its row of Your sets.
  - **Edit prices** per game with **Reset to defaults**; an optional price for one set is in that set's row. New prices only affect later packs.
  - Default prices: Pokémon $4.49, Magic $5.49, Yu-Gi-Oh! $4.49, Noctara $3.99. The Magic Collector Booster has its own price ($24.99); a set's own price is for the regular pack.
- **Backup:** **Save a backup file** downloads the collection, stats and settings as `booster-lab-backup-<date>.json`. **Restore from a backup** checks the file, shows what it holds, asks, replaces everything and reloads on Stats with "Backup restored."
  - Not-a-backup files and files from a newer version are refused with a message.
  - After 100 packs since the last backup (or with none), the line turns gold: "Back up your collection?" It shows on Stats only, never over the opening.
- **Saved data:** saved sets and their size, saved images and a storage estimate, plus **Clear saved images** and **Clear saved set data**. The collection stays.
- **Resets:** **Reset <set>** (in the set's row of Your sets) and **Reset everything**, each with an in-page confirm dialog.
  - **Undo:** after either reset, a toast offers **Undo** for 15 seconds (or press U). Opening a pack in that time ends the chance, since undoing would erase that pack.

**Other**
- **Settings** (the gear in the header, or the , key): volume, music (on/off and its volume), Open 10 speed (where Open 10 starts each visit; Normal unless changed here), motion (match the device, less or full), the rare tell, shards, the game to start with (or the last one played), and the **look**. Each saves at once.
- **Looks** (`looks.js`, `src/css/looks/`, `src/js/looks/`; Settings > Look, or the **L** key for the next one, which names it in a toast): the whole interface in another style. The page opens in **Cut & Paste** until one is picked; **Classic** is in the list too. The choice is saved (`prefs.look`: a look's id, or `classic`; none means the default) and also sets the phone's bar color. A look changes how things are drawn and may add decoration (a news masthead with headlines about your pulls, a TV ticker, a blueprint's title block, a teletext header); it never changes what the app does, the cards' own art, or the odds. Under every look the main controls stay uncovered, and on a phone the pack with its buttons and the pile with "Open another" still fit one screen (tested: `tests/scenarios/looks.py`, with Classic as the control).
- **The feel of the page** (`feel.css`, 2026-12-14; the same in every look; none of the movement with reduced motion):
  - **The pile spreads out:** the tap after the last card sends every card from the pile to its place in the grid (`fanOut` in `stack.js`, `FAN`), with a soft riffle. A card leaving the pile makes a quiet swish (`S.swish`).
  - **The next pack drops in** (`dropPack` in `pack.js`) on Open another and on a newly picked set. Opening it at once cuts that short.
  - **Dialogs** fade in and out, and a zoomed card grows out of the card that was clicked. A dialog that is fading can't be clicked.
  - **From one zoomed card to the next** (`browse.js`): arrows at the sides, the arrow keys, or a sideways swipe. The list is where the card was opened from: the pack (never a face-down card), a summary's row, an Open 10's cards, or the Binder as it is filtered. The best pull on Stats is a single card, without arrows.
  - **What a pack added** (`collect.js`): the summary says "73 of 250 collected +65" with a bar that grows (not for Chaos). New cards put a dot on the Binder tab, NEW on their pockets and a **New** filter in the Binder, until the Binder is left; this lasts for the visit and isn't saved. The dot waits until every card is shown, so it gives nothing away.
  - **Tabs keep their place** (the Binder per set); pressing the tab you're on scrolls to the top.
  - **Phones:** buttons give under the finger, quick taps don't zoom the page, the page behind a dialog stays put, the words say "Tap", and nothing is ever wider than the screen.
  - **Vibration** (`haptics.js`; on where the phone can, Settings turns it off): small ticks along a swipe to tear and a strong one as it bursts, a tick for the tear and for each card, stronger from Epic up; in an Open 10 only Ultra and Secret.
- **Keyboard and screen readers:**
  - Zoom, the set picker and the confirm dialog keep focus inside (Tab wraps) and give it back to whatever opened them. If that was re-rendered, focus goes to the card with the same key.
  - Arrow keys move between the cards of a pack and between binder cards (up and down jump a row), and from one zoomed card to the next. Binder cards, owned or missing, are focusable.
  - **Shortcuts** (press **?** for the list): O opens a pack (on the cards screen, the next one), T Open 10, P the Open tab, B Binder, S Stats, / search the Binder, C choose a set, M mute, U undo a reset, `,` Settings, L the next look. Not while typing, with Ctrl/Alt/Cmd, or behind a dialog.
  - A polite live region reads out each card as it flips, the pack summary, each finished Open 10 pack and its best pull, and god packs. The chase toast is a status message too.
- **Long set names:** smaller type on the wrapper past 20 and 34 characters (at most 3 lines), and the set button shows the full name on hover.
- **Choosing a set:**
  - Game chips, and a **set picker** with search, newest first.
  - In the picker: your **completion %** next to each set you've pulled from, a **☆ star** to make a set a favorite, and (when not searching) **Favorites** and **Recent** (the last 5 sets opened in that game) above **All sets**.
  - Remembers the last game and the last set per game.
  - The first-run default per game is a normal set (section 5). A set picked by hand is never replaced.
- **Loading:**
  - Progress ("Loading X… 250 / 412 cards"), a slow-load hint after 5 s, and automatic retries.
  - An error screen with Retry, Pick another set, and Play Noctara (offline).
- **Layout:** 5 cards per row (6 for 11- or 12-card packs, so 15 cards make 3 rows of 5), 3 on phones. Honors `prefers-reduced-motion` (Settings can override it either way).

---

## 4. Code map (`src/`)

**`py tests/map.py`** prints every file with its top-level names and line numbers (`py tests/map.py open10`, `py tests/map.py -n bulk`). Use this table for the overview.

The JS files are concatenated, in `build.py` order, into one `{ … }` block. Function declarations hoist, top-level `const`s don't, and startup runs last (`start.js`). Many lines are still minified.

| Area (file) | Key names |
|---|---|
| CSS (`src/css/`) | `base` (theme vars `--bg --panel --line --dim`, `--t1..--t6` rarity colors, the default `--g1/--g2`, the layout), `pack` (wrapper `.packbox .pack .ptilt .pbase .ptop .prip .pf`), **`games/<game>`** (its `body[data-game=…]` colors, its wrapper front `.g-<game>` with its long-name and Collector tweaks, its card back; Noctara's also holds the card frames `.oc .ot1..6`), `tear` (the tear, the Open 10 tear scene, pack types, Collector tag, long names), `swipetear` (the line `.pguide`, the lifting strip `.plift`, the light `#trace`), `cards` (`.slot .tilt .inner .back .front`, `body.realback`, holo), `open10` (summary, `.bulkbar .brows .brow .minis .mini .podium .pc`), `chase`, `extras`, `binder`, `stats`, `modals`, `devpanel`, `responsive` (the phone rules and the reduced-motion list). Order matters: `games/` sits between `pack` and `tear`, as the faces did in the old `pack.css`. |
| HTML shell (`shell.html`) | Header (tabs, mute), `#games`, `#setbtn`, `#stage`, footer, modals `#zoom` `#picker` `#confirm`, `<canvas id="fx">` |
| Utilities (`utils.js`) | `$`, `$$`, `wait`, **`esc`**, `hash`, `rng`, `natcmp`, `localDate`, `reduced` (a `let`: Settings can override it), and **`html`** (see *Templates* below): `raw(s)`, `Raw` |
| Hooks (`hooks.js`) | `on(name, fn)`, `emit(name, …)`, `allowed(name, …)` (any listener can veto), `act({name: fn})` (button handlers), `onInput(selector, fn, live)`, `panel(where, {order, html})`, `panels(where, …)`, `shortcut(key, label, run)` (`KEYS`), `achievement({…})` (`ACHS`), `expose({…})` (adds names to `window.__bps`). See *Hooks* below. |
| Dev switches (`dev.js`) | `DEV`, `force(o)` (`__bps.force({god: 1, wallet: 300, date: '2027-01-01', seed: 42})`, or `window.__bpsDev` before load), `devTake(k)` (uses up one forced god pack), `seedRandom(n)`. `look: 'classic'` (or a look's id) is the look a page opens in when none is saved. Features read `DEV` or listen to `dev:force`. |
| Dev panel (`devpanel.js`, `devpanel.css`) | Shown only while the address ends in `#dev`: a god pack next, the wallet balance, +1 day / real date, a seed, and two test sets from Noctara's cards (`DEVSETS`: *small*, 2 per tier so tiers run out; *hits*, Epic and up), loaded through `selectSet(game, {id, name, cards})`. `devPanel()` redraws it on `dev:force` and after packs. Its actions are real: they change saved data (a test set keeps its own collection; Reset this set clears it). |
| Config (`config.js`) | The numbers to tweak: `DEFAULT_GAME`, `PRICE` (per game), `WALLET`, `BACKUP_EVERY`, `TEAR`/`TEAR_END` (a tap's tear), `TEAR_SWIPE`/`TEAR_SWIPE_END` (after a swipe), `TRACE` (the swipe: how far opens it, flick, follow, curl, crackle), `SUSPENSE`, `O10`, `R10` (tear scene timings; `spread` and `fit` for a box), `RIP` (21 rip-sound keys), `BOX` (box discount, guarantee, default size), `SHARDS` (what duplicates give and cards cost). The odds stay in `TPL`/`GOD`. |
| Storage (`storage.js`) | `LS` (prefix `bps.`), `isObj`/`obj`, **`SCHEMA`**, `STEPS` (numbered migrations), `cleanData(raw)` (validate + migrate; used at load and on restore), **`savedPref(key, check)`** (`PREF_CHECKS`, `fixPref`, `objPref`: each feature declares its own prefs), `COL`, `STATS`, `prefs`, `money`, `priceC(game, sk, type)`, `keyPrice(key)`, `getCache`/`putCache` |
| Image cache (`imagecache.js`) | `IMG` (IndexedDB `bps-img`; queue of 3 at once, ≥110 ms apart; `noCors` hosts), `IMG.src(url)`, `IMG.prefetch`, `hydrate(root)` (turns `img[data-src]` into loaded images) |
| Sound (`sound.js`) | `S`: `init`, `tearStage(phase, vol)`, `tearAt`, `tear(vol)`, `noise`, `tone`, `rub`, `snap`, `bus`, `crackle`, `rip`, `thump`, `slide`, `flip(g)`, `flipT`, `tick`, `charge(tier, ms)`, `chime(tier)`, `chimeQ(tier)`, `boom` (settings: `RIP` in `config.js`) |
| Particles (`particles.js`) | `FX.burst(x, y, tier, scale)`, `shake`, `flash` |
| Rarity and odds (`odds.js`) | `TIERS`, `UNK` (unrecognized rarity names, per game), **`TPL`** (pack types per game), `packTypes(set)`, `packType(set)`, `packSize(type)`, `byTier`, `slotDist`, `roll`, `GOD`, `canGod(set, type)`, `godType`, `buildPack(set, type, god)`, `expSlots`, `expected(set, type)`, `expectedMix(set, ss)`, `cardChance(set, card, type)` |
| Games (`games/*.js`) | One file per game, in chip order: `noctara` (`ELEM`, `ODATA`, `OTIER`, `OFLAV`, `OSET`, `oArt` (procedural SVG), `oFace`, the `goorig` button on load errors), `pkmn` (`tierPkmn`), `mtg` (`tierMtg`, the real back), `ygo` (`YGO_SPECIAL`, `YGO_NOT_PACKS`, `tierYgo`), `gwent` (`GW` (the one fetch), `GW_SETS` (data set name → name, date), `GW_FACT` (faction colors), `tierGwent`, `gwAll`, `gwOwn`, `gwSetOf`, `gwFace` (the frame)), `chaos` (`chaosSources`, `chaosCards`, `chaosInfo`). Each sets `GAMES.<id>`: the fields are listed above `GAMES` in `sources.js`. |
| Card sources (`sources.js`) | `getJSON` (timeout + retries), **`DV`**, **`API`** (every source address), `PKGH`, `SCRY`, the list of `GAMES` descriptor fields and `GAMES` itself (filled by `games/`), `getSets` |
| State (`state.js`) | `st`, `setKey`, `setCol(set)` (the collection a set's cards count in), `renderControls`, `applyBack`, `updateMute`, `showLoading`, `showError` (panel `error:actions`), `selectSet(game, meta, pick)`, `autoPick`, `chooseGame` |
| Views (`views.js`) | `setTab`, `renderStage`, `refresh()` (redraw the current view when it's safe), `setPref(key, val)` (save a pref, then refresh), `keep(name)` (a `<details>` that stays open across redraws), `face(card, size)` |
| Pack wrapper (`pack.js`) | `crinkle`, `PACKART` + `packArt(set)`, `featured(set, n)`, `packCut(seed, flat, off)` (the jagged line; `off(x)` bends it), `wrinkles`, `packFace(set, f)`, `packHTML(set, f, seed, main)`, `hydratePack(root)`, `renderPack`, `bindPackTilt`, `typesHTML(set)` (the pack type switch) |
| Single pack (`reveal.js`) | `rarityNotice`, `record` (counts a pack, then emits `pack:recorded`), `tearPack(pack, delay, sound, phases)`, `openPack(swiped)`, `renderReveal`, `flipSlot(slot, entry, mode)`, `SW` + `bindSwipe`/`swipeAt`/`swipeStep`/`swipeEnd` (drag- and touch-to-flip), `revealAll` (test helper only), `renderSummary` |
| Lazy lists (`lazylist.js`) | `LAZY` (`min` 400, `chunk` 120, `margin`), `lazyFill(el, items, one)`: big lists drawn in chunks by an IntersectionObserver on a `.lazysen` sentinel; `el.dataset.drawn` |
| Music (`music.js`) | `MUSIC` (tempo, swing, level, `vol` default volume, look-ahead, `lp`/`air` filters, `drive` saturation, duck depth), `muCurve(k)`, `MU.tone`/`MU.air` (the warm and bright paths into the saturation), `MU` (state, `notes` counter), `muBus`, `muVoice`, `muNoise`, `muStep(i, t)` (one eighth of the 4-bar loop), `muTick` (scheduler), `muStart`/`muStop`/`muSync` (after every click or key), `muDuck(sec)`; `prefs.music`, `prefs.mvol` |
| Booster box (`box.js`, `box.css`) | `boxSize(type)`, `boxCost(set, type)`, `boxGuar(set, type, n)`, `drawBox(set, type, n)` (the guarantee), `openBox`, `boxSummary`; panels `pack:actions` and `bulk:summary` |
| Shards (`shards.js`) | `shardsOn`, `shardCount`, `shardNote`; `E.shards` on `pack:recorded`; panels `bulk:summary`, `binder:head`, `zoom:buttons` (Make it), `settings`; the `makecard` action |
| Open 10 (`open10.js`) | `OPEN10` (the default kind), `open10`, `startBulk(P, kind)` (shows packs already recorded; `st.kind`: titles, again button, tear scene or not, own speed), `rip10(id, n)`/`endRip10(id)` (tear scene for n packs), `fitR10(grid, n)` (a box's pack grid), `renderBulk(restore)` (rows, and the podium when done), `runBulk(id)` (pack by pack), `bulkImgs(id)`, `finishBulk(id, quiet)`, `bulkFinale(id)` (turns the podium) |
| Extras (`extras.js`) | `toast(html, kind, ms)` (`toast.until`), `toastLater(html, kind, fx, ms)` + `flushLater` (toasts that would spoil a pack wait for `pack:done`, `bulk:done` or Stats, and for the toast showing; each shows for `ms`, 300 ms apart; achievements use 2.6 s), `godBanner`, `godFanfare(row)`, `walletTick`, `packCost`, `affords(n)`, `canPay(n)`, `walletHTML`, `walletPanel`; listeners for god packs and the wallet |
| Keyboard (`a11y.js`) | `SYS_REDUCED`, `applyMotion()` (`prefs.motion` → `reduced` and `body.reduce`), `MODALS`, `focusables`, `topModal`, `lastFocus`, `modalChanged` (the MutationObserver), `trapTab`, `arrowNav`, `say(msg)` (the `#live` region), `pullText(entry)` |
| Swipe to tear (`swipetear.js`) | `TR` (the swipe in progress: `mode` is empty, `press`, `drag`, `heal` or `held`), `tracePress`/`traceBegin`/`traceStep`/`traceDraw`/`traceLift`/`traceDone`/`traceClear`, `S.trace(v)` (the crackle); on `pack:drawn` and `pack:tear` |
| Zoom browsing (`browse.js`) | `BR` (`L` the list, `i` the one shown), `browseList(el)`, `growFrom(el)`, `browse(d)`, `BRSW.far` (how far a swipe must go); on `zoom:drawn` |
| What's new (`collect.js`) | `FRESH` (this visit's new cards per set), `freshOf(set)`, `isFresh(card)`, `freshFlush`, `freshDot`, `progressHTML(n)`, `growBar(bar, from, to, delay)`; panel `bulk:head` |
| Vibration (`haptics.js`) | `HAPTIC` (the patterns by tier), `buzz(kind)`, `hapticCan()`, `hapticTick` (an iPhone has no vibration API: flipping a hidden switch control ticks), `prefs.haptic` |
| Chase card (`chase.js`) | `TARGET` (icon), `chaseOf(set)`, `oddsText(p)`, `within(p, q)`, `chaseHTML(set)` (the pin), `chaseCount(entries)` (on `pack:recorded`), `setChase(card)`, `chaseHit(el, entry)` (the celebration), `chaseToast` |
| Undo (`undo.js`) | `undoable(what, fn)` (copies `COL`/`STATS`, runs the reset, shows the Undo toast), `UNDO_MS`, `dropUndo` (on `pack:recorded`), the `undo` action, the U key |
| Binder, stats (`binder.js`, `stats.js`, `saved.js`) | `renderBinder`, `pocket`, the filters (`st.bfl`, `bfl(set)`, `binderCards(set, col)`, `rarities`, `facetsOf`, `filterHTML`, `gridHTML`, `drawGrid` redraws only the grid), `dayRuns`, `setFor(sk)` (a set's data from `st.set`, a fixed set or the card cache, without loading it), `openedSets()`, `factsHTML`, `moneyHTML`, `bestHTML`, `oddsTable(O)`, `allOddsHTML`, `setsHTML`/`setLine`/`setDetail`/`setActions` (Your sets), `renderStats` (a list of `stats` panels), `setKeys`, `showSaved`, `clearImages`, `backupHTML`, `exportData`, `importData` |
| Luck meter (`luck.js`) | `HIT` (4 = Epic+), `hitStats(set, type)` (mean and variance of hits per pack, god packs included), `normCdf`, `setLuck(set, ss)`, `luckPct(L)`, `luckHTML(L)`; `ss.luck` counted on `pack:recorded`; Stats panel 35 and a `stats:setTiles` tile |
| Forecast (`forecast.js`) | `packsFor(chances, q)` (fewest packs for chance q of owning them all, treating cards as independent), `forecastHTML(set, col)`; a `stats:set` panel (order 30) |
| Set picker extras (`setpicks.js`) | `prefs.fav`, `prefs.recent`, `prefs.sizes` (via `savedPref`), `setPct(g, s, col)`, `setsFor(keys, list, g)`, panels `picker:row` (completion, star) and `picker:top` (Favorites, Recent), the `favset` action; records sets on `set:selected` |
| Modals (`modals.js`) | `bindTilt`, `zoom`, `zoomBest`, `openPicker`, `drawPicker`, `pickRow(s)`, `ask` |
| Settings (`settings.js`, `settings.css`) | `openSettings()` (in `#picker`), `drawSettings`, `setRow(label, control, note)`, `selectHTML(attr, label, options, current)`, `prefs.start`; the rows are `settings` panels in their features |
| Looks (`looks.js`; one look = `css/looks/<id>.css` + `js/looks/<id>.js`, listed in `LOOKS` in `build.py`) | `LOOKS`, `look({id, name, bar, on(), off()})`, `applyLook()`, `setLook(id)`, `lookIs(id)`, `lookEl(cls, inner, into)` (a decoration element, class `lk`, hidden from screen readers, removed when the look goes), `prefs.look`; `body[data-look]` is what the CSS hangs on. `LOOK0` is the default look and `CLASSIC` (`'classic'`) the saved value for none; `lookId()` is the one in use (saved, else the dev switch `look`, else `LOOK0`). `shell.html`'s `<body data-look>` names `LOOK0` too, so the page is drawn in it before the script runs: change both together |
| Rare tell (`tell.js`, `tell.css`) | `TELL_TIER` (5), `S.hum`, `markTells(E)` (on `reveal:drawn`), `prefs.tell`; the tell is the back's `::before` (its `::after` is the emblem) |
| Milestones (`milestones.js`) | `MILESTONES`, `msOf(own, n)`, `foilTiers(set)`, `foilsOf(sk)`, `masterOf(set, sk, fo)`, `cheer(…)`; on `pack:recorded` and `set:reset`; panels `binder:head` and `zoom:info` |
| Achievements (`achievements.js`) | `ACH_G` (groups), `achs()` (`STATS.ach`), `achCtx(E, extra)` (what tests read), `checkAch(E, extra, quiet)`, the general badges, `achTile`, `achHTML`; Stats panel 47 |
| Shortcuts (`shortcuts.js`) | `pressAct(name)` (clicks the visible button for an action), `runShortcut(e)` (from `keydown`), `KEYS_ORDER`, `KEYS_FIXED`, `showKeys()` (the ? list, in `#picker`) |
| Events (`events.js`) | One delegated click handler (`data-act` → the `act` handlers; it zooms anything with `data-k`), the `change` and `input` handlers for `onInput` (`runInput`), `keydown` (ends with `runShortcut`), `visibilitychange`, and the test hook |
| Start (`start.js`) | Prunes saved set data from an older `DV`, then picks the game and set |
| Test hook | `window.__bps = {GOD, canGod, chaosCards, packHTMLFor, UNK, cleanData, buildPack, expected, expectedMix, packTypes, packType, cardChance, TPL, OSET, tierPkmn, tierMtg, tierYgo, GAMES, st, byTier, zoom, packArt, renderPack, S, FX, revealAll, force, DEV, html, raw, on, emit, allowed, panel, panels, setCol, priceC, localDate, prefs, TIERS, packSize}`. Features add their own names with `expose({…})` (`hitStats`, `packsFor`, `binderCards`, `setPct`, `KEYS`, `undoable`, `PREF_CHECKS`, `openSettings`, `markTells`, `msOf`, `masterOf`, `ACHS`, `checkAch`…). **Keep it**: the tests use it. (`COL` and `STATS` are left out on purpose: resets replace them.) |

**Open 10 state** (all on `st`):
- `mode` is `'bulk'` during Open 10, and `bulk` holds the 10 packs.
- `packId` is the run token: every async step checks it.
- `rip10` holds the run's id while the tear scene plays.
- `bulkDone` means finished.
- `bulkWait` and `bulkReady` track the wait for images.
- `podAnim` is the id whose podium `renderBulk` should draw face-down.
- `busy` holds the single pack's id while it tears; `rip10At` is when the tear scene started.

**Data shapes**
- **Normalized card:** `{k, id, name, num, rarity, tier, img, imgL}`.
  - Optional fields: `art` (pack fronts), `imgB, imgBL` (Magic back face), `ub: 1` (Universes Beyond) and `nr: 1` (no rarity in the source).
  - Noctara cards add `{type, el, flavor, pw, gd, cost, numL}` and are drawn by `oFace`.
  - Gwent cards add `{fa (faction), ty (Unit/Special/Artifact), pv (provision), cat (category), pw? (power), gold?: 1}`; `gwFace` draws the frame over the bare art (`img` is gwent.one's medium art, `imgL` the high one). `num` is the card's place in the set (by faction, then provision).
  - Chaos cards are copies with `sk` (their own set key), `sn` (set name) and `si` (source order).
- **Card key `k`:**
  - Pokémon: the card id (`me6-1`).
  - Magic: the Scryfall id.
  - Yu-Gi-Oh!: `${id}_${set_code}_${set_rarity_code || set_rarity}`.
  - Gwent: `gw` + the card id (`gw112101`).
  - Noctara: `o<id>` (set key `orig:gloam`, kept from its old name Gloamreach). Ids 1–78 are the original cards (fixed forever), 79–150 were added on 2026-12-03, and 151–250 later that day (each element's new cards in element order: Ember, Tide, Grove, Storm, Umbra, Lumen). The printed number is separate (`num`, `numL`).
  - **Never change how keys are built**: it orphans owned cards.
- **Pack:** an array of entries; `.god = true` on a god pack.
- **Pack entry:** `{c, t, foil, i, isNew, up}`, plus `chase: 1` on the pull of the chase card and `cs: 1` once its celebration has played.
- **Set key:** `setKey = game + ':' + setId`. YGO's set id is the set name.

**Templates:** markup is written with `html` tagged templates: `` html`<b>${c.name}</b>` ``.
- Every `${value}` is escaped, so API text is safe without `esc()`. An array is joined, and `null`, `undefined` and `false` print nothing.
- Nested `html` results and `raw(s)` go in as they are. Use `raw` only for markup you built yourself (`oArt`, `keep()`).
- A line break between two tags, or next to a `${}` at the edge of the template, disappears; any other line break becomes one space. So templates can be indented freely.
- The result is an object (always truthy): write `cond ? html`…` : ''`, never `cond && html`…``.

**Hooks: adding a feature without editing the core** (`hooks.js`):
- **Events** (`on(name, fn)`):
  - `pack:recorded (entries, {set, sk, ss, type, cents})`: once per pack opened.
  - `pack:drawn (pack)`: the pack screen drew its pack (`#pack`; nothing while a set loads).
  - `pack:tear (phase, pack)`: a tearing pack reached a phase of `TEAR` or `TEAR_SWIPE` (`burst`: a swipe let go).
  - `pack:shown (E)`: the single pack's cards are dealt.
  - `card:charging (el, entry, ms)`: a single-pack card starts its pause before turning (camera.js).
  - `card:revealed (el, entry, how)`: `how` is `click`, `all`, `swipe` or `bulk`.
  - `pack:done (E, quiet)`: the single pack's summary.
  - `bulk:row (row, E, i)` and `bulk:rowDone (row, E, i)`: an Open 10 row starts or finishes.
  - `bulk:done (packs, id)`: after the podium.
  - `view:stats`: the Stats page was drawn. `view:binder (set)`: the Binder was.
  - `tab:changed (tab, was)`: a tab was pressed (also the one already open).
  - `zoom:drawn (card, foil, el)`: the zoom shows a card; `el` is the card on the page it was opened from, if any.
  - `set:selected (set)`: a set finished loading and is now `st.set` (the picker's recent sets and set sizes, achievements).
  - `reveal:drawn (E, restore)`: the single pack's cards were drawn (the rare tell marks its cards).
  - `set:reset (sk)`: Reset this set is clearing a set (features clear their own rows, like the master set's foils).
- **Vetoes** (`allowed(name, n)` is false when any listener returns `false`): `pack:canOpen` (refuse an opening), `pack:canAfford` (grey out the buttons). The wallet uses both.
- **Panels** (`panel(where, {order, html: (...args) => html`…`})`): `pack:above` and `pack:below` (around the pack buttons), `pack:actions (set)` (extra buttons next to Open 10: the box), `bulk:head (P)` (beside the best three, under the rarity counts: the set's progress), `bulk:summary (P, kind)` (under a finished Open 10 or box: the box summary, shards), `stats ({L, uniq})` (the Stats page, in `order`: 10 totals, 15 your sets, 20 money, 30 fun facts, 35 luck meter, 40 best pull, 47 achievements, 50 every set's odds, 60 backup, 70 saved data, 80 Reset everything; `L` is `openedSets()`), `stats:set ({set, sk, ss, col, ex})` (a set's row detail: 10 its tiles, 30 forecast, 40 odds), `stats:setTiles` (tiles in that first grid: 10 luck here), `stats:money`, `zoom:info`, `zoom:buttons`, `error:actions`, `picker:row (set, game)` (after each set in the picker), `picker:top (list, game)` (sections above the full list, when not searching), `binder:head (set, col)` (under the Binder's progress bar), `settings ()` (the Settings rows: 10 volume, 20 Open 10 speed, 30 motion, 40 rare tell, 50 start with; use `setRow`).
- **Buttons:** `data-act="name"` plus `act({name(btn){…}})` in the feature's file. **Inputs:** `onInput('[data-x]', input => …)`; add `true` to run on every keystroke (the Binder search) instead of on change.
- **Keys:** `shortcut('x', 'What it does', () => …)`: one lower-case key; return `false` when it doesn't apply, so the key works as usual. `pressAct('open')` presses the visible button for an action. The ? list shows every registered key.
- **Saved prefs:** `savedPref('name', v => fixed value, or undefined to drop it)` next to the feature's code (`objPref` for a plain object). `cleanData` runs every check, at load and on restore. No schema bump needed while the shape stays compatible.
- **Test names:** `expose({fn})` puts a feature's functions on `window.__bps`.
- **Achievements:** `achievement({g, id, icon, name, desc, test: X => …, o?})` next to the feature; `g` is one of `ACH_G`, `o` orders it in its group. `X` is `achCtx` (STATS, the pack just opened, tier totals, each set's share owned, day runs, `bulk`).
- **Looks:** add `'<id>'` to `LOOKS` in `build.py`, then `src/css/looks/<id>.css` (one `body[data-look=<id>]{…}` block; every rule inside starts with `&`; outside it only `html:has(body[data-look=<id>])`, `@keyframes <id>-…` and `@property --<id>-…`) and `src/js/looks/<id>.js` (`look({id, name, bar, on(), off()})`: `on` adds decoration with `lookEl` and listeners, `off` stops its timers and observers). Don't put a transform, filter or overflow on `body`, `.app`, `#stage`, `.grid` or the pack's boxes: the fit code measures them and the shake animates `.app`. `py tests/looks.py <id> --all` shows every screen.
- **Toasts that would spoil a pack:** `toastLater(html, kind, fx, ms)` instead of `toast()`.
- **Removing a pack type:** mark it `gone: 1` rather than deleting it: it stops being offered, but packs already opened with it keep their odds.
- **A game's own Binder filters:** `facets: [{key, label, of: card => value}]` in its descriptor.
- After changing a pref, `setPref(key, value)` saves it and redraws.

**Adding a game:**
1. Create `src/js/games/<id>.js`: its tier function, and `GAMES.<id> = {short, g, tier, sets(), cards()}` plus the optional fields listed above `GAMES` in `sources.js` (`wrapper()` draws its pack front, `art()` picks the featured art, `back` a real card back…).
2. Add a `TPL.<id>` entry in `odds.js` (a list of pack types; at least one without `pick`) and a `PRICE.<id>` in `config.js`.
3. Create `src/css/games/<id>.css`: `body[data-game=<id>]` colors, the `.g-<id>` wrapper front, and its back.
4. Add both files to `build.py` (`'games/<id>'`, after the other games).
5. Add mocks in `tests/helpers.py` (`handle`), a scenario in `tests/scenarios/games.py`, and its keys to `u_card_keys`. `u_games` checks the descriptor, odds, price and wrapper by itself.

---

## 5. Data sources and limits

| Game | Set list | Cards | Images |
|---|---|---|---|
| Pokémon | `raw.githubusercontent.com/PokemonTCG/pokemon-tcg-data/master/sets/en.json`; newest first, `total ≥ 60`, no "promo" | `…/cards/en/<setId>.json` | `images.small/.large`, logo `images.logo`; hosts `images.scrydex.com` and `images.pokemontcg.io` (CORS ✅) |
| Magic | `api.scryfall.com/sets`: not digital; expansion/core/masters/draft_innovation; `card_count ≥ 80`; released | `/cards/search?q=e:<code>&unique=prints&order=set`, following `next_page` 550 ms apart. Basic lands are dropped. Keeps `booster: true` cards, or one print per name if fewer than 40 have it. | `image_uris.normal/.large` (double-faced cards: `card_faces[0/1]`), `art_crop`, `icon_svg_uri`, back from `backs.scryfall.io` (CORS ✅) |
| Gwent | `api.gwent.one/?key=data&response=json&language=en`: **one answer with every card** of the current version (~1.5 MB; fetched once a visit, `GW.all`). Sets are the data's `set` names counted over ownable cards (`Unmillable` starter cards count as `BaseSet`; `NonOwnable`, leader abilities and stratagems are left out; under 20 cards is skipped); names and dates from `GW_SETS`, an unknown name is listed as is, first | cut from the same answer | `gwent.one/image/card/medium/cid/png/<cardId>.png` (249×357, the bare art), `…/gwent/assets/card/art/high/<artId>.jpg` for zoom. **No CORS**: plain `<img>` |
| Yu-Gi-Oh! | `db.ygoprodeck.com/api/v7/cardsets.php`: `num_of_cards ≥ 50`, `tcg_date` not in the future, tins/decks/promos excluded, newest first | `cardinfo.php?cardset=<name>`; each matching `card_sets` entry is a print; placeholder "New" prints are dropped | `card_images[0].image_url`, `image_url_cropped`, pack photo `set_image`. **No CORS**, so they load as plain `<img>` (cached by the browser for 31 days) |

**Limits (from `CLAUDE.md`, with the detail):**
- **YGOPRODeck:** above 20 requests/second you get a **1-hour IP ban**. They ask clients to store data locally and not hotlink images repeatedly.
- **Scryfall:** at most 2 searches/second, other calls under 10/second. Send `Accept: application/json`. Don't repackage their data.
- **Pokémon:**
  - Never call `api.pokemontcg.io` from `file://` (section 10). It's only a fallback over http(s).
  - Never loop over sets or pages without delays.
- **Images:** all go through `IMG`'s queue.

**Default set** (first run of a game, `autoPick`):
- Newest first. Sets passing `GAMES[g].prefer` are tried first, at most 3 tries; otherwise the first candidate is used.
- **Pokémon:** the newest set.
- **Magic:** prefers expansions and skips Universes Beyond.
  - UB is detected by `promo_types` containing `"universesbeyond"`.
  - `check` rejects a UB set from its first search page, so a skip costs 1 request plus a 550 ms wait.
- **Yu-Gi-Oh!:** `prefer` skips premium lines by name. `ok` needs at least one Common, so a premium set the name filter misses is rejected after loading.
- **Gwent:** `prefer` picks the Base Set.
- Sets that were loaded and rejected stay saved, so picking one later is instant.

**Image cache:**
- `IMG.src(url)` checks IndexedDB first. Otherwise it fetches with CORS, stores the Blob, and returns a `blob:` URL.
- A failed fetch adds the host to `IMG.noCors` for the session (a 404 doesn't).
- `images.ygoprodeck.com` is listed as no-CORS up front; `games/gwent.js` adds `gwent.one`.

---

## 6. Rarity tiers

Six tiers drive the odds, colors, glow, suspense, particles and sound. The tier names (`TIERS`) label chips, tallies and Stats for every game, and they are the Noctara card rarities. Real cards show their own printed rarity.

| Tier | Name | Pokémon (`tierPkmn`) | Magic | Yu-Gi-Oh! (`tierYgo`) | Gwent (`tierGwent`) |
|---|---|---|---|---|---|
| 1 | Common | Common, Promo, missing | common | Common, Short Print, Super Short Print | Common |
| 2 | Uncommon | Uncommon | uncommon | (none) | (none) |
| 3 | Rare | Rare | rare | Rare (incl. Duel Terminal/Normal Parallel) | Rare |
| 4 | Epic (was "Holo" until 2026-12-03) | Rare Holo, Double Rare | (none) | Super, Shatterfoil, Starfoil, Mosaic | Epic |
| 5 | Ultra | Ultra, Illustration Rare, EX/GX/V/VMAX/VSTAR, ACE SPEC, Radiant, Amazing, Trainer Gallery, … | mythic | Ultra, Gold, Premium Gold, Ultra Parallel | Legendary |
| 6 | Secret | Secret, Hyper, Rainbow, Special Illustration, Shiny Ultra, Gold, Shining, … | special, bonus | Secret, Ultimate, Ghost, Starlight, Collector's, Quarter Century, Platinum, Prismatic, Grand Master | (none) |

- When a slot asks for a tier the set lacks, its weights are renormalized over the tiers that exist; if none exist, it uses the nearest tier.
- **New rarity strings** appear with new sets. Any name a tier function doesn't recognize gets a fallback tier and is counted in `UNK`. The live test prints them under "unknown rarity names" and in `live_report.json`, so map each one in `odds.js` on purpose.

---

## 7. Pack templates (`TPL`)

Invented, approximate odds (official rates mostly aren't published). Each game has a list of **pack types**:
- **Automatic:** a template without `pick`. The first whose `test(set)` passes is used; one without a test is the fallback. Pokémon picks by the set's release date (`st.set.date`, from the set list); Yu-Gi-Oh! picks premium when the set has no Commons.
- **Choosable:** a template with `pick: 1` and its own default `price`. It's offered next to the automatic one, and the choice is remembered per game in `prefs.ptype`.

| Game | Type | Size | Slots |
|---|---|---|---|
| Pokémon | Scarlet & Violet era (2023-03-31 on, or no date) | 10 | 4×C · 3×U · foil (C50/U35/R15) · foil "reverse or hit" (C40/U30/R14/Ultra11/Secret5) · rare (R66/Epic22/Ultra9/Secret3) |
| | Sun & Moon to Sword & Shield (2017-02-03 on) | 10 | 5×C · 3×U · reverse foil (C50/U35/R15) · rare (R58/Epic24/Ultra14/Secret4) |
| | Diamond & Pearl to XY (2007-05-23 on) | 10 | 5×C · 3×U · reverse foil (C55/U30/R15) · rare (R62/Epic26/Ultra10/Secret2) |
| | EX era (2003-06-18 on) | 9 | 5×C · 2×U · reverse foil (C55/U30/R15) · rare (R65/Epic25/Ultra9/Secret1) |
| | Vintage (before that) | 11 | 7×C · 3×U · rare (R66/Epic32/Ultra1/Secret1) |
| Magic | Play Booster | 12 | 6×C · 3×U · wildcard (C40/U35/R20/Mythic4/Special1) · foil (C60/U25/R11/M3/S1) · rare (R86/Mythic13/Special1) |
| | Collector Booster (pick, $24.99) | 15 | 4×foil C · 3×foil U · 3×wildcard (U40/R50/M8/S2) · 2×rare (R86/M13/S1) · 2×foil rare (R80/M17/S3) · foil rare (R78/M18/S4) |
| Yu-Gi-Oh! | Premium (no Commons in the set) | 5 | 4×foil (Super55/Ultra45) · foil (Ultra30/Secret70) |
| | Booster | 9 | 7×C · 1×Rare · foil (Super70/Ultra20/Secret10) |
| Gwent | Keg | 5 | 3×(C70/R24/Epic5/Leg1) · rare+ (R70/Epic24/Leg6) · the "pick of three" (R58/Epic30/Leg12); Epic and Legendary are premium (foil) as every Epic+ is; 20 to a box |
| | Premium Keg (pick, $2.99) | 5 | the same, every card foil |
| Noctara | Booster | 10 | 5×C · 3×U · foil (U40/R40/Epic20) · rare (R58/Epic24/Ultra14/Secret4) |
| | ~~Collector pack~~ (`gone`, removed 2026-12-03) | 5 | 2×foil (R60/Epic40) · 2×foil (Epic70/Ultra30) · foil (Ultra75/Secret25); kept only for packs already opened |
| Chaos | Chaos pack ($4.99) | 10 | 5×C · 3×U · foil (U30/R45/Epic25) · rare (R55/Epic25/Ultra15/Secret5), over all the mixed sets' cards |
| Any | God pack (1 in 500, `GOD`) | same as the pack | every slot foil (Epic50/Ultra35/Secret15) |

- **Tests:** the mocked `odds` scenario simulates each game's type in use, and `pack_types` simulates every template (6k packs each). Both should match to about ±0.02. `chase` checks `cardChance` against a 30k-pack simulation.
- **God packs:** `expected` and `cardChance` mix them in: (1 − 1/500) × normal + 1/500 × god. `canGod` needs a pack's worth of Epic-or-better cards.
- **Running out:** when a slot rolls a rarity whose cards are all in the pack already, it rolls again among its rarities that still have unused cards (it only repeats a card when none are left).
- **Card odds:** `cardChance` is the expected copies per pack (Σ slots × P(tier) ÷ cards of that tier). Cards don't repeat within a pack, so this is the chance of at least one.
- **Per-type stats:** `record` counts packs of a picked type in `STATS.sets[sk].pt`. `expectedMix` averages the expected pulls over the types opened.
- **Older Pokémon packs** opened before 2026-12-03 used the Scarlet & Violet layout, so their "expected" is slightly off.

---

## 8. Storage

- **localStorage** (prefix `bps.`):
  - `col`: `{setKey: {cardKey: count}}`.
  - `stats`: `{packs, cards, best, cents, dry: {packs, cents, unk?}, days: {YYYY-MM-DD: packs}, longest, bestPack: {score, tiers, set, sk, date}, god?, sets: {setKey: {packs, cards, tiers, name, game, cents, trk, trkCards, newC, foils, pt?: {typeId: packs}, god?, luck?: {n, mu, v, h}, date?}}}`. `date` (since 2026-12-03) keeps a Pokémon set's release date, so Stats can use its era odds when it isn't loaded.
    - `shards` (top level, opt-in): the shard pool; `made`: cards made from shards.
    - `ach` (top level): `{badgeId: 'YYYY-MM-DD'}`, or `''` for a badge found from older progress. `fo` (top level): `{setKey: {cardKey: 1}}`, the cards pulled as a foil (since 2026-12-03), for the master set.
    - `luck` (since 2026-12-03): packs counted by the luck meter, their summed expected Epic+ hits (`mu`) and variance (`v`), and the actual hits (`h`).
    - `chaos:mix` has its own stats row; its cards are counted in `col` under their own sets.
    - `trk*`, `newC`, `foils`, `days`, `longest` and `bestPack` started on 2026-12-03, so older packs aren't in them. Fun facts says "since stats update" when that matters.
  - `prefs`: `{muted, game, haptic?: false, o10d?, set: {game: setMeta + pick}, prices?, setPrice?, backup?: {t, packs}, ptype?: {game: typeId}, look?, chase?: {setKey: {k, n, got?}}, wallet?: {bal, daily, last}, fav?: [setKey], recent?: [setKey], sizes?: {setKey: cards}, vol?: 0-1, motion?: 'reduce'|'full', start?: game, tell?: false, music?: false, mvol?: 0-1, shards?: true}` (wallet amounts in cents).
    - `fav` and `recent` are the picker's favorites and recent sets (newest first, at most 15 kept); `sizes` is each opened set's card count, so the picker's completion matches the Binder.
    - `look` is a look's id, or `classic` for the first design; without it the page is in the default look (`LOOK0` in `looks.js`). A look that no longer exists is dropped.
    - `prices` also holds Collector prices as `'<game>-<typeId>'` (`'mtg-collector'`).
    - `o10d` is the Open 10 speed set in Settings (default Normal). The speed buttons on the Open 10 bar only last for the visit (`st.o10`). The old `o10` (saved by those buttons until 2026-12-03) is dropped at load.
    - A saved `ptype` pick that is no longer offered (Noctara's Collector pack) is dropped.
    - `chase.n` counts the packs opened in that set since the card was picked, up to and including the pull; `got` is the date it was pulled.
    - Each optional pref is declared with `savedPref` in its feature's file, which also holds its check; `cleanData` runs them all, so none needed a schema step.
  - `schema`: the saved-data version (now `3`). v3 (2026-12-03) renamed the saved Gloamreach names in stats to Noctara.
- **Schema and migrations:**
  - `cleanData()` is the only way saved data comes in, both at load and on restore. It fixes wrong shapes, then runs `STEPS[n]` from the save's version up to `SCHEMA`.
  - A save without `schema` counts as v1 if `stats.cents` is missing, otherwise as current.
  - **When the saved shape changes:** bump `SCHEMA`, add `STEPS[n]`, and add an old-save fixture to `s_legacy_saves` (and to the v1-backup case in `s_backup`).
  - **Not part of the schema:** the set-pick upgrade (in `chooseGame`, because it needs the set list) and cached card data (`DV`).
- **Backup file:** `{app: 'Booster Lab', kind: 'backup', schema, exported, col, stats, prefs}`. A restore writes localStorage and reloads, and a `sessionStorage` flag (`bps.restored`) opens Stats with the note.
  - `sets.<game>.<DV>`: the set list, refreshed after 3 days.
  - `set.<game>.<id>.<DV>`: normalized cards, an LRU of 17 via `cidx`.
- **Spend:**
  - Stored in whole **cents**. `record()` adds it when a pack opens, at that moment's price (`setPrice` › `prices` › `PRICE`).
  - `dry` restarts on any pack with a Secret.
  - Stats saved before v2 were backfilled once as packs × default price.
- **`prefs.set[g].pick`:** `'auto'` (chosen by `autoPick`) or `'hand'` (chosen in the picker).
- **`DV`** (now `v5`): bump it whenever card normalization changes, so saved set data reloads. At startup `pruneOld` deletes set data from other versions. Collections are unaffected.
- **IndexedDB** `bps-img`, store `i`: url → Blob (cleared from Stats → Saved data).
- **Resets** clear the collection and stats, not saved data.
- A `file://` page has its own storage origin: serving the app from localhost would start a fresh collection.

---

## 9. Backlog

**Ask the owner before building any of these:**
- **Declined or deferred ideas:**
  - A price sticker on the pack, and a "this session" spend counter.
  - A real recorded rip sound (embedded as base64; see `HISTORY.md`).
  - Swipe-to-flip in Open 10.
- **P3 (extras):** a pull history log (the owner wasn't interested, 2026-12-03).
- Built on 2026-12-03: pack types, the chase card, all of P2, the other P3 extras, and the first Part 2 batch (ideas 1, 3, 15, 16, 20, 21 in `PLAN-modular-and-features.md`).
- Built after that: the settings panel (24), the rare tell (7), completion milestones (2) and achievements (17).
- **Still open in Part 2:** a Noctara expansion (12), booster box (8), and the rest of the list. Ask first.

**Owner checks by hand:** how the hover feels, the Open 10 pacing and podium, touch swipe on a real iPhone, how swipe to tear feels, sounds and ticks on a real phone, and whether the shortcut keys feel right.

---

## 10. Gotchas

**Phones, dialogs and fonts**
- **Phones zoom the whole page out** when anything reaches past the right edge, even for one frame of an animation and even under `overflow-x:clip` on `body`. `.app` clips on phones for that reason (`feel.css`), and `s_phone_width` checks every look.
- **Don't replace an element in its own `pointerup`:** the browser is still finishing the touch and can lose the next tap. `browse.js` waits with `setTimeout(…, 0)`.
- **A finger lifted while still moving can cost the next tap too** (found 2026-12-15): Chrome takes it as a fling, and a tap in the next moments only "stops" it: the page gets `pointerup` but no `click`. `touch-action:none` doesn't help; `preventDefault()` in a non-passive `touchmove` does (`browse.js`). The swipe on the pack was checked for it and loses none (0 of 180).
- **A dialog is `hidden` at once but fades for 0.16 s:** in tests read the `hidden` property, or wait for the selector with `state='hidden'`.
- **Label widths depend on the device's fonts.** A long label under a dealt card is measured and lettered smaller (`fitTags` in `reveal.js`), and `s_looks_labels` repeats its check in a wide font. GitHub's test machine (Linux) has none of the Windows fonts, so a layout check with a tight number can pass here and fail there.

**Data sources**
- **`api.pokemontcg.io` rejects `Origin: null`.** Every request from a `file://` page gets an error page without a CORS header, which the browser reports as "Failed to fetch". That's why Pokémon data comes from GitHub.
- **Universes Beyond sets look like normal expansions** in Scryfall's `/sets`. Only the cards tell (`promo_types: ["universesbeyond"]`). `security_stamp` doesn't help: it's `oval` on regular sets too.
- **Scryfall `booster` can be `false` on every card** of a new set, hence the one-print-per-name fallback. Some sets flag basic lands `booster: true`, so those are filtered by `type_line`.
- **YGOPRODeck quirks:**
  - Future sets appear in `cardsets.php`.
  - Placeholder `set_rarity: "New"` prints sit next to the real ones.
  - `card_sets` doesn't link to an artwork, so `card_images[0]` is used.
  - Their card back image is blurry (not used).
- **Image hosts change:** new Pokémon sets moved to `images.scrydex.com`. If images stop loading, check the host's CORS with the live test.

**Pack**
- **Never change a running CSS animation's duration on hover:** the browser remaps the elapsed time and the element jumps (v1's pack jiggle). Put hover effects on a separate layer.
- **Idle float:**
  - The `wob` keyframes multiply by `--fa` (`1 - --lift`), so the float shrinks to 0 while hovering.
  - The animation itself (name, 4.6 s, running) never changes.
  - The test asserts both.
- **Pack layers:**
  - **The nesting:** `.packbox` (hover vars `--rx --ry --lift --lx --ly`) › `.pack` (the float, `#pack`, the click target) › `.ptilt` › `.pbase` + `.ptop` + `.prip`.
  - **`.pack` has no var defaults of its own:** the tilt test reads the inherited `--ry`.
  - **No seam:** `.pbody` and `.ptop` each hold a full copy of the face, clipped below and above one shared jagged line.
  - **The tear:** it animates `.ptop`, `.prip`, `.pcard` and `.pbase`, so it stacks with the tilt.
- **Pack faces:**
  - Sized in `cqw`.
  - The Magic set symbol is a CSS `mask` from `IMG.src(icon_svg_uri)`.
  - The YGO printed front drops `printed` on error. Its listener goes on before `hydrate`'s.
  - Pokémon art is the card image cropped to the artwork (`object-position 50% 18%`, `scale(1.3)`); go lower and the attack text shows.

**Cards and flipping**
- **Card shadows:** faces use `box-shadow` only. A `filter` on `.tilt` or `.inner` flattens the 3D and breaks the flip. The table shadow is `.slot::before`, set `12px` up from the slot's bottom so it sits under the card, not under the rarity label. The label (`.tag`) is `position:relative`, so it paints above the shadow (it used to be darkened by it).
- **Swipe to tear** (`swipetear.js`):
  - **Don't set CSS variables on the pack while the finger moves:** each one restyles everything inside it (29 ms a frame with the CPU slowed 6×). `traceDraw` sets styles on the few moving pieces (4–8 ms).
  - **Only `.pgrab`, the strip across the top, has `touch-action:none`,** so a finger anywhere else on the pack still scrolls the page.
  - **`#trace` (the dark and the light) is in `body`,** not in the pack: the pack floats in its own layer, and the trail must sit above the dark.
  - **The click at the end of a swipe is swallowed** through `SW.suppress` (below), or it would skip the tear it started.
  - **The pack is drawn and counted when the swipe opens it,** in `openPack(true)`, not when it starts; a swipe that heals has touched nothing.
- **Flip directions:**
  - `rotateY(-180deg)` (left) needs nothing on `.front`.
  - Vertical flips pre-turn `.front` with `rotateX(180deg)` so the face ends upright.
- **Drag-to-flip:**
  - **No pointer capture:** it would stop hit-testing the other cards. The code uses `document.elementFromPoint` instead (`#fx` and `.newb` are `pointer-events: none`).
  - **Suppressing the click after a drag:** it's swallowed in the capture phase. The flag clears after 0 ms for a mouse and 400 ms for touch, since a touch's click can arrive late.
- **Touch swipe:** only face-down cards have `touch-action:none`. Putting it on the whole grid would block scrolling over the cards.

**Timers and re-renders** (the stress test covers these)
- **Every delayed step must check that its run is still current.** That means `st.packId` (or `st.rip10`, `st.token`), plus the mode and tab where it matters. Anything that replaces the view bumps `st.packId` and clears `st.busy`: `selectSet`, `open10`, `another` and Reset everything. The single-pack tear stores its id in `st.busy` and only shows the reveal if that pack is still current.
- **Elements can leave the page mid-animation** (a tab switch re-renders). Re-find elements when a timer fires instead of holding on to them. `FX.burst` ignores 0,0 (where a detached element measures), and `flipSlot` returns after marking the card face-up.
- **Saved data is validated on load** (`isObj`/`obj`): a stats, collection, prefs or cache index of the wrong shape falls back to defaults.
- **Particles move by elapsed time** (`dt` in `FX.tick`), so they look the same on 60, 120 and 144 Hz screens.
- **`skiprip` ignores clicks in the first 400 ms** of the tear scene, so the second click of a double-click on Open 10 doesn't skip it.

**Open 10**
- **Face-down minis and podium cards carry `data-kq`, not `data-k` or `title`.** The global click handler zooms anything with `data-k`; `data-kq` is copied to `data-k` when the card turns.
- **A bulk opening has a kind** (`st.kind`, set by `startBulk`): `OPEN10`, or the box's own object with `box` details and a `speed` that `o10()` uses instead of the Open 10 speed. Anything new that opens many packs should draw and `record` them, then call `startBulk(P, kind)`.
- **`renderBulk(true)` marks the reveal finished** (that's how a return to the tab shows the completed view). So `open10` switches the tab itself instead of calling `setTab`.
- **Tear scene:**
  - Every `renderBulk` clears `st.rip10`, and `endRip10` only moves on if the id, mode, tab and `packId` still match.
  - The scene's packs have no `#pack` id (the tests and `bindPackTilt` expect exactly one).
- **Waiting for images:**
  - While `st.bulkWait` holds the id, `runBulk` stops and a second Skip is ignored.
  - Image downloads keep `IMG`'s pacing, which is why a set's first Skip takes a few seconds. Don't loosen it without checking each host's limits.
- **Smoothness:**
  - **The tear scene builds only its first 5 packs in the click's frame** (`rip10`); the rest come 8 per frame from two frames later (`requestAnimationFrame`), so a 36-pack box doesn't stutter. The tear timer looks the packs up when it fires, not at build time.
  - **Face-down minis skip drawing their face** (`.mini .front{content-visibility:hidden}` until `.up` or `.static`). Drawing 100 faces when the rows appeared was the ~300 ms hitch. It also keeps face-down names away from screen readers.
  - **`record(E, true)` skips the save:** Open 10 records 10 packs, then saves once.
- **Podium:**
  - `finishBulk` sets `st.podAnim` before `renderBulk(true)`. Any other render draws the podium face-up.
  - The best card keeps the `.bestcard` class, and the tests count it.
- **Full-width rows:** `.bulkbar` and `.brows` use `100vw`, which includes the scrollbar, so the 40 px margin is what stops sideways scrolling on Windows. Keep the margin and the test's `scrollWidth` checks.

**Sound**
- **Levels:**
  - The tear sums several layers. Raise one `RIP` gain and the peak climbs fast, so keep a full tear's peak under ~0.5 (the test fails at 0.9).
  - Grains and the rip are rendered into buffers in JS, not built from hundreds of nodes.
  - `S.bus` rebuilds its reverb when the `AudioContext` changes.

**Build and tests**
- **The built file is overwritten by every build.** `run.py` refuses to build if the HTML is newer than `src/` and differs from it (a hand edit), so the edit isn't lost. The guards fail on any difference.
- **File order matters** for top-level `const`/`let`, which can't be used before their file has run. New files go into the `CSS`/`JS` lists in `build.py`.
- **Seeded packs in the mocked tests:** `Math.random` is seeded and reseeded on every click or key press, because sparks and sounds draw random numbers at timing-dependent moments. Without the reseed, the later packs differed between runs and every screenshot diff was noise.
- **Mock images** are colored by `crc32(url)`. Python's `hash()` changes every run.
- **Parallel scenarios** share one browser. Timing checks (hover jiggle, podium timing, Open 10 duration) are in `SERIAL`, and the per-context `x.calls` keeps request counts separate.
- **The fake clock** (`page.clock`) speeds up JS timers but not CSS animations. Use it only where timing isn't what's being tested.
- **Line endings:** `.gitattributes` keeps text files LF in git. The built HTML is CRLF and marked `-text` so its bytes match the build. When a Python script writes a file, pass `newline='\n'`, since Windows text mode writes CRLF.
- **Frame budget** (`s_frame_budget`, stress): Open 10 and the podium at a 4× CPU slowdown. At most 10% of frames over 50 ms, a 95th percentile ≤ 60 ms, and no frame over 300 ms (the worst is ~140 ms).

**Code style**
- **Noctara frames:** per-tier rules on `.oc.ot1` to `.oc.ot6`, with the frame drawn by `.oc::before` (box-shadow rings; Secret uses a masked conic gradient). Everything is sized in `cqw`, so frames scale from thumbnails up to zoom.
- **CSS containers:** `container-type` sits on the face wrappers (`.front, .tf, .bface, .bf, .zface`), not on `.oc`, or Noctara text shrinks.
- **12-card packs** use `.grid.six`.
- **No `//` comments** in the JS: on a minified line, a `//` swallows the rest of it. Use `/* */`. The guards check this.
