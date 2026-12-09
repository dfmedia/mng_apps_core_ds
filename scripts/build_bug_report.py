"""Bug report for the Apps team: production problems the design-system work found, per app, with evidence and a suggested fix.
Usage: python3 scripts/build_bug_report.py   (after the token and comparison scripts)
Reads:  data/source/markets.json (iOS f79fe3339), data/source/android-markets.json (1cfb069a6), data/palette-analysis.json,
        data/button-spec.json, data/shell-colors.json, data/source/apps-team-answers/*.json
Writes: docs/BUG-REPORT.md (written for the Apps team: no internal file paths in the rows; our IDs only in the last column)
Every number is computed here from the data; the wording of each bug is hand-written below.
"""
import re
import json

def load(fn):
    d = json.load(open(fn)); T = {t: i for i, t in enumerate(d['tokens'])}
    return {m['code']: {k: (m['values'][i] or '') for k, i in T.items()} for m in d['markets']}
I, A = load('data/source/markets.json'), load('data/source/android-markets.json')
PA = {m['code']: m for m in json.load(open('data/palette-analysis.json'))['markets']}
BS = json.load(open('data/button-spec.json'))
SH = json.load(open('data/shell-colors.json'))
ANS_I = json.load(open('data/source/apps-team-answers/2026-11-19-DREAMT-4718-ios.json'))
h6 = lambda v: ('#' + v.lstrip('#')[-6:]).lower() if v else None
def lum(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
def ratio(a, b):
    x, y = lum(a), lum(b); return round((max(x, y) + 0.05) / (min(x, y) + 0.05), 2)
fails = lambda cid: sorted(c for c in PA if not next(x for x in PA[c]['checks'] if x['id'] == cid)['pass'])
lst = lambda xs: ', '.join(xs)

# ---- computed evidence
white_nav = sorted(c for c in I if h6(I[c]['navigationBarBackgroundColor']) == '#ffffff')
alert_ff = fails('alert')
tivdb_alert_text = h6(I['TIVDB']['breakingNewsBannerTextColor'])
spin = ANS_I['loading']['spinner']
spin_all = {**{c: spin['majority'] for c in I}, **spin['exceptions']}
spin_low = sorted((c, v, ratio(v.lower(), '#ffffff')) for c, v in spin['exceptions'].items() if ratio(v.lower(), '#ffffff') < 3)
alink = {c: h6(A[c]['link']) for c in A}   # DEC-24: the link is drawn in the color resource link (Apps team, 2026-11-23)
alink_low = sorted(c for c, v in alink.items() if ratio(v, '#ffffff') < 4.5)
alink_invisible = []
label_fail = BS['summary']['label_fail']; ios_link_fail = BS['summary']['ios_link_fail']
SAVA = json.load(open('data/source/android-markets.json')); _bi = SAVA['tokens'].index('btn_blue')
SAVF = sorted(((m['code'], h6(m['values'][_bi]), ratio(h6(m['values'][_bi]), '#ffffff')) for m in SAVA['markets'] if ratio(h6(m['values'][_bi]), '#ffffff') < 4.5), key=lambda x: x[2])
tsar15 = next(e['android15'] for e in SH['role_exceptions'] if e['code'] == 'tsar' and e.get('android15'))

S, M, L_ = 'High', 'Medium', 'Low'

# ---- brand color changes per market (DSC log combined into this report, Karl 2026-12-08): every role where an app ships
# something other than the design-system value. Breaking-news red is its own item (DSC-15, DSC-19).
RES = json.load(open('data/brand-color-resolution.json'))
ROLE = {'navbar': 'nav bar', 'action': 'button', 'tabactive': 'selected tab', 'tabinactive': 'unselected tab',
        'tabbar': 'tab bar', 'navtext': 'nav bar text'}
WHY = {'sheet': 'migration sheet', 'sheet+drift': 'migration sheet; iOS rounding', 'web-close': 'web theme color',
       'ios-default': 'iOS value', 'ios-close': 'iOS value', 'invisible-merge': 'source hex, invisible change',
       'follows-navbar': None}
CHG = {'ios': {}, 'android': {}}   # platform -> market -> [(role, ships, value, evidence)]
for m in RES['markets']:
    for role, r in m['roles'].items():
        if role not in ROLE or not r['value']:
            continue
        for p in ('ios', 'android'):
            if r.get(p) and r[p] != r['value']:
                CHG[p].setdefault(m['code'], []).append((role, r[p], r['value'], r['evidence']))
def chg_text(rows, platform='ios'):
    """'nav bar, button and tab bar #0070b8 → #4351af (migration sheet)'; the tab bar takes the nav bar's reason."""
    nav_ev = next((e for ro, a, b, e in rows if ro == 'navbar'), None)
    g = {}
    for ro, a, b, e in rows:
        e = nav_ev if e == 'follows-navbar' and nav_ev else e
        g.setdefault((a, b, e), []).append(ROLE[ro])
    out = []
    for (a, b, e), roles in g.items():
        rs = roles[0] if len(roles) == 1 else ', '.join(roles[:-1]) + ' and ' + roles[-1]
        why = 'migration sheet' if (e == 'sheet+drift' and platform == 'android') else WHY.get(e)   # the rounding is iOS's
        out.append(f"{rs} {a} → {b}" + (f" ({why})" if why else ''))
    return '; '.join(out)
by_ev = lambda p, evs: sorted(c for c, rows in CHG[p].items() if any(e in evs for _, _, _, e in rows))
I_SHEET, I_DRIFT = by_ev('ios', {'sheet'}), by_ev('ios', {'sheet+drift'})
A_SHEET = by_ev('android', {'sheet', 'sheet+drift'})
A_IOS = by_ev('android', {'ios-default', 'ios-close'})
WEB_I, WEB_A = by_ev('ios', {'web-close'}), by_ev('android', {'web-close'})
MERGE = sorted(set(by_ev('ios', {'invisible-merge'})) | set(by_ev('android', {'invisible-merge'})))
SEE = 'Every change, per market: section "Brand color changes by market" below.'
NOTI = json.load(open('data/source/android-notification-icons.json'))['facts']
MA = json.load(open('data/market-artwork.json'))['markets']   # DEC-32
NO_LOGO = sorted(m for m, r in MA.items() if not any(x['role'] in ('main-logo', 'lettermark') for x in r['ios_sets']))
NM = json.load(open('data/notification-icons.json'))['markets']   # DEC-31 alpha measurements
NOTI_TILE = [r['market'] for r in NM if r['shows_as'] == 'tile']; NOTI_TINT = [r['market'] for r in NM if r['shows_as'] == 'tinted']
BUGS = {'iOS': [
  (M, f'No main logo or lettermark in {len(NO_LOGO)} markets', f"{lst(NO_LOGO)} have no Main logo and no Lettermark image set in their asset catalog (every other market has both). They ship only the app icon, the paywall meter logo and black / white logos, so wherever the app shows the main logo or lettermark these markets have nothing to show.",
   'iOS logo delivery (DREAMT-4718, TroncKit f79fe3339), all 78 markets checked (docs/MARKET-ARTWORK.md).', 'Add Main logo and Lettermark image sets for these markets, like the others (vector where one exists).', 'DEC-32'),
  (S, 'Manage App Subscription button is white on white', f"In the {len(white_nav)} markets with a white nav bar ({lst(white_nav)}) the button is filled with the nav bar color and has white text, so it can't be read.",
   'Apps team answer (code, not checked on a device).', 'Use a fill that gives white text 4.5:1 in every market (for example the market action color), or dark text on white.', 'DSC-34'),
  (M, 'Breaking-news banner text fails contrast', f"White on #ff0000 is {ratio('#ffffff', '#ff0000')}:1 (needs 4.5:1) in {len(alert_ff)} markets. Android uses #cf000e ({ratio('#ffffff', '#cf000e')}:1).",
   'Export (breakingNewsBannerBackgroundColor).', 'Use #cf000e, like Android.', 'DSC-15'),
  (L_, 'TIVDB breaking-news text is black', f"Black text ({tivdb_alert_text}) passes on today's #ff0000 ({ratio(tivdb_alert_text or '#000000', '#ff0000')}:1) but fails on #cf000e ({ratio(tivdb_alert_text or '#000000', '#cf000e')}:1), so it breaks when the red is fixed (item above).",
   'Export (breakingNewsBannerTextColor).', 'White text, like every other market, together with the red fix.', 'DSC-19'),
  (M, 'Loading spinner hard to see in some markets', 'The spinner sits on a white card. ' + '; '.join(f'{c} {v} is {r}:1' for c, v, r in spin_low) + ' (graphics need 3:1).',
   'Apps team answer (spinner colors, corrected list).', 'Use a darker spinner color in these markets (or the default #004E87).', ''),
  (M, 'Blank logo on the Manage Subscription screen', 'The 100 pt logo at the top of the Manage Subscription modal (ManageSubscriptionIcon) has no image file, so the area is empty in every market.',
   'Apps team answer.', 'Add the market logo, or remove the empty space.', 'ICON-04'),
  (M, 'Paywall Log In link fails contrast', f"The link color (paywallLinkColor) is under 4.5:1 on the white paywall in {len(ios_link_fail)} markets: {lst(ios_link_fail)}.",
   'Export.', 'Darken the link color in those markets.', 'CLR-04'),
  (L_, f'Brand colors that differ from the migration sheet in {len(I_SHEET)} markets', '; '.join(f"{c}: {chg_text([x for x in CHG['ios'][c] if x[3] in ('sheet', 'follows-navbar')])}" for c in I_SHEET) + '. TLR carries Lowell Sun red and TUDJ Vacaville blue (the next market alphabetically). Android and the migration sheet agree on the right value.',
   'Export vs Android and the migration sheet.', 'Set the right brand color in those markets.', 'DSC-02, DSC-03, DSC-04, DSC-06'),
  (L_, f'Brand colors off by one in a color channel in {len(I_DRIFT)} markets', f"TroncKit stores each channel as a 2-decimal fraction, so many colors come back 1 off (for example #22 becomes #21): {lst(I_DRIFT)}. Invisible, but the values no longer match the brand. {SEE}",
   'Export vs Android and the migration sheet.', 'Store colors as hex.', 'DSC-01'),
  (L_, 'Checkbox and Continue button are pre-colored images', 'The Your News checkbox ships 8 per-market image sets and the Continue button 10 pre-colored PNG copies. Android tints one drawn control for each, so every iOS color change means new images.',
   'iOS style guide and export; Android export.', 'Draw both and tint them with the market color tokens, like Android (Continue can then use the Primary button).', 'DSC-23, DSC-24'),
  (L_, '"Chevron - Up" image points right', 'The General image set ships "Chevron - Up" drawn pointing right, not up. Expand / collapse also draw Font Awesome chevrons.',
   'iOS style guide (General image set; Font Awesome list).', 'Use SF Symbols chevron.up / chevron.down (Regular) for expand / collapse and delete the image and the Font Awesome chevrons.', 'DSC-36'),
  (L_, 'Unused GIF badge image named as a play button', 'PostKit ships gif-play.png, a "GIF" label on a blue square, though its name says play. Nothing shows it: its only layout (WPDownloadableItemAnimatedVideoView.xib) belongs to an animated-video article embed that has been switched off since April 2025 (DREAMT-3695b). GIFs in articles use the normal image view.',
   'Apps team answer (DREAMT-4753, 2026-12-08).', 'Delete both copies (TroncKit/Resources/Assets.xcassets/PostKit/ and PostKit/Core/Render/PostKit.xcassets/) and the unused layout.', 'DEC-35'),
  (L_, 'Unused code and assets', 'UIImage(systemName: "saved") in updateTabBasedOnIsPagesuite() (never called; "saved" is not an SF Symbol); the tab-newspaper image set (only referenced by an unused property); the embed-3d image (both PostKit copies) and WPDownloadableItem3DModelView.xib, left over from a 3D-model embed whose code was deleted in December 2019; and the old eNewspaper reader\'s first-launch tutorial overlay (deleted in December 2023 with the move to PageSuite): its layout files, menu-line and overlay-close in TroncKit, and the ENewspaper/Overlay image set (circle, expand, expand-line, left-line, menu-line, overlay-menu, right-line, tap-articles-to-read, zoom-in-out) in the CT, NYDN, SS, BS, MC, OS, VP, DP and HC catalogs.',
   'Apps team answers (embed-3d and the overlay: DREAMT-4753 and the iOS style guide, 2026-12-08).', 'Remove them.', 'DEC-35'),
], 'Android': [
  (M, 'Paywall Log In link fails contrast', f"The link (color resource link) is under 4.5:1 on the white paywall in {len(alink_low)} of {len(alink)} markets: #56A1DD ({ratio('#56a1dd', '#ffffff')}:1) in most, NYDN #4591E0 ({ratio('#4591e0', '#ffffff')}:1). DP, VP (#004E87) and MC (#000000) pass.",
   'Export and Apps team answer (PaywallManagerImpl.java:165).', 'Darken link (or use the market action color where it passes).', 'CLR-04'),
  (M, 'Savings label text fails contrast', (lambda f: f"The `<n>% savings` text (btn_blue, Roboto Bold 14sp) is under 4.5:1 on its white pill in {len(f)} markets: " + ', '.join(f"{c} {h.upper()} {r}:1" for c, h, r in f) + '.')(SAVF),
   'Export (btn_blue) and Apps team answer (5.6).', 'Darken btn_blue in those markets, or use black text on the white pill.', 'CLR-10'),
  (L_, 'Color keys that no code uses', 'Paywall_LoginButton_Text (white in OS and SS, #F5F5F5 in TSAR) and Settings_Background (#333333 in about 70 markets) are set per market but never drawn. They make the market palettes look wrong (white link, dark Settings).',
   'Apps team answers (5.11, 3.3).', 'Remove them from the flavors, or mark them unused.', ''),
  (M, 'TSAR status bar icons invisible on Android 15+', f"The status bar is {tsar15['statusbar'].upper()} with white icons: {tsar15['contrast']}:1.",
   'Confirmed in production (Apps team).', 'Use dark icons when the bar is light, not only when it is exactly #FFFFFF.', 'CLR-09'),
  (M, 'Article text size is not remembered, and the Settings entry does nothing', 'The chosen size is not re-applied after a cold start (FontSizeManager.init() is never called), and the Settings text-size entry is in no preference XML and has an empty handler. Steps are raw px, so they shrink on denser screens.',
   'Android style guide and Apps team answer.', 'Call FontSizeManager.init() at start-up; wire or remove the Settings entry; scale in sp or a percentage.', 'TYPE-07'),
  (L_, 'NYDN font file name typo', 'StreamModule_Font_Time_And_Blurb points to OpenSansCondensed-Bold.ttff (double f), so the time / blurb line falls back to Roboto.',
   'Apps team answer.', 'Rename to OpenSansCondensed-Bold.ttf. (MC also has two unused strings pointing to OpenSans-Semibold.ttf; delete them.)', 'TYPE-06'),
  (L_, f'Brand colors that differ from iOS and the migration sheet in {len(A_SHEET)} markets', '; '.join(f"{c}: {chg_text([x for x in CHG['android'][c] if x[3] in ('sheet', 'sheet+drift')], 'android')}" for c in A_SHEET) + '. MC\'s button is Hartford\'s blue.',
   'Export vs iOS and the migration sheet.', 'Set the right brand color in those markets.', 'DSC-05, DSC-07, DSC-08'),
  (L_, f'Brand colors that differ from iOS in {len(A_IOS)} markets', f"Where the migration sheet and the web themes give no value, the design system uses the iOS color (template blue, SCNG orange, black or white bars, tab and bar text colors): {lst(A_IOS)}. BS is decommissioned (Nov 1, 2026) and may need no change. {SEE}",
   'Export vs iOS; no other source (design-system decision, iOS as default).', 'Use the iOS color in those markets.', 'DSC-09, DSC-10, DSC-11, DSC-12, DSC-13, DSC-14, DSC-16, DSC-17'),
  (L_, 'Sections menu section name is black', 'The section name in the Sections menu (SectionsMenu_Text) is #000000 in all markets; iOS draws the same text #333333, the color of most iOS list text.',
   'Both exports (sectionListCellTitleColor / SectionsMenu_Text).', 'Use #333333.', 'DSC-32'),
  (S, 'Notification icon is a white square in 5 markets', f"{lst(NOTI['fullColorOpaque']['markets'])} ship a full-color, fully opaque notification_icon PNG. Android draws the status-bar and notification-header icon from the alpha channel only, so the mark shows as a solid white square.",
   'Android style guide (Notification icon by market, 2026-12-07; Apps team, DREAMT-4753).', 'Ship a white-on-transparent mark for these markets (vector drawable), like the other markets.', 'DREAMT-4753'),
  (S, 'SDUT has no notification icon', 'SDUT has no notification_icon, so pushes fall back to the full-color launcher icon (@mipmap/ic_launcher), which shows as a solid white shape in the status bar.',
   'Android style guide (Notification icon by market, 2026-12-07; Apps team, DREAMT-4753).', 'Add a white-on-transparent SDUT notification icon (vector drawable).', 'DREAMT-4753'),
  (M, f'Notification icon is a white tile in {len(NOTI_TILE)} markets', f"{lst(NOTI_TILE)} ship the mark as dark letters on an opaque tile. Android draws the icon from the alpha channel only, so it shows as a white square with the letters cut out, not as the mark.",
   'Android style guide PNGs, alpha measured (docs/NOTIFICATION-ICONS.md, DEC-31).', 'Ship the letters themselves, white on transparent (vector drawable), with no tile behind them.', 'DEC-31'),
  (M, f'Notification icon has a tinted background in {len(NOTI_TINT)} markets', f"{lst(NOTI_TINT)} ship a photo or gradient behind the mark in which every pixel is partly transparent. Android draws the icon from the alpha channel, so the whole square shows as grey haze around the mark (in TFMT and TJA the ducks and wind turbines show).",
   'Android style guide PNGs, alpha measured (docs/NOTIFICATION-ICONS.md, DEC-31).', 'Remove the background: ship the mark alone, white on transparent (vector drawable).', 'DEC-31'),
], 'Both apps': [
  (L_, 'Icons are raster images from several sources', 'iOS mixes Font Awesome glyphs, PNG image sets (many copied once per market in a different color) and a few SF Symbols; Android mixes PNGs (copied per market) with a few vector drawables. Neither app has vector masters, so icons blur at some sizes and every color change means new images.',
   'Both style guides (icon inventory: docs/ICON-SOURCES.md).', 'Use the design system icons: SF Symbols on iOS and Material Symbols on Android under the shared names (docs/ICON-REPLACEMENTS.md), Karl\'s vectors for the custom ones, tinted with the color tokens. Remove Font Awesome and the per-market PNG copies.', 'DEC-26, DEC-29'),
  (L_, 'Brand colors to change to the web theme color', f"Where a market's web theme color is close to what ships, it becomes the brand color so app and web match: {len(WEB_I)} markets on iOS, {len(WEB_A)} on Android ({lst(sorted(set(WEB_I) | set(WEB_A)))}). In {" and ".join(MERGE)} a color that is invisibly different from the confirmed hex takes that hex. {SEE}",
   'Exports vs the web themes (Cluster Audit).', 'Set those colors in both apps.', 'DSC-18, DEC-37'),
  (L_, 'Sections menu divider differs', 'iOS sets no divider color (the UIKit default separator); Android uses #f1f1f1.',
   'Both exports (sectionListSectionSeparatorColor / SectionMenu_Item_Divider).', 'Use one divider color on both apps.', 'DSC-33'),
  (L_, 'Primary button built differently on each app', 'Same paywall button: iOS 45 pt tall, radius 8, 0.7 pt border, Open Sans Bold 14; Android 60 dp tall, square corners, Roboto Medium 14sp.',
   'Both exports; Apps team answers.', 'One height, corner radius and label style on both apps (design-system Button spec).', 'DSC-20, BTN-01, BTN-02'),
  (M, 'White text on the primary button fails contrast', f"White on the market action color is under 4.5:1 in {len(label_fail)} markets: {lst(label_fail)}.",
   'Export (both apps ship white on action).', 'Darken action in those markets (suggested values in the design system), or use black text.', 'CLR-04'),
  (M, 'Nav bar title, selected tab and section header fail contrast in some iOS markets', f"Nav title under 4.5:1 in {len(fails('nav'))} ({lst(fails('nav'))}); selected tab under 3:1 in {len(fails('tab'))}; header text under 4.5:1 in {len(fails('header'))}.",
   'Export (iOS values; Android mostly the same colors).', 'Darken those market colors.', 'CLR-02, CLR-03, CLR-05'),
]}
# Style guides: both errors we found (savings label text, log-in link) are corrected in the Android guide (Apps team, 2026-11-23 and 2026-11-24).

# Improvements a bug item covers though its ref column names something else.
COVERED_BY_TITLE = {'ICON-03': 'Unused code and assets', 'ICON-01': 'Icons are raster images from several sources',
                    'ICON-02': 'Icons are raster images from several sources'}

# ADA (accessibility) items go first in every section (Karl, 2026-12-08): contrast failures, marks or text that can't be seen,
# and text size that can't be changed (WCAG 2.1 AA 1.4.3, 1.4.11, 1.4.4).
ADA_WORDS = ('contrast', 'white on white', 'hard to see', 'invisible', 'text size', 'breaking-news text is black')
is_ada = lambda b: any(w in b[1].lower() for w in ADA_WORDS)

L = ['# Bug report: what the design-system work found in the apps', '',
     'Generated by `scripts/build_bug_report.py` from the app exports (iOS TroncKit `f79fe3339`, Android android-tribpub `1cfb069a6`), the Apps team answers (DREAMT-4718, DREAMT-4719) and the Android screenshots. Do not edit by hand.', '',
     'A Google Doc copy (snapshot, ADA items first) is linked at the top of the three design-system Figma files: https://docs.google.com/document/d/1Pl-U1vZNHfCaq6mc-qQ9DHUowqq86FEeT13ix_FmSf8/edit . It is not sent to the Apps team. This file stays the source; refresh the doc from it when items change.', '',
     'Written for the Apps team. Each row is something that ships today and looks wrong: what it is, which markets, how we know, and a suggested fix. '
     'Contrast targets: text 4.5:1, icons and large text 3:1 (WCAG AA). The design system documents these values as shipped and does not change the apps; open questions stay in docs/MISSING-ASSETS.md.', '',
     f"**Summary:** {sum(len(v) for v in BUGS.values())} items: " + ', '.join(f"{k} {len(v)}" for k, v in BUGS.items()) + '. '
     + f"{sum(1 for v in BUGS.values() for b in v if is_ada(b))} ADA, "
     + ', '.join(f"{sum(1 for v in BUGS.values() for b in v if b[0] == s and not is_ada(b))} {s.lower()}" for s in (S, M, L_)) + '.', '',
     'Priority: **ADA** = an accessibility failure (WCAG 2.1 AA: contrast, text that can\'t be seen, text size that can\'t be changed); fix these first (Karl, 2026-12-08) · '
     '**High** = can\'t be read or used · **Medium** = misbehaves · **Low** = data or naming, no visible harm.', '']
where = {}   # improvement ID -> the bug item that already covers it, e.g. 'Android 2'
for app, bugs in BUGS.items():
    bugs = sorted(bugs, key=lambda b: (0 if is_ada(b) else 1, (S, M, L_).index(b[0])))
    L += [f'## {app}', '', '| # | Priority | Bug | Details | Evidence | Suggested fix | Our ref |', '|---|---|---|---|---|---|---|']
    n = 0
    for b in bugs:
        pr, title, det, ev, fix, ref = b
        n += 1; L.append(f"| {n} | {'ADA' if is_ada(b) else pr} | {title} | {det} | {ev} | {fix} | {ref or '—'} |")
        for r in re.findall(r'[A-Z]+-\d+', ref or ''):
            where.setdefault(r, []).append(f'{app} {n}')
        for r, t in COVERED_BY_TITLE.items():
            if title == t:
                where.setdefault(r, []).append(f'{app} {n}')
    L.append('')

# Brand color changes by market: the full list behind the brand color items above (one row per market with a change).
L += ['## Brand color changes by market', '',
      'Every brand color an app ships that differs from the design-system value (docs/BRAND-COLORS.md), with the reason in brackets. '
      'The tab bar uses the nav bar color, so it changes with it. Breaking-news red is the separate iOS item above.', '',
      '| # | Market | iOS | Android |', '|---|---|---|---|']
for i, c in enumerate(sorted(set(CHG['ios']) | set(CHG['android'])), 1):
    L.append(f"| {i} | {c} | {chg_text(CHG['ios'].get(c, [])) or '—'} | {chg_text(CHG['android'].get(c, []), 'android') or '—'} |")
L.append('')

# Proposed improvements (Karl, 2026-12-08): every PROPOSED row of docs/IMPROVEMENTS.md, so the Apps team sees them beside
# the bugs. Not bugs: changes we suggest. Full reasoning per item stays in docs/IMPROVEMENTS.md.
imp = []
for line in open('docs/IMPROVEMENTS.md'):
    c = [x.strip() for x in line.strip().strip('|').split('|')]
    if len(c) == 5 and re.match(r'^[A-Z]+-\d+$', c[0]) and c[4].startswith('PROPOSED'):
        imp.append(c)
L += ['## Proposed improvements', '',
      f'{len(imp)} changes we suggest to the apps (not bugs: what ships works). Each is explained in full in docs/IMPROVEMENTS.md under its ID. '
      '"In the bug list" points to the bug item that already asks for the same fix.', '',
      '| # | Ref | Area | Improvement | Impact | Status | In the bug list |', '|---|---|---|---|---|---|---|']
for i, (rid, area, text, impact, status) in enumerate(imp, 1):
    L.append(f"| {i} | {rid} | {area} | {text} | {impact} | {status} | {', '.join(where.get(rid, [])) or '—'} |")
L.append('')
open('docs/BUG-REPORT.md', 'w').write('\n'.join(L) + '\n')
print(f"{sum(len(v) for v in BUGS.values())} bugs; white nav {len(white_nav)}, alert {len(alert_ff)}, android link low {len(alink_low)}, spinner low {spin_low}")
