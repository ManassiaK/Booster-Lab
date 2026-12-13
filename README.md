# Booster Lab

## ▶ [Play it here](https://manassiak.github.io/Booster-Lab/booster-pack-simulator.html)

**[Home page](https://manassiak.github.io/Booster-Lab/):** install steps, what's new, and every version to download.

A booster pack opening simulator that runs in your browser. Tear open packs, flip the cards and fill your binder.

## Games

- **Pokémon**, **Magic**, **Yu-Gi-Oh!** and **Gwent**: real sets, with card data and images loaded from public card databases.
- **Noctara**: an original 250-card set drawn entirely in code.
- **Chaos**: packs that mix cards from the sets you've loaded.

## Features

- Open single packs, 10 at a time, or a whole booster box.
- A binder for every set, with search and filters.
- Stats, a wallet, achievements and milestones.
- Chase cards, god packs and shards for making missing cards.
- Generated sound effects and ambient music.
- Share a link to a set or to a pull you're proud of.
- Install it from your browser ("Add to Home Screen" or "Install app"); it then starts offline too.

Your collection is saved in your browser. Nothing is uploaded.

## Running it yourself

Download `booster-pack-simulator.html` and open it. It's one self-contained file with no install.

To change it, edit the files in `src/` and rebuild:

```
py build.py
py tests/run.py
```

`DEV-GUIDE.md` explains how the code is organised.

## Credits

Card data and images come from the [Pokémon TCG data project](https://github.com/PokemonTCG/pokemon-tcg-data), [Scryfall](https://scryfall.com), [YGOPRODeck](https://ygoprodeck.com), [Yugipedia](https://yugipedia.com) and [gwent.one](https://gwent.one). This is a fan project and is not affiliated with or endorsed by any card game publisher. No card art is stored in this repository.

## Ideas and bugs

Log them on the [issues page](https://github.com/ManassiaK/Booster-Lab/issues). Tagged versions are on the [releases page](https://github.com/ManassiaK/Booster-Lab/releases).
