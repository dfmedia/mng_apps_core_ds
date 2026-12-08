#!/usr/bin/env python3
"""QA (Phase 5): is each generated Figma table section still what its emitter would build from today's data?

Usage: python3 scripts/qa_figma_sections.py js core|ios|android     -> JS for figma_execute in that file: returns, per section,
                                                                        a digest of its texts and their count
       python3 scripts/qa_figma_sections.py compare core|ios|android '<json returned by the JS>'
       python3 scripts/qa_figma_sections.py strings <emitter key>     -> the expected texts of one section (to diff a mismatch)

Digest = FNV-1a (32-bit, over UTF-16 code units) of the sorted unique texts joined by U+0001. A section matches when the
texts in Figma are exactly the texts the emitter would write today. Only sections built with scripts/figma/build_table_section.js
(PAGE + T) are covered here; the others are checked by hand.
"""
import json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EMITTERS = {   # key: (file, command)
    'core:component-ownership': ('core', ['figma_component_ownership.py']),
    'core:font-exceptions-4': ('core', ['figma_font_exceptions.py', '4']),
    'core:font-exceptions-5': ('core', ['figma_font_exceptions.py', '5']),
    'core:orientation': ('core', ['figma_orientation.py']),
    'core:shell': ('core', ['figma_shipped_specs.py', 'shell']),
    'core:motion': ('core', ['figma_shipped_specs.py', 'motion']),
    'core:controls': ('core', ['figma_shipped_specs.py', 'controls']),
    **{f'core:system-{n}': ('core', ['figma_system_colors.py', str(n)]) for n in range(1, 9)},   # 7 and 8 use const C
    'core:icon-list': ('core', ['figma_icon_names.py', '0']),
    'core:ads': ('core', ['figma_guide_extras.py', 'core-ads']),
    'ios:button-3': ('ios', ['figma_button_ios_review.py', '3']),
    'ios:button-4': ('ios', ['figma_button_ios_review.py', '4']),
    'android:widget-colors': ('android', ['figma_guide_extras.py', 'android-widget']),
    'android:eedition': ('android', ['figma_guide_extras.py', 'android-eedition']),
    'android:whats-new': ('android', ['figma_guide_extras.py', 'whats-new']),
}


def emit(cmd):
    r = subprocess.run([sys.executable, os.path.join(ROOT, 'scripts', cmd[0])] + cmd[1:], cwd=ROOT, capture_output=True, text=True)
    js = r.stdout
    if 'const C = {"' in js:   # figma_system_colors.py 7|8: compact rows expanded in JS (EXPAND); same expansion here
        page = json.loads(re.search(r'const PAGE = (".*?");', js).group(1))
        C, _ = json.JSONDecoder().raw_decode(js[js.index('const C = {"') + len('const C = '):])
        rgb = lambda h: ', '.join(str(int(h[i:i + 2], 16)) for i in (1, 3, 5)) + (f", alpha {round(int(h[7:9], 16) / 255 * 100) / 100:g}" if len(h) == 9 else '')
        sw = lambda h: f'{h} · {rgb(h)}'
        def maj(m):
            if not m.startswith('#'):
                return m
            if '|' in m:
                h, role, mk = m.split('|'); return f'= {role} → {h} · {rgb(h)} ({mk} brand token)'
            return sw(m)
        rows = [{'group': r} if isinstance(r, str) else [{'t': r[0]}, maj(r[1]), sw(r[2])] for r in C['rows']]
        return page, {**C, 'rows': rows}
    if 'const T = {"' not in js:
        return None, None
    page = json.loads(re.search(r'const PAGE = (".*?");', js).group(1))
    i = js.index('const T = {"') + len('const T = ')
    T, _ = json.JSONDecoder().raw_decode(js[i:])
    return page, T


def strings(T):
    out = {T['title'], T.get('intro', '')} | {c['name'] for c in T['columns']}
    for r in T['rows']:
        if isinstance(r, dict):
            out.add(r.get('group', ''))
            continue
        for c in r:
            if isinstance(c, dict):
                if 'clone' in c:
                    continue
                for k in ('chip', 't'):
                    if c.get(k) is not None:
                        out.add(str(c[k]))
            elif c is not None:
                out.add(str(c))
    return {s for s in out if s != ''}


