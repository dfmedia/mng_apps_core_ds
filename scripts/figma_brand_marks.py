#!/usr/bin/env python3
"""Prints JS for <platform file> › Icons · Components › "Shipped PNG icons (generated)" (DEC-34), from data/brand-marks.json.

Usage: python3 scripts/figma_brand_marks.py ios|android

First import the PNGs into the file (figma_import_image, directory = Karl's
downloads/figma-import/brand-<platform>/, parent = a frame tagged pluginData mng-build=brand-marks-import on the
Icons · Components page). The JS reads each image hash from the imported layer (named by file stem), builds one
component per icon name (Icon/<name>, image fill, shipped PNG as is) and removes the temp frame. Re-running replaces
only this section (pluginData mng-build=brand-marks).

Size: iOS at a third of the PNG's pixel size (the style guide's files are @3x: For-You-2.png 22x20 sits beside
For-You.png 66x60); Android For You at 24 dp tall (bottom-nav icons are 24 dp, Apps team, DREAMT-4719).
"""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
plat = sys.argv[1] if len(sys.argv) > 1 else ''
if plat not in ('ios', 'android'):
    raise SystemExit(__doc__)
data = json.load(open(os.path.join(ROOT, 'data', 'brand-marks.json')))
FIGMA_PICK = {'tab-for-you': {'ios': 'tab-foryou.png'}}   # the component uses the plain (template) file; colors stay in the repo

items = []
for r in data['marks']:
    if r[plat + '_kind'] != 'png':
        continue
    files = r[plat]
    want = FIGMA_PICK.get(r['name'], {}).get(plat)
    f = next((x for x in files if x['file'] == want), files[0])
    w, h = (int(v) for v in f['size'].split('x'))
    if plat == 'ios':
        size = [round(w / 3, 2), round(h / 3, 2)]
        note = f"{f['file']} · {w}×{h} px, shown at @3x"
    else:
        size = [round(24 * w / h, 2), 24]
        note = f"{f['file']} · {w}×{h} px, 24 dp tall"
    white = all(c.upper() in ('#FFFFFF', '#FFFFFE', '#FEFEFE') for c in f['ink']) and f['ink']
    extra = len(files) - 1
    if extra:
        note += f" · +{extra} more files in the repo (per-market colors)"
    items.append({'name': r['name'], 'layer': os.path.splitext(f['file'])[0], 'size': size, 'note': note,
                  'dark': bool(white), 'owner': r['owner']})

title = 'Shipped PNG icons · brand marks and For You (DEC-34)'
body = ('Icons with no vector master, shipped as the PNG the app ships (Karl, 2026-12-08). Brand marks with a shipped '
        'vector (Facebook, X, Bluesky, Instagram) are vectors in the Core file. Dark cells hold white artwork. '
        'Source: docs/BRAND-MARKS.md, scripts/figma_brand_marks.py.')
print(f"""return (async () => {{
const ITEMS = {json.dumps(items)};
const page = figma.root.children.find(p => p.name.startsWith('Icons · Components')); await page.loadAsync();
const tmp = page.children.find(n => n.getPluginData('mng-build') === 'brand-marks-import');
const hash = {{}};
if (tmp) for (const n of tmp.findAll(n => 'fills' in n)) {{ const im = (n.fills || []).find(f => f.type === 'IMAGE'); if (im) hash[n.name] = im.imageHash; }}
const missing = ITEMS.filter(i => !hash[i.layer]).map(i => i.layer);
if (missing.length) return {{error: 'import these PNGs first', missing}};
for (const s of page.children.filter(n => n.getPluginData('mng-build') === 'brand-marks')) s.remove();
await Promise.all(['Regular', 'SemiBold', 'Bold'].map(s => figma.loadFontAsync({{family: 'Open Sans', style: s}})));
const rgb = h => ({{r: parseInt(h.slice(1, 3), 16) / 255, g: parseInt(h.slice(3, 5), 16) / 255, b: parseInt(h.slice(5, 7), 16) / 255}});
const solid = h => [{{type: 'SOLID', color: rgb(h)}}];
const text = (s, size, style, color, w) => {{ const t = figma.createText(); t.fontName = {{family: 'Open Sans', style}}; t.fontSize = size; t.characters = s; t.fills = solid(color); if (w) {{ t.textAutoResize = 'HEIGHT'; t.resize(w, t.height); }} return t; }};
const prev = page.children.find(n => n.getPluginData('mng-build') === 'icon-components');
const sec = figma.createSection(); sec.name = 'Shipped PNG icons (generated)'; sec.setPluginData('mng-build', 'brand-marks'); page.appendChild(sec);
const content = figma.createFrame(); content.name = 'content'; content.layoutMode = 'VERTICAL'; content.itemSpacing = 24;
content.paddingLeft = content.paddingRight = content.paddingTop = content.paddingBottom = 64; content.fills = solid('#ffffff');
content.resize(1000, 100); content.primaryAxisSizingMode = 'AUTO'; content.counterAxisSizingMode = 'FIXED';   // resize() resets sizing, so set it after
sec.appendChild(content);
content.appendChild(text({json.dumps(title)}, 32, 'Bold', '#1a1a1a'));
content.appendChild(text({json.dumps(body)}, 14, 'Regular', '#333333', 872));
const grid = figma.createFrame(); grid.name = 'grid'; grid.layoutMode = 'HORIZONTAL'; grid.layoutWrap = 'WRAP'; grid.itemSpacing = 16; grid.counterAxisSpacing = 16; grid.fills = [];
content.appendChild(grid); grid.resize(872, 100); grid.primaryAxisSizingMode = 'FIXED'; grid.counterAxisSizingMode = 'AUTO';
for (const it of ITEMS) {{
  const cell = figma.createFrame(); cell.name = 'Icon/' + it.name; cell.layoutMode = 'VERTICAL'; cell.itemSpacing = 8; cell.counterAxisAlignItems = 'CENTER';
  cell.paddingTop = cell.paddingBottom = 16; cell.paddingLeft = cell.paddingRight = 8; cell.cornerRadius = 6;
  cell.fills = solid(it.dark ? '#1a1a1a' : '#f7f7f7'); grid.appendChild(cell);
  cell.resize(Math.max(146, it.size[0] + 16), 100); cell.primaryAxisSizingMode = 'AUTO'; cell.counterAxisSizingMode = 'FIXED';
  const c = figma.createComponent(); c.name = 'Icon/' + it.name; c.resize(it.size[0], it.size[1]);
  c.fills = [{{type: 'IMAGE', imageHash: hash[it.layer], scaleMode: 'FIT'}}];
  c.description = 'Shipped PNG (' + it.owner + ' name, DEC-34): ' + it.note;
  cell.appendChild(c);
  const fg = it.dark ? '#ffffff' : '#1a1a1a', sub = it.dark ? '#cccccc' : '#666666', w = cell.width - 16;
  cell.appendChild(text(it.name, 11, 'SemiBold', fg, w)); cell.appendChild(text(it.note, 9, 'Regular', sub, w));
  for (const t of cell.children.filter(n => n.type === 'TEXT')) t.textAlignHorizontal = 'CENTER';
}}
await new Promise(r => setTimeout(r, 50));
sec.resizeWithoutConstraints(content.width, content.height);
sec.x = prev ? prev.x + prev.width + 80 : 0; sec.y = prev ? prev.y : 400;
if (tmp) tmp.remove();
return {{id: sec.id, w: sec.width, h: sec.height, n: ITEMS.length}};
}})()""")
