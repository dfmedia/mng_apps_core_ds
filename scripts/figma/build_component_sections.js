// Component sections finished 2026-12-07 (backlog items that were partly built).
// Run through scripts/figma_component_builds.py, which prepends `const DATA = {...}` and `const BUILD = '<name>'`.
// Every number comes from DATA (tokens/*.json and data/source answers), and every size or color is bound to a variable.
// Idempotent: each section is tagged with pluginData built=<BUILD>; a re-run removes that section and rebuilds it.

const TAG = 'built';
const INK = { r: 0.102, g: 0.102, b: 0.102 }, BODY = { r: 0.2, g: 0.2, b: 0.2 }, MUTED = { r: 0.333, g: 0.333, b: 0.333 };
const hex = h => { h = h.replace('#', ''); return { r: parseInt(h.slice(0, 2), 16) / 255, g: parseInt(h.slice(2, 4), 16) / 255, b: parseInt(h.slice(4, 6), 16) / 255 }; };
const fontCache = new Set();
async function font(family, style) { const k = family + '|' + style; if (!fontCache.has(k)) { await figma.loadFontAsync({ family, style }); fontCache.add(k); } return { family, style }; }

async function page(name) { await figma.loadAllPagesAsync(); let p = figma.root.children.find(x => x.name === name); if (!p) { p = figma.createPage(); p.name = name; } await figma.setCurrentPageAsync(p); return p; }

async function section(pg, name, width) {
  for (const n of pg.children.filter(n => n.getPluginData(TAG) === BUILD + ':' + name)) n.remove();
  const y = pg.children.reduce((m, n) => Math.max(m, n.y + n.height), 0) + (pg.children.length ? 80 : 0);
  const f = figma.createFrame(); pg.appendChild(f);
  f.name = name; f.setPluginData(TAG, BUILD + ':' + name); f.x = 0; f.y = y;
  f.layoutMode = 'VERTICAL'; f.primaryAxisSizingMode = 'AUTO'; f.counterAxisSizingMode = 'FIXED'; f.resize(width, 100);
  f.paddingTop = f.paddingBottom = f.paddingLeft = f.paddingRight = 64; f.itemSpacing = 16; f.fills = [{ type: 'SOLID', color: { r: 1, g: 1, b: 1 } }];
  await text(f, name, 'Open Sans', 'Bold', 32, INK, { lineHeight: 44 });
  const ref = pg.children.find(n => n !== f && n.explicitVariableModes && Object.keys(n.explicitVariableModes).length);   // preview the same market as the page's other sections
  if (ref) for (const [cid, mid] of Object.entries(ref.explicitVariableModes)) { try { f.setExplicitVariableModeForCollection(await figma.variables.getVariableCollectionByIdAsync(cid), mid); } catch (e) {} }
  return f;
}
async function text(parent, chars, family, style, size, color, o = {}) {
  const t = figma.createText(); t.fontName = await font(family, style); t.fontSize = size; t.characters = chars;
  t.fills = [{ type: 'SOLID', color }]; if (o.lineHeight) t.lineHeight = { value: o.lineHeight, unit: 'PIXELS' };
  if (o.underline) t.textDecoration = 'UNDERLINE'; if (o.upper) t.textCase = 'UPPER';
  if (o.name) t.name = o.name; parent.appendChild(t);
  if (o.width) { t.textAutoResize = 'HEIGHT'; t.resize(o.width, t.height); }
  return t;
}
const desc = (sec, s) => text(sec, s, 'Open Sans', 'Regular', 14, BODY, { width: sec.width - 128, lineHeight: 20 });
const caption = (parent, s) => text(parent, s, 'Open Sans', 'Bold', 12, INK);
function row(parent, name, gap = 32, vertical = false) {
  const r = figma.createFrame(); r.name = name; r.layoutMode = vertical ? 'VERTICAL' : 'HORIZONTAL'; r.itemSpacing = gap;
  r.primaryAxisSizingMode = 'AUTO'; r.counterAxisSizingMode = 'AUTO'; r.fills = []; r.counterAxisAlignItems = vertical ? 'MIN' : 'CENTER'; parent.appendChild(r); return r;
}
async function block(parent, cap) { const b = row(parent, 'Block · ' + cap.split(' · ')[0], 10, true); await caption(b, cap); return b; }

