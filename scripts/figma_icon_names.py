"""Emit the Figma build for Core page "Icons · System Comparison" › 05 · Icon list (DEC-17 names, DEC-29 vectors).
One row per icon purpose: the shared name, owner, what each app ships today (rule 1: as shipped), and the vector the design
system uses for it: the SF Symbol on iOS, the Material Symbol on Android, the Core custom vector (Karl's drawings, redraws,
brand marks), and the decision behind it. Glyphs are drawn from the same SVGs as the Icon components
(scripts/figma_icon_components.py), so this page and the libraries cannot disagree.
Usage: python3 scripts/figma_icon_names.py [part]  ->  prints JS for figma_execute in the Core file (with scripts/figma/build_table_section.js).
       No part: everything in one call (about 105 KB). part 0: the table without glyphs; parts 1..n: the glyphs, added to the
       table cell by cell (about 25 KB each; the part count goes to stderr). Re-running a glyph part skips cells that have one.
05 sits at x 0, y 800 on Icons · System Comparison.
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
import figma_icon_components as FIC

D = json.load(open('data/icon-names.json')); S = D['summary']
R = {r['name']: r for r in json.load(open('data/icon-replacements.json'))['names']}
V = {p: FIC.items_for(p) for p in ('core', 'ios', 'android')}
STATUS = {'symbol': 'Stock symbol', 'shipped': 'Shipped artwork', 'partly-redraw': 'Symbol; market marks redrawn',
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
    svg = re.sub(r'(?<![#\d.])(\d+\.\d+)', lambda m: (f'{float(m.group()):.{1 if kind == "sf" else 2}f}'.rstrip('0').rstrip('.') or '0'), svg).strip()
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
PART = int(sys.argv[1]) if len(sys.argv) > 1 else None
GLYPHS, k = [], -1   # [data-row index, column index, svg, scale]
for r in C['rows']:
    if isinstance(r, dict):
        continue
    k += 1
    for ci, c in enumerate(r):
        if isinstance(c, dict) and c.get('svg'):
            GLYPHS.append([k, ci, c['svg'], c.get('scale')])
            if PART is not None:
                c['svg'] = ''
chunks, cur, n = [], [], 0
for g in GLYPHS:
    if cur and n + len(g[2]) > 24000:
        chunks.append(cur); cur, n = [], 0
    cur.append(g); n += len(g[2]) + 40
if cur:
    chunks.append(cur)
if PART:
    sys.stderr.write(f'{len(chunks)} glyph parts\n')
    print(f"const PAGE = {json.dumps('Icons · System Comparison')}; const NAME = {json.dumps(C['name'])}; const G = {json.dumps(chunks[PART - 1], separators=(',', ':'))};\n" + r"""
const page = figma.root.children.find(p => p.name === PAGE); await page.loadAsync();
const root = page.children.find(n => n.name === NAME); if (!root) throw new Error('run part 0 first');
const rows = root.children.filter(n => n.name === 'Row'); let made = 0;
for (const [ri, ci, svg, scale] of G) {
  const cell = rows[ri].children[ci]; if (cell.children.some(n => n.name === 'glyph box')) continue;
  const n = figma.createNodeFromSvg(svg); n.rescale(scale || Math.min(24 / n.width, 24 / n.height)); n.name = 'glyph';
  for (const v of n.findAll(x => 'fills' in x && x.type !== 'FRAME')) if (v.fills.length) v.fills = [{ type: 'SOLID', color: { r: 0, g: 0, b: 0 } }];
  n.fills = []; const box = figma.createFrame(); box.name = 'glyph box'; box.layoutMode = 'VERTICAL'; box.fills = [];
  box.primaryAxisSizingMode = box.counterAxisSizingMode = 'FIXED'; box.resize(28, 28); box.primaryAxisAlignItems = box.counterAxisAlignItems = 'CENTER';
  box.appendChild(n); cell.insertChild(0, box); made++;
}
return { made, rows: rows.length };""")
    sys.exit()
js = open('scripts/figma/build_table_section.js').read()
i = js.rindex('return {')
print(f"const PAGE = {json.dumps('Icons · System Comparison')}; const T = {json.dumps(C, ensure_ascii=False, separators=(',', ':'))};\n"
      + js[:i] + MOVE + js[i:])
