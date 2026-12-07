"""Emit the Figma build for Core page "Icons · System Comparison" › 05 · Icon list (DEC-17 names, DEC-29 vectors).
One row per icon purpose: the shared name, owner, what each app ships today (rule 1: as shipped), and the vector the design
system uses for it: the SF Symbol on iOS, the Material Symbol on Android, the Core custom vector (Karl's drawings, redraws,
brand marks), and the decision behind it. Glyphs are drawn from the same SVGs as the Icon components
(scripts/figma_icon_components.py), so this page and the libraries cannot disagree.
Usage: python3 scripts/figma_icon_names.py  ->  prints JS for figma_execute in the Core file (then scripts/figma/build_table_section.js).
05 sits at x 0, y 800 on Icons · System Comparison.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import figma_icon_components as FIC

D = json.load(open('data/icon-names.json')); S = D['summary']
R = {r['name']: r for r in json.load(open('data/icon-replacements.json'))['names']}
V = {p: FIC.items_for(p) for p in ('core', 'ios', 'android')}
STATUS = {'symbol': 'Stock symbol', 'shipped': 'Shipped artwork (no vector yet)', 'partly-redraw': 'Symbol; market marks redrawn',
          'redraw': 'Redrawn vector', 'open': 'Open: waiting on the Apps team', 'ask': 'Asked of the Apps team', 'decide': 'PNGs received; vector source to decide'}
C = {'name': '05 · Icon list', 'title': 'Icon list · one name per purpose, and the vector we use (DEC-17, DEC-29)',
     'intro': (f"One row per icon purpose ({S['purposes']} purposes → {S['names']} names). Ships today: what each app uses now, documented as shipped "
               f"(iOS {D['source']['ios']}, Android {D['source']['android']}). Vector columns: what the design system uses. iOS uses SF Symbols at the "
               "weight Karl chose, Android uses Material Symbols, and Core holds the custom vectors (Karl's drawings, redraws, brand marks). Nothing is "
               "traced (DEC-29). The same glyphs are the Icon components in each library (Icon/<name>). Sources: docs/ICON-NAMES.md, "
               "docs/ICON-REPLACEMENTS.md, docs/MISSING-ASSETS.md §1."),
     'columns': [{'name': 'Name', 'w': 170}, {'name': 'Purpose', 'w': 170}, {'name': 'Owner', 'w': 150}, {'name': 'iOS ships', 'w': 250},
                 {'name': 'Android ships', 'w': 250}, {'name': 'iOS vector · SF Symbol', 'w': 230}, {'name': 'Android vector · Material', 'w': 230},
                 {'name': 'Core vector', 'w': 170}, {'name': 'Decision', 'w': 330}],
     'rows': []}

def cell(platform, n):
    v = V[platform].get(f'Icon/{n}')
    if not v:
        return '—'
    svg, kind, note = v
    label = note.replace('SF ', '').replace(' regular', '').replace('Material ', '') if kind in ('sf', 'material') else note.split('/')[-1]
    return {'svg': svg, 'scale': 0.5 if kind == 'sf' else None, 't': label}

for g in dict.fromkeys(r['group'] for r in D['icons']):
    rs = [r for r in D['icons'] if r['group'] == g]
    C['rows'].append({'group': f'{g} ({len(rs)})'})
    for r in rs:
        n = r['name']; rp = R.get(n)
        if n.startswith('brand-'):
            dec = 'Brand mark: the brand\'s own artwork (DEC-26).'
        elif rp:
            dec = STATUS.get(rp['status'], rp['status']) + (f". {rp['note']}" if rp['note'] else '')
        else:
            dec = '—'
        if r['apps_team']:
            dec += f" · Ask: MISSING-ASSETS {r['apps_team']}"
        C['rows'].append([{'t': n, 'b': True}, r['purpose'], {'chip': r['bucket']}, r['ios'] or '—', r['android'] or '—',
                          cell('ios', n), cell('android', n), cell('core', n), dec])

MOVE = """const _old = page.children.find(n => n.name === '05 · Icon names'); if (_old) _old.remove();   // the earlier names-only version (2026-11-10)
const _n = await figma.getNodeByIdAsync(root.id); _n.x = 0; _n.y = 800;
const _s03 = page.children.find(n => n.name.startsWith('03 · Source')); if (_s03) { _s03.x = _n.width + 200; _s03.y = 800; }
"""
js = open('scripts/figma/build_table_section.js').read()
i = js.rindex('return {')
print(f"const PAGE = {json.dumps('Icons · System Comparison')}; const T = {json.dumps(C, ensure_ascii=False, separators=(',', ':'))};\n"
      + js[:i] + MOVE + js[i:])
