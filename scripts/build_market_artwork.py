#!/usr/bin/env python3
"""DEC-32: market home-tab marks and logos, documented and shipped as the apps ship them (no redraws, no Illustrator masters).

Usage: python3 scripts/build_market_artwork.py [--import DIR]
  --import DIR  copies the delivered files into the platform repos first. DIR holds Karl's downloads (git-ignored):
                market-logos/<MARKET>/<image set>/      iOS asset catalog per market (DREAMT-4718, TroncKit f79fe3339)
                style-guides/android/Home tab by market/<MARKET>.png   Android home-tab mark per market (Android guide)
                style-guides/ios/Tab Bar/tab-*.png      iOS home-tab icons (8 markets + the generic tab-home)
                into ../mng_apps_ios_ds/assets/markets/<MARKET>/<image set>/ (as delivered, Contents.json kept),
                ../mng_apps_ios_ds/icons/home-tab/ and ../mng_apps_android_ds/icons/home-tab/.
  Always: reads the platform repos and writes data/market-artwork.json and docs/MARKET-ARTWORK.md.

Files are byte-identical to what the Apps team delivered. Where an iOS image set ships only a vector (SVG), that file
is the shipped artwork and is kept as delivered (the README of the delivery: vector when one exists, else the largest PNG).
"""
import hashlib
import json
import os
import shutil
import sys
from collections import OrderedDict, Counter

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IOS = os.path.join(ROOT, '..', 'mng_apps_ios_ds')
AND = os.path.join(ROOT, '..', 'mng_apps_android_ds')
IOS_MARKETS = os.path.join(IOS, 'assets', 'markets')
IOS_TABS = os.path.join(IOS, 'icons', 'home-tab')
AND_TABS = os.path.join(AND, 'icons', 'home-tab')
# iOS home-tab icons named per market in the Tab Bar catalog (the other markets use the generic tab-home)
IOS_TAB_MARKET = OrderedDict([('tab-baltimoresun.png', 'BS'), ('tab-dailypress.png', 'DP'), ('tab-hart.png', 'HC'),
                              ('tab-morningcall.png', 'MC'), ('tab-nydn-active.png', 'NYDN'), ('tab-os.png', 'OS'),
                              ('tab-sunsentinel.png', 'SS'), ('tab-viginia.png', 'VP'), ('tab-home.png', None)])
ROLES = OrderedDict([('app-icon', 'App icon'), ('main-logo', 'Main logo'), ('lettermark', 'Lettermark'),
                     ('logo-black', 'Logo, black'), ('logo-white', 'Logo, white'), ('paywall', 'Paywall meter logo'),
                     ('masthead', 'Masthead'), ('bell', 'Bell / push'), ('other', 'Other')])


def role_of(s):
    n = s.lower()
    if n.endswith('.appiconset'):
        return 'app-icon'
    if 'main logo' in n:
        return 'main-logo'
    if 'lettermark' in n or 'leermark' in n:
        return 'lettermark'
    if 'paywall' in n:
        return 'paywall'
    if 'masthead' in n:
        return 'masthead'
    if 'bell' in n or 'push' in n:
        return 'bell'
    if 'white' in n:
        return 'logo-white'
    if 'black' in n or 'logo' in n:
        return 'logo-black'
    return 'other'


