#!/usr/bin/env python3
"""Emit the Figma build for the Icon components (DEC-29, ARCHITECTURE §Icons), one design-system file at a time.

Usage: python3 scripts/figma_icon_components.py core|ios|android "<page name>" [part/parts]  ->  prints JS for figma_execute in that file.
       part/parts (e.g. 1/3, 2/3, 3/3) splits a long list over several calls: part 1 rebuilds the section, later parts append to its grid.

What goes where (docs/ARCHITECTURE.md: "Core holds the semantic list and custom vectors (brands, gaps). iOS holds SF Symbols
glyphs (mockup licence only), Android holds Material Symbols, named to match"):
  core     custom vectors shared by both apps: Karl's drawings (icons/drawn/), the redraws that are not iOS only
           (icons/redrawn/), and the brand marks both apps ship as SVG (author profile: Bluesky, Facebook, Instagram, X)
  ios      SF Symbols (assets/sf-symbols/vector/, Karl's export, git-ignored) at the weight Karl chose
           (data/icon-sf-weights.json: Regular, light for the eNewspaper menus), plus iOS-only redraws (none since DEC-35)
  android  Material Symbols (@material-symbols/svg-400 outlined, Apache-2.0) for every name Android ships
Names: `Icon/<name>` with the DEC-17 name (docs/ICON-NAMES.md), so a mockup swaps between the iOS and Android libraries.
A name drawn with more than one glyph on a platform gets extra components `Icon/<name> · <symbol>` (e.g. play · circle).
Not built: names with no vector (tab-for-you: shipped PNG, DEC-34; notification: shipped PNGs, DEC-31) and logos. embed-3d and enews-coach-arrow are dropped (DEC-35).
Glyphs are black (#000000); color comes from the screen that uses the icon. Each component is 24 x 24 (Material grid);
SF Symbols are placed at 20 pt, centred, so their optical sizes stay as Apple draws them.
Re-running replaces only the section this script made (tagged with plugin data, rule 4).
"""
import json, os, re, sys
from collections import OrderedDict

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
MATERIAL = '/tmp/material-symbols-0.49.0/package/outlined'   # fetched by scripts/match_material_icons.py
SF = os.path.join(ROOT, 'assets', 'sf-symbols', 'vector')
SECTION = 'Icon components (generated)'

rep = json.load(open(os.path.join(ROOT, 'data', 'icon-replacements.json')))
names = {i['name']: i for i in json.load(open(os.path.join(ROOT, 'data', 'icon-names.json')))['icons']}
weights = {r['file']: r for r in json.load(open(os.path.join(ROOT, 'data', 'icon-sf-weights.json')))['files']}
SKIP = {'tab-for-you', 'notification', 'embed-3d', 'tab-home-market'}

def bucket(n):
    bs = {i['bucket'] for i in json.load(open(os.path.join(ROOT, 'data', 'icon-names.json')))['icons'] if i['name'] == n}
    return 'Core' if any(b.startswith('Core') for b in bs) else (bs.pop() if bs else '')

def path_d(svg):
    return re.findall(r'\sd="([^"]+)"', svg)

def material_svg(sym):
    return open(os.path.join(MATERIAL, sym + '.svg')).read()

def sf_svg(sym, weight):
    f = os.path.join(SF, f'{sym}.svg' if weight in (None, 'regular') else f'{sym}@{weight}.svg')
    return open(f).read() if os.path.exists(f) else None

