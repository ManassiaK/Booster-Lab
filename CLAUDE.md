# Booster Lab

A personal booster pack opening simulator: Pokémon, Magic, Yu-Gi-Oh! and an original set called Gloamreach.
The whole app is **`booster-pack-simulator.html`**, one self-contained file of vanilla HTML/CSS/JS that the owner opens by double-clicking (so it runs from `file://`).

## Docs
- **`DEV-GUIDE.md`:** how the app works. It has the status, features, code map, data sources and limits, rarity tiers, odds, storage, backlog and gotchas.
- **`HISTORY.md`:** what was built when, and the **owner's decisions**. Check them before changing or re-adding anything.
- **`CLAUDE-WORKFLOW.md`:** how to find, edit and test code here quickly, and how to report to the owner.
- **`PLAN-faster-development.md`:** a proposed plan (2026-12-03, not built yet) for cheaper, faster development and future-proofing. Check which phases the owner has approved.

## Rules
- **Keep it one file.** No frameworks, npm, build step or server unless the owner agrees.
- **Don't remove or weaken any feature** in DEV-GUIDE section 3. The owner wants all of them.
- **Never embed real card art, logos or card backs in the file.** They load only at runtime from the card sources (the Magic back comes from Scryfall). Pack art, Gloamreach, and the Pokémon, Yu-Gi-Oh! and default backs are original CSS designs. Never draw real logos or symbols.
- **Pokémon data** comes from the pokemontcg.io team's GitHub data files. Never call `api.pokemontcg.io` from `file://`: it rejects every such request.
- **APIs:**
  - Escape every API string with `esc()`.
  - Respect the limits: YGOPRODeck bans your IP for an hour above 20 requests/second, and Scryfall allows 2 searches/second.
- **Code:**
  - Odds live in `TPL`.
  - Keep the `window.__bps` test hook.
  - Bump `DV` when card normalization changes. Never change how card keys `k` are built.
  - Use `/* */` comments in the script, not `//` (much of it is minified onto single lines).
- **Ask the owner** before building anything on the "ask before building" list in `HISTORY.md`.

## Test
```bash
py tests/test_mocked.py     # after every change; pass = exit 0 and only 2x ERR_FAILED (fonts) + 1x 503 (deliberate retry)
py tests/test_stress.py     # after changes to flows, timers or saved data; all scenarios PASS
py tests/test_live.py       # real APIs, sparingly; --games pkmn|mtg|ygo, --profile <dir>
```
After each change, follow the checklist in `CLAUDE-WORKFLOW.md` section 5: tests, screenshots, docs, and a short "what to try" for the owner.