// ---- variables
async function local(coll, name, value, type = 'FLOAT') {
  let c = (await figma.variables.getLocalVariableCollectionsAsync()).find(x => x.name === coll);
  if (!c) c = figma.variables.createVariableCollection(coll);
  let v = null; for (const id of c.variableIds) { const x = await figma.variables.getVariableByIdAsync(id); if (x.name === name) v = x; }
  if (!v) v = figma.variables.createVariable(name, c, type);
  v.setValueForMode(c.modes[0].modeId, type === 'COLOR' ? hex(value) : value);
  return v;
}
let LIBVARS = null;   // Core library variables already used in this file, by key (importVariableByKeyAsync can stall: CLAUDE.md)
async function lib(key) {
  if (!LIBVARS) { LIBVARS = {}; for (const p of figma.root.children) { await p.loadAsync(); p.findAll(n => { const bv = n.boundVariables || {}; for (const k in bv) for (const x of [].concat(bv[k])) if (x && x.id && x.id.includes('/')) LIBVARS[x.id.split(':')[1].split('/')[0]] = x.id; if ('fills' in n && Array.isArray(n.fills)) for (const f of n.fills) if (f.boundVariables && f.boundVariables.color) LIBVARS[f.boundVariables.color.id.split(':')[1].split('/')[0]] = f.boundVariables.color.id; return false; }); } }
  if (LIBVARS[key]) return figma.variables.getVariableByIdAsync(LIBVARS[key]);
  return Promise.race([figma.variables.importVariableByKeyAsync(key), new Promise((_, no) => setTimeout(() => no(new Error('library import stalled for ' + key + ': accept Core library updates in this file')), 20000))]);
}
const paint = (v, fallback = '#000000') => figma.variables.setBoundVariableForPaint({ type: 'SOLID', color: hex(fallback) }, 'color', v);
const fill = (n, v, fb) => { n.fills = [paint(v, fb)]; };
const stroke = (n, v, fb) => { n.strokes = [paint(v, fb)]; };
const bind = (n, field, v) => n.setBoundVariable(field, v);
function radius(n, v) { for (const k of ['topLeftRadius', 'topRightRadius', 'bottomLeftRadius', 'bottomRightRadius']) n.setBoundVariable(k, v); }

function box(name, w, h, layout = 'HORIZONTAL') {
  const c = figma.createComponent(); c.name = name; c.layoutMode = layout; c.primaryAxisAlignItems = 'CENTER'; c.counterAxisAlignItems = 'CENTER';
  c.primaryAxisSizingMode = 'FIXED'; c.counterAxisSizingMode = 'FIXED'; c.resize(w, h); c.fills = []; return c;
}
function combine(parent, comps, name, vertical = false) { const s = figma.combineAsVariants(comps, parent); s.name = name; s.layoutMode = vertical ? 'VERTICAL' : 'HORIZONTAL'; s.itemSpacing = 24; s.paddingTop = s.paddingBottom = s.paddingLeft = s.paddingRight = 16; s.primaryAxisSizingMode = 'AUTO'; s.counterAxisSizingMode = 'AUTO'; s.counterAxisAlignItems = 'CENTER'; s.fills = [{ type: 'SOLID', color: { r: 0.97, g: 0.97, b: 0.97 } }]; s.cornerRadius = 8; return s; }
function image(b64) { return figma.createImage(figma.base64Decode(b64)); }
function spinner(name, size, v, fb, spokes = 8) {   // the iOS system activity indicator: 8 rounded spokes fading round the circle
  const g = figma.createFrame(); g.name = name; g.resize(size, size); g.fills = []; g.clipsContent = false;
  const w = Math.max(2, size * 0.09), h = size * 0.28, rr = size / 2 - h / 2;
  for (let i = 0; i < spokes; i++) {
    const r = figma.createRectangle(); r.name = 'spoke ' + (i + 1); r.resize(w, h); r.cornerRadius = w / 2; fill(r, v, fb); r.opacity = 0.25 + 0.75 * (i / (spokes - 1)); g.appendChild(r);
    const a = (i / spokes) * 2 * Math.PI, cx = size / 2 + Math.sin(a) * rr, cy = size / 2 - Math.cos(a) * rr, co = Math.cos(a), si = Math.sin(a);
    r.relativeTransform = [[co, -si, cx - (co * w / 2 - si * h / 2)], [si, co, cy - (si * w / 2 + co * h / 2)]];   // rotate about the spoke's own center
  }
  return g;
}
function ring(name, size, v, fb, width) {   // an indeterminate Material circular indicator, drawn as a 270° ring segment
  const e = figma.createEllipse(); e.name = name; e.resize(size, size); fill(e, v, fb);
  e.arcData = { startingAngle: -Math.PI / 2, endingAngle: Math.PI, innerRadius: 1 - 2 * width / size }; return e;
}