def items_for(platform):
    """[(component name, svg text, kind, note)]"""
    out = OrderedDict()
    if platform == 'core':
        for r in rep['names']:
            for p in r.get('redrawn', []):
                repo, rel = p.split('/', 1)
                if repo != 'mng_apps_core_ds':
                    continue
                out[f"Icon/{r['name']}"] = (open(os.path.join(ROOT, rel)).read(), 'drawn' if '/drawn/' in rel else 'redrawn', rel)
        sg = os.path.join(ROOT, 'downloads', 'style-guides', 'android', 'Social')
        for brand, f in (('brand-bluesky', 'author_contact_bluesky.svg'), ('brand-facebook', 'author_contact_facebook.svg'),
                         ('brand-instagram', 'author_contact_instagram.svg'), ('brand-x', 'author_contact_x.svg')):
            p = os.path.join(sg, f)
            if os.path.exists(p):
                out[f'Icon/{brand}'] = (open(p).read(), 'shipped SVG', f'shipped by both apps ({f})')
        return out
    for r in rep['names']:
        n = r['name']
        if n in SKIP:
            continue
        b = r['bucket'] or bucket(n)
        if platform == 'ios':
            if b == 'Android only':
                continue
            from collections import Counter
            used = Counter()
            for f in rep['files']:
                if f['platform'] == 'ios' and f['name'] == n and f.get('sf'):
                    used[(f['sf'], (weights.get(f['file']) or {}).get('chosen') or 'regular')] += 1
            if used:   # default: the symbol most iOS files use, at Regular; then the others
                top = Counter()
                for (sym, w), c in used.items():
                    top[sym] += c
                first = top.most_common(1)[0][0]
                syms = [(first, 'regular')] + [k for k, _ in used.most_common() if k != (first, 'regular')]
            else:      # no shipped iOS file (system-drawn): the SF Symbols listed for the name
                syms = [(one, 'regular') for x in r['sf'] for one in x.split(' · ')]
            for i, (s, w) in enumerate(syms):
                svg = sf_svg(s, w)
                if not svg:
                    continue
                key = f'Icon/{n}' if i == 0 else f"Icon/{n} · {s}{'' if w == 'regular' else ' (' + w + ')'}"
                out[key] = (svg, 'sf', f"SF {s} {w}")
            for p in r.get('redrawn', []):
                repo, rel = p.split('/', 1)
                if repo == 'mng_apps_ios_ds' and f'Icon/{n}' not in out:
                    out[f'Icon/{n}'] = (open(os.path.join(ROOT, '..', repo, rel)).read(), 'redrawn', rel)
        else:
            if b == 'iOS only':
                continue
            from collections import Counter
            used = Counter(f['material'] for f in rep['files'] if f['platform'] == 'android' and f['name'] == n and f.get('material'))
            syms = [k for k, _ in used.most_common()] if used else list(r['material'])
            for i, s in enumerate(syms):
                if not os.path.exists(os.path.join(MATERIAL, s + '.svg')):
                    continue
                key = f'Icon/{n}' if i == 0 else f'Icon/{n} · {s}'
                out[key] = (material_svg(s), 'material', f'Material {s}')
    return out

