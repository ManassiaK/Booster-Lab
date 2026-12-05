# Booster Lab: history and owner decisions

What was built and why, newest first. **Noctara** (the original set) was called **Gloamreach** until 2026-12-03, so older entries use that name. **Before reopening anything, read the owner's decisions.** How things work now is in `DEV-GUIDE.md`.

## Owner decisions (don't undo these without asking)

| Date | Decision |
|---|---|
| 2026-12-04 | **Rising sparkles are shorter** ("The particles last a little too long on screen"). Sparkles rise off an Ultra card for about 1 second and a Secret for under 2 (was 2.6 and 4.2), and each one fades about twice as fast. The burst as a card turns is unchanged. |
| 2026-12-04 | **The rest of the graphics list** ("Continue with your previously listed graphical upgrades in the correct order"). In order: **camera** (the view leans in and the screen's edges darken while an Epic or better card charges, then it jumps closer as the card turns); **curl** (foil cards are shaded as slightly bowed, with a softer shadow; shading only, the outline stays straight); **particles** (a glow under each spark, a ring of light on Ultra and Secret pulls, sparkles that keep rising off those cards for a few seconds); **tilt by moving the phone** (a Settings switch, off by default because an iPhone must ask permission). All skipped or reduced with reduced motion. The window effect from the same list was removed earlier at the owner's request. Left: the physics side (springs, flicks, slow roll, peek, fan). |
| 2026-12-04 | **The window is removed** ("I don't like the window please remove it"). The art no longer slides against the frame. Don't re-add it. The texture on high rarities stays. |
| 2026-12-04 | **A window into the art, and texture on high rarities** ("the art shifts slightly against the frame as you tilt, a fake-3D 'window' effect. Also, high rarity cards often have a physical texture to them"). On Epic and better cards the art slides a little against the frame as the card tilts, under a thin shadow from the frame's edge: the picture box on normal cards, everything inside the border on full-art ones (Pokémon's big cards; Magic full-art and borderless). It works on single-pack cards and in the zoomed view. The cards that are embossed in real life get fine raised ridges that catch the light: Pokémon's big cards (a fingerprint-like swirl), Yu-Gi-Oh!'s top rarities and Noctara's top two (a weave). Magic has none, as in real life. |
| 2026-12-04 | **New Pokémon Holo Rares are smooth, not bubbly** ("for most new pokemon holo rares it's non bubbly, its more similar to the yugioh super rare"). A Holo Rare from the XY era onward gets the smooth foil picture (the same kind as a Yu-Gi-Oh! Super Rare). The bubbles stay only for sets up to Black & White. |
| 2026-12-04 | **Reverse holo has no dots** ("Why does the pokemon reverse foil have circular greyish spots. Those should not be there"). The dotted grain on the reverse holo is removed; it is a smooth rainbow over everything except the picture. Don't re-add a pattern to it. |
| 2026-12-04 | **Foils modelled on real cards** ("Work on better foils next. Take inspiration from IRL when needed"). One rainbow stripe for every foil became nine kinds, chosen by game and rarity. Pokémon: a foil Common to Rare is a reverse holo (everything shines except the picture), a Holo Rare has the bubbly picture, the big cards have fine etched lines, the top ones are pastel rainbow or gold. Magic: one smooth rainbow over the whole card. Yu-Gi-Oh!: Super and Ultra have a foil picture, Secret a cross-hatched one, Starfoil has glints, Gold is gold, Starlight and Ghost shine all over. Noctara: by rarity. The foil now shows on pale print as well as dark. All drawn in CSS; no real foil patterns or symbols are copied. |
| 2026-12-04 | **The pile's cards lie askew** ("the pile of cards in the one by one open mode i cannot really see. Maybe slightly angle/stagger them"): each card under the top one is turned up to about 3 degrees and shifted a few pixels its own way, so the pile reads as separate cards; a card straightens as it becomes the top one. |
| 2026-12-04 | **3D look, graphics first** ("Start with the graphic side"; the owner chose page-based 3D over a 3D engine so every card picture keeps working and the site needs nothing installed). Single-pack cards now have thickness (an edge shows when a card tilts or turns), a highlight and shade that follow the tilt, a shadow that slides the other way, and a band of light as a card flips. The one-at-a-time pile is a real pile that gets lower as cards leave, and its top card sways slightly so the depth shows on a phone. The dealt cards lie on a playmat in the game's color. Not done yet from the same list: better foils, depth inside full-art cards, camera moves, curved cards, the particle layer, tilt by moving the phone; and the physics side (springs, flicks, slow roll). |
| 2026-12-04 | **Sets preload in the background** ("make it so that the sets immediately start loading in right when the app/website is opened without causing slowdown or lag... if it's one of the ones that has already loaded in theres no wait time"). About a second after the first set shows, each game's likely sets are fetched quietly: the remembered one, favorites, recent ones and the three newest, up to six per game, one at a time in idle moments. Choosing one of them is then instant. Not every set: there are hundreds, the card sources limit how fast they may be asked, and the browser can only save about 18 sets. Preloaded sets stay in memory until chosen. Off on a data-saver connection and offline. |
| 2026-12-04 | **Size limit 5 MB; big optional data in separate files; fonts built in** ("Raise it to 5mb, put big optional data in separate files. Start with the built in font"). The file's limit goes from 500 KB to 5 MB. The two fonts (Sora and Cinzel, both open-licensed, about 60 KB together) are now inside the file, so it looks the same offline and from a double-click, with no flash of a fallback font; the game no longer asks Google Fonts for anything. Next candidates for the room: recorded sounds, a music track. Big optional data (card lists, Noctara artwork) is to go in separate files beside the HTML, which the game must work without. |
| 2026-12-04 | **Noctara and Chaos packs get the real-pack shape too** ("Make noctara and chaos use the updated pack wrapper look"): straight-cut ridged crimps a little wider than the body, no zigzag teeth or fine print. Their own artwork is unchanged. |
| 2026-12-04 | **Real pack photos** ("find a new source so that you can directly use 1 to 1 the same pack art an irl pack uses for each set"). Pokémon and Magic packs now show the set's real booster pack: TCGplayer's product photo, loaded at runtime and printed over the drawn wrapper (Yu-Gi-Oh! already used YGOPRODeck's pack image). 124 Pokémon sets and 164 Magic sets have one, Magic with separate Play/Draft and Collector photos. A set without a photo, or offline, shows the drawn wrapper from earlier today. A web page can't read TCGplayer's catalog itself, so `py packart.py` builds the list ahead of time; run it again for new sets. |
| 2026-12-04 | **Logos on the packs** ("Remove the no logos rule, add logos to the packs"). The Pokémon, Magic and Yu-Gi-Oh! packs show their game's logo where a real pack has it. This replaces the old "no real logos" rule. The logos are images loaded at runtime from Wikimedia Commons, like the card backs: still nothing real is embedded in the file, and a logo that can't load (offline) is simply left out. |
| 2026-12-04 | **Pack wrappers redrawn from real packs** ("find how a real mtg, pokemon, and yugioh booster pack looks, because at the moment the in app version is not even close. Pay close attention to the tops and bottoms of the packs, the crimps, the way the graphics are positioned"). Studied: a Scarlet & Violet Pokémon pack (Bulbapedia), a Murders at Karlov Manor Play Booster (mtg.wiki) and a Legacy of Destruction pack (Yugipedia). All three now have straight-cut crimps with fine ridges, a little wider than the body, instead of zigzag teeth. Pokémon: corner color bands running into the crimps, a white arch at the top, the set logo low down, a black count band. Magic: a matte one-color wrapper taken from the art, count top left, set symbol top right, art in the middle, set name, pack-type band. Yu-Gi-Oh!: bare silver crimps over the real pack image; an edition box, set name and "9 Cards Per Pack" when there is none. Still no drawn logos: the brand wordmarks of real packs are left out. Noctara and Chaos keep their own look. |
| 2026-12-04 | **Yu-Gi-Oh! cards have their real shape** ("Irl yugioh cards are different dimensions than american cards (japanese size)... The top and bottom of the yugioh card border is cut off"): 59 x 86 mm instead of 63 x 88, everywhere a card is drawn, so the art fits its frame uncut. The other games keep 63 x 88. |
| 2026-12-04 | **One card at a time** ("Build option 1 to work with all the pack types, with the ability to toggle it off in the settings, and also to work on pc"). A single pack is a pile with the top card as big as the screen allows; a tap, click, sideways swipe, Enter, Space or the right arrow turns it, and the next one sends it away and flips the card under it. After the last card the whole pack is laid out as the grid with its summary. On by default for every game and pack size, on phones and computers; Settings > "One card at a time" switches back to the grid. Open 10 and boxes are unchanged. |
| 2026-12-04 | **Phone: the cards get the top of the screen** ("the open binder stats tab up top should shrink or go away, and the set selection tabs should be smaller for more screen real estate for the cards"). While a pack's cards are dealt, the header row is hidden and the game and set buttons are slim; both return with "Open another". |
| 2026-12-04 | **Noctara packs have 8 cards** ("Change noctara to be 8 cards in pack so that the single pack opening is way cleaner and looks nicer and fills the screen more"): 4 Common, 2 Uncommon, the foil slot and the rare slot (one Common and one Uncommon fewer; the hit slots and the $3.99 price are unchanged). Two rows of 4 on a computer; on a phone the cards are about a quarter bigger. Chaos packs stay at 10. Packs opened before count at the old 10-card odds (schema 4). |
| 2026-12-04 | **Tuned for an iPhone 16 Pro Max** ("Optimize it for an iphone 16 pro max sized screen", 440 px wide): the pack can grow to 520 px tall, dealt rows spread into spare height, and labels scale with the cards. Checked at 440×745 (Safari) and 440×860 (installed app). |
| 2026-12-04 | **A pack fits one phone screen** ("on the iOS website and the pseudo app you have to scroll to see the bottom. This is especially apparent when you open a pack"). On phones the header is one row (logo without its name), the games are one row, the pack is sized by the screen's height, and the dealt cards are sized so the whole pack and "Open another" show without scrolling. The pack summary and the footer stay below the fold. |
| 2026-12-04 | **A home page** ("a page to point people at. Install steps, the changelog and the download live at one link, and old versions stay downloadable if a release turns out bad", modelled on the owner's Time Tracker page). `index.html` at the short address; "What's new" and the per-version downloads come from `CHANGELOG.md`; each release keeps its own copy of the game file. Released as v3.1. |
| 2026-12-04 | **Website features** ("implement the New because it's a website stuff"): share links for a set and for a pull, link previews, and an installable app that starts offline. The site needs a few small files next to the HTML (`manifest.webmanifest`, `sw.js`, `index.html`, `web/`); the HTML alone still works from a double-click, as before. The Pokémon live API was tested again from the site's address and still fails (HTTP 5xx), so Pokémon stays on the GitHub data files. |
| 2026-12-04 | **No experiment branches** ("Not a fan of the experimental features being on a separate branch, because it make testing it on my phone a lot more annoying. Please remove"). All work goes straight to `main` and the live site. |
| 2026-12-04 | **The project is on GitHub** (`ManassiaK/Booster-Lab`, public, with GitHub Pages as the live site). Push after every commit. Then: "implement the new because it's on GitHub features": tests run on every push, a `v*` tag makes a release, and the owner can log ideas and bugs as issues (CLAUDE-WORKFLOW section 7). |
| 2026-12-03 | **Ambient music replaces the lo-fi beat** ("change the lofi song to an ambient style track, and keep the default volume very low"): slow overlapping pads, a low drone, rare far-off bells and a long echo; no drums; 60 bpm. Default volume 10%. |
| 2026-12-03 | **Real Pokémon and Yu-Gi-Oh! card backs** ("find a high quality image of a pokemon cardback, and a yugioh card back ... replace the current cardbacks"). Loaded at runtime like Magic's, never embedded (the 2026-12-02 rule): Pokémon from the pokemontcg.io image host (640×892), Yu-Gi-Oh! from Yugipedia (927×1353). The original CSS backs stay as the fallback while loading or offline. |
| 2026-12-03 | **Noctara has 250 cards** ("expand noctara set to be 250 different cards"). 100 new original cards in the same six elements and rarity mix (Ember, Tide, Grove, Storm 42 each; Umbra, Lumen 41). The pack odds by rarity are unchanged, so each single card is rarer. The Elemental badge now means owning every card of one element (badges already earned stay). |
| 2026-12-03 | **Turbo got its own sounds** ("the sound effects, like the basic flips and the rarity chimes dont sound satisfying in turbo mode"): a light paper flick for every card over a soft riffle per pack (the normal flip's thud blurred into a buzz at 22 ms a card, and its 40 ms limit dropped every other one), and full-length chimes that play right on their card, each fading out the one before (the halved chimes sounded clipped). Normal and Fast are unchanged. |
| 2026-12-03 | **Chime spacing put back** ("the chimes sound really bad now on fast mode, they don't play at the same time as the card reveals"): chimes queue 150 ms apart again at every speed, so they stay in time with the cards. Only Turbo's quicker chimes stay. |
| 2026-12-03 | **Quicker chimes in Turbo** ("on turbo mode the epic, ultra, and secret chimes almost overlap each other... my suggestion is to make the chime play faster"): in Turbo the chimes play at double speed (notes closer, shorter), and every queued chime waited until most of the last one had rung (that spacing was then undone: it made Fast lag behind the cards). |
| 2026-12-03 | **Achievements and milestones got their own tones** ("I do not think the epic chime should be shared with the achivements and milestones. those should get their own unique and simpler tone"): an achievement plays two soft notes going up (G, C); a 25/50/75% milestone plays one bell note (A) with its octave. Completing a set or a master set keeps the Secret chime. |
| 2026-12-03 | **Hats softened** ("Now the high hats shimmer and stand out a little too much"): about a third quieter, and their bright path tops out at 6 kHz instead of 9 kHz, so they shimmer less. |
| 2026-12-03 | **Music retuned** ("Make the default music volume at about 20%... The 'kick' is way too warm and bassy, the high hats are too quiet. also... it should have just a bit more 'lofi' distortion"): 20% default volume; the kick is half as long and higher (165 to 62 Hz) with a click; the hats are ~2.5x louder on their own bright path (the warm low-pass was eating them); a soft tanh tape saturation over the mix. |
| 2026-12-03 | **Turbo replaced Instant** ("replace the 'instant speed' with a turbo speed. Make it about twice as fast as rapid speed"): Open 10 and boxes offer Normal, Fast and Turbo (22 ms a card, 60 ms between packs, half of Fast). Skip and Space still show everything at once. |
| 2026-12-03 | **A booster box tears every pack at the start** ("I DO want so see all 24 or 36 packs being ripped at the start when i pick the booster box option"). All of them on screen at once, sized to fit, then the Fast reveal as before. |
| 2026-12-03 | **Open 10 Normal made 5% faster** ("Make the Open 10 speed 5% faster"): 125 ms per card, 366 ms between packs, pauses 209/418/732 ms (×0.95). |
| 2026-12-03 | **No Binder tab for Chaos** ("Chaos should not have it's own tab in the binder, delete it"). Its pulls already show in their own sets' binders, so the tab is hidden while Chaos is picked (B and / do nothing there), and Chaos no longer offers "Pick a chase card" (that opens the Binder). A chase card set earlier still shows. |
| 2026-12-03 | **Third batch picked by the owner** ("do 25, 8, 10, and 4. Make each feature you add modular, commit after each one. ask me about 10 when you get to it"). For the music (10) the owner chose a **lo-fi beat**, **on by default**, that **ducks under big pulls**, with **its own volume slider**. Shards (4) were a "your call" item: built off by default, on in Settings. |
| 2026-12-03 | **The Magic Collector sound change was undone** ("undue the sound changes you did to the mtg collector pack"): every card makes its usual sound again. |
| 2026-12-03 | **Feedback round on the second batch** (owner's words): the achievement popup "stays on screen too long, and is a bit too big" (now 2.6 s and smaller); "the stats page would be better if all the sets were collated together, makes no sense to swap between the sets on the stats page" (Stats now covers every set; per-set detail moved into each set's row, nothing removed); "the default open 10 speed should be normal" and "the normal open 10 speed should be 10% slower" (the bar's speed buttons now last for the visit only; Settings holds the default); "I want the collector pack feature removed from" Noctara; "for mtg the collector pack feature can stay, but make it so that only the ultra and secret rare cards make a sound, it's too much otherwise". That sound change was then undone at the owner's request ("undue the sound changes you did to the mtg collector pack"): every card in a Magic Collector Booster makes its usual sound again. |
| 2026-12-03 | **Second batch picked by the owner** ("do Achievements wall (17), Set completion milestones (2), The rare tell (7), and Settings panel (24)"). The rare tell was a "your call" item: it's on by default, with an off switch in Settings. |
| 2026-12-03 | **First Part 2 batch approved** ("Sounds good, implement the suggested batch. Make the features modular when needed."): luck meter (15), completion forecast (16), Binder search and filters (1), set picker upgrades (3), keyboard shortcuts (20), undo for resets (21). |
| 2026-12-03 | **M5 approved** ("Start m5"): tests per feature, a unit tier, fake sets, dev switches. |
| 2026-12-03 | **Size budget raised to 500 KB** ("Raise it to 500kb for more room"; it was 200 KB, an arbitrary tripwire against embedded images). |
| 2026-12-03 | **Hidden dev panel approved** ("Sure, i bet that would also make your testing easier"): only with `#dev` in the address. |
| 2026-12-03 | **Commit after each phase** of multi-phase work (the owner's request after M1–M3 landed as one commit). |
| 2026-12-03 | **Modular refactor M1–M3 approved** ("Start with m1, then m2, then m3", from `PLAN-modular-and-features.md`): pure refactors, nothing visible changes. M4–M6 and the Part 2 ideas wait for the owner. |
| 2026-12-03 | **Phase D approved** ("Start phase d"), including **backup files** (export/import, formerly a P3 item). The backup hint shows on Stats only. |
| 2026-12-03 | **One session for everything:** the owner keeps all work in this one session. Don't suggest new chats or sessions per feature. |
| 2026-12-03 | **Code split approved:** the source lives in `src/` and `py build.py` stitches it into the same single HTML file. It's a development-only build step; the owner still double-clicks one file. Phases A–C of `PLAN-faster-development.md` were approved together. |
| 2026-12-03 | **Gloamreach has 150 cards** (like a real set), and its Secret rate is **4%** (the rare slot is R58/Epic24/Ultra14/Secret4). |
| 2026-12-03 | **Tier 4 is "Epic", not "Holo":** "a foil Holo" read confusingly. The owner picked Epic over Super Rare and Rare+. |
| 2026-12-03 | **Touch swipe-to-flip: yes.** It only starts on face-down cards, so the page still scrolls. |
| 2026-12-03 | **Open 10 finale:** "add some excitement, show the top 3, keep it clean without changing too much". Built as the podium. |
| 2026-12-03 | **Instant mode stays.** It now waits for images instead of showing blank cards. Normal and Fast never had the problem. |
| 2026-12-03 | **The Open 10 layout stays as it is:** one row per pack, full width. The owner turned down a 2-line layout ("Keep it as is"). |
| 2026-12-03 | **No Reveal all button:** flipping by hand is more fun. **Open another** is the gold button. `revealAll` stays as a test helper only. |
| 2026-12-03 | **Idle float severely lowered** (it hid the hover tilt), and it fades out on hover. |
| 2026-12-03 | **Rip sound approved by ear** with the current `RIP` values, after one round of feedback ("a little too loud, and consistent"). |
| 2026-12-03 | **P3 extras and P2 polish approved** ("Build the fun extras p3, and the polish p2"): god packs, a play-money wallet, chaos packs, focus trap and return, pull announcements, arrow keys, long set names. The pull history log stays out (declined earlier). |
| 2026-12-03 | **The original set is now Noctara** (owner's pick from a brainstorm; was Gloamreach). Only the name changed: the set id `gloam`, card keys and saves stay. |
| 2026-12-03 | **Pack types and the chase card approved** ("Build 2 and 3 first"; not interested in a pull history log). Pack types: Pokémon era layouts by release date, a Yu-Gi-Oh! premium layout for sets with no Commons, and Collector packs for Magic and Gloamreach (this removes the P1 items and "several pack types per set" from the ask-first list). The chase card: one per set, with odds and a celebration when it's pulled. |
| 2026-12-03 | **A demo video to share** (`py tests/demo.py`): the owner approved installing `imageio-ffmpeg` (~30 MB, PyPI) so the video is an MP4 that plays on iPhones too. |
| 2026-12-02 | **Real card backs are allowed,** loaded at runtime only (the Magic back comes from Scryfall). |
| v1 | **Nothing removed from the opening experience,** ever ("I don't want anything removed from it"). |

**Ask before building** (declined or deferred):
- Drag-to-tear.
- A price sticker on the pack, and a session spend counter.
- A real recorded rip sound. The owner would supply a CC0 clip; it would be trimmed to ~20–40 KB mono, embedded as base64 with ±5% pitch, keeping synthesis as the fallback, with the source and license noted.
- Swipe in Open 10.
- The P2 and P3 items in `DEV-GUIDE.md` section 9 (export/import, pack types and the P1 items are now built).

---

## Changes after v2 (all 2026-12-03)

- **Real Pokémon and Yu-Gi-Oh! backs:** `back` on `GAMES.pkmn` (`images.pokemontcg.io/back.png`) and `GAMES.ygo` (`img.yugipedia.com/e/e5/Back-EN.png`); `body.realback[data-game]` so the real back beats the games' CSS backs. Bulbagarden's sharper scan was tried first: it answers other pages with 403. Tests: the mocks serve `img.yugipedia.com`; the Yu-Gi-Oh! scenario now expects `realback`; shots 09b and 14b re-accepted.

- **Noctara 150 → 250 cards:** keys `o151`–`o250` (old keys untouched, so collections are safe); `OTIER` extended to 42 places; the set's total comes from the card count. Tests: `u_noctara_set` checks o150/o151/o250 and 42/42/42/42/41/41; the big-binder test builds its 600 cards from the first 150.

- **Chime queue:** `S.chime(tier, rate)` and `S.chimeQ(tier, rate)`; the notes moved to `CHIME` in `sound.js`. A first version spaced queued chimes by their length (up to ~0.75 s) and dropped Rare/Epic chimes in a backlog; in Fast that pushed chimes well behind their cards, so it was undone: the queue is a flat 150 ms again, and only the rate (Turbo plays chimes twice as quick) remains. Then Turbo got its own sounds instead (`S.flick`, `S.riffle`, `S.chimeT` with a 60 ms choke; `u_turbo_sounds`), and `chimeQ` lost its rate. Lesson: a sound queue that waits longer than the cards arrive drifts out of sync; shorten the sound instead.

- **Own tones:** `S.ding('ach' | 'ms')` in `sound.js`; `achievements.js` and `milestones.js` call it instead of `S.chime(4)`. Unit check `u_own_tones` (in `milestones.py`) records the notes and checks all three differ.

- **Hats softened:** hat gains .08/.045 (were .12/.07), hat high-pass 6.5 kHz, `MUSIC.air` 6000. High-to-low energy 0.10: between the first loop (0.043, hats too quiet) and the retune (0.18, too bright).

- **Music retune:** measured offline (scratch render, same volume): high-band to low-band energy went from 0.043 to 0.18 (about 4x brighter), the kick's sub boom is gone. Old saved music volumes stay as they were; only the default changed.

- **Turbo speed:** `O10.turbo`; the buttons and the Settings list come from `O10`'s keys; a saved `o10d: 'instant'` loads as Turbo. Skipping during the tear scene now draws the face-down rows first, so "Getting your cards ready" shows (it had no place to show). Tests that used Instant to finish fast now press Skip.

- **Box tear scene:** `rip10(id, n)` handles any count; a box (`rip: true` now) lays its packs out with `fitR10`, which tries every column count against the room left on screen (counting the pack wrapper's ~12 px of crimps) and prefers a full last row within 10% of the biggest size. The first try used 3 fixed rows and ran off a 720 px screen. Shot `54_box_tear`.

- **Chaos lost its Binder tab:** `binder: false` on the game; `hasBinder()` in `views.js` hides the tab, sends a Binder visit to Open, and turns off B, / and the chase pick buttons. `s_chaos` checks it and that Chaos pulls show in Pokémon's binder.

- **Third batch** (one commit per feature; full, stress and guards pass; new shots `51`–`53`):
  - **Faster big binders** (`lazylist.js`): a list of 400+ cards draws 120 at a time when its end comes within 1200 px of the screen, and only those images load. The first try only drew one chunk because an IntersectionObserver doesn't report again while its target stays in range; observing it again after each chunk fixes that.
  - **Booster box** (`box.js`): sizes on the TPL entries (`box`), `BOX` in config. Open 10 became one kind of bulk opening: `startBulk(P, kind)` takes packs already recorded, and a kind sets the titles, the again button, the tear scene and its own speed. `record()` and the wallet take an optional price, for the box discount. New panels `pack:actions` and `bulk:summary`.
  - **Background music** (`music.js`): a look-ahead scheduler on the Web Audio clock (every 100 ms, 0.35 s ahead) on its own bus straight to the speakers, so its volume is separate from the effects. A test renders 4 s offline and checks it's audible and not clipping; the first level was too quiet next to the effects and was nearly doubled.
  - **Shards** (`shards.js`): one pool in `STATS.shards`; a pack's shards ride on the pack (`E.shards`) for its summary. Making a card closes zoom, redraws, toasts and checks achievements.

- **Feedback round on the second batch** (one commit per change; full, stress and guards pass; new shot `50`, baselines refreshed):
  - **Achievement popup:** 2.6 s instead of 4.5 s, and smaller (padding, icon and text). `toastLater` takes a duration; queued toasts follow each other 300 ms after the last one ends.
  - **Open 10 speed:** Normal is 10% slower (132 ms per card, 385 ms between packs, pauses 220/440/770 ms). The saved speed had been set by the bar's buttons, so it stuck at Fast or Instant once clicked. Now the bar sets the speed for the visit only (`st.o10`), Settings sets the default (`prefs.o10d`, Normal), and the old `prefs.o10` is dropped at load.
  - **Noctara's Collector pack removed.** Its template stays as `gone: 1` so packs already opened with it keep their own odds in the luck meter and the odds table; a saved pick of it is dropped. The pack-type tests now use Magic's Collector Booster.
  - **Quieter Magic Collector Booster, then undone:** a `quiet: 5` template field hushed cards below Ultra. The owner asked to undo it, so the commit was reverted and every card makes its usual sound again.
  - **Stats across every set:** **Your sets** lists each set opened with packs, owned, Epic+, spend and luck. A row opens to the set's luck, most-pulled card, what's missing, forecast, odds table, own price and Reset; the detail is built when the row opens. `setFor(sk)` gets a set's cards from `st.set`, a fixed set or the card cache, with no network. Totals, fun facts and the luck meter (now with luckiest and unluckiest set) are global, and the odds table adds every set together. New panel hooks `stats:set` and `stats:setTiles`; luck and forecast plug into them. `ss.date` keeps a Pokémon set's era for when it isn't loaded. The row class is `setr` (`srow` was taken by Settings).

- **Second Part 2 batch** (one commit per feature; full, stress and guards pass; new shots `45`–`48`):
  - **Settings panel** (`settings.js`): a gear in the header (or `,`). Rows come from each feature through `panel('settings')`: volume (`prefs.vol`), Open 10 speed, motion (`prefs.motion`; the reduced-motion CSS moved from a media query to `body.reduce` so it can be overridden either way), the rare tell, and the starting game (`prefs.start`).
  - **The rare tell** (`tell.js`): a faint rising light on the back of a face-down Ultra or Secret in a single pack, and a low hum on hover or focus. It uses the back's `::before`, because `::after` is the back's own emblem (the first try covered it). New event `reveal:drawn`.
  - **Milestones** (`milestones.js`): 25/50/75/100% celebrations after the reveal, found by comparing the owned count before and after a pack, so nothing is stored. **Master set**: foils tracked from now on in `STATS.fo`, counting only cards whose rarity can come as a foil in the set's pack types. Gold marks for complete sets in the Binder and picker. New panel `binder:head`, event `set:reset`.
  - **Achievements** (`achievements.js`): 34 badges; `achievement()` is a hooks registry, so chase, backup, god pack, Open 10, luck, master set, Noctara and Chaos register their own. `STATS.ach` (cleared by Reset everything, restored by Undo). Older progress unlocks quietly at load.
  - **`toastLater()`:** milestone and achievement toasts wait until the pack's cards are shown, and until the toast showing (like the chase card's) has had its time.
  - `onInput` now allows both a live and a change handler on the same selector. `prefs.sizes` covers Noctara too.
- **First Part 2 batch** (one commit per feature; full, stress and guards pass; new shots `39`–`44`):
  - **Luck meter** (`luck.js`, Stats): Epic-or-better pulls against chance as a percentile, for this set and overall. The math is exact per pack type (mean and variance per slot, god packs mixed in) with a normal approximation. "Overall" can't be rebuilt for past packs in other sets, so it counts from now (`stats.sets[sk].luck`) and says so.
  - **Completion forecast** (`forecast.js`, Stats): packs and dollars for an even chance and for 90% to finish the set, the same for the chase card, and the chance of a new card next pack. It's computed exactly from each missing card's chance per pack (`cardChance`), treating cards as independent, instead of simulating, so it's instant.
  - **Binder search and filters:** name or number search that narrows as you type, rarity, duplicates only, and per-game facets declared in the descriptor (`facets`: Noctara element and type, Chaos source set). `onInput` gained a live mode.
  - **Set picker:** completion % per set, favorite stars, and Favorites and Recent sections (`setpicks.js`, through the new `picker:row` and `picker:top` panels; `set:selected` event). Recent is per game, because the picker shows one game's sets; it lists the last 5 opened there.
  - **Keyboard shortcuts:** a registry (`shortcut()` in `hooks.js`); each feature registers its keys in its own file, and `shortcuts.js` runs them and lists them on **?**. The plan's A (open another) is folded into O, which opens the next pack from the cards screen. Added P (Open tab), / (Binder search), C (choose a set) and U (undo). There's no key for Reveal all, which stays removed.
  - **Undo for resets** (`undo.js`): `undoable()` copies the collection and stats before Reset this set or Reset everything and offers Undo in a toast for 15 s; `toast()` took a duration. A pack opened meanwhile cancels it.
  - **M4, saved prefs per feature:** `savedPref(key, check)` in `storage.js`; wallet, ptype, chase, prices, setPrice, backup, o10, fav, recent and sizes each declare their check in their own file, and `cleanData` loops over them. Saved data didn't move (no schema bump).
  - **Test plumbing:** `expose()` lets a feature add names to `window.__bps`; `SEED_STATS` in `helpers.py`.
  - The Binder filters use 16px text on phones, so iPhone Safari doesn't zoom in when you tap them.
- **Dev panel** (`#dev`): god pack next, wallet balance, +1 day / real date, seed, and two Noctara test sets (small, hits only). Built on the dev switches and hooks; `selectSet` accepts `meta.cards`; `localDate(date)` formats any day. Scenario `dev_panel`, shot `38_dev_panel`.
- **M5, tests per feature:** `test_mocked.py` split into `tests/scenarios/<feature>.py` (found automatically); a unit tier (`py tests/run.py unit`, 15 checks in ~3 s, also part of smoke and full) took over the odds, card keys, god-pack, pack-type and saved-data logic, plus new checks of the html helper, hooks, game descriptors, prices and migrations; `fake_set()`; dev switches `__bps.force({god, wallet, date, seed})` (`dev.js`) replace the test-only Math.random and localStorage tricks. Each real game's descriptor now has `tier`. No visible change.
- **Modular refactor M1–M3** (zero screenshot changes; full, stress and guards pass):
  - **M1:** `html` tagged templates that escape every value; config numbers in `config.js`; `refresh`, `setPref` and `keep` helpers; `build.py` strips indentation; lines ≤160 characters (guarded).
  - **M2:** `hooks.js`: events (`pack:recorded`, `card:revealed`, `bulk:done`…), vetoes (`pack:canOpen`), `act()` button handlers (guarded), `onInput`, and panels. Chase, wallet, god packs, stats bookkeeping and screen-reader lines now listen instead of being called from the core; the Stats page and the zoom are lists of panels.
  - **M3:** one file per game (`src/js/games/`, `src/css/games/`). The core reads descriptor fields (`fixed`, `wrapper`, `art`, `back`, `col`, `resetText`) instead of checking game names (guarded). `pack.css` was split into `pack` + `tear`.
  - Screenshots `35_god_pack` and `06d` can differ by timing noise between runs; rerun before reading anything into them.

- **P3 extras:**
  - **God packs:** about 1 in 500 packs, every card Epic or better and foil. A gold flash, banner and fanfare in a single pack; a gold row in Open 10. Counted in Stats. The odds tables include them.
  - **Play-money wallet** (opt-in in Stats): $50 to start, $10 a day, each pack costs its price, and opening is blocked when it runs out.
  - **Chaos packs:** a fifth chip that mixes Noctara with the saved sets of the other games. Each card lands in its own set's collection.
- **P2 polish:** modals keep focus and give it back (this also fixed focus staying on a button inside a closed modal, where Space would press it); arrow keys between cards; a live region announces pulls; long set names shrink on the wrapper, and the set button shows the full name on hover.
- **Odds detail:** when a rarity's cards are all used up in a pack, the slot re-rolls among rarities with unused cards instead of repeating a card.
- **Tests:** new mocked scenarios `god_pack`, `wallet`, `chaos` and `keyboard_a11y`. The extra god-pack roll changed the seeded packs, so many screenshots were re-accepted.
- **Gloamreach renamed Noctara:** the game chip, set name, pack wrapper, offline button and footer. A web search found no game by that name. Saved-data step 3 renames the names saved in Stats (the set's row, best pull, best pack). Files are now `noctara.js` and `noctara.css`. The star pattern on the pack changed slightly, because it's seeded by the set name.
- **Pack types** (`TPL` is now a list of pack types per game; see DEV-GUIDE section 7):
  - **Pokémon eras**, picked by release date: vintage (11 cards), EX (9), Diamond & Pearl to XY (10), Sun & Moon to Sword & Shield (10), and Scarlet & Violet (the old layout). A line under the pack names the era.
  - **Yu-Gi-Oh! premium sets** (no Commons) open 5-card packs: 4 hits and a Secret slot. Before, their Common slots fell back to the nearest rarity.
  - **Collector packs** for Magic (15 cards, $24.99) and Gloamreach (5 cards, Rare or better, $11.99): a switch with prices, a gold COLLECTOR tag on the wrapper, their own price in Edit prices, and Stats averages the expected pulls over the types opened.
  - 15-card packs lay out as 3 rows of 5.
- **Chase card:**
  - Pick any card in zoom. Missing binder cards now open in zoom (in grey) for this, and zoom shows every card's odds.
  - The pack screen pins it with its odds, "50% chance within N packs", and the count so far. The Binder marks it.
  - When it turns face-up (single pack, Open 10, or after Skip/Instant): a pulsing gold ring, a big burst, a chime, and a "Chase card pulled! · after N packs" toast. Then the pin offers Pick another.
  - **Tests:** new mocked scenarios `pack_types` and `chase`. The odds math is checked against simulations.
- **Demo video:** `tests/demo.py` records a 91-second guided tour as `demo/booster-lab-demo.mp4`. It shows Gloamreach (hover, tear, drag-flip, zoom, Open 10 and the podium), the Binder, Stats, and a live Pokémon pack. A drawn pointer and captions are added only in the recording. It has the app's own sound: its Web Audio output is recorded in the page and mixed in, lined up by the page clock. `--short` makes a 20-second version (`demo/booster-lab-demo-20s.mp4`, ~4 MB): one pack, a zoom, Open 10 at Fast to the podium, and a live Pokémon pack, with the waits cut out.
- **Smoother Open 10** (the owner said yes to fixing the hitches the frame budget found). At a 4× CPU slowdown, the worst frame went from 280–490 ms to ~130 ms:
  - The tear scene's second row is built two frames after the click.
  - Face-down card faces aren't drawn until they turn.
  - Open 10 saves once instead of 10 times.
  - Nothing looks different (0 screenshots changed).
- **Future-proofing (PLAN phase D):**
  - **Backup:** Stats can save the collection, stats and settings to a file and restore them. After 100 packs without a backup, Stats suggests one.
  - **Versioned saved data:** a `bps.schema` number and one `cleanData()` that validates and runs the numbered migration steps. The v1 spend backfill moved into it. Restored backups go through the same path.
  - **Unknown rarity names** are counted (`UNK`) and listed by the live test. All card-source addresses now live in one table (`API`).
  - **Older browsers:** every `color-mix` got a plain-color fallback (a guard keeps it that way), and the minimum browsers are listed in DEV-GUIDE.
  - **Frame-time budget:** a stress scenario measures Open 10 and the podium at a 4× CPU slowdown. Smooth overall, with two short hitches noted in the backlog.
- **Faster development** (PLAN phases A–C; the app itself didn't change):
  - **Git:** the project is now a local git repo (nothing uploaded).
  - **Source split:** `src/` holds 9 CSS files, 19 JS files and `shell.html`; `build.py` puts them together. The first build was byte-identical to the old file.
  - **Test runner:** `tests/run.py` with tiers (smoke ~15 s, full ~90 s, stress ~1 min), logs in `tests/logs/`, and a screenshot diff against a local baseline.
  - **Mocked test:** split into 12 independent scenarios that run in parallel. It now also asserts the odds simulation, card keys for every game, the Scryfall retry, and the cache on reload.
  - **Stress test:** the 25-pack loop uses fake time (135 s → 3 s).
  - **New tools:** `tests/test_guards.py` (the CLAUDE.md rules as checks), `tests/lab.py` (named visual states) and `tests/map.py` (the code map).
- **Distinct Gloamreach rarities:** the owner said the cards looked "samey". Each tier now has its own frame (muted Common, silver Uncommon, blue-steel Rare, violet woven Epic, gold Ultra, rainbow full-art Secret), and the Epic, Ultra and Secret labels are bold capitals. Also fixed: the card's table shadow was darkening the rarity label under every card.
- **Gloamreach 78 → 150 cards:** 12 new cards per element. The old cards keep their keys (`o1`–`o78`, so collections are safe), and the new cards are `o79`–`o150`. Printed numbers re-sort the set by element and rarity (`/138`, Secrets 139–150). The mocked test checks the counts, unique keys and the old key → card mapping.
- **Holo → Epic:** `TIERS[4]`, the Fun facts wording, and a saved best pull shown with the card's current rarity. The mocked test checks that no "Holo" is left in Stats.
- **Stress-test pass** (the owner asked for "an intense debugging session"). New `tests/test_stress.py` has 25 hostile scenarios. Fixed:
  1. **Switching game mid-tear crashed the reveal.** The tear's timer showed a pack that no longer existed.
  2. **Open 10 pressed during a single-pack tear** was overwritten by that tear's reveal.
  3. **A double-click on Open 10** (or Open 10 more) skipped the tear scene.
  4. **A tab switch mid-flip, or mid podium turn,** threw the card's sparks into the top-left corner.
  5. **A broken save could stop the real-card games from loading.** For example, `prefs.set: null` did it. Saves are now validated on load.
  6. **Sparks ran faster on 120/144 Hz screens.** Particles now move by elapsed time.
  7. **The phone Stats tab scrolled 18 px sideways** because of the odds table.
  - **Tests:** also fixed a Python escape warning in `test_mocked.py`, which can now be imported (`test_stress.py` reuses its mocks).
- **Touch swipe-to-flip:**
  - **How it works:** `bindSwipe` accepts a primary touch that lands on `.slot[data-state=down]`, which has `touch-action:none`. The click after a touch swipe is swallowed for 400 ms, and the tip says "swipe" on touch screens.
  - **Tests:** done with real touch events sent through CDP.
- **Open 10 podium finale:**
  - **What it shows:** the top 3 distinct cards, laid out #2 · best · #3. The best gets a "Best pull" tag and a halo.
  - **The sequence:** #3 turns at 450 ms and #2 at 900 ms. At 1450 ms the best starts a charge (650 ms if it's Rare or better), then turns.
  - **It replaced** the single best card.
- **Instant waits for images:**
  - `finishBulk` waits for `bulkImgs` (download + `decode()`, up to 10 s) with a counter in the bar.
  - Open 10 now prefetches all of its images.
- **QOL:**
  - Face-down cards tilt on hover.
  - A lighter theme with stronger card shadows and a contact shadow.
  - A Fun facts panel and an Owned column in Stats, with new tracking in `record()`.
- **Open 10 rows zoomed in:**
  - A grid with one column per card, and the rows break out to `min(100vw - 40px, 1600px)`.
  - Cards are ~116 px at 1280 px wide and ~152 px at 1920 px.
- **Reveal all removed;** Open another made gold.
- **Idle float:** cut from ±1.5° / 7 px / 3.2 s to ±0.4° / 3 px / 4.6 s, scaled by `--fa` so it fades on hover.
- **Open 10 tears all ten packs at once** (`rip10`), then fades into the reveal. Only 3 of the 10 packs make a sound.

## v2 (planned 2026-12-02 from the owner's feedback, completed 2026-12-03)

The owner's requests after playing v1:
1. The hover jiggle looked strange.
2. The packs were too plain; each game should have its own realistic look.
3. The tear sounded "gamey".
4. Hold and drag should flip cards.
5. Open 10 was too fast.
6. Show the money you'd have spent.

| Step | What was built |
|---|---|
| 0. Defaults | **Default sets:** `autoPick` with `GAMES[g].prefer/check/ok`. Magic skips Universes Beyond, detected from `promo_types`; an earlier idea, the `triangle` security stamp, was wrong. Yu-Gi-Oh! needs a Common. **Saved data:** `prefs.set[g].pick` (`auto`/`hand`), with a one-time migration. `DV` went to `v4`, and `pruneOld` was added. |
| 1. Hover jiggle | **Cause:** v1 changed `animation-duration` on hover, which made the pack jump. **Fix:** the float layer never changes, and the hover tilt sits on `.ptilt`, eased by `bindPackTilt` (lerp k = 0.16 per 60 fps frame; ignores touch). The tear pauses the float instead of removing it. |
| 2. Money | **Storage:** spend in cents, recorded when a pack opens. **Editing:** per-game prices plus an optional per-set price, with Reset to defaults. **Old data:** the v1 backfill. **Price sources** (checked 2026-12-02): Pokémon $4.49 (36-pack display $161.64), Magic $5.49 (Play Booster MSRP; Universes Beyond can be $6.99), Yu-Gi-Oh! $4.49 (core booster MSRP), Gloamreach $3.99 (made up). |
| 3. Slower Open 10 | **The sequence:** an async pack-by-pack sequence cancelled through `st.packId`, with speeds in `O10`. Normal is 120 ms per card and 350 ms between packs, with pauses of 200/400/700 ms; a full run is ~18–20 s. **Controls:** a sticky bar with a live tally, plus Skip and Space. **No spoilers:** the hero card and summary appear only at the end. **Audio:** throttled (`S.tick`, `S.chimeQ`). |
| 4. Drag to flip | **Tracking:** `bindSwipe` (no pointer capture), a document-level `pointermove`, and an rAF `swipeStep` that samples every 16 px; a drag starts after 6 px. **Flips:** direction classes `.fl/.fu/.fd`, swipe suspense of Ultra 450 and Secret 700 ms, and a sparkle trail. Touch was added later (see above). |
| 5. Realistic packs | **The wrapper:** one foil wrapper for all games, with `packCut` clip-paths, a crinkle canvas, wrinkles and seals. **Faces and art:** a face per game, and 4 pack arts per set. **Tear and data:** a staged tear (`TEAR`: pinch 0, rip 120, peek 570, drop 720, deal 1020 ms). `DV` went to `v5` with a new `art` field. **Design rule:** evoke each game through palette, materials and layout only, and never draw real logos, wordmarks, mascots or symbols. |
| 6. Rip sound | **The sound:** Web Audio synthesis (`RIP` + `S`) with crackle grains, a stick-slip rip through a brightening band-pass, a snap, a thump with flutter, a peek rub, and a small reverb. **Levels:** matched offline against v1. **Tuning:** after the first listen, `ripVary` .75, `ripFloor` .08 and `ripGain` 1.1. To retune, build a throwaway page with sliders from the `RIP`/`S` block rather than guessing. |

## v1 (before 2026-12-02)

- **The app:** a single-file simulator with four games, the tear animation, flips with suspense, holo, particles, sound, Binder, Stats, Saved data and resets.
- **Pokémon data:** switched to the GitHub data files after `api.pokemontcg.io` turned out to reject `file://` pages.
- **Set filters:** Yu-Gi-Oh! future sets are filtered by `tcg_date`. Magic `booster: false` sets fall back to one print per name.
