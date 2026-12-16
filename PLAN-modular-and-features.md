# Plan: a modular codebase, then new features

Written 2026-12-03. **Nothing here is built yet.** This plan has two parts:
- **Part 1** makes the code cheaper to change.
- **Part 2** lists improvements, new ideas and QOL features to build after that.

Ideas you've already declined aren't included. They're listed in section 5.

**Effort:**
- **S:** a small job, a fraction of a session.
- **M:** a solid chunk of a session.
- **L:** most of a session.
- ★ marks my top picks.

---

## 0. In short

- **Part 1 has six steps (M1–M6).** Each one is a pure refactor: the app looks and behaves exactly the same.
  - The proof for each step: the full and stress tests pass, and **not a single screenshot changes**.
- **The two biggest wins:**
  - **M2:** features plug into the opening flow through hooks, instead of edits to the core code.
  - **M3:** each game lives in its own file.
  - After both, something like the Chaos pack would be about 2 new files and 2 lines in `build.py`. Today it took edits to 11 files.
- **Part 2 has 28 ideas in 6 groups.** My top picks:
  - The luck meter
  - The completion forecast
  - Binder search and filters
  - Completion % and recent sets in the set picker
  - Keyboard shortcuts
  - Undo for resets
  - Set completion milestones
  - A Noctara expansion
  - The rare-card "tell" (your call: it changes the opening feel)
- **Order:**
  1. M1, then M2, then M3.
  2. Then features, with M4–M6 done alongside them.

---

## 1. What makes changes expensive today

Measured on the current source (181 KB in 33 files).

| What I found | Numbers | Why it costs time and tokens |
|---|---|---|
| **Game checks scattered through the code** | 29 checks of the form "if the game is Pokémon…" across 8 files: 12 in `state.js`, 10 in `pack.js` | Adding or changing a game means finding and editing all of them. The Chaos pack touched 11 files. |
| **Features wired into the core by hand** | `record()` holds the chase card, god packs, wallet, dry streak, best pack and fun facts. A single pack and Open 10 each call the wallet check, the god fanfare, the chase hit and the screen-reader text separately. | Every feature is two integrations, so there are two places to forget one. Each one means reading the core flow again. |
| **One central action table** | `events.js` holds all 28 button actions, plus the price and wallet inputs. 10 handlers save settings and re-render by hand, each slightly differently. | Every feature edits the same file, and re-render bugs creep in. |
| **Panels in a fixed order** | `renderPack` builds the hint, rarity notice, wallet line, buttons, pack types, chaos info and chase panel in one template. Stats works the same way. | Adding a panel means editing someone else's template. |
| **Very long lines** | 86 JS lines are over 200 characters, 30 are over 400, and the longest is 787. 52 CSS lines are over 200. | An edit has to quote a unique piece of a long line. That's more tokens, more failed edits, and diffs that show whole lines changed. |
| **Escaping by memory** | Every API string needs `esc()`. A guard test catches some misses after the fact. | It's one more thing to check on every template. |
| **Saved-data checks in one place** | `cleanData` grows with every feature. | Each feature edits `storage.js`. |
| **Tests in one file** | `test_mocked.py` is 971 lines. Forcing a state uses tricks, such as `FIRST0` for god packs. | Adding a scenario means reading around a big file. |
| **Docs updated by hand** | The TPL table, code map, file counts and size in `DEV-GUIDE.md`. | A doc edit after almost every change. |

---

## 2. Part 1: making the code modular

### M1. Readable source and small helpers (S–M)  **(built 2026-12-03)**

1. **Short lines.** One statement per line, and long HTML templates split one element per line.
   - A guard test keeps every line under 160 characters.
   - The built file grows about 10–15 KB from indentation. `build.py` can strip leading spaces to keep it the same size.
2. **An `html` template helper.** `` html`<b>${name}</b>` `` escapes every value automatically, and `raw(x)` marks trusted markup.
   - This removes the "did I remember `esc()`?" risk.
   - Templates convert file by file, and new code uses it from day one.
3. **`refresh()`:** re-renders whatever is on screen, and safely skips a pack that's mid-animation.
   - It replaces the hand-written "if the Binder is open… else if the pack screen is open…" chains.
4. **`setPref(key, value)`:** saves and refreshes in one call.
5. **`config.js` for the tunable numbers:** wallet amounts, default prices, Open 10 speeds, tear timings and rip-sound values.
   - A change like "make the daily allowance $5" becomes a one-line edit.
   - **The odds stay in `TPL`**, and `GOD` stays next to it (rule).
6. **Panels that remember being open:** any `<details data-keep="x">` keeps its open state across re-renders automatically.
   - This replaces `st.walletOpen`, `st.pricesOpen` and their toggle code.