// ---- builds
const B = {};

B['ios-buttons'] = async () => {
  const D = DATA.ios, pg = await page('Components · Button');
  const sec = await section(pg, '05 · Manage subscription and sign-in buttons (as shipped)', 1200);
  await desc(sec, 'Built as they ship (Apps team, DREAMT-4718, TroncKit f79fe3339; iOS style guide Buttons). Manage App Subscription modal: two buttons, ' + D.modalH + ' pt, radius ' + D.modalR + ', system font 15 (the guide draws them at 15; the export does not name a size). The filled one takes the nav bar color with white text, so it is white on white in DP, MC, NYDN, OS, SS, TSAR and VP (bug report, DSC-34). Cancel is white with a ' + D.modalBorder + ' pt black outline. Newsletters sign-in (the only native sign-in on iOS): Apple and Google, at least ' + D.nlH + ' pt, radius ' + D.nlR + ', ' + D.nlBorder + ' pt outline in the system label color, Open Sans SemiBold 18 (Dynamic Type), ' + D.nlIcon + ' pt icon, ' + D.nlGap + ' pt gap; the icons are the shipped PNGs (AppleIcon is white artwork tinted black). Widths are samples: both follow their container. Sizes: Components · iOS variables; colors: Brand theme › navbar.');
  const C = 'Components · iOS';
  const vH = await local(C, 'modal-button/height', D.modalH), vR = await local(C, 'modal-button/radius', D.modalR), vB = await local(C, 'modal-button/border-width', D.modalBorder);
  const nH = await local(C, 'newsletters-button/height', D.nlH), nR = await local(C, 'newsletters-button/radius', D.nlR), nB = await local(C, 'newsletters-button/border-width', D.nlBorder);
  const nI = await local(C, 'newsletters-button/icon', D.nlIcon), nG = await local(C, 'newsletters-button/icon-gap', D.nlGap);
  const navbar = await lib(DATA.lib.navbar);
  const b1 = await block(sec, 'Button/Modal · ' + D.modalH + ' pt · radius ' + D.modalR + ' · system 15 · navbar fill, white text · Cancel: white, ' + D.modalBorder + ' pt black outline');
  const mk = async (style, label, filled) => {
    const c = box('Style=' + style, 220, D.modalH); bind(c, 'height', vH); radius(c, vR);
    if (filled) fill(c, navbar, '#ffffff'); else { c.fills = [{ type: 'SOLID', color: { r: 1, g: 1, b: 1 } }]; c.strokes = [{ type: 'SOLID', color: { r: 0, g: 0, b: 0 } }]; bind(c, 'strokeWeight', vB); c.strokeAlign = 'INSIDE'; }
    await text(c, label, 'SF Pro Text', 'Regular', 15, filled ? { r: 1, g: 1, b: 1 } : { r: 0, g: 0, b: 0 }, { name: 'label' }); return c;
  };
  combine(b1, [await mk('Manage subscription', 'Manage App Subscription', true), await mk('Cancel', 'Cancel', false)], 'Button/Modal');
  const b2 = await block(sec, 'Button/Sign in · ≥ ' + D.nlH + ' pt · radius ' + D.nlR + ' · ' + D.nlBorder + ' pt outline · Open Sans SemiBold 18 · icon ' + D.nlIcon + ' pt · gap ' + D.nlGap + ' pt');
  const si = async (provider, label, b64, tint) => {
    const c = box('Provider=' + provider, 300, D.nlH); bind(c, 'height', nH); radius(c, nR); bind(c, 'itemSpacing', nG);
    c.fills = [{ type: 'SOLID', color: { r: 1, g: 1, b: 1 } }]; c.strokes = [{ type: 'SOLID', color: { r: 0, g: 0, b: 0 } }]; bind(c, 'strokeWeight', nB); c.strokeAlign = 'INSIDE';
    const icon = figma.createFrame(); icon.name = 'icon'; icon.resize(D.nlIcon, D.nlIcon); icon.fills = []; bind(icon, 'width', nI); bind(icon, 'height', nI); c.appendChild(icon);
    const img = figma.createRectangle(); img.name = 'artwork (shipped PNG)'; img.resize(D.nlIcon, D.nlIcon); icon.appendChild(img);
    img.fills = [{ type: 'IMAGE', scaleMode: 'FIT', imageHash: image(b64).hash }];
    if (tint) { img.isMask = true; const k = figma.createRectangle(); k.name = 'tint (black)'; k.resize(D.nlIcon, D.nlIcon); k.fills = [{ type: 'SOLID', color: { r: 0, g: 0, b: 0 } }]; icon.appendChild(k); }
    await text(c, label, 'Open Sans', 'SemiBold', 18, { r: 0, g: 0, b: 0 }, { name: 'label' }); return c;
  };
  combine(b2, [await si('Apple', 'Continue with Apple', DATA.img.apple, true), await si('Google', 'Continue with Google', DATA.img.google, false)], 'Button/Sign in');
  return sec;
};

