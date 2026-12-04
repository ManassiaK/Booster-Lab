"""Saved data: old saves, migrations, backup files."""
import json
from helpers import Ctx, LS, check, game, reveal_all


LEGACY = '''if(!localStorage.getItem("bps.seeded")){localStorage.setItem("bps.seeded","1");
  localStorage.setItem("bps.prefs",JSON.stringify({muted:true,game:"ygo",set:{
    ygo:{id:"Magnificent Mock",name:"Magnificent Mock",total:120},      /* old auto-pick (newest set): re-picked */
    mtg:{id:"nob",name:"No Booster Data",total:91,sub:"expansion"}}}));  /* old, not the newest: treated as hand-picked */
  localStorage.setItem("bps.col",JSON.stringify({"ygo:Old Pack":{"x":2}}));
  localStorage.setItem("bps.stats",JSON.stringify({packs:7,cards:63,best:{t:6,name:"Old Secret",rarity:"Secret Rare",set:"Gloamreach",sk:"orig:gloam",k:"o150",orig:true},sets:{   /* v1 stats: no spend yet */
    "ygo:Old Pack":{packs:5,cards:45,tiers:{1:40,3:4,6:1},name:"Old Pack",game:"ygo"},
    "orig:gloam":{packs:0,cards:0,tiers:{},name:"Gloamreach",game:"orig"},   /* the original set before its rename to Noctara */
    "mtg:nob":{packs:2,cards:24,tiers:{1:24},name:"No Booster Data",game:"mtg"}}}));
  localStorage.setItem("bps.set.mtg.zzz.v3","[1,2,3]");localStorage.setItem("bps.set.mtg.yyy.v4","[4]");localStorage.setItem("bps.sets.mtg.v3",JSON.stringify({t:1,list:[]}));
  localStorage.setItem("bps.cidx",JSON.stringify({"set.mtg.zzz.v3":1}))}'''


async def s_legacy_saves(b):
    """Saved data from older versions: set re-pick rules, old cache keys cleaned up, v1 stats backfilled, hand-picked UB kept."""
    async with Ctx(b) as x:
        await x.go(LEGACY); p = x.p
        r = await p.evaluate('({name:window.__bps.st.set.name,prefs:JSON.parse(localStorage.getItem("bps.prefs")),keys:Object.keys(localStorage).filter(k=>/\\.v[34]$/.test(k)),'
                             'cidx:JSON.parse(localStorage.getItem("bps.cidx")||"{}"),col:localStorage.getItem("bps.col"),packs:JSON.parse(localStorage.getItem("bps.stats")).packs})')
        print('legacy ygo pref ->', r['name'], r['prefs']['set']['ygo'].get('pick'), '| old v3 keys left:', r['keys'])
        assert r['name'] == 'Phantom Test' and r['prefs']['set']['ygo']['pick'] == 'auto', r
        assert r['keys'] == [] and 'set.mtg.zzz.v3' not in r['cidx'], 'old DV keys should be cleaned up'
        assert r['col'] == '{"ygo:Old Pack":{"x":2}}' and r['packs'] == 7, 'collection and stats must be untouched'
        m = await p.evaluate(LS('stats'))
        print('v1 stats backfill:', m['cents'], {k: v['cents'] for k, v in m['sets'].items()}, m['dry'])
        assert m['cents'] == 5 * 449 + 2 * 549 and m['sets']['ygo:Old Pack']['cents'] == 2245 and m['dry'] == {'packs': 0, 'cents': 0, 'unk': 1}, m
        assert m['sets']['orig:gloam']['name'] == 'Noctara' and m['best']['set'] == 'Noctara' and m['sets']['ygo:Old Pack']['name'] == 'Old Pack', 'Gloamreach is renamed Noctara in saved stats'
        assert await p.evaluate('localStorage.getItem("bps.schema")') == '4', 'the save is marked with the current schema after migrating'
        await game(p, 'mtg')
        r = await p.evaluate('({name:window.__bps.st.set.name,pick:JSON.parse(localStorage.getItem("bps.prefs")).set.mtg.pick})')
        print('legacy mtg pref (not newest) ->', r)
        assert r == {'name': 'No Booster Data', 'pick': 'hand'}, r
        # a hand-picked set is never replaced, even a Universes Beyond one
        await p.evaluate('''(()=>{const p=JSON.parse(localStorage.getItem("bps.prefs"));p.game="mtg";p.set.mtg={id:"ubx",name:"Crossover Test",total:60,sub:"expansion",pick:"hand"};localStorage.setItem("bps.prefs",JSON.stringify(p))})()''')
        await p.reload(); await p.wait_for_selector('#pack', timeout=15000)
        r = await p.evaluate('({name:window.__bps.st.set.name,n:window.__bps.st.set.cards.length,ub:window.__bps.st.set.cards.filter(c=>c.ub).length})')
        print('hand-picked UB set ->', r)
        assert r == {'name': 'Crossover Test', 'n': 60, 'ub': 60}, r
        await x.shot('16b_handpicked_ub')
        return x.errors


