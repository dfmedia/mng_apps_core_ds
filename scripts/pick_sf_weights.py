#!/usr/bin/env python3
"""Pick the SF Symbol weight closest to each shipped iOS icon (DEC-29, 2026-11-30).

Usage: python3 scripts/pick_sf_weights.py [--sheets DIR]     (after build_icon_replacements.py)
Reads  data/icon-replacements.json (the SF Symbol per shipped file), data/icon-sources.json,
       downloads/style-guides/ (shipped PNGs) and assets/sf-symbols/vector/<symbol>[@<weight>].svg
       (all 9 weights, exported on Karl's Mac by scripts/sf_symbols_vectors.swift; both folders git-ignored).
Writes data/icon-sf-weights.json: per shipped iOS file, the closest weight, its shape score and the Regular score,
       and a verdict: close (the drawing matches once the weight is right) / differs / different (a real shape
       difference for Karl). With --sheets DIR: review sheets (not in the repo: they contain the shipped images).
Score: soft IoU of the ink, both cropped to the ink and fitted into 48 x 48, 1 px blur (as match_material_icons.py).
For a two-tone PNG (a light glyph on a colored shape) the light glyph counts as a hole, as in the filled SF Symbols.
Color, padding and size are not compared: color comes from tokens, and the SVGs are cropped to the ink.
"""
import json, os, sys, io, subprocess
import numpy as np
from PIL import Image, ImageFilter, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
SG = os.path.join(ROOT, 'downloads', 'style-guides')
SF = os.path.join(ROOT, 'assets', 'sf-symbols', 'vector')
WEIGHTS = ['ultralight', 'thin', 'light', 'regular', 'medium', 'semibold', 'bold', 'heavy', 'black']
N, FIT, BLUR = 48, 40, 2   # 2 px blur: thin-line icons (menu) are scored on shape, not on exact line position
# Karl's call (2026-11-30): Regular weight for every icon, except the two eNewspaper menus, which take the closest weight.
# embed-3d and Chevron - Up wait until Karl sees them in context.
CLOSEST = {'black_menu.png', 'menu.png'}
PENDING = {'embed-3d.png': 'Karl decides once he sees it in context (MISSING-ASSETS 1.4)',
           'Chevron---Up.png': 'Karl decides once he sees it in context: the PNG is drawn pointing right'}
CLOSE, DIFFERS = 0.75, 0.4   # verdict thresholds (soft IoU), set by eye on the 2026-11-30 sheets