B['ios-controls'] = async () => {
  const D = DATA.ios, pg = await page('Components · Controls');
  const sec = await section(pg, '04 · Push prompt, segmented control, loading indicator (as shipped)', 1200);
  await desc(sec, 'Built as they ship (Apps team, DREAMT-4718; iOS style guide Buttons and Controls). Push prompt: both buttons ' + D.pushH + ' pt, radius ' + D.pushR + '; Yes is filled with pushNotificationPromptYesButtonBackgroundColor, which follows Brand theme › action in 75 of 78 markets (TDCD #000000, TIVDB #807C7C, TSAR #FFFFFF documented only), white Open Sans Bold 14; No has no fill, Open Sans Regular 14 in #333333, underlined except in VP. Widths are samples. Segmented control (For You / Saved / Alerts): the iOS system control, the same in every market, white selected segment on #F2F2F7, system title font, centered in a ' + D.segBand + ' pt band; drawn at the UIKit default size (32 pt, radius 9). Loading indicator: the large system spinner in progressHUDForegroundColor (#004E87 in 67 markets; exceptions in docs/SYSTEM-TOKENS.md) on a white card with radius ' + D.hudR + '; the card size is not in the export (drawn 100 × 100).');
  const C = 'Components · iOS', K = 'Controls · iOS', S = 'System colors · iOS';
  const pH = await local(C, 'permission-prompt/height', D.pushH), pR = await local(C, 'permission-prompt/radius', D.pushR);
  const yes = await local(K, 'permission-prompt/yes-label', D.yesLabel, 'COLOR'), no = await local(K, 'permission-prompt/no-label', D.noLabel, 'COLOR');
  const action = await lib(DATA.lib.action);
  const b1 = await block(sec, 'Push prompt · ' + D.pushH + ' pt · radius ' + D.pushR + ' · Yes: action fill, white Open Sans Bold 14 · No: Open Sans Regular 14, #333333, underlined (VP: not)');
  const pb = async (kind, label) => {
    const c = box('Button=' + kind, 150, D.pushH); bind(c, 'height', pH); radius(c, pR);
    if (kind === 'Yes') fill(c, action, '#004e87');
    const t = await text(c, label, 'Open Sans', kind === 'Yes' ? 'Bold' : 'Regular', 14, { r: 0, g: 0, b: 0 }, { name: 'label', underline: kind === 'No' });
    fill(t, kind === 'Yes' ? yes : no); return c;
  };
  combine(b1, [await pb('Yes', 'Yes, notify me'), await pb('No', 'No, thanks.')], 'Push prompt');
  const band = await local(C, 'segmented-control/band-height', D.segBand);
  const sel = await local(K, 'segmented/selected', D.segSelected, 'COLOR'), trk = await local(K, 'segmented/track', D.segTrack, 'COLOR');
  const b2 = await block(sec, 'Segmented control · system style · ' + D.segBand + ' pt band · selected #FFFFFF on #F2F2F7 · SF Pro 13');
  const seg = async (selected) => {
    const c = box('Selected=' + selected, 343, D.segBand); bind(c, 'height', band);
    const t = figma.createFrame(); t.name = 'track'; t.layoutMode = 'HORIZONTAL'; t.primaryAxisSizingMode = 'FIXED'; t.counterAxisSizingMode = 'FIXED'; t.resize(343, 32);
    t.paddingTop = t.paddingBottom = t.paddingLeft = t.paddingRight = 2; t.itemSpacing = 0; t.cornerRadius = 9; fill(t, trk, '#f2f2f7'); c.appendChild(t);
    for (const s of ['For You', 'Saved', 'Alerts']) {
      const g = figma.createFrame(); g.name = s; g.layoutMode = 'HORIZONTAL'; g.primaryAxisAlignItems = 'CENTER'; g.counterAxisAlignItems = 'CENTER'; t.appendChild(g);
      g.layoutGrow = 1; g.layoutAlign = 'STRETCH'; g.cornerRadius = 7;
      if (s === selected) { fill(g, sel, '#ffffff'); g.effects = [{ type: 'DROP_SHADOW', color: { r: 0, g: 0, b: 0, a: 0.12 }, offset: { x: 0, y: 3 }, radius: 8, spread: 0, visible: true, blendMode: 'NORMAL' }]; } else g.fills = [];
      await text(g, s, 'SF Pro Text', s === selected ? 'Semibold' : 'Regular', 13, { r: 0, g: 0, b: 0 });
    }
    return c;
  };
  combine(b2, [await seg('For You'), await seg('Saved'), await seg('Alerts')], 'Segmented control', true);
  const hr = await local(C, 'loading-indicator/radius', D.hudR);
  const hb = await local(S, 'progress-hud-background', D.hudBg, 'COLOR'), hf = await local(S, 'progress-hud-foreground', D.hudFg, 'COLOR');
  const b3 = await block(sec, 'Loading indicator · large system spinner · progressHUDForegroundColor on a white card · radius ' + D.hudR);
  const card = box('Loading indicator', 100, 100); radius(card, hr); fill(card, hb, '#ffffff');
  card.effects = [{ type: 'DROP_SHADOW', color: { r: 0, g: 0, b: 0, a: 0.15 }, offset: { x: 0, y: 2 }, radius: 12, spread: 0, visible: true, blendMode: 'NORMAL' }];
  card.appendChild(spinner('spinner (large)', 37, hf, '#004e87')); b3.appendChild(card);
  return sec;
};