async def s_backup(b):
    """Save a backup file, reset everything, restore it (Stats shows a note); bad and newer files are refused;
    Stats suggests a backup after 100 packs."""
    async with Ctx(b) as x:
        await x.go(); p = x.p
        await p.click('#pack', force=True); await p.wait_for_selector('.slot'); await reveal_all(p)
        await p.click('[data-tab=stats]'); await p.wait_for_selector('#bkinfo')
        assert 'No backup yet' in await p.inner_text('#bkinfo')
        async with p.expect_download() as dl:
            await p.click('[data-act=export]')
        d = await dl.value; path = await d.path(); name = d.suggested_filename
        data = json.loads(open(path, encoding='utf-8').read())
        print('backup file:', name, {k: (v if not isinstance(v, dict) else len(v)) for k, v in data.items()})
        assert name.startswith('booster-lab-backup-') and name.endswith('.json'), name
        assert data['app'] == 'Booster Lab' and data['kind'] == 'backup' and data['schema'] == 4 and data['stats']['packs'] == 1 and data['col'], data.keys()
        assert 'Last backup' in await p.inner_text('#bkinfo') and 'Saved booster-lab-backup' in await p.inner_text('#bkmsg')
        await x.shot('22_backup', el='#stage')
        # reset everything, then restore from the file
        await p.click('[data-act=resetall]'); await p.click('#confirm [data-r="1"]'); await p.wait_for_timeout(200)
        assert (await p.evaluate(LS('stats')))['packs'] == 0
        async def restore(file_path, confirm=True):
            async with p.expect_file_chooser() as fc:
                await p.click('[data-act=import]')
            await (await fc.value).set_files(file_path)
            if confirm:
                await p.wait_for_selector('#confirm:not([hidden])'); txt = await p.inner_text('#confirm')
                async with p.expect_navigation():
                    await p.click('#confirm [data-r="1"]')
                return txt
        txt = await restore(path); print('restore dialog:', txt.replace('\n', ' | '))
        assert '1 packs opened' in txt and 'different cards' in txt, txt
        await p.wait_for_selector('#bkmsg', timeout=15000)
        r = await p.evaluate('({tab: window.__bps.st.tab, msg: document.querySelector("#bkmsg").textContent, packs: JSON.parse(localStorage.getItem("bps.stats")).packs, col: Object.keys(JSON.parse(localStorage.getItem("bps.col"))).length, schema: localStorage.getItem("bps.schema")})')
        print('after restore:', r)
        assert r == {'tab': 'stats', 'msg': 'Backup restored.', 'packs': 1, 'col': 1, 'schema': '4'}, r
        # files that aren't backups, or come from a newer version, are refused with a message
        import os, tempfile
        tmp = tempfile.mkdtemp()
        for fname, body, want in [('junk.json', '{not json', "couldn't be read"), ('other.json', '{"hello": 1}', "isn't a Booster Lab backup"),
                                  ('newer.json', json.dumps(dict(data, schema=99)), 'newer version')]:
            fp = os.path.join(tmp, fname); open(fp, 'w', encoding='utf-8').write(body)
            await restore(fp, confirm=False); await p.wait_for_timeout(200)
            m = await p.inner_text('#bkmsg'); assert want in m, (fname, m)
            assert await p.locator('#confirm').is_hidden()
        # a v1 backup (before spend tracking) is upgraded on restore, like an old save
        old = dict(data, schema=1, stats={'packs': 5, 'cards': 50, 'best': None, 'sets': {'orig:gloam': {'packs': 5, 'cards': 50, 'tiers': {'1': 50}, 'name': 'Gloamreach', 'game': 'orig'}}})
        fp = os.path.join(tmp, 'old.json'); open(fp, 'w', encoding='utf-8').write(json.dumps(old))
        await restore(fp); await p.wait_for_selector('#bkmsg', timeout=15000)
        s = await p.evaluate(LS('stats')); assert s['cents'] == 5 * 399 and s['packs'] == 5 and s['sets']['orig:gloam']['name'] == 'Noctara', s
        # 100+ packs since the last backup: Stats suggests one
        await p.evaluate('(() => { const s = JSON.parse(localStorage.getItem("bps.stats")); s.packs = 140; localStorage.setItem("bps.stats", JSON.stringify(s)); })()')
        await p.reload(); await p.wait_for_selector('#pack'); await p.click('[data-tab=stats]'); await p.wait_for_selector('#bkinfo')
        info = await p.inner_text('#bkinfo'); print('backup hint:', info[:90])
        assert 'Back up your collection?' in info and await p.locator('#bkinfo.bkdue').count() == 1, info
        return x.errors