def info(path):
    data = open(path, 'rb').read()
    out = OrderedDict(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
    if path.endswith('.png'):
        im = Image.open(path)
        out['px'] = list(im.size)
        out['format'] = 'PNG'
    else:
        out['format'] = path.rsplit('.', 1)[1].upper()
    return out


def do_import(src):
    n = 0
    for m in sorted(os.listdir(os.path.join(src, 'market-logos'))):
        mdir = os.path.join(src, 'market-logos', m)
        if not os.path.isdir(mdir):
            continue
        for s in os.listdir(mdir):
            sdir = os.path.join(mdir, s)
            if not os.path.isdir(sdir):
                continue
            dst = os.path.join(IOS_MARKETS, m, s)
            os.makedirs(dst, exist_ok=True)
            for f in os.listdir(sdir):
                if f != '.DS_Store':
                    shutil.copyfile(os.path.join(sdir, f), os.path.join(dst, f)); n += 1
    os.makedirs(AND_TABS, exist_ok=True)
    tabs = os.path.join(src, 'style-guides', 'android', 'Home tab by market')
    for f in os.listdir(tabs):
        if f.endswith('.png'):
            shutil.copyfile(os.path.join(tabs, f), os.path.join(AND_TABS, f)); n += 1
    os.makedirs(IOS_TABS, exist_ok=True)
    for f in IOS_TAB_MARKET:
        shutil.copyfile(os.path.join(src, 'style-guides', 'ios', 'Tab Bar', f), os.path.join(IOS_TABS, f)); n += 1
    print(f'imported {n} files')


if '--import' in sys.argv:
    do_import(sys.argv[sys.argv.index('--import') + 1])

markets = OrderedDict()
for m in sorted(os.listdir(IOS_MARKETS)):
    mdir = os.path.join(IOS_MARKETS, m)
    if not os.path.isdir(mdir):
        continue
    sets = []
    for s in sorted(os.listdir(mdir)):
        files = sorted(f for f in os.listdir(os.path.join(mdir, s)) if f != 'Contents.json')
        sets.append(OrderedDict(set=s, role=role_of(s), files=[OrderedDict(
            [('path', f'mng_apps_ios_ds/assets/markets/{m}/{s}/{f}')] + list(info(os.path.join(mdir, s, f)).items())) for f in files]))
    markets[m] = OrderedDict(ios_sets=sets)
for f in sorted(os.listdir(AND_TABS)):
    m = f[:-4]
    markets.setdefault(m, OrderedDict(ios_sets=[]))['android_home_tab'] = OrderedDict(
        [('path', f'mng_apps_android_ds/icons/home-tab/{f}')] + list(info(os.path.join(AND_TABS, f)).items()))
for f, m in IOS_TAB_MARKET.items():
    rec = OrderedDict([('path', f'mng_apps_ios_ds/icons/home-tab/{f}')] + list(info(os.path.join(IOS_TABS, f)).items()))
    if m:
        markets.setdefault(m, OrderedDict(ios_sets=[]))['ios_home_tab'] = rec
generic = OrderedDict([('path', 'mng_apps_ios_ds/icons/home-tab/tab-home.png')] + list(info(os.path.join(IOS_TABS, 'tab-home.png')).items()))

role_formats = Counter()
for m, r in markets.items():
    for s in r['ios_sets']:
        role_formats[(s['role'], '/'.join(sorted({f['format'] for f in s['files']})))] += 1
vector_main = sorted(m for m, r in markets.items() if any(s['role'] == 'main-logo' and any(f['format'] == 'SVG' for f in s['files']) for s in r['ios_sets']))
out = OrderedDict(
    decision='DEC-32',
    rule='Market home-tab marks and logos are documented and shipped exactly as the apps ship them (PNG, and the delivered vector where an '
         'iOS image set has only a vector). Nothing is redrawn; the Illustrator logo masters are not used (Karl, 2026-12-08).',
    sources=OrderedDict(ios='DREAMT-4718 logo delivery (TroncKit f79fe3339), 78 markets', android='Android style guide, Home tab by market (77)',
                        ios_tabs='iOS style guide, Tab Bar (8 market home-tab icons + the generic tab-home)'),
    counts=OrderedDict(markets=len(markets), android_home_tab=sum(1 for r in markets.values() if 'android_home_tab' in r),
                       ios_home_tab=sum(1 for r in markets.values() if 'ios_home_tab' in r),
                       ios_image_sets=sum(len(r['ios_sets']) for r in markets.values()),
                       main_logo_vector=len(vector_main)),
    roles=OrderedDict((f'{k[0]} ({k[1]})', v) for k, v in sorted(role_formats.items())),
    ios_generic_home_tab=generic,
    markets=markets)
json.dump(out, open(os.path.join(ROOT, 'data', 'market-artwork.json'), 'w'), indent=1)


def short(rec):
    if not rec:
        return '—'
    px = f" {rec['px'][0]}×{rec['px'][1]}" if 'px' in rec else ''
    return f"{rec['format']}{px}"


c = out['counts']
md = ['# Market home-tab marks and logos (generated)', '',
      '_Generated by `scripts/build_market_artwork.py`. Do not edit._', '',
      f"**Decision (DEC-32, Karl, 2026-12-08):** {out['rule']}", '',
      '**Where the files are:**', '',
      f"- iOS asset catalog per market, as delivered (Contents.json kept): `mng_apps_ios_ds/assets/markets/<MARKET>/` ({c['ios_image_sets']} image sets, {c['markets']} markets).",
      f"- Android home-tab mark per market: `mng_apps_android_ds/icons/home-tab/<MARKET>.png` ({c['android_home_tab']}).",
      f"- iOS home-tab icons: `mng_apps_ios_ds/icons/home-tab/` ({c['ios_home_tab']} markets have their own; the others use the generic `tab-home.png`).",
      '', f"Main logo and lettermark ship as a vector (SVG) in {c['main_logo_vector']} markets: {', '.join(vector_main)}. Everywhere else the apps ship PNG.", '',
      '## Image sets by role (iOS)', '', '| Role (format) | Image sets |', '|---|---|']
md += [f'| {k} | {v} |' for k, v in out['roles'].items()]
md += ['', '## By market', '', '| Market | Android home tab | iOS home tab | App icon | Main logo | Lettermark | Other iOS image sets |', '|---|---|---|---|---|---|---|']
for m, r in markets.items():
    def first(role):
        s = next((s for s in r['ios_sets'] if s['role'] == role), None)
        return short(s['files'][0]) if s and s['files'] else '—'
    others = ', '.join(f"{s['set']} ({short(s['files'][0]) if s['files'] else 'empty'})" for s in r['ios_sets']
                       if s['role'] not in ('app-icon', 'main-logo', 'lettermark'))
    md.append(f"| {m} | {short(r.get('android_home_tab'))} | {short(r.get('ios_home_tab')) if r.get('ios_home_tab') else 'generic tab-home'} | "
              f"{first('app-icon')} | {first('main-logo')} | {first('lettermark')} | {others or '—'} |")
open(os.path.join(ROOT, 'docs', 'MARKET-ARTWORK.md'), 'w').write('\n'.join(md) + '\n')
print(f"{c['markets']} markets: {c['ios_image_sets']} iOS image sets, {c['android_home_tab']} Android home tabs, {c['ios_home_tab']} iOS home tabs; vector main logos {c['main_logo_vector']}")
