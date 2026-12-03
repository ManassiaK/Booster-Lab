"""Mocked end-to-end tests for booster-pack-simulator.html: every flow, no real network.

The scenarios (s_<name>) live in tests/scenarios/<feature>.py, one file per feature, found automatically. All
traffic is answered from the mock data in helpers.py (Pokémon data files, Scryfall, YGOPRODeck, generated images).
Each scenario runs in its own fresh browser context; up to 4 run at once, and each file's SERIAL ones run alone at
the end. Screenshots go to tests/shots/. Math.random is seeded, so packs repeat run to run.

Run:  py tests/test_mocked.py              all scenarios
      py tests/test_mocked.py podium phone  only scenarios whose name contains a word
      py tests/test_mocked.py -j 1          one at a time
Pass: every scenario PASS (each fails on any page error or unexpected console error/warning).
"""
from helpers import cli, load_scenarios

if __name__ == '__main__':
    scenarios, _, serial = load_scenarios()
    cli(scenarios, serial)
