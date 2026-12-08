#!/usr/bin/env python3
"""Near-duplicate market palettes (CLR-06 hexes, CLR-07 palettes), from today's resolved brand colors. Review data only:
nothing here changes a token.

Usage: python3 scripts/find_palette_merges.py
Reads:  data/brand-color-resolution.json (the resolved value of each role per market: what the brand tokens ship)
Writes: data/palette-merges.json, docs/PALETTE-MERGES.md

Palette = the 8 brand roles of a market (navbar, navtext, tabbar, tabactive, tabinactive, action, alert, alerttext).
Two hexes are "same" when OKLab ΔE < 0.012 (off by about 1 in a channel: invisible) and "close" when ΔE < 0.05
(the CLAUDE.md thresholds). Two palettes are near-duplicates when every role is the same or close.
Tiers: identical (every role byte-equal), invisible (every role ΔE < 0.012), close (every role ΔE < 0.05).
"""
import json, math, os
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = ['navbar', 'navtext', 'tabbar', 'tabactive', 'tabinactive', 'action', 'alert', 'alerttext']
SAME, CLOSE = 0.012, 0.05
EXCLUDE = {'BS': 'decommissioned Nov 1 2026', 'TB': 'decommissioned Dec 2024', 'TBCP': 'not using', 'TROT': 'not using'}   # as DEC-06

d = json.load(open(os.path.join(ROOT, 'data', 'brand-color-resolution.json')))
M = {m['code']: m for m in d['markets']}
P = {c: tuple(m['roles'][r]['value'].lower() for r in R) for c, m in M.items()}


def ok(h):
    lin = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = [lin(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5)]
    l = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    return (0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s, 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
            0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s)


de = lambda a, b: math.dist(ok(a), ok(b))
uses = defaultdict(list)   # hex -> [(market, role)]
for c, p in P.items():
    for r, h in zip(R, p):
        uses[h].append((c, r))


def groups(nodes, dist, limit):
    """Complete linkage: two clusters join only when every pair across them is under the limit, closest pairs first,
    so no group stretches past the threshold by chaining."""
    cl = {n: {n} for n in nodes}
    for _, a, b in sorted((dist(a, b), a, b) for i, a in enumerate(nodes) for b in nodes[i + 1:] if dist(a, b) < limit):
        if cl[a] is cl[b]:
            continue
        if all(dist(x, y) < limit for x in cl[a] for y in cl[b]):
            merged = cl[a] | cl[b]
            for n in merged:
                cl[n] = merged
    seen, out = set(), []
    for n in nodes:
        if id(cl[n]) not in seen and len(cl[n]) > 1:
            seen.add(id(cl[n])); out.append(sorted(cl[n]))
    return out


# CLR-06: hex clusters. Keep = the most-used hex of the cluster (ties: the one a migration-sheet match backs, else first).
hexes = sorted(uses)
hex_same = groups(hexes, de, SAME)
hex_close = groups(hexes, de, CLOSE)
def hex_row(g):
    keep = max(g, key=lambda h: (len(uses[h]), h))
    return {'keep': keep, 'merge': [h for h in g if h != keep], 'max_dE': round(max(de(a, b) for a in g for b in g), 4),
            'uses': {h: [f'{c} {r}' for c, r in uses[h]] for h in g}}

# CLR-07: palettes.
codes = sorted(P)
ident = defaultdict(list)
for c in codes:
    ident[P[c]].append(c)
pal_dist = lambda a, b: max(de(x, y) for x, y in zip(P[a], P[b]))
inv = groups(codes, pal_dist, SAME)
close = groups(codes, pal_dist, CLOSE)
def pal_row(g):
    diff = []   # roles that differ inside the group, with the hexes
    for i, r in enumerate(R):
        hs = sorted({P[c][i] for c in g})
        if len(hs) > 1:
            diff.append({'role': r, 'hexes': {h: [c for c in g if P[c][i] == h] for h in hs},
                         'max_dE': round(max(de(a, b) for a in hs for b in hs), 4)})
    return {'markets': g, 'names': {c: M[c]['name'] for c in g}, 'excluded': {c: EXCLUDE[c] for c in g if c in EXCLUDE},
            'identical_subgroups': [v for v in ident.values() if len(v) > 1 and set(v) <= set(g)], 'differs': diff}

