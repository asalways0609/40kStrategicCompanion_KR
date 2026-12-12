#!/usr/bin/env python3
"""
Compiles each faction's meta.json + units/*.json into data/factions/<faction>.bundle.json
for single-request lazy loading on GitHub Pages.
"""
import json, glob, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
factions_dir = os.path.join(ROOT, 'data/factions')

for fdir in sorted(glob.glob(os.path.join(factions_dir, '*/'))):
    fk = os.path.basename(os.path.dirname(fdir))
    with open(os.path.join(fdir, 'meta.json'), 'r', encoding='utf-8') as f:
        bundle = json.load(f)
    datasheets = {}
    for upath in sorted(glob.glob(os.path.join(fdir, 'units/*.json'))):
        with open(upath, 'r', encoding='utf-8') as f:
            u = json.load(f)
        meta = u.pop('_meta', {})
        ds_key = meta.get('id') or u.get('en') or os.path.splitext(os.path.basename(upath))[0]
        datasheets[ds_key] = u
    bundle['datasheets'] = datasheets
    out_path = os.path.join(factions_dir, f'{fk}.bundle.json')
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(bundle, f, ensure_ascii=False)
    print(f"Built {out_path} ({len(datasheets)} units, {os.path.getsize(out_path):,} bytes)")
