#!/usr/bin/env python3
"""DEC-32 Figma: Core page "Brand · Market marks and logos" › 01 · Market marks and logos (as shipped).

Usage: 1. python3 scripts/figma_market_artwork.py previews OUTDIR
          writes flat preview PNGs named <MARKET>__<column>.png (Android / iOS home tab and the PNG logos copied as they ship;
          app icons scaled to 256 px; vector main logos and lettermarks rendered to PNG at 240 px tall, for display only).
          Put OUTDIR on Karl's Mac (git-ignored downloads/market-previews/) and import it into a temporary frame on the page
          with the figma-console assets toolset: figma_import_image {"directory": ..., "parentId": <frame tagged
          mng-build=market-import>} (50 per call, "offset" for the rest).
       2. python3 scripts/figma_market_artwork.py  ->  prints JS for figma_execute in the Core file. It reads the image hashes
          from the imported layers, builds the table and removes the temporary frame. Re-running replaces only this section.
Data: data/market-artwork.json (scripts/build_market_artwork.py).
"""
import json
import os
import subprocess
import sys

from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
D = json.load(open(os.path.join(ROOT, 'data', 'market-artwork.json')))
REPOS = os.path.dirname(ROOT)
COLS = [('android-tab', 'Android home tab'), ('ios-tab', 'iOS home tab'), ('app-icon', 'App icon'),
        ('main-logo', 'Main logo'), ('lettermark', 'Lettermark')]


def sources(m, r):
    out = {}
    if r.get('android_home_tab'):
        out['android-tab'] = r['android_home_tab']
    if r.get('ios_home_tab'):
        out['ios-tab'] = r['ios_home_tab']
    for role in ('app-icon', 'main-logo', 'lettermark'):
        s = next((s for s in r['ios_sets'] if s['role'] == role and s['files']), None)
        if s:
            out[role] = max(s['files'], key=lambda f: (f.get('px') or [0, 0])[0])
    return out


if len(sys.argv) > 2 and sys.argv[1] == 'previews':
    outdir = sys.argv[2]
    os.makedirs(outdir, exist_ok=True)
    n = 0
    for m, r in D['markets'].items():
        for col, rec in sources(m, r).items():
            src = os.path.join(REPOS, rec['path'])
            dst = os.path.join(outdir, f'{m}__{col}.png')
            if rec['format'] == 'SVG':
                subprocess.run(['rsvg-convert', '-h', '240', '--keep-aspect-ratio', src, '-o', dst], check=True)
            elif col == 'app-icon':
                Image.open(src).resize((256, 256), Image.LANCZOS).save(dst)
            else:
                open(dst, 'wb').write(open(src, 'rb').read())
            n += 1
    print(f'{n} previews in {outdir}')
    sys.exit()

rows = []
for m, r in D['markets'].items():
    src = sources(m, r)
    rows.append({'m': m, 'cells': [{'k': f'{m}__{c}', 'f': (src[c]['format'] + (f" {src[c]['px'][0]}×{src[c]['px'][1]}" if 'px' in src[c] else '')) if c in src else None}
                                   for c, _ in COLS]})
c = D['counts']
TITLE = 'Market marks and logos (as shipped)'
INTRO = (f"DEC-32 (Karl, 2026-12-08): the market home-tab marks and logos are documented and shipped exactly as the apps ship them; nothing is "
         f"redrawn. {c['markets']} markets. Android home tab: the per-market mark (Android style guide). iOS home tab: {c['ios_home_tab']} markets have their "
         f"own; the others use the generic tab-home. App icon, main logo and lettermark: the iOS asset catalog per market (DREAMT-4718, TroncKit "
         f"f79fe3339); main logo and lettermark ship as a vector in {c['main_logo_vector']} markets (shown here as a render). Shown on grey because most marks "
         f"are white. Every image set, incl. paywall, masthead, bell and black / white logos: docs/MARKET-ARTWORK.md. Files: mng_apps_ios_ds/assets/markets, "
         f"mng_apps_ios_ds/icons/home-tab, mng_apps_android_ds/icons/home-tab.")
