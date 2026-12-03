# Plan: faster, cheaper and future-proof development

Written 2026-12-03 at the owner's request. Each phase is independent, and steps marked **needs your OK** change a project rule.

**Progress:**
- **Done (2026-12-03):** phases A, B and C, approved together ("start phase 1-2. Do the code split").
  - Phase C is the full split, not the middle option. The minified lines are reflowed when they're touched; there was no bulk reformat.
  - **Changes from the plan:** section markers became separate files in `src/`, the code map is `tests/map.py`, and the tests also run in parallel.
- **Done (2026-12-03):** phase D ("Start phase d").
  - D1 backup file with a Stats-only hint, D2 `SCHEMA` + `cleanData()`, D3 `UNK` + the `API` table, D4 color fallbacks + the browser list, D5 `s_frame_budget`.
  - **Skipped:** D3's optional monthly reminder to run the live test (it needs a scheduled task; ask if wanted).
  - **D5 found** two hitches of a few hundred ms at a 4× slowdown; they were fixed the same day (worst frame ~130 ms).
- **Phase E:** the owner turned down "one session per feature" and keeps everything in one session. The other Phase E habits still apply.

**Measured after A–C:**
- **Tests:** smoke 12 s, full mocked 86 s (was 119 s, as one script where the first failure hid the rest), stress ~60 s (was 187 s).
- **Reading code:** the largest source file is 13 KB, against a 142 KB file before.
- **Screenshots:** 42 of 44 are compared automatically, and an unchanged run reports 0 changed.

---

## 1. Where the time and tokens go today

Measured on this project:

| Cost | Today | Why it's expensive |
|---|---|---|
| **Reading the app** | One 142 KB file, with 26 lines over 400 characters (the longest is 711) | Claude can't read "just the Open 10 code", so it has to grep, cut and read slices. The minified lines mean even a small read pulls in a lot. |
| **Editing** | A throwaway Python script per change, with exact-match replacements | Every edit restates long stretches of minified code. Quoting and escaping slips (`\b`, heredocs, stray `</div>`) have cost retries. |
| **Undo** | Manual copies in the scratch folder | The project has no git, so there's no diff to review and no clean revert. |
| **Tests** | Mocked test ~4–5 min, stress test ~5 min | The mocked test is one long script: the first failure hides everything after it, and you can't run one part. It waits in real time (an Open 10 at Normal speed is ~20 s; 25 packs is ~2 min). |
| **Screenshots** | 66 files; each image costs ~1.5k tokens, and full-page shots more | Claude looks at them by eye, because nothing says which ones changed. |
| **Docs upkeep** | 4 docs (~49 KB), updated after every change | The status, history, features, code map and gotchas each need hand edits. |
| **Session length** | This session has run very long and been summarized once | A long conversation makes every message more expensive. After a summary, Claude re-reads files to recover detail. |

The plan below attacks these in order of payoff per effort.

---

## 2. Phase A: quick wins (no rule changes, about one session)

### A1. Put the project in git (local only, nothing uploaded)
- Run `git init`, commit the current state, and add a `.gitignore` for `tests/shots/` and logs.
- **Gains:** `git diff` shows exactly what changed, which is cheaper to review than re-reading. `git checkout -- file` replaces the scratch backups. One commit per change gives a history for free, so HISTORY.md can shrink to decisions only.
- **Cost:** none to you. Your PC gets a hidden `.git` folder.

### A2. One test runner that prints only what matters
- Add `tests/run.py`, which runs the chosen suites and writes full logs to `tests/logs/`. It prints one line per check (PASS/FAIL), then the errors, then which screenshots changed.
- **Saves:** the grep/tail dance after every run, and keeps long tracebacks out of the conversation unless something fails.

### A3. Screenshot diffing (Pillow, a one-time `pip install pillow`)
- Keep baseline copies in `tests/baseline/`. After each run, compare every shot to its baseline with a small tolerance, and list only the shots that changed (with a crop of the changed area).
- Claude then looks only at changed shots, typically 1–3 instead of 5–10. Run `tests/run.py --accept` to update the baselines once a change is approved.

### A4. A permanent "visual lab" script
- Add `tests/lab.py <view>`. It renders a named state and screenshots it: `rarities` (one Gloamreach card of each tier), `podium`, `open10-live`, `stats-phone`, `zoom <tier>`, `pack <game>`.
- These replace the throwaway scripts written this session (the rarity line-up, debug probes). Claude reuses them instead of rewriting them.

### A5. Section markers and an auto code map
- Add one-line markers in the file, like `/* == SECTION: open10 == */`. Add `tests/map.py`, which prints each section with its current line range and function names.
- The code-map table in DEV-GUIDE.md becomes "run `py tests/map.py`", which ends that manual upkeep and stays exact.

### A6. A lighter docs routine
- After a change, Claude updates DEV-GUIDE only if behavior or a gotcha changed, and adds one line to HISTORY only for an owner decision. Git holds everything else.
- Status shrinks to 3 lines.

**Expected effect of Phase A:**
- About 30–40% fewer tokens per typical change: smaller reads, fewer screenshots, less docs editing.
- Safer undo through git.

---

## 3. Phase B: faster, sturdier tests (no rule changes)

### B1. Fake time instead of waiting
- Playwright 1.65 (installed) has a controllable clock (`page.clock`). Tests can fast-forward through tears, flips, Open 10 pacing and the podium instead of sleeping.
- **Target:** the mocked suite in ~1 minute instead of ~4–5, and the stress suite in ~1–2 minutes (its 25-pack loop alone is 2+ minutes today).

