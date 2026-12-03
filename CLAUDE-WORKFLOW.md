# Claude's workflow notes

How Claude works on this project quickly and without surprises. This is the "how I work" file: app facts are in `DEV-GUIDE.md` and decisions are in `HISTORY.md`.

## 1. Start of a session

1. `CLAUDE.md` loads automatically. Then skim `DEV-GUIDE.md` sections 1 (Status) and 9 (Backlog), and the decisions table at the top of `HISTORY.md`.
2. **Don't read the whole HTML file** (~1,360 lines, many minified). Search for the name you need from the `DEV-GUIDE.md` code map, then read only those lines.
3. If the request touches something in the HISTORY "ask before building" list, ask first. If the owner asks for it outright, that counts as the go-ahead; record it in HISTORY.

## 2. Finding code

```bash
grep -n 'function bulkFinale\|const O10' booster-pack-simulator.html | cut -c1-200   # where things are
sed -n '1140,1165p' booster-pack-simulator.html | cut -c1-400                      # read a range, long lines trimmed
grep -o '.\{0,80\}podAnim.\{0,120\}' booster-pack-simulator.html                    # context inside a minified line
```

- **CSS selectors** are one rule per line: `grep -n '\.pc\b'`.
- **The reduced-motion list and the mobile rules** are in the `@media` blocks near the end of the CSS.

## 3. Editing

- **The project isn't a git repo.** Before a big edit, copy the file to the scratchpad (`cp booster-pack-simulator.html <scratchpad>/bps_before_X.html`).
- **Short, unique snippets:** use the Edit tool.
- **Long minified lines or several edits:** write a Python script to the scratchpad **with the Write tool**, then run `py <script>`. The pattern:
  ```python
  F='booster-pack-simulator.html'; s=open(F,encoding='utf-8').read()
  def rep(old,new):
      global s
      assert s.count(old)==1,(old[:90],s.count(old)); s=s.replace(old,new)
  rep("old exact text","new text")
  open(F,'w',encoding='utf-8').write(s)
  ```
- **Don't put Python in a bash heredoc:** some content tripped a false safety block. Write the file instead.
- **Backslashes:**
  - Use **raw strings** (`r"""…"""`) for any JS that contains regex backslashes. In a normal Python string, `\b` becomes a backspace character.
  - In the tests, JS inside a Python string needs `\\b`, `\\d`.
- **Before slicing by index** (`s[:i]+new+s[j:]`), check which closing tags `s[j:]` starts with. A stray `</div>` once nearly broke the Open 10 header.
- **When card normalization changes,** bump `DV`.
- **Use `/* */` comments, never `//`.**
- **Escape API strings with `esc()`.**

## 4. Testing

**Run it and read the result:**
```bash
py tests/test_mocked.py > <scratchpad>/run.log 2>&1; echo exit $?
grep -n 'Traceback\|AssertionError\|Error:' <scratchpad>/run.log | cut -c1-300
tail -3 <scratchpad>/run.log | cut -c1-300        # the last line is the ERRORS list
```
- Give the Bash call `timeout: 600000`; the run takes a few minutes.
- **Pass** = exit 0, and the ERRORS list is exactly 2× `ERR_FAILED` + 1× `503`.
- **After changing flows, timers or saved data,** also run `cd tests && py test_stress.py` (~5 min; `py test_stress.py tear podium` runs only the matching scenarios). It prints PASS/FAIL per scenario.
- **New race-prone feature?** Add a scenario: a `s_<name>(b)` function using `Ctx`. It's picked up automatically.
- **Printing page text** that has ★ needs `PYTHONIOENCODING=utf-8` on Windows.
- On a failure, the traceback names the test line. Print the state you need, rerun, then remove the debug print.

**Writing tests:**
- **Flipping every card:** the Reveal all button is gone, so use `await page.evaluate('void window.__bps.revealAll()')`.
- **Clicking the pack:** use `page.click('#pack', force=True)`, because it floats.
- **After clicking a game chip,** wait for `window.__bps.st.set`, not `#pack`. The old pack stays on screen while the new set loads, which caused a flaky failure once.
- **Motion:** headless Chrome runs rAF at ~270 fps, so measure motion per millisecond over ≥16 ms windows.
- **Touch:**
  - Send `Input.dispatchTouchEvent` through `context.new_cdp_session(page)`. It honours `touch-action`; Playwright has no touch-move API.
  - Never start a swipe near the screen edge: emulated Chrome treats it as the back gesture.
  - Only cards on screen can be hit.
- **A fresh profile** (for example, Instant on a real-image set): create a new context, route non-`file:` requests through `handle`, set `bps.prefs` in localStorage, then reload.
- **Sound:** render with an `OfflineAudioContext` (see the rip test). `RIP` must have 21 keys.
- **Desktop vs phone:** the desktop flow uses `page` (1280×900); the phone section uses `mp` (390×844, touch).

**Screenshots to look at** (`tests/shots/`, read with the Read tool):

| Area | Shots |
|---|---|
| Pack and tear | `01*_orig_*`, `09*` (Pokémon), `12*` (Magic), `14*` (Yu-Gi-Oh!) |
| Single-pack reveal | `02*`, `03`, `04_tilt`, `05_zoom` |
| Open 10 | `06b` tearing, `06a` mid-reveal, `06c` 1920 wide, `06d` Instant, `06e` podium mid-flip, `06_open10` finished (full page) |
| Binder, Stats | `07`, `08`, `08b_money_prices`, `15b_saved_data` |
| Phone | `17`–`21_m_*` (`19b` = Open 10 finished) |
| Live test | `live_<game>_*` |

## 5. After every change

1. Run the mocked test and look at the relevant screenshots.
2. Update `DEV-GUIDE.md`: section 1 (Status), section 9 (Backlog), and the features, code map and gotchas if they changed.
3. Add a line to `HISTORY.md` ("Changes after v2"), and a row in the decisions table if the owner decided something.
4. Tell the owner in a few lines what changed and **what to try**. Mention anything not verified.

## 6. Working with the owner

- **Who they are:** the owner plays for fun, isn't reading code, and wants short, plain answers. They check the feel and sound by hand, so say what to look or listen for.
- **How they open the app:** on Windows, by double-clicking the file. Sometimes they use the Claude iOS app remotely:
  - To let them try a build, send `booster-pack-simulator.html` with SendUserFile (display `render`).
  - In that preview only Gloamreach works, because network loads are blocked.
- **Pausing:** if they say pause or stop, stop at once (end background tasks too) and resume when they say continue.
- **Taste so far:** clean over flashy ("keep it clean without changing too much"), hand-flipping over automation, and big readable Open 10 cards. They're sensitive to sound that's too loud or too regular.
- **Before the tests ran,** say so. Never call something done while the mocked test is failing.