JS = r"""
const page = figma.root.children.find(p => p.name === PAGE);
if (!page) throw new Error('create the page first: ' + PAGE);
await page.loadAsync();
await Promise.all(['Regular', 'Bold', 'SemiBold'].map(style => figma.loadFontAsync({ family: 'Open Sans', style })));
const hex = h => ({ type: 'SOLID', color: { r: parseInt(h.slice(1, 3), 16) / 255, g: parseInt(h.slice(3, 5), 16) / 255, b: parseInt(h.slice(5, 7), 16) / 255 } });
const imp = page.children.find(n => n.getPluginData('mng-build') === 'market-import');
const old = page.children.find(n => n.getPluginData('mng-build') === 'market-artwork');
const HASH = {};
if (imp) for (const n of imp.findAll(n => 'fills' in n && Array.isArray(n.fills) && n.fills.some(f => f.type === 'IMAGE')))
  HASH[n.name.replace(/\.png$/, '')] = n.fills.find(f => f.type === 'IMAGE').imageHash;
else if (old) for (const n of old.findAll(n => n.getPluginData('k'))) HASH[n.getPluginData('k')] = n.fills[0].imageHash;
const miss = []; for (const r of ROWS) for (const c of r.cells) if (c.f && !HASH[c.k]) miss.push(c.k);
if (miss.length) throw new Error('not imported: ' + miss.slice(0, 10).join(', ') + (miss.length > 10 ? ' …' : ''));
const keep = old ? { x: old.x, y: old.y } : null; if (old) old.remove();
function text(chars, size, style = 'Regular', color = '#1a1a1a') {
  const t = figma.createText(); t.fontName = { family: 'Open Sans', style }; t.fontSize = size; t.characters = String(chars); t.fills = [hex(color)]; return t;
}
function frame(name, dir, gap = 0) {
  const f = figma.createFrame(); f.name = name; f.layoutMode = dir; f.itemSpacing = gap; f.fills = [];
  f.primaryAxisSizingMode = 'AUTO'; f.counterAxisSizingMode = 'AUTO'; return f;
}
const W = { m: 120, col: [150, 150, 150, 330, 190] };
const sec = figma.createSection(); sec.name = '01 · ' + TITLE; sec.setPluginData('mng-build', 'market-artwork');
const root = frame('content', 'VERTICAL', 0); root.fills = [hex('#ffffff')];
root.paddingLeft = root.paddingRight = root.paddingTop = root.paddingBottom = 64;
root.appendChild(text(TITLE, 32, 'Bold'));
const sp = frame('spacer', 'VERTICAL'); sp.resize(1, 12); root.appendChild(sp);
const tw = W.m + W.col.reduce((a, b) => a + b, 0);
const intro = text(INTRO, 14, 'Regular', '#333333'); intro.textAutoResize = 'HEIGHT'; intro.resize(tw, intro.height); root.appendChild(intro);
const sp2 = frame('spacer', 'VERTICAL'); sp2.resize(1, 24); root.appendChild(sp2);
const head = frame('Header', 'HORIZONTAL'); head.paddingTop = head.paddingBottom = 8;
head.strokes = [hex('#1a1a1a')]; head.strokeBottomWeight = 2; head.strokeTopWeight = head.strokeLeftWeight = head.strokeRightWeight = 0;
['Market', ...COLS].forEach((h, i) => { const c = frame('cell', 'HORIZONTAL'); c.primaryAxisSizingMode = 'FIXED'; c.resize(i ? W.col[i - 1] : W.m, 10); c.counterAxisSizingMode = 'AUTO'; c.appendChild(text(h, 12, 'SemiBold')); head.appendChild(c); });
root.appendChild(head);
for (const r of ROWS) {
  const row = frame('Row', 'HORIZONTAL'); row.paddingTop = row.paddingBottom = 10; row.counterAxisAlignItems = 'CENTER';
  row.strokes = [hex('#e6e6e6')]; row.strokeBottomWeight = 1; row.strokeTopWeight = row.strokeLeftWeight = row.strokeRightWeight = 0;
  const mc = frame('cell', 'HORIZONTAL'); mc.primaryAxisSizingMode = 'FIXED'; mc.resize(W.m, 10); mc.counterAxisSizingMode = 'AUTO'; mc.appendChild(text(r.m, 13, 'SemiBold')); row.appendChild(mc);
  r.cells.forEach((c, i) => {
    const cell = frame('cell', 'VERTICAL', 4); cell.resize(W.col[i], 10); cell.primaryAxisSizingMode = 'AUTO'; cell.counterAxisSizingMode = 'FIXED';   // resize() resets sizing: set AUTO after it
    if (c.f) {
      const tileW = W.col[i] - 16, tileH = i === 3 ? 72 : (i === 4 ? 72 : 64);
      const tile = figma.createFrame(); tile.name = 'tile'; tile.resize(i === 3 ? tileW : Math.min(tileW, 96), tileH); tile.fills = [hex('#808080')]; tile.cornerRadius = 4;
      const img = figma.createRectangle(); img.name = c.k; img.setPluginData('k', c.k); img.resize(tile.width - 8, tileH - 8); img.x = 4; img.y = 4;
      img.fills = [{ type: 'IMAGE', imageHash: HASH[c.k], scaleMode: 'FIT' }]; tile.appendChild(img); cell.appendChild(tile);
      cell.appendChild(text(c.f, 10, 'Regular', '#666666'));
    } else cell.appendChild(text(i === 1 ? 'generic tab-home' : '—', 11, 'Regular', '#666666'));
    row.appendChild(cell);
  });
  root.appendChild(row);
}
sec.appendChild(root); root.x = 0; root.y = 0; sec.resizeWithoutConstraints(root.width, root.height);
page.appendChild(sec);
if (keep) { sec.x = keep.x; sec.y = keep.y; } else { sec.x = 0; sec.y = 0; }
if (imp) imp.remove();
return { section: sec.id, rows: ROWS.length, w: root.width, h: root.height };
"""

if __name__ == '__main__':
    print('const PAGE = ' + json.dumps('Brand · Market marks and logos') + '; const TITLE = ' + json.dumps(TITLE) + '; const INTRO = ' + json.dumps(INTRO)
          + '; const COLS = ' + json.dumps([n for _, n in COLS]) + '; const ROWS = ' + json.dumps(rows, separators=(',', ':'), ensure_ascii=False) + ';\n' + JS)
