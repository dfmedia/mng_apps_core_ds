"""Prints the JS for the component sections finished on 2026-12-07 (scripts/figma/build_component_sections.js).
Usage: python3 scripts/figma_component_builds.py ios-buttons|ios-controls|ios-shell|android-controls|android-whats-new|android-widget  (comma-separated for several in one call)
Paste the output into figma_execute with fileKey = the iOS (uNxwBNoP4ODDUFGByi73mZ) or Android (FGUeuRYhGudxo0VQdToZT9) file.
Values come from tokens/ (DTCG) and data/source/ (Apps team answers, shipped PNGs); nothing is typed by hand.
"""
import json, sys, base64, glob

def flat(paths):
    out = {}
    def walk(o, p=''):
        if isinstance(o, dict):
            if '$value' in o: out[p] = o['$value']; return
            for k, v in o.items():
                if not k.startswith('$'): walk(v, p + '.' + k if p else k)
    for f in paths: walk(json.load(open(f)))
    return out

T = flat(glob.glob('tokens/*/*.tokens.json'))
n = lambda k: float(str(T[k]).replace('px', ''))
c = lambda k: T[k]
A19 = json.load(open('data/source/apps-team-answers/2026-11-19-DREAMT-4719-android.json'))
ST = json.load(open('data/system-color-comparison.json'))
CORE_LIB = {'navbar': 'bac8e2422fb811d41b029194f2f101d6fea306a0', 'navtext': '8235f63355882f770c26b8d73d8bfa46c928c54b',
            'action': '60121a98828fd46052a9fc1c2d219b2b2cbee96f'}   # Core Brand theme variable keys (MNG Apps Core Design System)
b64 = lambda f: base64.b64encode(open(f, 'rb').read()).decode()

I = 'component.ios.'; A = 'component.android.'
DATA = {
 'lib': CORE_LIB,
 'ios': {'modalH': n(I + 'modal-button.height'), 'modalR': n(I + 'modal-button.radius'), 'modalBorder': n(I + 'modal-button.border-width'),
         'nlH': n(I + 'newsletters-button.height'), 'nlR': n(I + 'newsletters-button.radius'), 'nlBorder': n(I + 'newsletters-button.border-width'),
         'nlIcon': n(I + 'newsletters-button.icon'), 'nlGap': n(I + 'newsletters-button.icon-gap'),
         'pushH': n(I + 'permission-prompt.height'), 'pushR': n(I + 'permission-prompt.radius'),
         'yesLabel': c('color.ios-control.permission-prompt.yes-label'), 'noLabel': c('color.ios-control.permission-prompt.no-label'),
         'segBand': n(I + 'segmented-control.band-height'), 'segSelected': c('color.ios-control.segmented.selected'), 'segTrack': c('color.ios-control.segmented.track'),
         'hudR': n(I + 'loading-indicator.radius'), 'hudBg': c('color.ios-system.progress-hud-background'), 'hudFg': c('color.ios-system.progress-hud-foreground'),
         'hdrH': n(I + 'section-header-band.height'), 'hdrInset': n(I + 'section-header-band.inset')},
 'android': {'segR': n(A + 'segmented-control.radius'), 'segTrack': c('color.android-control.segmented.track'), 'segSelected': c('color.android-control.segmented.selected'),
             'segSelLabel': c('color.android-control.segmented.selected-label'), 'segLabel': c('color.android-control.segmented.label'),
             'spin': n(A + 'loading.section-front-spinner'), 'bar': n(A + 'loading.top-bar-progress'),
             'cSF': c('color.android-control.loading.section-front'), 'cPW': c('color.android-control.loading.paywall'),
             'cWB': c('color.android-control.loading.web-view-bar'), 'cWT': c('color.android-control.loading.web-view-track'),
             'cBarStart': c('color.android-control.loading.top-bar-start'), 'cBarEnd': c('color.android-control.loading.top-bar-end'),
             'wnR': n(A + 'whats-new-continue.radius'), 'wnPad': n(A + 'whats-new-continue.padding'), 'wnFill': c('color.android-system.whats-new-button-color'),
             'wnPhone': A19['whats_new']['label_sizes']['phone'], 'wnLand': A19['whats_new']['label_sizes']['landscape'], 'wnTab': A19['whats_new']['label_sizes']['tablet'],
             'wMinW': n(A + 'widget.min-width'), 'wMinH': n(A + 'widget.min-height'), 'wR': n(A + 'widget.radius'), 'wPad': n(A + 'widget.padding'),
             'wLogoW': n(A + 'widget.logo-width'), 'wLogoH': n(A + 'widget.logo-height'), 'wThumb': n(A + 'widget.thumbnail-width'), 'wThumbR': n(A + 'widget.thumbnail-radius'),
             'wDiv1': n(A + 'widget.divider1'), 'wDiv2Gap': n(A + 'widget.divider2-gap'),
             'wColors': [[f'widget-{k}', c(f'color.android-system.widget-{k}'), c(f'color.android-system.widget-night.{k}')] for k in ('bg', 'text-main', 'divider1', 'divider2')]},
 'img': {'apple': b64('data/source/ios-assets/sign-in/AppleIcon.png'), 'google': b64('data/source/ios-assets/sign-in/GoogleIcon.png')},
}
builds = sys.argv[1].split(',')
plat = {b.split('-')[0] for b in builds}; assert len(plat) == 1, 'one file per call'
if 'ios-buttons' not in builds: DATA.pop('img', None)
DATA.pop('android' if 'ios' in plat else 'ios')
src = open('scripts/figma/build_component_sections.js').read()
head, rest = src.split("\nB['", 1)
blocks = ["B['" + b for b in rest.split("\nB['")]
tail = blocks[-1][blocks[-1].index('\nconst out = '):]
blocks[-1] = blocks[-1][:blocks[-1].index('\nconst out = ')]
keep = [b for b in blocks if any(b.startswith(f"B['{x}']") for x in builds)]
assert len(keep) == len(builds), f'unknown build in {builds}'
tail = """
const res = [];
for (const b of BUILDS) { BUILD = b; const out = await B[b](); res.push({ built: b, section: out.name, id: out.id, size: [Math.round(out.width), Math.round(out.height)] }); }
return res;"""
js = head + '\n' + '\n'.join(keep) + tail
js = '\n'.join(l for l in js.split('\n') if not l.strip().startswith('//'))
print(f'const DATA = {json.dumps(DATA, separators=(",", ":"))};\nconst BUILDS = {json.dumps(builds)};\nlet BUILD = BUILDS[0];\n' + js)