def norm(alpha):
    m = alpha >= 0.5
    if not m.any():
        return np.zeros((N, N))
    ys, xs = np.where(m)
    crop = alpha[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    h, w = crop.shape
    s = FIT / max(h, w)
    im = Image.fromarray((crop * 255).astype(np.uint8)).resize((max(1, round(w * s)), max(1, round(h * s))), Image.LANCZOS)
    c = Image.new('L', (N, N), 0)
    c.paste(im, ((N - im.width) // 2, (N - im.height) // 2))
    return np.asarray(c.filter(ImageFilter.GaussianBlur(BLUR))) / 255.0

def soft_iou(a, b):
    return float(np.minimum(a, b).sum() / max(1e-6, np.maximum(a, b).sum()))

def render(path, px=192):
    png = subprocess.run(['rsvg-convert', '-w', str(px), '-h', str(px), '--keep-aspect-ratio', path], capture_output=True, check=True).stdout
    return np.asarray(Image.open(io.BytesIO(png)).convert('RGBA'))[:, :, 3] / 255.0

def shipped_ink(path, two_tone):
    """The PNG's ink as coverage 0..1: faint pixels and thin separator lines along the edges dropped (several player
    PNGs carry a 1 px rule at one side); on a two-tone PNG the pixels that differ from the main ink color (a light glyph
    on a colored circle) count as holes, as in the filled SF Symbols."""
    from scipy import ndimage
    a = np.asarray(Image.open(path).convert('RGBA')).astype(float)
    H, W = a.shape[:2]
    alpha = a[:, :, 3] / 255.0
    mask = alpha >= 0.5 * max(alpha.max(), 1e-6)
    lab, n = ndimage.label(mask)
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        vertical_rule = w <= 0.06 * W and h >= 0.5 * H and (sl[1].start <= 2 or sl[1].stop >= W - 2)
        horizontal_rule = h <= 0.06 * H and w >= 0.5 * W and (sl[0].start <= 2 or sl[0].stop >= H - 2)
        if vertical_rule or horizontal_rule:   # a rule along the image edge it runs beside
            mask[lab == i] = False
    if two_tone and mask.any():
        rgb = a[:, :, :3]
        q = (rgb[mask] // 16).astype(int)
        vals, counts = np.unique(q, axis=0, return_counts=True)
        dom = vals[counts.argmax()] * 16 + 8
        far = np.sqrt(((rgb - dom) ** 2).sum(axis=2)) > 90
        hole = mask & far
        if 0.02 < hole.sum() / mask.sum() < 0.6:
            mask &= ~hole
    return alpha * mask

def sf_file(sym, w):
    return os.path.join(SF, f'{sym}.svg' if w == 'regular' else f'{sym}@{w}.svg')

def main():
    rep = json.load(open(os.path.join(ROOT, 'data', 'icon-replacements.json')))
    src = {(a['platform'], a['file']): a for a in json.load(open(os.path.join(ROOT, 'data', 'icon-sources.json')))['assets']}
    cache, rows = {}, []
    for f in rep['files']:
        if f['platform'] != 'ios' or not f['sf']:
            continue
        a = src[('ios', f['file'])]
        p = os.path.join(SG, 'ios', a['folder'], a['file'])
        ship = norm(shipped_ink(p, a['colours'] == 'two-tone'))
        scores = {}
        for w in WEIGHTS:
            fp = sf_file(f['sf'], w)
            if not os.path.exists(fp):
                continue
            if fp not in cache:
                cache[fp] = norm(render(fp))
            scores[w] = round(soft_iou(ship, cache[fp]), 3)
        if not scores:
            rows.append(dict(file=f['file'], folder=a['folder'], name=f['name'], sf=f['sf'], weight=None, verdict='not exported'))
            continue
        best = max(scores, key=scores.get)
        sc = scores[best]
        rows.append(dict(file=f['file'], folder=a['folder'], name=f['name'], sf=f['sf'], weight=best, score=sc,
                         regular=scores.get('regular'), verdict='close' if sc >= CLOSE else 'differs' if sc >= DIFFERS else 'different',
                         scores=scores))
        r = rows[-1]
        r['chosen'] = None if f['file'] in PENDING else (r['weight'] if f['file'] in CLOSEST else 'regular')
        if f['file'] in PENDING:
            r['pending'] = PENDING[f['file']]
    rows.sort(key=lambda r: (r['name'], r['file']))
    summary = {v: sum(r['verdict'] == v for r in rows) for v in ('close', 'differs', 'different', 'not exported')}
    json.dump({'generated_by': 'scripts/pick_sf_weights.py', 'decision': 'DEC-29',
               'score': 'soft IoU of ink-fitted 48 x 48 masks (light glyphs on two-tone PNGs count as holes)',
               'thresholds': {'close': CLOSE, 'differs': DIFFERS}, 'summary': summary, 'files': rows},
              open(os.path.join(ROOT, 'data', 'icon-sf-weights.json'), 'w'), indent=1)
    print(json.dumps(summary))
    if '--sheets' in sys.argv:
        sheets(rows, sys.argv[sys.argv.index('--sheets') + 1])

def sheets(rows, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    T = 72
    for verdicts, fname, title in (({'different'}, 'sf-different.png', 'Different drawing: shipped PNG | closest SF weight | Regular'),
                                   ({'differs'}, 'sf-differs.png', 'Same idea, different style: shipped PNG | closest SF weight | Regular'),
                                   ({'close'}, 'sf-close.png', 'Match once the weight is right: shipped PNG | closest SF weight | Regular')):
        rs = [r for r in rows if r['verdict'] in verdicts]
        cols = 3; cw = 3 * (T + 6) + 190
        nrows = (len(rs) + cols - 1) // cols
        sheet = Image.new('RGB', (cols * cw, nrows * (T + 10) + 30), (255, 255, 255)); d = ImageDraw.Draw(sheet)
        d.text((4, 8), title, fill=(0, 0, 0))
        for i, r in enumerate(rs):
            x = (i % cols) * cw; y = 30 + (i // cols) * (T + 10)
            im = Image.open(os.path.join(SG, 'ios', r['folder'], r['file'])).convert('RGBA'); im.thumbnail((T - 6, T - 6))
            bg = Image.new('RGBA', (T, T), (225, 225, 225, 255)); bg.alpha_composite(im, ((T - im.width) // 2, (T - im.height) // 2))
            sheet.paste(bg.convert('RGB'), (x, y))
            for j, w in enumerate((r['weight'], 'regular')):
                png = subprocess.run(['rsvg-convert', '-w', str(T - 12), '-h', str(T - 12), '--keep-aspect-ratio', sf_file(r['sf'], w)], capture_output=True).stdout
                s = Image.open(io.BytesIO(png)).convert('RGBA')
                bg = Image.new('RGBA', (T, T), (255, 255, 255, 255)); bg.alpha_composite(s, ((T - s.width) // 2, (T - s.height) // 2))
                sheet.paste(bg.convert('RGB'), (x + (j + 1) * (T + 6), y))
            d.text((x + 3 * (T + 6), y + 6), r['name'][:24], fill=(0, 0, 0))
            d.text((x + 3 * (T + 6), y + 22), f"{r['sf'][:22]}", fill=(80, 80, 80))
            d.text((x + 3 * (T + 6), y + 38), f"{r['weight']}  {r['score']}  (reg {r['regular']})", fill=(80, 80, 80))
            d.text((x + 3 * (T + 6), y + 54), r['file'][:24], fill=(140, 140, 140))
        sheet.save(os.path.join(out_dir, fname))

if __name__ == '__main__':
    main()