n_ident = len(ident)
n_inv = len(codes) - sum(len(g) - 1 for g in inv)
n_close = len(codes) - sum(len(g) - 1 for g in close)
out = {'generated_by': 'scripts/find_palette_merges.py', 'source': 'data/brand-color-resolution.json (resolved brand token values)',
       'roles': R, 'thresholds': {'same': SAME, 'close': CLOSE}, 'excluded_markets': EXCLUDE,
       'summary': {'markets': len(codes), 'unique_hexes': len(hexes),
                   'hexes_after_merging_same': len(hexes) - sum(len(g) - 1 for g in hex_same),
                   'hexes_after_merging_close': len(hexes) - sum(len(g) - 1 for g in hex_close),
                   'palettes_identical': n_ident, 'palettes_if_invisible_merged': n_inv, 'palettes_if_close_merged': n_close},
       'hex_same': [hex_row(g) for g in hex_same], 'hex_close': [hex_row(g) for g in hex_close if g not in hex_same],
       'palettes_identical': sorted([v for v in ident.values() if len(v) > 1], key=len, reverse=True),
       'palettes_invisible': [pal_row(g) for g in sorted(inv, key=len, reverse=True)],
       'palettes_close': [pal_row(g) for g in sorted(close, key=len, reverse=True)]}
json.dump(out, open(os.path.join(ROOT, 'data', 'palette-merges.json'), 'w'), indent=1)

S = out['summary']
L = ['# Near-duplicate market palettes (generated)', '',
     'Generated by `scripts/find_palette_merges.py` from `data/brand-color-resolution.json` (the resolved value of each brand role, '
     'as the brand tokens ship). Review data for CLR-06 and CLR-07 in docs/IMPROVEMENTS.md; nothing here changes a token.', '',
     f"Palette = the {len(R)} brand roles ({', '.join(R)}). Same = OKLab ΔE < {SAME} (about 1 off in a channel: invisible). "
     f"Close = ΔE < {CLOSE}. Markets marked † are decommissioned or not using the app ({', '.join(EXCLUDE)}).", '',
     '## Summary', '', '| | Count |', '|---|---|',
     f"| Markets | {S['markets']} |", f"| Unique brand hexes | {S['unique_hexes']} |",
     f"| Hexes if invisible duplicates merge | {S['hexes_after_merging_same']} |", f"| Hexes if close ones merge too | {S['hexes_after_merging_close']} |",
     f"| Distinct palettes today | {S['palettes_identical']} |", f"| Palettes if invisible differences merge | {S['palettes_if_invisible_merged']} |",
     f"| Palettes if close differences merge | {S['palettes_if_close_merged']} |", '']
mk = lambda c: c + ('†' if c in EXCLUDE else '')
def pal_section(title, rows, note):
    L.extend([f'## {title}', '', note, ''])
    if not rows:
        L.extend(['None.', '']); return
    L.extend(['| Markets | Roles that differ (hex: markets, max ΔE) |', '|---|---|'])
    for g in rows:
        diff = '; '.join(f"{x['role']}: " + ', '.join(f"`{h}` {'/'.join(map(mk, cs))}" for h, cs in x['hexes'].items()) + f" (ΔE {x['max_dE']})" for x in g['differs']) or 'none (identical)'
        L.append(f"| {', '.join(map(mk, g['markets']))} | {diff} |")
    L.append('')
L += ['## Identical palettes', '', 'Every role byte-equal: these markets already share one palette.', '',
      '| Markets | ' + ' | '.join(R) + ' |', '|---|' + '---|' * len(R)]
for g in out['palettes_identical']:
    L.append(f"| {', '.join(map(mk, g))} | " + ' | '.join(f'`{h}`' for h in P[g[0]]) + ' |')
L.append('')
pal_section('Near-duplicates: invisible differences', out['palettes_invisible'],
            f'Every role within ΔE {SAME}: the difference cannot be seen. Merging these is a data clean-up.')
pal_section('Near-duplicates: close differences', [g for g in out['palettes_close'] if g['markets'] not in [x['markets'] for x in out['palettes_invisible']]],
            f'Every role within ΔE {CLOSE}: visible side by side, hard to tell apart alone. Merging these is a brand decision.')
L += ['## Brand hexes: invisible duplicates (CLR-06)', '', '| Keep | Merge in | Max ΔE | Where |', '|---|---|---|---|']
for h in out['hex_same']:
    L.append(f"| `{h['keep']}` | {', '.join('`'+x+'`' for x in h['merge'])} | {h['max_dE']} | " + '; '.join(f"`{x}`: {', '.join(u)}" for x, u in h['uses'].items() if x != h['keep']) + ' |')
L += ['', '## Brand hexes: close (CLR-06, brand decision)', '', '| Keep | Merge in | Max ΔE | Where |', '|---|---|---|---|']
for h in out['hex_close']:
    L.append(f"| `{h['keep']}` | {', '.join('`'+x+'`' for x in h['merge'])} | {h['max_dE']} | " + '; '.join(f"`{x}`: {', '.join(u)}" for x, u in h['uses'].items() if x != h['keep']) + ' |')
open(os.path.join(ROOT, 'docs', 'PALETTE-MERGES.md'), 'w').write('\n'.join(L) + '\n')
print(json.dumps(S))