B['ios-shell'] = async () => {
  const D = DATA.ios, pg = await page('Components · App shell');
  const sec = await section(pg, '03 · Section header band (as shipped)', 1200);
  await desc(sec, 'The band above a section list (Style.json cell-tertiary-header), as it ships (Apps team, DREAMT-4718): ' + D.hdrH + ' pt tall, text inset ' + D.hdrInset + ' pt, Open Sans Bold 14 (cell-tertiary-headertext). Fill: Shell theme · iOS › header, which equals the nav bar in most markets (DEC-15); text: Brand theme › navtext. DP, MC, NYDN, OS, SS, TSAR, TPD and VP override the band with their own color and white text (section 01). Set the frame\'s Brand theme and Shell theme modes to preview a market.');
  const C = 'Components · iOS';
  const h = await local(C, 'section-header-band/height', D.hdrH), ins = await local(C, 'section-header-band/inset', D.hdrInset);
  let header = null; for (const c of await figma.variables.getLocalVariableCollectionsAsync()) if (c.name === 'Shell theme · iOS') for (const id of c.variableIds) { const v = await figma.variables.getVariableByIdAsync(id); if (v.name === 'header') header = v; }
  const navtext = await lib(DATA.lib.navtext);
  const b = await block(sec, 'App shell/Section header band · ' + D.hdrH + ' pt · inset ' + D.hdrInset + ' pt · Open Sans Bold 14 · header / navtext');
  const c = box('App shell/Section header band', 390, D.hdrH); c.primaryAxisAlignItems = 'MIN'; bind(c, 'height', h); bind(c, 'paddingLeft', ins); bind(c, 'paddingRight', ins);
  fill(c, header, '#ffffff'); const t = await text(c, 'Local News', 'Open Sans', 'Bold', 14, { r: 0, g: 0, b: 0 }, { name: 'section title' }); fill(t, navtext, '#000000');
  b.appendChild(c);
  return sec;
};

