#!/usr/bin/env python3
"""Emit the Figma build for the Android notification icons (DEC-31).

Usage: 1. Import the PNGs into the Android file (FGUeuRYhGudxo0VQdToZT9) with the figma-console assets toolset, from Karl's local
          clone: figma_import_image {"directory": "/Users/kuschold/Github/mng_apps_android_ds/icons/notification/png",
          "parentId": <a temporary frame on "Icons · Components" tagged mng-build=notif-import>} (50 per call; pass "offset": 50).
       2. python3 scripts/figma_notification_icons.py  ->  prints JS for figma_execute. It reads each image hash from the imported
          layers (named by market), builds the section and removes the temporary frame. Re-running replaces only this section
          (rule 4).

Each market gets a card: the shipped PNG on grey, and how Android shows it (the PNG as an alpha mask over white, because
Android draws a small icon from alpha only). DP also shows its vector (the Apps team SVG, DEC-31). Data:
data/notification-icons.json (scripts/build_notification_icons.py).
"""
import json, os, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
SRC = os.path.join(ROOT, 'data', 'source', 'android-notification-icons')
PAGE = 'Icons · Components'
SECTION = 'Notification icons (generated)'

data = json.load(open(os.path.join(ROOT, 'data', 'notification-icons.json')))
LABEL = {'mark': 'Mark', 'solid': 'Solid square', 'tile': 'White tile', 'tinted': 'Tinted background'}


cards = []
for r in data['markets']:
    svg = open(os.path.join(SRC, 'svg', f"{r['market']}.svg")).read() if r['vector'] else None
    cards.append(dict(m=r['market'], png=True, kind=r['shows_as'], label=LABEL[r['shows_as']],
                      size=f"{r['width']}×{r['height']}", svg=svg))
for k, v in data['no_icon'].items():
    cards.append(dict(m=k, png=None, kind='none', label='No icon', size='', svg=None))

c = data['counts']
TITLE = 'Notification icons (Android, per market)'
INTRO = ("As shipped (DEC-31, Karl 2026-12-07): the shipped notification_icon PNG for each market, from the Android style guide "
         "(2026-12-07). Left: the PNG as shipped, on grey. Right: how Android shows it. Android draws a notification icon from "
         "the alpha channel only, so every visible pixel turns white. "
         f"{c['mark']} show their mark; {c['solid']} are solid squares; {c['tile']} are white tiles with the letters knocked out; "
         f"{c['tinted']} have a tinted background. SDUT has no notification icon. DP also has a vector: the Apps team SVG, the only "
         "one adopted. Files: mng_apps_android_ds/icons/notification/. Data: docs/NOTIFICATION-ICONS.md.")