### B2. Split the mocked test into named scenarios
- Use the same pattern as `test_stress.py`: each scenario gets a fresh browser, and a failure doesn't stop the rest. Run a subset by name (`run.py open10 podium`).
- Shared helpers (open a pack, flip all, finish Open 10, swipe by touch) go in one module instead of being repeated.

### B3. Test tiers
- **`smoke`** (~20 s): load, open a pack, flip, Open 10 with Skip, Stats. Run after every change.
- **`full`:** every scenario plus the screenshot diff. Run before telling you something is done.
- **`stress`:** run when timers, flows or saved data change.
- **`live`:** the real APIs, monthly or when a game breaks.

### B4. Guard tests for things that must never break
- These turn the CLAUDE.md rules into automatic checks, so Claude doesn't have to remember to verify them:
  - **Card keys stay stable** for every game, not just Gloamreach. A fixture of known cards must keep the same `k`.
  - **No real art is embedded:** fail if the HTML contains `data:image` or base64 blobs above a size, or the known API image hosts outside the runtime code.
  - **No `//` comments** in the script, and every `${…}` that holds API data passes through `esc()` (a simple lint check).
  - **A file-size budget** (for example, fail above 200 KB) so the single file stays light.

---

## 4. Phase C: split the source, still one file to open (**needs your OK**)

**The idea:**
- Claude edits small readable files, and a tiny Python script (`py build.py`, no npm) stitches them into the same single `booster-pack-simulator.html` you double-click today.
- Proposed layout: `src/style/*.css` (pack, cards, Open 10, stats…), `src/js/*.js` (sound, sources, Open 10, stats…), `src/gloamreach.js` (card data), `src/shell.html`.

**Why:**
- Claude reads only the 5–15 KB file it needs instead of slices of 142 KB, and edits normal multi-line code instead of minified lines. Probably the single biggest token saving.
- Changes are easier to review in git.

**Trade-offs:**
- It breaks the "one file, no build step" rule, but only for development. You still get one file and never run anything.
- Risk: someone edits the built HTML by hand and the next build overwrites it. Mitigations: a header comment saying "built file, edit src/", and a test that fails if the HTML doesn't match a fresh build.
- One session of careful, mechanical work. All tests must pass on the built file before and after.

**Middle option, if you'd rather keep one source file:**
- Un-minify the JS into normal short lines inside the same HTML.
- Smaller gain (cheaper slices, simpler edits), no build step, no rule change. The file grows to roughly 180–200 KB, which is still fine.

---

## 5. Phase D: future-proofing the app itself

### D1. Your collection outlives the browser (**needs your OK**: it's on the P3 list)
- **Export and import** your collection, stats and settings as a JSON file. Clearing browser data, switching browsers, or moving the file into another folder can wipe localStorage; today that loses everything.
- Optionally, show a gentle reminder after every 100 packs: "Back up your collection?"

### D2. Versioned saved data
- Add a single `bps.schema` number and one `migrate()` function with numbered steps (v1 → v2 → …). Today the migrations are scattered (spend backfill, pick migration, `DV` pruning).
- Every future data change adds one step and one test with a saved fixture from the old version.

### D3. Card sources that change under us
- **Unknown rarities get noticed:** the app counts rarity strings it doesn't recognize, and the live test lists them. A new set with "Mega Shiny Rare" then shows up in the report instead of silently becoming Common.
- **One place per source** for URL builders and response checks, so a host move (like Pokémon's move to `images.scrydex.com`) is a one-line fix.
- **A monthly live check:** optionally, a scheduled reminder (or task) to run `tests/test_live.py` and report what changed.

### D4. Browser compatibility
- **Minimum browsers:** list them in DEV-GUIDE: Chrome/Edge 111+, Safari/iOS 16.2+ (needed for `color-mix`, container units and mask compositing).
- **Fallbacks:** add one for the newest CSS used (a plain color before each `color-mix`), so an older phone degrades to flat colors instead of blank areas.

### D5. Performance budget
- **Frame-time measurement:** a stress scenario records frame times during Open 10 and the podium on a throttled CPU (4× slowdown) and fails if frames regularly exceed ~50 ms. That catches heavy effects before they reach a slower phone.

---

## 6. Phase E: how we work together (costs nothing, saves the most per message)

- ~~One session per feature.~~ **Declined by the owner (2026-12-03):** all work stays in one session. Claude keeps the cost down with the runner, the screenshot diff and the small `src/` files instead.
- **Say the size.**
  - "Quick" or "low effort" for small tweaks: Claude skips the stress test and the deep checks.
  - "Thorough" when you want everything checked.
- **Batch small tweaks** into one message, so one test run covers them all.
- **Say whether you want the file sent** at the end ("send it to my phone when done"), which saves a round trip.
- **Claude's side:** use the runner and lab scripts, look only at changed screenshots, and keep replies short.

---

## 7. Suggested order and effort

| Order | Phase | Effort | Payoff | Your OK needed? |
|---|---|---|---|---|
| 1 | **A** (git, runner, screenshot diff, lab, map, lighter docs): **done** | 1 session | High, immediately | No (Pillow install and git are local) |
| 2 | **B** (fake time, split tests, tiers, guard tests): **done** | 1 session | High: tests ~4× faster, fewer missed rules | No |
| 3 | **C** (split source + build): **done, approved** | 1 session | Highest per change afterwards | **Yes** (given) |
| 4 | **D1** (export/import): **done** | Small | Protects your collection | **Yes** (given) |
| 5 | **D2–D5**: **done** | 1 session | Fewer surprises as browsers and APIs change | No |
| always | **E** | none | High | — |

Each phase ends with the full test suite passing and the docs updated. Nothing in the app's look or behavior changes, except D1 (new buttons) and D4 (fallbacks on old browsers).