B['android-controls'] = async () => {
  const D = DATA.android, pg = await page('Components · Controls');
  const sec = await section(pg, '04 · Segmented control and loading indicators (as shipped)', 1200);
  await desc(sec, 'Built as they ship (Apps team, DREAMT-4719, 2026-11-19). Segmented control (For You / Saved / Alerts, MaterialButtonToggleGroup): track #EEEEEE, radius ' + D.segR + 'dp; selected segment white (TSAR #F5F5F5, documented only) with black text; unselected transparent with #696969 text; labels bold 17sp. The control height is not in the answer: drawn at 40dp. Loading: section fronts show a ' + D.spin + 'dp spinner in #D5D5D5 and a ' + D.bar + 'dp progress bar under the top bar (#49B0D6 → #35B5E4); the paywall spinner is #2A2A2A; web views use a #1E88E5 bar on #E3F2FD; other progress bars use each market\'s MainStyle_Control_Activated. Spinners are drawn as the Material indeterminate arc; the paywall spinner and web-view bar are drawn at the Android defaults (48dp, 4dp).');
  const C = 'Components · Android', K = 'Controls · Android';
  const r = await local(C, 'segmented-control/radius', D.segR);
  const trk = await local(K, 'segmented/track', D.segTrack, 'COLOR'), sel = await local(K, 'segmented/selected', D.segSelected, 'COLOR');
  const sl = await local(K, 'segmented/selected-label', D.segSelLabel, 'COLOR'), ul = await local(K, 'segmented/label', D.segLabel, 'COLOR');
  const b1 = await block(sec, 'Segmented control · track #EEEEEE · radius ' + D.segR + 'dp · selected #FFFFFF, black · unselected #696969 · Roboto Bold 17sp');
  const seg = async (selected) => {
    const c = box('Selected=' + selected, 360, 40); radius(c, r); fill(c, trk, '#eeeeee'); c.paddingLeft = c.paddingRight = c.paddingTop = c.paddingBottom = 0; c.itemSpacing = 0;
    for (const s of ['For You', 'Saved', 'Alerts']) {
      const g = figma.createFrame(); g.name = s; g.layoutMode = 'HORIZONTAL'; g.primaryAxisAlignItems = 'CENTER'; g.counterAxisAlignItems = 'CENTER'; c.appendChild(g);
      g.layoutGrow = 1; g.layoutAlign = 'STRETCH'; radius(g, r);
      if (s === selected) fill(g, sel, '#ffffff'); else g.fills = [];
      const t = await text(g, s, 'Roboto', 'Bold', 17, { r: 0, g: 0, b: 0 }); fill(t, s === selected ? sl : ul);
    }
    return c;
  };
  combine(b1, [await seg('For You'), await seg('Saved'), await seg('Alerts')], 'Segmented control', true);
  const sp = await local(C, 'loading/section-front-spinner', D.spin), bh = await local(C, 'loading/top-bar-progress', D.bar);
  const cSF = await local(K, 'loading/section-front', D.cSF, 'COLOR'), cPW = await local(K, 'loading/paywall', D.cPW, 'COLOR');
  const cWB = await local(K, 'loading/web-view-bar', D.cWB, 'COLOR'), cWT = await local(K, 'loading/web-view-track', D.cWT, 'COLOR');
  const cS = await local(K, 'loading/top-bar-start', D.cBarStart, 'COLOR'), cE = await local(K, 'loading/top-bar-end', D.cBarEnd, 'COLOR');
  const b2 = await block(sec, 'Loading · section-front spinner ' + D.spin + 'dp #D5D5D5 · top progress bar ' + D.bar + 'dp gradient · paywall spinner #2A2A2A · web-view bar #1E88E5 on #E3F2FD');
  const rowL = row(b2, 'Loading indicators', 40);
  const mkSpin = (name, size, v, fb, vSize) => { const c = box('Loading/' + name, size, size); if (vSize) { bind(c, 'width', vSize); bind(c, 'height', vSize); } const e = ring('arc', size, v, fb, Math.max(3, size / 12)); c.appendChild(e); e.layoutPositioning = 'ABSOLUTE'; e.x = 0; e.y = 0; e.constraints = { horizontal: 'SCALE', vertical: 'SCALE' }; return c; };
  rowL.appendChild(mkSpin('Section-front spinner', D.spin, cSF, D.cSF, sp));
  rowL.appendChild(mkSpin('Paywall spinner', 48, cPW, D.cPW));
  const bar = box('Loading/Section-front top bar', 240, D.bar); bind(bar, 'height', bh);
  bar.fills = [{ type: 'GRADIENT_LINEAR', gradientTransform: [[1, 0, 0], [0, 1, 0]], gradientStops: [{ position: 0, color: { ...hex(D.cBarStart), a: 1 } }, { position: 1, color: { ...hex(D.cBarEnd), a: 1 } }] }];
  bar.setPluginData('note', 'gradient stops follow loading/top-bar-start and loading/top-bar-end (Figma cannot bind gradient stops)'); rowL.appendChild(bar);
  const wb = box('Loading/Web-view bar', 240, 4); fill(wb, cWT, D.cWT); wb.primaryAxisAlignItems = 'MIN';
  const prog = figma.createRectangle(); prog.name = 'progress'; prog.resize(96, 4); fill(prog, cWB, D.cWB); wb.appendChild(prog); rowL.appendChild(wb);
  return sec;
};