7. **An action guard:** every button action in the markup has a handler, and every handler is used. Typos get caught in under a second.

**Done when:** no screenshot changes, and full and stress pass.

### M2. Feature hooks: the biggest win (M)  **(built 2026-12-03)**

**The event bus.** A tiny one, about 20 lines in `utils.js`:
- `on(name, fn)` subscribes to an event.
- `emit(name, data)` announces one.
- `veto(name, data)` asks the subscribers whether something may happen.

**The events.** The core flows announce these, and **single packs and Open 10 announce them the same way**:

| Event | When | Who listens (today's features) |
|---|---|---|
| `pack:canOpen` (a veto) | Before opening 1 or 10 packs | Wallet |
| `pack:built` | The pack is ready, with its god flag | God pack flash and banner |
| `pack:recorded` | After the cards are counted | Chase count, wallet charge, god stats, dry streak, best pack, fun facts |
| `card:revealed` | A card flips, or an Open 10 card shows | Chase celebration, screen-reader text |
| `pack:done` | The summary shows | Screen-reader text, the god chip |
| `set:changed` | A new set is picked | Chase panel, wallet line |

**Action registry:**
- Each feature registers its own buttons from its own file: `act({walleton(){…}})`.
- Inputs work the same way: `onInput('[data-wallet]', fn)`.
- `events.js` keeps only the dispatcher and the keyboard handling.

**Panel registry:**
- Each feature adds its own panel: `panel('pack', {id:'wallet', order:30, html:set=>…})`.
- The pack screen, Stats and zoom render whatever is registered, in order.

**The result:**
- A new feature is a new JS file, a CSS file if it needs one, and 2 lines in `build.py`.
- It works in single packs and Open 10 without extra wiring.
- `record()` shrinks to the core: the collection and pack counts.

**The risk:** hidden ordering. For example, the wallet charge must come after recording, and the chase toast before the summary.
- The build order sets the order subscribers run in, and I'll document it.
- The existing tests already check these orders.

### M3. One file per game (M–L)  **(built 2026-12-03)**

**The files:**
- `src/js/games/` gets `pkmn.js`, `mtg.js`, `ygo.js`, `noctara.js` and `chaos.js`.
- `src/css/games/` gets one CSS file per game for its pack face and card back.

**What each game file describes:**
- Its name and colors.
- Whether it has a set button. Noctara and Chaos don't.
- How to load its sets and cards.
- How its rarities map to tiers.
- Its pack face, which art to use, its card back and its default price.
- Its reset message, plus anything extra in zoom.

**How the rest changes:**
- The core asks the current game's file, instead of checking "if the game is Pokémon…".
- **Goal: no game-name checks outside `games/`.** A guard test keeps it that way.
- **What stays:**
  - `TPL` stays one table in `odds.js` (rule).
  - Card keys `k` don't change, and the guard already checks them.
  - The cards come out identical, so `DV` doesn't change.
- `build.py` learns subfolders (`'games/pkmn'`).

**The payoff:** a new game (Part 2, idea 13) becomes one JS file and one CSS file.

### M4. Saved data per feature (S–M)  **(built 2026-12-03, as `savedPref(key, check)` for prefs)**

- Each feature declares its own saved piece, its default and its check, next to its code: `data('wallet', {in:'prefs', clean(v){…}})`.
- `cleanData` just loops over the declared pieces.
- **Nothing moves in your saved data:** the same fields stay in the same places. So there's no schema bump and no migration.
- Migrations (`STEPS`) stay in one place.

### M5. Tests per feature and dev switches (M)  **(built 2026-12-03, including the dev panel)**

1. **Split `test_mocked.py`** into `tests/scenarios/<feature>.py`, found automatically.
   - `py tests/run.py full chase` still works.
2. **A fake-set builder:** `fake_set(tiers={1:60, 2:30, …})` instead of hand-written card lists.
3. **A unit tier:** `py tests/run.py unit` takes about 3 seconds, compared with about 90 for the full run.
   - It checks the pure logic in one page load with no clicking: the odds add up, pack sizes, the saved-data checks and the migrations.
   - Most odds and storage changes can be checked here first.
4. **Dev switches for tests:** `__bps.force({god:true, wallet:0, date:'2027-01-01', seed:42})`.
   - These replace the `FIRST0` and fake-clock tricks.
5. **Optional: a hidden dev panel**, shown only when the address ends in `#dev`. **Your call.**
   - It would have buttons to force a god pack, set the wallet balance, skip to tomorrow, and load test sets.
   - Seeing a god pack would take one click instead of hoping for 1 in 500.

### M6. Docs that write themselves (S)

- `py tests/map.py --docs` rewrites the marked blocks in `DEV-GUIDE.md` from the code:
  - The status numbers (size, file counts)
  - The code map table
  - The TPL table
- `py tests/run.py full` runs it, so the docs can't drift.
- A short **"how to add a feature"** and **"how to add a game"** checklist goes into `CLAUDE-WORKFLOW.md`: files, hooks, panel, saved data, test, docs.

### The payoff of Part 1

| Task | Today | After M1–M6 |
|---|---|---|
| Add a feature that reacts to pulls (for example, achievements) | Edit `record`, `openPack`, `open10`, `renderPack`, stats, events and storage | 1–2 new files |
| Add a panel to Stats or the pack screen | Edit the template, the events and the toggle code | One `panel(...)` call in the feature's file |
| Add a game | About 10 files | 2 files and the build list |
| Tweak a number | Search for it | `config.js` |
| Check an odds change | Full run, ~90 s | Unit run, ~3 s |
| Edit a template | Quote a 400–800 character line | Quote one short line |

---

## 3. Part 2: improvements, new ideas and QOL

"After M2" means the idea gets much cheaper once that step is done. "Your call" marks ideas that change something you've decided before, or the feel of opening.

### A. Collection and Binder

1. ★ **Binder search and more filters** (S)  **(built 2026-12-03)**
   - Search by name.
   - Filter by rarity, duplicates only, or Noctara element.
   - These sit next to the current All / Owned / Missing and sort buttons.
2. ★ **Set completion milestones** (S–M)  **(built 2026-12-03, with the master set)**
   - A small celebration at 25, 50, 75 and 100%.
   - Completed sets get a gold mark in the picker.
   - An optional "master set" goal: every card also pulled as a foil.
3. ★ **Set picker upgrades** (S)  **(built 2026-12-03; recent sets are per game, since the picker shows one game)**
   - Your completion % next to each set.
   - A **recent sets** row at the top: your last 5 sets across all games.
   - Optional stars for favorite sets.
4. **Duplicates into shards** (M, after M2)  **(built 2026-12-03; off by default, on in Settings)**
   - Each duplicate gives shards by rarity, and you spend shards to make a missing card. Digital card games use this as their pity system.
   - **Your call:** it changes how collecting works. It would be off by default.
5. **A binder page view** (M)
   - Pages of 3×3 pockets with a page turn, as an alternative to the grid.
6. **More than one chase card per set** (S)
   - Up to 3. The chase card is one per set by design, so **your call**.

### B. Opening experience (only additions; nothing removed)

7. ★ **The rare tell** (S–M)  **(built 2026-12-03; on by default, off switch in Settings)**
   - When a slot holds an Ultra or Secret, its back gives a subtle sign before you flip it: a faint rising shimmer and a low hum.
   - It would have an off switch.
   - **Your call:** it changes the feel of opening.
8. **Booster box mode** (M–L)  **(built 2026-12-03: 36/12/24 packs, 85% price, a 75% Ultra-or-better guarantee)**
   - Open a 24- or 36-pack box with a box summary: the top 10 cards, rarity counts, and cost versus value.
   - Box guarantees like real boxes, for example at least N cards of Epic or better.
   - It runs on the Open 10 engine at fast speed. The Open 10 layout itself stays as it is.
9. **Grading** (M)
   - From zoom, send a card to "grading" and get a weighted grade from 1 to 10.
   - The card shows in an original slab frame labelled "Lab Grade", with no real grading company's look.
   - Your best grades appear in Stats.
10. **A volume slider** (S), and an optional generated background loop (M)  **(built 2026-12-03: the slider with Settings, then a lo-fi loop, on by default)**
    - Today there's only mute.
11. **A share image** (M)
    - Save a PNG of a pack summary or your best pull, drawn on a canvas from the saved card images.
    - The image cache stores the pictures as files fetched with CORS, so the canvas can use them. I'd confirm this for each game first.

### C. New content

12. ★ **A Noctara expansion** (M–L). *Partly done 2026-12-03: Noctara itself grew to 250 cards. A second set, a new element and alt-art Secrets are still open.*
    - A second original 150-card set, with a new element or mechanic and its own palette.
    - Plus alt-art treatments for the Secrets.
    - It's mostly data, because Noctara is drawn in code.
13. **New real games** (M each, after M3)
    - Candidates: Lorcana, One Piece, Digimon, Flesh and Blood.
    - Each needs a live check first that its card data source allows requests from a double-clicked file, and of its rate limits.
    - Pack faces would be original designs, as always.
14. **House rules** (M)
    - A sandbox where you change a set's odds with sliders and watch Expected update.
    - `TPL` stays the default, and a badge shows while custom odds are on.

### D. Stats and odds

15. ★ **Luck meter** (S)  **(built 2026-12-03)**
    - Your rare pulls compared with what was expected, as a percentile: "luckier than 78% of openers".
    - Shown per set and overall.
    - It's pure math on the stats you already have.
    - *Since the feedback round (2026-12-03), Stats covers every set at once: each set's luck, forecast and odds are in its row of Your sets.*
16. ★ **Completion forecast** (S–M)  **(built 2026-12-03; computed exactly instead of simulated)**
    - How many more packs, and dollars, you'd likely need to finish the set or pull your chase card.
    - Simulated from your current collection.
17. **An achievements wall** (M, after M2, where it's one listener)  **(built 2026-12-03: 34 badges)**
    - About 30 badges, such as: first Secret, 3 sets complete, a god pack, $100 spent, a 20-pack dry streak survived.
    - A toast when you unlock one.
18. **Charts** (S–M)
    - Packs per day (already tracked) and rarities over time.
19. **Card values, for Magic and Yu-Gi-Oh!** (M)
    - Scryfall and YGOPRODeck include prices. As far as I know the Pokémon data files don't; I'd confirm that.
    - What you'd see: pack value versus pack price, your best-value pull, and what your collection is worth.
    - The prices are a snapshot from when the set was downloaded.
    - It needs a `DV` bump, but card keys don't change.

### E. QOL

20. ★ **Keyboard shortcuts** (S)  **(built 2026-12-03; A folded into O, plus P, /, C, U)**
    - O open, T Open 10, A open another, B/S Binder and Stats, M mute.
    - **?** shows the list.
21. ★ **Undo for resets** (S)  **(built 2026-12-03)**
    - Reset this set and Reset everything show an Undo toast for 15 seconds.
22. **Automatic local snapshots** (S–M)
    - A daily copy of your collection, keeping the last 7, that you can restore from Saved data.
    - The backup hint stays on Stats only, as you decided.
23. **Save a set for offline** (M)
    - Downloads all of a set's card images in the background, with a progress bar and polite pacing.
    - After that, opening works with no connection.
24. **A settings panel** (S–M)  **(built 2026-12-03)**
    - One place for volume, Open 10 speed, a reduced-motion override and the default game.
25. **Faster big binders** (S)  **(built 2026-12-03: chunks of 120 from 400 cards)**
    - Sets with 400+ cards render only what's on screen.
26. **Favorite sets** (S)  **(built with idea 3)**
    - Covered by idea 3 if you want it there.

### F. Checks

27. **A live check** of all four games (the last full one was 2026-12-02), plus Edge and Firefox. (S)
28. **A real iPhone check** of touch swipe and the newer screens. This one is yours, by hand.

---

## 4. Suggested order

1. **M1** (readable source and helpers), then **M2** (hooks), then **M3** (game files). Each lands with zero screenshot changes.
2. **First feature batch** **(built 2026-12-03)**: cheap and fun, and each one exercises the new hooks.
   - Luck meter (15)
   - Completion forecast (16)
   - Binder search and filters (1)
   - Picker upgrades (3)
   - Keyboard shortcuts (20)
   - Undo for resets (21)
3. Do **M5** (tests per feature, unit tier) and **M6** (generated docs) alongside the first batch, because each new feature gets its own test file anyway.
4. **Second batch** (the owner picked achievements, milestones, the rare tell and Settings; built 2026-12-03, then a feedback round: shorter achievement popup, Stats across every set, Open 10 Normal by default and 10% slower, Noctara's Collector pack removed):
   - Achievements (17)
   - Completion milestones (2)
   - Noctara expansion (12)
   - Booster box (8)
5. **Third batch** (the owner picked big binders (25), booster boxes (8), music (10) and shards (4); built 2026-12-03).
6. **Later:**
   - Card values (19)
   - Grading (9)
   - Shards (4)
   - New games (13)
   - Share image (11)
7. Do **M4** (saved data per feature) when the next feature that saves data comes along.

---

## 5. Left out on purpose (you declined these)

- A pull history log
- A Reveal all button
- ~~Drag across the top to tear~~ (asked for and built on 2026-12-15: swipe to tear)
- A price sticker on the pack, and a session spend counter
- A recorded rip sound
- Swipe in Open 10
- A two-row Open 10 layout

---

## 6. What I need from you

- **Part 1:** OK to do M1–M3? They're refactors with no visible change.
  - Do you want the hidden `#dev` panel (M5, item 5)?
- **Part 2:** pick features by number.
- **Your call on these:**
  - The rare tell (7)
  - Shards (4)
  - Multiple chase cards (6)
  - House rules (14)
