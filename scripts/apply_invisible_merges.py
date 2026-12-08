"""DEC-37: a brand color with no source of truth that is invisibly different (OKLab ΔE < 0.012) from a sourced hex takes
that sourced hex. Close but visible differences stay as they are (Karl, 2026-12-08: they look intentionally different).

Sourced = the value comes from the migration sheet or the Cluster Audit web color (evidence sheet, sheet+drift,
agree+sheet, web-close). A market's own sourced value is never changed. A sourced hex of the same market wins over one
from another market. tabbar values that follow navbar follow the change.
Usage: python3 scripts/apply_invisible_merges.py data/brand-color-resolution.json
Run after apply_new_markets.py, before build_tokens.py. Rewrites the resolution file in place; safe to run twice.
"""
import json, math, sys

SAME = 0.012
SOURCED = {'sheet', 'sheet+drift', 'agree+sheet', 'web-close'}
path = sys.argv[1]
R = json.load(open(path))


def ok(h):
    lin = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = [lin(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5)]
    l = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    return (0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s, 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
            0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s)


de = lambda a, b: math.dist(ok(a), ok(b))
rgb = lambda h: [int(h[i:i + 2], 16) for i in (1, 3, 5)]

# undo an earlier run, so the result does not depend on how often this runs
for m in R['markets']:
    for x in m['roles'].values():
        if x.get('evidence') == 'invisible-merge':
            p = x.pop('merged_from'); x['value'], x['evidence'] = p['value'], p['evidence']; x['value_rgb'] = rgb(x['value'])

sourced = {}   # hex -> markets whose sourced value it is
for m in R['markets']:
    for x in m['roles'].values():
        if x.get('value') and x['evidence'] in SOURCED:
            sourced.setdefault(x['value'].lower(), set()).add(m['code'])

changes = []
for m in R['markets']:
    own = {x['value'].lower() for x in m['roles'].values() if x.get('value') and x['evidence'] in SOURCED}
    for role, x in m['roles'].items():
        v = (x.get('value') or '').lower()
        if not v or x['evidence'] in SOURCED or x['evidence'] == 'follows-navbar' or v in own:
            continue
        near = sorted((h for h in sourced if h != v and de(v, h) < SAME), key=lambda h: (h not in own, de(v, h)))
        if not near:
            continue
        h = near[0]
        x['merged_from'] = {'value': x['value'], 'evidence': x['evidence']}
        x['value'], x['evidence'], x['value_rgb'] = h, 'invisible-merge', rgb(h)
        x['merge_source'] = {'hex': h, 'markets': sorted(sourced[h]), 'dE': round(de(v, h), 4)}
        changes.append((m['code'], role, x['merged_from']['value'], h, sorted(sourced[h])))
    tb = m['roles'].get('tabbar')
    if tb and tb['evidence'] == 'follows-navbar' and tb['value'] != m['roles']['navbar']['value']:
        tb['value'] = m['roles']['navbar']['value']; tb['value_rgb'] = rgb(tb['value'])
        changes.append((m['code'], 'tabbar', '(follows navbar)', tb['value'], []))

R['invisible_merges'] = {'rule': 'DEC-37', 'threshold': SAME, 'changes': [
    {'market': c, 'role': r, 'from': f, 'to': t, 'source_markets': s} for c, r, f, t, s in changes]}
json.dump(R, open(path, 'w'), indent=1)
for c in changes:
    print(*c)