B['android-whats-new'] = async () => {
  const D = DATA.android, pg = await page('Components · Button');
  const sec = await section(pg, "05 · What's New Continue by screen size (as shipped)", 1200);
  await desc(sec, "What's New Continue (Apps team, DREAMT-4719, 2026-11-19): fill whats_new_button_color per market (#DAA520 in 52 of 77; exceptions in docs/SYSTEM-TOKENS.md), radius " + D.wnR + 'dp, padding ' + D.wnPad + 'dp (about 50dp tall), white Open Sans Bold, all caps: ' + D.wnPhone + 'sp on phones, ' + D.wnLand + 'sp in landscape, ' + D.wnTab + 'sp on tablets. The width is a sample: the button follows its screen. Section 04 holds the phone button with its review notes.');
  const C = 'Components · Android', S = 'System colors · Android';
  const r = await local(C, 'whats-new-continue/radius', D.wnR), p = await local(C, 'whats-new-continue/padding', D.wnPad);
  const f = await local(S, 'whats-new-button-color', D.wnFill, 'COLOR');
  const b = await block(sec, "Button/What's New Continue · radius " + D.wnR + 'dp · padding ' + D.wnPad + 'dp · Open Sans Bold ' + D.wnPhone + ' / ' + D.wnLand + ' / ' + D.wnTab + 'sp, caps, white');
  const mk = async (size, sp) => {
    const c = box('Size=' + size, 280, 50); c.primaryAxisSizingMode = 'FIXED'; c.counterAxisSizingMode = 'AUTO'; radius(c, r);
    for (const k of ['paddingTop', 'paddingBottom', 'paddingLeft', 'paddingRight']) bind(c, k, p); fill(c, f, D.wnFill);
    await text(c, 'Continue', 'Open Sans', 'Bold', sp, { r: 1, g: 1, b: 1 }, { name: 'label', upper: true }); return c;
  };
  combine(b, [await mk('Phone', D.wnPhone), await mk('Landscape', D.wnLand), await mk('Tablet', D.wnTab)], "Button/What's New Continue");
  return sec;
};