def js(platform, page, part=1, parts=1):
    items = items_for(platform)
    # 2 decimals are enough for a 24 px component (SF glyphs are drawn on a ~40-unit canvas: < 0.003 px error); keeps the paste small
    short = lambda svg: re.sub(r'(?<![#\d.])(\d+\.\d{3,})', lambda m: (f'{float(m.group()):.2f}'.rstrip('0').rstrip('.') or '0'), svg)
    # SF Symbols are exported on a ~40-unit canvas and placed at half size: 1 decimal (< 0.03 pt error at 20 pt) halves the paste
    short1 = lambda svg: re.sub(r'(?<![#\d.])(\d+\.\d+)', lambda m: (f'{float(m.group()):.1f}'.rstrip('0').rstrip('.') or '0'), svg)
    data = [{'name': k, 'svg': (short1 if v[1] == 'sf' else short)(v[0]), 'kind': v[1], 'note': v[2]} for k, v in items.items()]
    n = -(-len(data) // parts); data = data[(part - 1) * n: part * n]
    title = {'core': 'Icon components · custom vectors shared by both apps (DEC-29)',
             'ios': 'Icon components · SF Symbols, named to match Core (DEC-29)',
             'android': 'Icon components · Material Symbols, named to match Core (DEC-29)'}[platform]
    intro = {'core': "Core holds the shared custom vectors: Karl's drawings, clean redraws with no stock symbol, and the brand marks both apps ship as SVG. "
                     "Platform glyphs live in the iOS (SF Symbols) and Android (Material Symbols) files under the same names. Source: docs/ICON-REPLACEMENTS.md.",
             'ios': "SF Symbols for every icon name iOS uses, at the weight Karl chose (Regular; Light for the eNewspaper menus). Mockup use only (Apple licence). "
                    "Names match Core and Android, so mockups swap libraries. Source: docs/ICON-REPLACEMENTS.md, scripts/figma_icon_components.py.",
             'android': "Material Symbols (outlined, weight 400, Apache-2.0) for every icon name Android uses. Names match Core and iOS, so mockups swap libraries. "
                        "Source: docs/ICON-REPLACEMENTS.md, scripts/figma_icon_components.py."}[platform]
    return ("const PAGE_NAME = " + json.dumps(page) + "; const SECTION = " + json.dumps(SECTION) + "; const PLATFORM = " + json.dumps(platform) +
            "; const TITLE = " + json.dumps(title) + "; const INTRO = " + json.dumps(intro) + "; const PART = " + str(part) + "; const ICONS = " + json.dumps(data, separators=(',', ':')) + ";\n" + BUILD)

BUILD = r"""
const page = figma.root.children.find(p => p.name === PAGE_NAME);
if (!page) throw new Error('page not found: ' + PAGE_NAME);
await page.loadAsync();
await Promise.all(['Regular', 'Bold', 'SemiBold'].map(style => figma.loadFontAsync({ family: 'Open Sans', style })));
const solid = (r, g, b) => ({ type: 'SOLID', color: { r, g, b } });
// part 1 removes the section this script made before (rule 4); later parts append to it
if (PART === 1) for (const n of page.children.filter(n => n.getPluginData('mng-build') === 'icon-components')) n.remove();
const prev = PART > 1 ? page.children.find(n => n.getPluginData('mng-build') === 'icon-components') : null;
if (PART > 1 && !prev) throw new Error('run part 1 first');
function text(chars, size, style = 'Regular', color = [0.1, 0.1, 0.1]) {
  const t = figma.createText(); t.fontName = { family: 'Open Sans', style }; t.fontSize = size; t.characters = String(chars);
  t.fills = [solid(...color)]; return t;
}
let sec, wrap, grid;
if (prev) { sec = prev; wrap = sec.children[0]; grid = wrap.findOne(n => n.name === 'grid'); } else {
sec = figma.createSection(); sec.name = SECTION; sec.setPluginData('mng-build', 'icon-components');
wrap = figma.createFrame(); wrap.name = 'content'; wrap.layoutMode = 'VERTICAL'; wrap.itemSpacing = 24;
wrap.paddingLeft = wrap.paddingRight = wrap.paddingTop = wrap.paddingBottom = 64; wrap.fills = [solid(1, 1, 1)];
wrap.resize(1400, 100); wrap.primaryAxisSizingMode = 'AUTO'; wrap.counterAxisSizingMode = 'FIXED';   // resize() resets sizing to FIXED, so set AUTO after it
wrap.appendChild(text(TITLE, 32, 'Bold'));
const intro = text(INTRO, 14); intro.textAutoResize = 'HEIGHT'; intro.resize(1272, intro.height); wrap.appendChild(intro);
grid = figma.createFrame(); grid.name = 'grid'; grid.layoutMode = 'HORIZONTAL'; grid.layoutWrap = 'WRAP';
grid.itemSpacing = 16; grid.counterAxisSpacing = 16; grid.fills = [];
grid.resize(1272, 100); grid.primaryAxisSizingMode = 'FIXED'; grid.counterAxisSizingMode = 'AUTO'; wrap.appendChild(grid);
}
const made = [];
for (const ic of ICONS) {
  const tile = figma.createFrame(); tile.name = ic.name; tile.layoutMode = 'VERTICAL'; tile.itemSpacing = 8; tile.counterAxisAlignItems = 'CENTER';
  tile.paddingTop = tile.paddingBottom = 16; tile.paddingLeft = tile.paddingRight = 8; tile.fills = [solid(0.97, 0.97, 0.97)]; tile.cornerRadius = 6;
  tile.primaryAxisSizingMode = 'AUTO'; tile.counterAxisSizingMode = 'FIXED'; tile.resize(146, 100);
  const comp = figma.createComponent(); comp.name = ic.name; comp.resize(24, 24); comp.fills = [];
  comp.description = ic.note;
  const node = figma.createNodeFromSvg(ic.svg);
  // fit: Material and the redraws fill the 24 box; SF Symbols (exported at 40 pt, cropped to the glyph) go in at 20 pt
  const w = node.width, h = node.height;
  let s;
  if (ic.kind === 'sf') s = 0.5; else s = Math.min(24 / w, 24 / h);
  node.rescale(s);
  node.x = (24 - node.width) / 2; node.y = (24 - node.height) / 2;
  node.name = 'glyph'; node.fills = [];
  for (const v of node.findAll(n => 'fills' in n && n.type !== 'FRAME')) {
    if (ic.kind !== 'redrawn' || !ic.name.includes('coach')) v.fills = [solid(0, 0, 0)];
  }
  comp.appendChild(node); comp.clipsContent = false;
  tile.appendChild(comp);
  const lab = text(ic.name.replace('Icon/', ''), 11, 'SemiBold'); lab.textAutoResize = 'HEIGHT'; lab.resize(130, lab.height); lab.textAlignHorizontal = 'CENTER'; tile.appendChild(lab);
  const sub = text(ic.note, 9, 'Regular', [0.4, 0.4, 0.4]); sub.textAutoResize = 'HEIGHT'; sub.resize(130, sub.height); sub.textAlignHorizontal = 'CENTER'; tile.appendChild(sub);
  grid.appendChild(tile); made.push(comp.id);
}
if (!prev) { sec.appendChild(wrap); wrap.x = 0; wrap.y = 0; }
sec.resizeWithoutConstraints(wrap.width, wrap.height);
if (prev) return { section: sec.id, components: made.length, part: PART, page: page.name };
// place below everything else on the page
const others = page.children.filter(n => n !== sec);
const bottom = others.length ? Math.max(...others.map(n => n.y + n.height)) : 0;
page.appendChild(sec); sec.x = 0; sec.y = bottom + 400;
return { section: sec.id, components: made.length, page: page.name };
"""

if __name__ == '__main__':
    platform, page = sys.argv[1], sys.argv[2]
    part, parts = (map(int, sys.argv[3].split('/')) if len(sys.argv) > 3 else (1, 1))
    print(js(platform, page, part, parts))