BUILD = r"""
const page = figma.root.children.find(p => p.name === PAGE_NAME);
if (!page) throw new Error('page not found: ' + PAGE_NAME);
await page.loadAsync();
await Promise.all(['Regular', 'Bold', 'SemiBold'].map(style => figma.loadFontAsync({ family: 'Open Sans', style })));
const solid = (r, g, b) => ({ type: 'SOLID', color: { r, g, b } });
const hex = h => solid(parseInt(h.slice(1, 3), 16) / 255, parseInt(h.slice(3, 5), 16) / 255, parseInt(h.slice(5, 7), 16) / 255);
// image hashes: from the temporary import frame, or (re-run) from the section built before
const imp = page.children.find(n => n.getPluginData('mng-build') === 'notif-import');
const old = page.children.find(n => n.getPluginData('mng-build') === 'notification-icons');
const HASH = {};
if (imp) for (const n of imp.findAll(n => 'fills' in n && Array.isArray(n.fills) && n.fills.some(f => f.type === 'IMAGE')))
  HASH[n.name.replace(/\.png$/, '')] = n.fills.find(f => f.type === 'IMAGE').imageHash;
else if (old) for (const n of old.findAll(n => n.name === 'notification_icon.png'))
  HASH[n.parent.parent.parent.parent.getPluginData('market')] = n.fills[0].imageHash;
const miss = CARDS.filter(c => c.png && !HASH[c.m]).map(c => c.m);
if (miss.length) throw new Error('not imported (run figma_import_image first): ' + miss.join(', '));
for (const n of page.children.filter(n => n.getPluginData('mng-build') === 'notification-icons')) n.remove();
const prev = null;
function text(chars, size, style = 'Regular', color = '#1a1a1a') {
  const t = figma.createText(); t.fontName = { family: 'Open Sans', style }; t.fontSize = size; t.characters = String(chars);
  t.fills = [hex(color)]; return t;
}
let sec, wrap, grid;
if (prev) { sec = prev; wrap = sec.children[0]; grid = wrap.findOne(n => n.name === 'grid'); } else {
  sec = figma.createSection(); sec.name = SECTION; sec.setPluginData('mng-build', 'notification-icons');
  wrap = figma.createFrame(); wrap.name = 'content'; wrap.layoutMode = 'VERTICAL'; wrap.itemSpacing = 24;
  wrap.paddingLeft = wrap.paddingRight = wrap.paddingTop = wrap.paddingBottom = 64; wrap.fills = [solid(1, 1, 1)];
  wrap.resize(1400, 100); wrap.primaryAxisSizingMode = 'AUTO'; wrap.counterAxisSizingMode = 'FIXED';
  wrap.appendChild(text(TITLE, 32, 'Bold'));
  const intro = text(INTRO, 14); intro.textAutoResize = 'HEIGHT'; intro.resize(1272, intro.height); wrap.appendChild(intro);
  grid = figma.createFrame(); grid.name = 'grid'; grid.layoutMode = 'HORIZONTAL'; grid.layoutWrap = 'WRAP';
  grid.itemSpacing = 16; grid.counterAxisSpacing = 16; grid.fills = [];
  grid.resize(1272, 100); grid.primaryAxisSizingMode = 'FIXED'; grid.counterAxisSizingMode = 'AUTO'; wrap.appendChild(grid);
}
const have = new Set(grid.children.map(n => n.getPluginData('market')));
const CHIP = { mark: ['#e6e6e6', '#1a1a1a'], solid: ['#fde8e8', '#8a1c1c'], tile: ['#fde8e8', '#8a1c1c'], tinted: ['#fde8e8', '#8a1c1c'], none: ['#fde8e8', '#8a1c1c'] };
function tileFrame(name, bg) {
  const f = figma.createFrame(); f.name = name; f.resize(72, 72); f.fills = [hex(bg)]; f.cornerRadius = 4; f.clipsContent = true; return f;
}
function captioned(node, cap) {
  const v = figma.createFrame(); v.name = cap; v.layoutMode = 'VERTICAL'; v.itemSpacing = 4; v.fills = [];
  v.primaryAxisSizingMode = 'AUTO'; v.counterAxisSizingMode = 'AUTO'; v.counterAxisAlignItems = 'CENTER';
  v.appendChild(node); v.appendChild(text(cap, 9, 'Regular', '#666666')); return v;
}
let made = 0;
for (const c of CARDS) {
  if (have.has(c.m)) continue;
  const card = figma.createFrame(); card.name = c.m; card.setPluginData('market', c.m);
  card.layoutMode = 'VERTICAL'; card.itemSpacing = 8; card.paddingTop = card.paddingBottom = 12; card.paddingLeft = card.paddingRight = 12;
  card.primaryAxisSizingMode = 'AUTO'; card.counterAxisSizingMode = 'AUTO'; card.fills = [hex('#f7f7f7')]; card.cornerRadius = 6;
  const head = figma.createFrame(); head.name = 'head'; head.layoutMode = 'HORIZONTAL'; head.itemSpacing = 8; head.fills = [];
  head.primaryAxisSizingMode = 'AUTO'; head.counterAxisSizingMode = 'AUTO'; head.counterAxisAlignItems = 'CENTER';
  head.appendChild(text(c.m, 12, 'SemiBold'));
  const chip = figma.createFrame(); chip.name = 'chip'; chip.layoutMode = 'HORIZONTAL'; chip.paddingLeft = chip.paddingRight = 6;
  chip.paddingTop = chip.paddingBottom = 2; chip.cornerRadius = 8; chip.fills = [hex(CHIP[c.kind][0])];
  chip.primaryAxisSizingMode = 'AUTO'; chip.counterAxisSizingMode = 'AUTO'; chip.appendChild(text(c.label, 9, 'SemiBold', CHIP[c.kind][1]));
  head.appendChild(chip); card.appendChild(head);
  const row = figma.createFrame(); row.name = 'tiles'; row.layoutMode = 'HORIZONTAL'; row.itemSpacing = 8; row.fills = [];
  row.primaryAxisSizingMode = 'AUTO'; row.counterAxisSizingMode = 'AUTO';
  if (c.png) {
    const hash = HASH[c.m];
    const a = tileFrame('png', '#808080');
    const r1 = figma.createRectangle(); r1.name = 'notification_icon.png'; r1.resize(72, 72);
    r1.fills = [{ type: 'IMAGE', imageHash: hash, scaleMode: 'FIT' }]; a.appendChild(r1);
    row.appendChild(captioned(a, 'PNG ' + c.size));
    const b = tileFrame('as shown', '#303030');
    const mk = figma.createRectangle(); mk.name = 'alpha'; mk.resize(72, 72);
    mk.fills = [{ type: 'IMAGE', imageHash: hash, scaleMode: 'FIT' }]; b.appendChild(mk);
    mk.isMask = true; mk.maskType = 'ALPHA';
    const w = figma.createRectangle(); w.name = 'white'; w.resize(72, 72); w.fills = [solid(1, 1, 1)]; b.appendChild(w);
    row.appendChild(captioned(b, 'As Android shows it'));
  } else {
    const b = tileFrame('none', '#303030');
    const t = text('No icon', 10, 'SemiBold', '#ffffff'); b.appendChild(t); t.x = (72 - t.width) / 2; t.y = (72 - t.height) / 2;
    row.appendChild(captioned(b, 'Launcher icon instead'));
  }
  if (c.svg) {
    const v = tileFrame('vector', '#303030');
    const g = figma.createNodeFromSvg(c.svg); g.name = c.m + ' vector'; g.fills = [];
    g.rescale(Math.min(72 / g.width, 72 / g.height)); v.appendChild(g); g.x = (72 - g.width) / 2; g.y = (72 - g.height) / 2;
    row.appendChild(captioned(v, 'Vector (DEC-31)'));
  }
  card.appendChild(row); grid.appendChild(card); made++;
}
if (!prev) { sec.appendChild(wrap); wrap.x = 0; wrap.y = 0; }
sec.resizeWithoutConstraints(wrap.width, wrap.height);
if (!prev) {
  const others = page.children.filter(n => n !== sec);
  const bottom = others.length ? Math.max(...others.map(n => n.y + n.height)) : 0;
  page.appendChild(sec); sec.x = 0; sec.y = bottom + 200;
}
if (imp) imp.remove();
return { section: sec.id, made, cards: grid.children.length };
"""

if __name__ == '__main__':
    print('const PAGE_NAME = ' + json.dumps(PAGE) + '; const SECTION = ' + json.dumps(SECTION) + '; const TITLE = ' + json.dumps(TITLE)
          + '; const INTRO = ' + json.dumps(INTRO) + '; const CARDS = ' + json.dumps(cards, separators=(',', ':')) + ';\n' + BUILD)