def fnv(ss):
    h = 0x811c9dc5
    data = '\u0001'.join(sorted(ss)).encode('utf-16-le')
    for i in range(0, len(data), 2):
        h ^= data[i] | (data[i + 1] << 8)
        h = (h * 0x01000193) & 0xffffffff
    return f'{h:08x}'


mode = sys.argv[1]
if mode == 'js':
    f = sys.argv[2]
    secs = {}
    for k, (file, cmd) in EMITTERS.items():
        if file != f:
            continue
        page, T = emit(cmd)
        if T:
            secs[k] = [page, T['name']]
    print('const SECS = ' + json.dumps(secs) + ''';
const fnv = ss => { let h = 0x811c9dc5; const s = [...new Set(ss)].filter(x => x !== '').sort().join('\\u0001');
  for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 0x01000193) >>> 0; } return h.toString(16).padStart(8, '0'); };
const out = {};
for (const [k, [pg, name]] of Object.entries(SECS)) {
  const p = figma.root.children.find(x => x.name === pg); if (!p) { out[k] = 'no page'; continue; }
  await p.loadAsync(); const s = p.children.find(x => x.name === name); if (!s) { out[k] = 'no section'; continue; }
  const t = s.findAll(x => x.type === 'TEXT').map(x => x.characters); out[k] = [fnv(t), new Set(t.filter(x => x !== '')).size];
}
return out;''')
elif mode == 'compare':
    got = json.loads(sys.argv[3])
    for k, v in got.items():
        page, T = emit(EMITTERS[k][1])
        exp = strings(T)
        if not isinstance(v, list):
            print(f'{k}: {v}')
            continue
        ok = v[0] == fnv(exp)
        print(f"{k}: {'current' if ok else 'STALE'} (Figma {v[1]} texts, today {len(exp)}) · {page} › {T['name']}")
elif mode == 'strings':
    page, T = emit(EMITTERS[sys.argv[2]][1])
    print(json.dumps(sorted(strings(T)), ensure_ascii=False))
elif mode == 'diffjs':   # JS listing, for the given emitter keys, the Figma texts today's emitter would not write and the missing ones (as hashes)
    def fnv1(s):
        h = 0x811c9dc5; d = s.encode('utf-16-le')
        for i in range(0, len(d), 2):
            h ^= d[i] | (d[i + 1] << 8); h = (h * 0x01000193) & 0xffffffff
        return f'{h:08x}'
    secs = {}
    for k in sys.argv[2].split(','):
        page, T = emit(EMITTERS[k][1]); secs[k] = [page, T['name'], sorted(fnv1(s) for s in strings(T))]
    print('const SECS = ' + json.dumps(secs) + ''';
const f1 = s => { let h = 0x811c9dc5; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 0x01000193) >>> 0; } return h.toString(16).padStart(8, '0'); };
const out = {};
for (const [k, [pg, name, hs]] of Object.entries(SECS)) { const p = figma.root.children.find(x => x.name === pg); await p.loadAsync(); const s = p.children.find(x => x.name === name);
  const t = [...new Set(s.findAll(x => x.type === 'TEXT').map(x => x.characters).filter(x => x !== ''))]; const H = new Set(hs); const have = new Set(t.map(f1));
  out[k] = {extra: t.filter(x => !H.has(f1(x))).map(x => x.slice(0, 200)), missing: hs.filter(h => !have.has(h))}; }
return out;''')
elif mode == 'missing':   # map missing hashes back to the expected texts: missing <key> <hash,hash,...>
    def fnv1(s):
        h = 0x811c9dc5; d = s.encode('utf-16-le')
        for i in range(0, len(d), 2):
            h ^= d[i] | (d[i + 1] << 8); h = (h * 0x01000193) & 0xffffffff
        return f'{h:08x}'
    page, T = emit(EMITTERS[sys.argv[2]][1]); m = {fnv1(s): s for s in strings(T)}
    for h in sys.argv[3].split(','):
        print(m.get(h, h)[:300])