B['android-widget'] = async () => {
  const D = DATA.android, pg = await page('Layout · Ads, widget, eEdition');
  const sec = await section(pg, '04 · Home-screen widget (as shipped)', 1200);
  await desc(sec, 'The home-screen widget as it ships (Apps team, DREAMT-4719, 2026-11-19): minimum ' + D.wMinW + ' × ' + D.wMinH + 'dp (2 × 1 cells, not resizable, refreshes every 30 minutes); ' + D.wR + 'dp rounded card, ' + D.wPad + 'dp padding; date 12sp top right; logo ' + D.wLogoW + ' × ' + D.wLogoH + 'dp; ' + D.wDiv1 + 'dp widget_divider1; lead row with a ' + D.wThumb + 'dp-wide thumbnail (' + D.wThumbR + 'dp corners) and a bold 15sp headline (max 3 lines); a 2px widget_divider2 with ' + D.wDiv2Gap + 'dp above; second headline bold 16sp (max 2 lines). Day and night colors from System colors · Android (no market overrides). The logo and photo are placeholders; the font is the system font (Roboto). Gaps the answer does not give (header to divider, divider to lead row, divider2 to headline) are drawn at 8dp.');
  const C = 'Components · Android', S = 'System colors · Android';
  const n = async (k, v) => local(C, 'widget/' + k, v);
  const vMinW = await n('min-width', D.wMinW), vMinH = await n('min-height', D.wMinH), vR = await n('radius', D.wR), vPad = await n('padding', D.wPad);
  const vLW = await n('logo-width', D.wLogoW), vLH = await n('logo-height', D.wLogoH), vTW = await n('thumbnail-width', D.wThumb), vTR = await n('thumbnail-radius', D.wThumbR), vD1 = await n('divider1', D.wDiv1), vG2 = await n('divider2-gap', D.wDiv2Gap);
  const col = {}; for (const [k, day, night] of D.wColors) col[k] = [await local(S, k, day, 'COLOR'), await local(S, k.replace('widget-', 'widget-night-'), night, 'COLOR'), day, night];
  const b = await block(sec, 'Widget · ' + D.wMinW + ' × ' + D.wMinH + 'dp · radius ' + D.wR + ' · padding ' + D.wPad + ' · Theme = Day / Night');
  const mk = async (theme) => {
    const i = theme === 'Day' ? 0 : 1, pick = k => [col[k][i], col[k][i + 2]];
    const c = box('Theme=' + theme, D.wMinW, D.wMinH, 'VERTICAL'); c.primaryAxisAlignItems = 'MIN'; c.counterAxisAlignItems = 'MIN';
    bind(c, 'width', vMinW); c.primaryAxisSizingMode = 'AUTO'; bind(c, 'minHeight', vMinH); radius(c, vR); for (const k of ['paddingTop', 'paddingBottom', 'paddingLeft', 'paddingRight']) bind(c, k, vPad);
    c.itemSpacing = 0; fill(c, ...pick('widget-bg'));
    const stack = (name, padTop) => { const f = figma.createFrame(); f.name = name; f.layoutMode = 'VERTICAL'; f.itemSpacing = 8; f.fills = []; c.appendChild(f); f.layoutSizingHorizontal = 'FILL'; f.primaryAxisSizingMode = 'AUTO'; if (padTop) bind(f, 'paddingTop', padTop); return f; };
    const mast = stack('Masthead');
    const top = figma.createFrame(); top.name = 'Header'; top.layoutMode = 'HORIZONTAL'; top.fills = []; top.counterAxisAlignItems = 'CENTER'; top.primaryAxisAlignItems = 'SPACE_BETWEEN'; mast.appendChild(top); top.layoutSizingHorizontal = 'FILL'; top.counterAxisSizingMode = 'AUTO';
    const logo = figma.createFrame(); logo.name = 'Logo (placeholder)'; logo.resize(D.wLogoW, D.wLogoH); bind(logo, 'width', vLW); bind(logo, 'height', vLH); logo.fills = []; stroke(logo, ...pick('widget-text-main')); logo.dashPattern = [3, 3]; top.appendChild(logo);
    const dt = await text(top, 'DEC 7', 'Roboto', 'Regular', 12, { r: 0, g: 0, b: 0 }, { name: 'date' }); fill(dt, ...pick('widget-text-main'));
    const d1 = figma.createRectangle(); d1.name = 'widget_divider1'; d1.resize(D.wMinW - 2 * D.wPad, D.wDiv1); bind(d1, 'height', vD1); fill(d1, ...pick('widget-divider1')); mast.appendChild(d1); d1.layoutAlign = 'STRETCH';
    const lead = figma.createFrame(); lead.name = 'Lead row'; lead.layoutMode = 'HORIZONTAL'; lead.itemSpacing = 10; lead.paddingTop = 8; lead.fills = []; c.appendChild(lead); lead.layoutSizingHorizontal = 'FILL'; lead.counterAxisSizingMode = 'AUTO';
    const th = figma.createRectangle(); th.name = 'Thumbnail (placeholder)'; th.resize(D.wThumb, 50); bind(th, 'width', vTW); radius(th, vTR); th.fills = [{ type: 'SOLID', color: { r: 0.8, g: 0.8, b: 0.8 } }]; lead.appendChild(th);
    const h1 = await text(lead, 'Storm closes mountain passes as snow piles up across the Front Range', 'Roboto', 'Bold', 15, { r: 0, g: 0, b: 0 }, { name: 'headline (max 3 lines)' }); h1.layoutSizingHorizontal = 'FILL'; h1.textAutoResize = 'HEIGHT'; h1.maxLines = 3; h1.textTruncation = 'ENDING'; fill(h1, ...pick('widget-text-main'));
    const second = stack('Second story', vG2);
    const d2 = figma.createRectangle(); d2.name = 'widget_divider2 (2px)'; d2.resize(D.wMinW - 2 * D.wPad, 1); fill(d2, ...pick('widget-divider2')); second.appendChild(d2); d2.layoutAlign = 'STRETCH';
    const h2 = await text(second, 'City council approves new transit plan', 'Roboto', 'Bold', 16, { r: 0, g: 0, b: 0 }, { name: 'second headline (max 2 lines)' }); h2.layoutSizingHorizontal = 'FILL'; h2.textAutoResize = 'HEIGHT'; h2.maxLines = 2; h2.textTruncation = 'ENDING'; fill(h2, ...pick('widget-text-main'));
    return c;
  };
  combine(b, [await mk('Day'), await mk('Night')], 'Widget');
  return sec;
};

const out = await B[BUILD]();
figma.viewport.scrollAndZoomIntoView([out]);
return { built: BUILD, section: out.name, id: out.id, size: [Math.round(out.width), Math.round(out.height)] };
