#!/usr/bin/env python3
"""
WH40K 11th Ed Companion - Data Integrity & Schema QA Gate
Run before deploying or bundling:
  python3 scripts/validate.py
"""
import json, glob, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
errors = []
warnings = []

def check_json(path):
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)

# 1. Core & Layouts
for rel in ['data/core.json', 'data/layouts.json']:
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        errors.append(f"Missing required file: {rel}")
    else:
        try:
            check_json(p)
        except Exception as e:
            errors.append(f"Invalid JSON in {rel}: {e}")

# 2. Factions & Units
faction_dirs = sorted(glob.glob(os.path.join(ROOT, 'data/factions/*/')))
if not faction_dirs:
    errors.append("No faction directories found under data/factions/")

OCR_GARBAGE_STAT = re.compile(r'(?:DO\)|\.=2|Sve|S- inSv|Donct)')
BLEED_RE = re.compile(r'(?:\bUNIT\s+COMPOSITION\b|\bNIT\s+COMPOSITION\b|\bTRANSPORT\s+This model has a transport capacity\b)', re.I)

total_units = 0
for fdir in faction_dirs:
    fk = os.path.basename(os.path.dirname(fdir))
    meta_path = os.path.join(fdir, 'meta.json')
    if not os.path.exists(meta_path):
        errors.append(f"[{fk}] Missing meta.json")
    else:
        try:
            check_json(meta_path)
        except Exception as e:
            errors.append(f"[{fk}] Invalid meta.json: {e}")

    unit_files = sorted(glob.glob(os.path.join(fdir, 'units/*.json')))
    if not unit_files:
        errors.append(f"[{fk}] No unit JSON files found")
        continue

    seen_ids = set()
    for upath in unit_files:
        total_units += 1
        fname = os.path.basename(upath)
        try:
            u = check_json(upath)
        except Exception as e:
            errors.append(f"[{fk}/{fname}] Invalid JSON: {e}")
            continue

        uid = u.get('_meta', {}).get('id')
        if not uid:
            errors.append(f"[{fk}/{fname}] Missing _meta.id")
        elif uid in seen_ids:
            errors.append(f"[{fk}/{fname}] Duplicate unit id: {uid}")
        else:
            seen_ids.add(uid)

        stats = u.get('stats', {})
        for sk in ['M', 'T', 'Sv', 'W', 'Ld', 'OC']:
            val = str(stats.get(sk, '')).strip()
            if not val or val == '?' or OCR_GARBAGE_STAT.search(val):
                errors.append(f"[{fk}/{uid}] Invalid stat {sk}={val!r}")

        weapons = u.get('weapons', [])
        if not weapons:
            warnings.append(f"[{fk}/{uid}] No weapons defined")
        for wi, w in enumerate(weapons):
            wname = (w.get('name') or w.get('enName') or '').strip()
            if not wname:
                errors.append(f"[{fk}/{uid}] Weapon #{wi} missing name")
            for wk in ['range', 'A', 'skill', 'S', 'AP', 'D']:
                wval = str(w.get(wk, '')).strip()
                if OCR_GARBAGE_STAT.search(wval):
                    errors.append(f"[{fk}/{uid}] Weapon {wname} OCR garbage in {wk}={wval!r}")

        for ai, ab in enumerate(u.get('abilities', [])):
            ko_t = (ab.get('ko') or '').strip()
            desc = (ab.get('desc') or '').strip()
            en_desc = (ab.get('enDesc') or '').strip()
            if not ko_t:
                errors.append(f"[{fk}/{uid}] Ability #{ai} empty ko title")
            if not desc and not en_desc:
                errors.append(f"[{fk}/{uid}] Ability #{ai} ({ko_t}) empty description")
            if desc and not re.search(r'[가-힣]', desc):
                warnings.append(f"[{fk}/{uid}] Ability '{ko_t}' desc has no Korean characters")
            if BLEED_RE.search(desc) or BLEED_RE.search(en_desc):
                errors.append(f"[{fk}/{uid}] Ability '{ko_t}' contains OCR bleed (UNIT COMPOSITION / TRANSPORT)")

print(f"Validated {len(faction_dirs)} factions, {total_units} units.")
print(f"Errors: {len(errors)}, Warnings: {len(warnings)}")
for w in warnings[:20]:
    print("  WARN:", w)
for e in errors[:30]:
    print("  ERR:", e)

sys.exit(1 if errors else 0)