async def u_migrations(p):
    """cleanData: a v1 save (no spend yet, the set still called Gloamreach) migrates to the current schema; junk is fixed."""
    r = await p.evaluate('''() => { const B = window.__bps;
      const v1 = B.cleanData({col: {'ygo:Old Pack': {x: 2}}, prefs: {game: 'ygo', o10: 'warp', wallet: {bal: -5, daily: 1.5, last: 7}, prices: 3},
        stats: {packs: 7, cards: 63, best: {t: 6, name: 'Old Secret', set: 'Gloamreach', sk: 'orig:gloam', k: 'o150', orig: true}, sets: {
          'ygo:Old Pack': {packs: 5, cards: 45, tiers: {1: 40, 3: 4, 6: 1}, name: 'Old Pack', game: 'ygo'},
          'orig:gloam': {packs: 0, cards: 0, tiers: {}, name: 'Gloamreach', game: 'orig'},
          'mtg:nob': {packs: 2, cards: 24, tiers: {1: 24}, name: 'No Booster Data', game: 'mtg'}}}});
      const junk = B.cleanData('not a save'), cur = B.cleanData({schema: 4, stats: {packs: 1, cards: 10, cents: 399, sets: {}}});
      /* v3 -> v4: Noctara packs opened as 10-card packs count as the old type (not the Collector ones) */
      const v3 = B.cleanData({schema: 3, stats: {packs: 5, cards: 40, cents: 0, sets: {'orig:gloam': {packs: 5, cards: 40, tiers: {}, name: 'Noctara', game: 'orig', pt: {collector: 2}}}}});
      const m8 = B.expectedMix(B.OSET, v3.stats.sets['orig:gloam']), e8 = B.expected(B.OSET, B.TPL.orig[0]);
      return {schema: v1.schema, migrated: v1.migrated, cents: v1.stats.cents, set: v1.stats.sets['ygo:Old Pack'].cents, dry: v1.stats.dry,
        name: v1.stats.sets['orig:gloam'].name, best: v1.stats.best.set, col: v1.col, prefs: v1.prefs,
        junk: [junk.schema, junk.stats.packs, Object.keys(junk.col).length, junk.prefs.game], cur: [cur.migrated, cur.stats.cents],
        v3: [v3.schema, v3.stats.sets['orig:gloam'].pt, Math.abs(m8[1] - 3) < .02 && Math.abs(e8[1] - 4) < .02]} }''')   # 3 old packs x 5 Commons + 2 Collector x 0, over 5
    check(r == {'schema': 4, 'migrated': True, 'cents': 5 * 449 + 2 * 549, 'set': 2245, 'dry': {'packs': 0, 'cents': 0, 'unk': 1},
                'name': 'Noctara', 'best': 'Noctara', 'col': {'ygo:Old Pack': {'x': 2}},
                'prefs': {'muted': False, 'game': 'ygo', 'set': {}, 'wallet': {'bal': 0, 'daily': 0, 'last': ''}},
                'junk': [4, 0, 0, 'orig'], 'cur': [False, 399], 'v3': [4, {'collector': 2, 'booster10': 3}, True]}, r)
