# Improvements Log — MNG Apps Core Design System

Things we could improve in the apps. **The design system documents shipped values exactly as they are**, including failing ones; every proposed change lives here and is shown beside the shipped value in Figma (Color Palettes page → "Suggested" rows). Nothing here is applied to the shipped tokens until the Apps team approves it.

Status key: `PROPOSED` · `REQUIRED` (Karl: must be fixed in the apps; the design system keeps the shipped value) · `FUTURE` (agreed direction, not scheduled) · `APPROVED` · `REJECTED` · `DONE`
Source: iOS TroncKit @ `e30ad2585` (via the App iOS Design System artifact). Data and math: `data/palette-analysis.json`, `scripts/analyze_palettes.py`.

## Summary

| ID | Area | Improvement | Impact | Status |
|----|------|-------------|--------|--------|
| ICON-01 | Icons | Consolidate three icon systems (Font Awesome, TroncKit PNGs, SF Symbols) into one semantic icon set | All 77 apps, ~250 icon files | PROPOSED (step 4, retire Font Awesome: APPROVED, DEC-26) |
| ICON-02 | Icons | Replace per-market recolored icon copies with one tinted icon | ~60 duplicate PNGs | PROPOSED |
| ICON-03 | Icons | Remove dead `"saved"` SF Symbol reference | 1 call site | PROPOSED |
| ICON-04 | Icons | iOS Manage Subscription modal: the 100 pt logo (`ManageSubscriptionIcon`) has no image, so the area ships blank | All iOS markets | PROPOSED |
| CLR-01 | Color | Breaking-news red fails 4.5:1 with white text | 70 markets | APPROVED (DEC-05) |
| CLR-02 | Color | Nav bar title contrast | 6 markets | PROPOSED |
| CLR-03 | Color | Selected tab icon contrast | 34 markets | PROPOSED |
| CLR-04 | Color | White label on primary button; iOS text link on white | 15 + 9 markets | REQUIRED (DEC-07) |
| CLR-05 | Color | White text on section header band | 6 markets | PROPOSED |
| CLR-06 | Color | Merge near-duplicate brand hexes | 59 → ~45 unique values | DONE (DEC-37, 2026-12-08): pursued; 2 merged, the rest kept |
| CLR-07 | Color | Collapse identical market palettes into shared themes | 77 markets → 45 palettes | DONE (DEC-37, 2026-12-08): pursued; no palettes merged |
| CTRL-01 | Controls | Bring touch targets to 44 pt | Checkbox (30), social icons (24) | PROPOSED |
| CTRL-02 | Buttons | Add Secondary, Text, Disabled and Loading button states | All markets | NOT PURSUED (2026-11-10; pilot built Disabled and Text link, DEC-07) |
| BTN-01 | Buttons | One primary button height for both apps (iOS 44 provisional, Android 60) | All markets | FUTURE (DEC-07) |
| BTN-02 | Buttons | One button label style for both apps (iOS Open Sans Bold 14, Android system font) | All markets | FUTURE (DEC-07) |
| BTN-03 | Buttons | Continue button: replace the iOS PNG images with a drawn button, then fold Continue into the Primary button (DSC-24) | 10 iOS image copies; both apps | FUTURE (DEC-14) |
| CLR-08 | Color | Bring the exception markets in line with the majority (controls and app shell; docs/CONTROL-EXCEPTIONS.md, docs/SHELL-EXCEPTIONS.md) | ~25 markets | FUTURE (DEC-14) |
| CLR-09 | Color | Saratogian (TSAR) Android 15+ status bar: white icons on #F5F5F5 (1.09:1) because the app only switches to dark icons for exactly #FFFFFF | 1 market (Android) | PROPOSED (Apps team, 2026-11-19: production still shows white icons on #F5F5F5; the 2026-11-10 correction is removed) |
| CLR-10 | Color | Android savings label text on its white pill (target 4.5:1) | 16 markets (Android) | PROPOSED (DEC-25) |
| TYPE-03 | Type | One serif for both apps | — | REJECTED (Karl 2026-10-30: fonts stay per platform) |
| TYPE-04 | Type | Shared type scale: one set of sizes for both apps, each in its own fonts | All markets | FUTURE (DEC-09) |
| TYPE-05 | Type | Remove per-market font exceptions (iOS NYDN, VP…; Android Open Sans group, NYDN, CT, MC…) | ~13 markets | FUTURE (DEC-09) |
| LAY-01 | Layout | Reconcile the two breakpoint sets (668/835/1113 vs 668/769/1025) | iPad section fronts | NOT PURSUED (2026-11-10: both documented as shipped) |
| TYPE-01 | Type | Retire the legacy Style.json template (7 markets) | BS, DP, HC, MC, OS, SS, VP | PROPOSED |
| TYPE-02 | Type | Remove font fallbacks that change size (e.g. 12 → 10) | `AppThemeable.swift:630` | PROPOSED |
| TYPE-06 | Type | Android font file names that never load: NYDN `.ttff`; MC unused `OpenSans-Semibold.ttf` strings | NYDN, MC (Android) | PROPOSED |
| TYPE-07 | Type | Android article text size: saved choice lost after a cold start; Settings text-size entry not wired | All Android markets | PROPOSED |

---

## Icons

### ICON-01 · One semantic icon system — `PROPOSED`

**Today:** iOS draws icons from three unrelated sources: Font Awesome 5.15.1 (7 glyphs), 218 TroncKit images (mostly PNG), and ~21 SF Symbols. The same idea often exists in all three (e.g. Saved = FA `bookmark` + `Saved-*` PNGs + `nav-save-*` PNGs).

**Can it be one system?** Yes — as one *semantic* system, not one glyph file. SF Symbols are Apple-only (licence limits them to Apple-platform UI), and Android's native equivalent is Material Symbols, so a single shared glyph set across both platforms would mean giving up native icons. Recommended structure:

1. **Core DS defines the icon *names and meanings*** — `icon/search`, `icon/share`, `icon/bookmark`, `icon/bookmark-filled`, `icon/settings`, `icon/close`, `icon/play`, … one entry per purpose, with size and color tokens.
2. **Each platform file supplies the glyph**:
   - iOS → SF Symbols wherever one exists (search → `magnifyingglass`, share → `square.and.arrow.up`, settings → `gearshape`, bookmark → `bookmark` / `bookmark.fill`, home → `house`, sections → `line.3.horizontal`, alerts → `bell`, close → `xmark`, play/pause, `gobackward.15` / `goforward.15`, rating → `star` / `star.fill` / `star.leadinghalf.filled`, text size → `textformat.size`, checkbox → `checkmark.circle.fill` / `circle`).
   - Android → Material Symbols for the same names.
3. **A small custom vector set in Core only for what neither platform provides**: social/brand marks (Facebook, Google, Apple, X, Bluesky, Instagram, YouTube, Vimeo — use each brand's official asset), eNewspaper-specific controls, Your News, follow/unfollow topic.
4. **Retire Font Awesome** from the iOS app (7 glyphs; all have SF Symbol equivalents). **Approved (Karl, 2026-11-25, DEC-26):** the design system uses SF Symbols for these 7; Karl picks each symbol, fill and weight.

Result: one icon list to design and review, native look on each platform, no raster icons.

### ICON-02 · One tinted icon instead of per-market copies — `PROPOSED`

`Saved-Filled-*` / `Saved-Unfilled-*` (9 markets each), `Checkmark-*`, `Uncheck-*`, `YourNews-*`, `Continue-*`, `TopicSelection-*`, `Saved - *` tab icons are the same glyph exported in different colors. Replace each family with one template icon tinted by the market's color token (`tabactive`, `action`, …).

Apps team (DREAMT-4718, 2026-11-18, answer to MISSING-ASSETS 1.6, closed by Karl): this works on iOS; each set is one glyph saved as separate PNGs, so one template image tinted per market can replace it.

### ICON-03 · Dead `"saved"` SF Symbol — `WITHDRAWN`

`CoreTabBarViewController.swift:140` asks for `"saved"`, which is not an SF Symbol. Point it at `bookmark` / `bookmark.fill` (see MISSING-ASSETS 1.3).

Apps team (DREAMT-4718, 2026-11-18, TroncKit `f79fe3339`): still the case; `UIImage(systemName: "saved")` returns no image, so the Saved tab shows no icon. The intended icon is asked again in MISSING-ASSETS 1.3.

**Withdrawn 2026-11-19** (Apps team, DREAMT-4718): there is no Saved tab; Saved is the middle segment of the YOU tab. The `"saved"` call is in `updateTabBasedOnIsPagesuite()`, which nothing calls, so the missing icon never shows. No fix needed.

### ICON-04 · Blank logo on the iOS Manage Subscription modal — `PROPOSED`

Apps team (DREAMT-4718, 2026-11-18, TroncKit `f79fe3339`, answer to old MISSING-ASSETS 1.2): `ManageSubscriptionIcon` is the 100 pt logo at the top of the Manage Subscription modal. The image set has no image file, so the area is blank in every market. Fix on iOS: add the market logo (or remove the empty space). Source: data/source/apps-team-answers/2026-11-18-DREAMT-4718-ios.md.

---

## Color — contrast

Shipped values stay in the design system as-is. The suggestions below change **only lightness** (OKLCH) of the one color that needs to move, keeping hue, so each brand still reads the same. Targets: 4.5:1 for text (WCAG 2.2 AA, SC 1.4.3) and 3:1 for icons/UI (SC 1.4.11). Each suggestion is the smallest lightness change that clears the target, so margins are thin (≈4.56–4.65:1, ≈3.06–3.1:1). Not AAA.

> **Known limitation — revisit later (decision 2026-10-16):** the selected-tab suggestions are checked at 3:1 as icons. Tab *labels* are text and would need 4.5:1; suggestions at ~3.1:1 (P03, P11, P13, P14, P25, P39, P40) and the dimmed unselected-tab values (~3.06:1) pass for the icon but not the label. The "white selected tab" fixes pass both.

### CLR-01 · Breaking-news banner (target 4.5:1) — darken `alert` — `APPROVED` 2026-10-21 as DEC-05: one Core red `#cf000e`, white text 5.74:1

70 markets fail.

| Shipped (fg on bg) | Ratio | Suggested | New ratio | Markets |
|---|---|---|---|---|
| `#ffffff` on `#ff0000` | 4.0:1 | `alert` `#ff0000` → `#e81b12` | 4.57:1 | TBAN, TBH, TBHS, TBCP, TBE, TB, TCCDR, CT, TCE, TCHW, TDB, TDF, TDLW, TDCD, TDPS, TEPTG, TETS, TFMT, TGT, TJA, TLBPT, TLTC, TLADN, TLR, TLS, TMD, TMI, TMCH, NYDN, TOD, OCR, OS, PSN, PAC, TRE, TRDF, TRH, TROT, SGVT, TSCS, TSAR, TSEB, TSV, SIT, TSPPP, TCV, TDC, TDP, TEBT, TMN, TMJ, TMS, TNH, TOP, TPM, TPD, TPE, TR, TSBS, SDUT, TSS, TTH, TT, TRR, TTT, TUDJ, TVR, TVTH, TWDN, TWDD |

### CLR-02 · Nav bar title (target 4.5:1) — darken `navbar`

In these markets `navbar`, `tabbar`, `header` and `action` are the same color today. If `navbar` is darkened, `tabbar` should most likely follow so the top and bottom bars still match (it is shown unchanged on the Figma page because the tab bar itself passes).

6 markets fail.

| Shipped (fg on bg) | Ratio | Suggested | New ratio | Markets |
|---|---|---|---|---|
| `#ffffff` on `#408fcc` | 3.49:1 | `navbar` `#408fcc` → `#287ab5` | 4.62:1 | TUDJ, TVR |
| `#ffffff` on `#1591b7` | 3.64:1 | `navbar` `#1591b7` → `#147fa1` | 4.59:1 | TDLW |
| `#ffffff` on `#5b9bc8` | 3.01:1 | `navbar` `#5b9bc8` → `#3b7ba6` | 4.6:1 | TDCD |
| `#ffffff` on `#c75c14` | 4.23:1 | `navbar` `#c75c14` → `#c05606` | 4.59:1 | TDPS |
| `#ffffff` on `#5480ba` | 4.06:1 | `navbar` `#5480ba` → `#4b77b0` | 4.6:1 | TEBT |

### CLR-03 · Selected tab on tab bar (target 3:1)

34 markets fail.

| Shipped (fg on bg) | Ratio | Suggested | New ratio | Markets |
|---|---|---|---|---|
| `#000000` on `#004e87` | 2.44:1 | `tabactive` `#000000` → `#ffffff` + unselected `#ffffff`→`#759fbe` (3.06:1) | 8.61:1 | TBAN, TCE, TLBPT, TMI, TSPPP, TMN, TT |
| `#000000` on `#36408a` | 2.26:1 | `tabactive` `#000000` → `#ffffff` + unselected `#ffffff`→`#8c92bc` (3.08:1) | 9.3:1 | TCCDR, TCHW, TETS, TJA, TSCS |
| `#ff6900` on `#b01f36` | 2.35:1 | `tabactive` `#ff6900` → `#fc9364` | 3.07:1 | PSN, SGVT, TPE, TSBS, TWDN |
| `#000000` on `#424a54` | 2.34:1 | `tabactive` `#000000` → `#ffffff` + unselected `#ffffff`→`#93989e` (3.09:1) | 8.98:1 | TRH, TCV, TSS, TTT |
| `#000000` on `#33408f` | 2.27:1 | `tabactive` `#000000` → `#ffffff` + unselected `#ffffff`→`#8b92bf` (3.07:1) | 9.25:1 | TEPTG, TFMT |
| `#000000` on `#405278` | 2.7:1 | `tabactive` `#000000` → `#ffffff` + unselected `#ffffff`→`#9aa3b7` (3.08:1) | 7.79:1 | TMD, TMS |
| `#004e87` on `#000000` | 2.44:1 | `tabactive` `#004e87` → `#1a5e98` | 3.1:1 | TRE, TSV |
| `#daa520` on `#ffffff` | 2.24:1 | `tabactive` `#daa520` → `#ba8c13` | 3.07:1 | BS |
| `#004e87` on `#b01f36` | 1.27:1 | `tabactive` `#004e87` → `#000000` | 3.1:1 | TBHS |
| `#000000` on `#004e87` | 2.44:1 | `tabactive` `#000000` → `#9a9a9a` | 3.06:1 | TIVDB |
| `#000000` on `#003b66` | 1.82:1 | `tabactive` `#000000` → `#ffffff` + unselected `#ffffff`→`#6689a3` (3.12:1) | 11.55:1 | TROT |
| `#6bd1e6` on `#5480ba` | 2.3:1 | `tabactive` `#6bd1e6` → `#98edff` | 3.07:1 | TEBT |
| `#004e87` on `#0b151e` | 2.14:1 | `tabactive` `#004e87` → `#2467a2` | 3.1:1 | TOP |
| `#000000` on `#8c0a2e` | 2.2:1 | `tabactive` `#000000` → `#ffffff` + unselected `#ffffff`→`#c38092` (3.1:1) | 9.55:1 | TVTH |

### CLR-04 · White label on primary button (target 4.5:1) — `REQUIRED`

The first pass (iOS shipped values, 2026-10-16) found 22 markets. Since then DEC-01…03 settled the Core `action` colors, so the list below is regenerated from the Core values on every build.

<!-- BUTTON-CLR-04:START generated by scripts/build_button_tokens.py; do not edit inside -->
**REQUIRED** (Karl, DEC-07, 2026-10-26): the design system keeps the shipped colors, and these markets must be fixed in the apps. Checked against the Core `action` values (tokens/core/brand.tokens.json). 15 of 78 markets fail.

| Market | Shipped `action` | White label | Suggested `action` | New ratio | Black label instead |
|---|---|---|---|---|---|
| BS | `#daa520` · 218, 165, 32 | 2.24:1 | `#9f6d00` · 159, 109, 0 | 4.5:1 | 9.38:1 |
| CT | `#9dd1f5` · 157, 209, 245 | 1.63:1 | `#4b7c9d` · 75, 124, 157 | 4.5:1 | 12.87:1 |
| HC | `#4fa8d1` · 79, 168, 209 | 2.67:1 | `#1e7fa6` · 30, 127, 166 | 4.52:1 | 7.85:1 |
| MC | `#539cc4` · 83, 156, 196 | 3.03:1 | `#337ea5` · 51, 126, 165 | 4.5:1 | 6.92:1 |
| NYDN | `#4492e0` · 68, 146, 224 | 3.26:1 | `#2979c5` · 41, 121, 197 | 4.53:1 | 6.43:1 |
| OS | `#15919d` · 21, 145, 157 | 3.77:1 | `#00838f` · 0, 131, 143 | 4.52:1 | 5.57:1 |
| SGVT | `#ff6900` · 255, 105, 0 | 2.89:1 | `#d64200` · 214, 66, 0 | 4.53:1 | 7.27:1 |
| TDB | `#9dd1f5` · 157, 209, 245 | 1.63:1 | `#4b7c9d` · 75, 124, 157 | 4.5:1 | 12.87:1 |
| TDCD | `#539cc4` · 83, 156, 196 | 3.03:1 | `#337ea5` · 51, 126, 165 | 4.5:1 | 6.92:1 |
| TDF | `#9dd1f5` · 157, 209, 245 | 1.63:1 | `#4b7c9d` · 75, 124, 157 | 4.5:1 | 12.87:1 |
| TDLW | `#1591b7` · 21, 145, 183 | 3.64:1 | `#0080a6` · 0, 128, 166 | 4.53:1 | 5.77:1 |
| TDP | `#f7a430` · 247, 164, 48 | 2.04:1 | `#b16300` · 177, 99, 0 | 4.51:1 | 10.31:1 |
| TDPS | `#c75c14` · 199, 92, 20 | 4.23:1 | `#c25709` · 194, 87, 9 | 4.51:1 | 4.97:1 |
| TEBT | `#6bd1e6` · 107, 209, 230 | 1.77:1 | `#008296` · 0, 130, 150 | 4.53:1 | 11.89:1 |
| TVR | `#408fcb` · 64, 143, 203 | 3.49:1 | `#2b7cb7` · 43, 124, 183 | 4.5:1 | 6.01:1 |

iOS text link (`paywallLinkColor`) on the white paywall, target 4.5:1. 9 markets fail.

| Market | Shipped link | Ratio | Suggested | New ratio |
|---|---|---|---|---|
| HC | `#4fa8d1` · 79, 168, 209 | 2.67:1 | `#1e7fa6` · 30, 127, 166 | 4.52:1 |
| MC | `#539cc4` · 83, 156, 196 | 3.03:1 | `#337ea5` · 51, 126, 165 | 4.5:1 |
| NYDN | `#4591e0` · 69, 145, 224 | 3.29:1 | `#2c79c7` · 44, 121, 199 | 4.5:1 |
| TDCD | `#5b9bc8` · 91, 155, 200 | 3.01:1 | `#3c7ca8` · 60, 124, 168 | 4.53:1 |
| TDLW | `#1591b7` · 21, 145, 183 | 3.64:1 | `#0080a6` · 0, 128, 166 | 4.53:1 |
| TDPS | `#c75c14` · 199, 92, 20 | 4.23:1 | `#c25709` · 194, 87, 9 | 4.51:1 |
| TEBT | `#5480ba` · 84, 128, 186 | 4.06:1 | `#4d78b2` · 77, 120, 178 | 4.52:1 |
| TUDJ | `#408fcc` · 64, 143, 204 | 3.49:1 | `#2a7bb7` · 42, 123, 183 | 4.55:1 |
| TVR | `#408fcc` · 64, 143, 204 | 3.49:1 | `#2a7bb7` · 42, 123, 183 | 4.55:1 |

Android text link (`link`, DEC-24) on the white paywall, target 4.5:1. 74 markets fail; most ship #56A1DD (2.79:1).

| Market | Shipped link | Ratio | Suggested | New ratio |
|---|---|---|---|---|
| BS | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| CT | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| HC | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| NYDN | `#4591e0` · 69, 145, 224 | 3.29:1 | `#2c79c7` · 44, 121, 199 | 4.5:1 |
| OCR | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| OS | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| PAC | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| PSN | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| SDUT | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| SGVT | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| SIT | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| SS | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TB | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TBAN | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TBCP | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TBE | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TBH | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TBHS | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TCCDR | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TCE | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TCHW | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TCV | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TDB | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TDC | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TDCD | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TDF | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TDLW | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TDP | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TDPS | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TEBT | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TEPTG | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TETS | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TFMT | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TGT | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TIVDB | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TJA | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TLADN | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TLBPT | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TLR | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TLS | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TLTC | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TMCH | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TMD | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TMI | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TMJ | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TMN | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TMS | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TNH | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TOD | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TOP | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TPD | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TPE | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TPM | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TR | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TRDF | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TRE | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TRH | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TROT | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TRR | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TSAR | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TSBS | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TSCS | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TSEB | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TSPPP | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TSS | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TSV | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TT | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TTH | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TTT | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TUDJ | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TVR | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TVTH | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TWDD | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
| TWDN | `#56a1dd` · 86, 161, 221 | 2.79:1 | `#2e7bb5` · 46, 123, 181 | 4.55:1 |
<!-- BUTTON-CLR-04:END -->

### CLR-05 · White text on section header band (target 4.5:1) — darken `header`

DEC-15 (2026-11-05): `header` now follows `navbar`, so these markets are covered by CLR-02 (nav bar contrast) going forward; the table below is the shipped header values.

6 markets fail.

| Shipped (fg on bg) | Ratio | Suggested | New ratio | Markets |
|---|---|---|---|---|
| `#ffffff` on `#408fcc` | 3.49:1 | `header` `#408fcc` → `#287ab5` | 4.62:1 | TUDJ, TVR |
| `#ffffff` on `#1591b7` | 3.64:1 | `header` `#1591b7` → `#147fa1` | 4.59:1 | TDLW |
| `#ffffff` on `#5b9bc8` | 3.01:1 | `header` `#5b9bc8` → `#3b7ba6` | 4.6:1 | TDCD |
| `#ffffff` on `#c75c14` | 4.23:1 | `header` `#c75c14` → `#c05606` | 4.59:1 | TDPS |
| `#ffffff` on `#547fba` | 4.1:1 | `header` `#547fba` → `#4d77b2` | 4.57:1 | TEBT |

---

## Color — consolidation

### CLR-06 · Merge near-duplicate hexes — `DONE` (DEC-37)

**Outcome (Karl, 2026-12-08):** pursued and closed. Re-run on the resolved brand colors (scripts/find_palette_merges.py, docs/PALETTE-MERGES.md): 49 unique hexes, 6 invisible pairs (ΔE < 0.012), 3 close pairs. Invisible differences take the source-of-truth hex where one value has no source: Delaware County Daily Times (TDCD) navbar, tab bar and action `#5b9bc8` → `#539cc4` (Morning Call's migration-sheet value) and NYDN selected tab `#4591e0` → `#4492e0` (NYDN's Cluster Audit web color). Kept: TCHW `#353f8a`, TSAR `#00919e` / OS `#15919d` and TBCP `#3f51b5` (each is its own market's source), TBHS `#b01e35` / SGVT `#b01f36` (no source either side). Close pairs kept as intentionally different: OCR vs TLADN group, TDLW vs TVR, TGT vs TMCH. Nothing else was done. The table below is the October analysis, kept as written.

The 539 brand tokens use 59 unique hex values. Several are visually identical (ΔE OKLab < 0.01) and look like typos or rounding:

| Keep | Merge in | Notes |
|------|----------|-------|
| `#b01f36` | `#b01e35` | TBHS `action` |
| `#36408a` | `#363e8a`, `#33408f` | TCHW `header`; 8 uses of `#33408f` |
| `#4050b6` | `#3f50b6`, `#4052b5`, `#4252b0` | VP header; Boulder/Buffzone family |
| `#0f73a8` | `#0f73a9` | SIT `header` |
| `#5c5b59` | `#5d5b59` | MC / TSAR header |
| `#ffeb00` | `#ffea00` | SIT / PAC `tabactive` |
| `#5480ba` | `#547fba` | TEBT `header` |
| `#007538` | `#007739` | TDC / TWDD |
| `#5b9bc8` | `#539cc4` | TDCD / MC (review — slightly more visible) |

**Decision 2026-10-16:** keep shipped values as-is for now; merges not applied. Revisit when building the color variables.

### CLR-07 · Shared themes instead of 77 one-off palettes — `DONE` (DEC-37)

**Outcome (Karl, 2026-12-08):** pursued and closed. Today 78 markets use 44 distinct palettes (11 groups share one exactly). No palettes were merged: the near-duplicates are separate brands, and even merging all of them (39 palettes) stays above the 20-mode Figma limit, which DEC-06 already handles. Nothing else was done.

77 markets use only **45 unique 7-color palettes** (the largest shared by 7 markets). Figma allows 20 modes per collection on our plan, so grouping markets into shared themes is also what makes variable modes workable. **Decision 2026-10-16:** revisit later.

---

## Controls, layout, type

### CTRL-01 · 44 pt touch targets — `PROPOSED`
Your News checkbox is 30 × 30 and social login icons are 24 pt. Keep the visual size, extend the hit area to `size-touch-min` (44).

### CTRL-02 · Missing button states — `NOT PURSUED` (Karl, 2026-11-10: document what exists, design nothing new)
Only Primary exists. Disabled is styled only on tracking-consent Continue; loading is a full-screen overlay. Propose Secondary, Text, Disabled and inline Loading variants. Not pursued: neither app ships Secondary or an in-button Loading state, so the design system documents Primary, Disabled and Text link as built (DEC-07) and the full-screen loading overlay as shipped. If the Apps team adds these states, document them then.

### BTN-01 · One primary button height — `FUTURE`
Decided 2026-10-26 (DEC-07): keep each app's height for now, as tokens: iOS `button.ios.primary.height` 45 pt (the meter paywall purchase button; was 44 provisional until DEC-22, 2026-11-19), Android `button.android.primary.height` 60 dp (`paywall_button_height`). Future change: one height for both, at least 48 so it meets both apps' touch minimums (44 pt / 48 dp).

### BTN-02 · One button label style — `FUTURE`
Decided 2026-10-26 (DEC-07): the Button is a Core component, but the label font stays per platform for now: iOS Open Sans Bold 14 uppercase, Android system font uppercase (Roboto Medium 14sp, confirmed by the Apps team 2026-11-19). Future change: one label style in Core so the platform files no longer need their own label.

### BTN-03 · Continue button — `FUTURE`
Karl, 2026-11-04 (DEC-14): keep Continue as shipped on each platform. iOS draws it as PNG images (Continue-*, 159 x 55 pt, background and chevron only, 10 market copies); Android draws it (bg_continue.xml, 152 x 54 dp, radius 9, Open Sans SemiBold 15, fill `btn_continue` = action in 70 of 77 markets). Future change: replace the iOS images with a drawn, token-tinted button, then fold Continue into the Primary button (DSC-24).

### CLR-08 · Exception markets — `FUTURE`
Karl, 2026-11-04 (DEC-14): every color is built with the majority value; markets that ship something else are documented only (docs/CONTROL-EXCEPTIONS.md, docs/SHELL-EXCEPTIONS.md). Future change: bring those markets in line, or confirm them as a market-specific design and add them back as tokens.
DEC-15 (2026-11-05): the 15 iOS header band and Android status bar exceptions were accepted as market overrides (the shipped color), so they are built and closed here. The Android ones stay: on Android 14 and below the app always uses white status-bar icons (Apps team, 2026-11-10).

### CLR-09 · TSAR status-bar icons on Android 15+ — `PROPOSED` (fix on Android)
What ships (android-tribpub `EdgeToEdgeUtil.java:30`, Ameer M., 2026-11-10): on Android 15+ the status bar shows the market's `NavigationBar_Background` (= top bar) and the app switches to dark icons only when that color is exactly `#FFFFFF`. Saratogian's top bar is `#F5F5F5` (245, 245, 245), so it keeps white icons: **1.09:1, fails 3:1**. Android 14 and below is fine (accepted black override, 21:1). Documented and built as shipped (`statusbar.android.tsar.icons15` = light; Figma Android › Components · App shell › 01).
Possible fixes, for the Apps team to choose: pick dark icons by luminance instead of an exact match (e.g. when the bar's contrast with white is below 3:1), or ship TSAR's bar as `#FFFFFF`. Nothing changes in the design system until the app does.
**Resolved (Karl, 2026-11-10):** TSAR shows a **white status bar (`#FFFFFF`) with dark icons** on Android 15+ (21:1); assume this correction is in production. Built as a production correction: `data/shell-overrides.json` `statusbar_icons.android15.production_corrections.tsar` → token `color.android.tsar.statusbar15` + `icons15` dark, Kotlin `statusbar15Override`, `flavors/tsar/res/values-v35`, Figma Android variable `TSAR/statusbar15`. The top bar stays `#F5F5F5`. Ameer M. to confirm what production shows (MISSING-ASSETS 5.5).

**Production checked (Rajal Patel, DREAMT-4719, 2026-11-19):** Saratogian shows the off-white `#F5F5F5` bar with **white icons, barely visible** on Android 15+. The production correction is removed (Karl, 2026-11-19): tokens, Kotlin and Figma document it as shipped (`icons15` = light, no `statusbar15` override). The fix stays with the Apps team (options above).

<!-- SAVINGS-CLR-10:START generated by scripts/build_control_tokens.py; do not edit inside -->
### CLR-10 · Android savings label text (target 4.5:1) — `PROPOSED`
What ships (Apps team, DREAMT-4719, 2026-11-24; DEC-25): `<n>% savings` in Roboto Bold 14sp, color `btn_blue`, on a white pill. 14sp bold is under the WCAG large-text size, so the target is 4.5:1. 16 of 77 markets miss it:

| Market | Text (`btn_blue`) | Ratio on white |
|---|---|---|
| TOP | `#5ab1c3` · 90, 177, 195 | 2.47:1 |
| DP | `#4fa8d1` · 79, 168, 209 | 2.67:1 |
| MC | `#4fa8d1` · 79, 168, 209 | 2.67:1 |
| HC | `#4fa8d1` · 79, 168, 209 | 2.67:1 |
| BS | `#779dcf` · 119, 157, 207 | 2.8:1 |
| NYDN | `#4591e0` · 69, 145, 224 | 3.29:1 |
| TVR | `#408fcb` · 64, 143, 203 | 3.49:1 |
| TDCD | `#4891b3` · 72, 145, 179 | 3.51:1 |
| TDLW | `#1591b5` · 21, 145, 181 | 3.65:1 |
| OS | `#15919d` · 21, 145, 157 | 3.77:1 |
| TEPTG | `#3e8e75` · 62, 142, 117 | 3.94:1 |
| TSV | `#557fba` · 85, 127, 186 | 4.09:1 |
| TEBT | `#557fba` · 85, 127, 186 | 4.09:1 |
| TSPPP | `#557fba` · 85, 127, 186 | 4.09:1 |
| TDPS | `#c75d14` · 199, 93, 20 | 4.2:1 |
| TT | `#357dad` · 53, 125, 173 | 4.48:1 |

Possible fixes, for the Apps team: darken `btn_blue` in these markets (the CLR-04 suggested `action` values fit most of them, since `btn_blue` equals buy = action in most markets), or use black text on the white pill. Nothing changes in the design system until Karl decides; the tokens keep the shipped values.
<!-- SAVINGS-CLR-10:END -->

### LAY-01 · One breakpoint set — `NOT PURSUED` (Karl, 2026-11-10: document what exists, design nothing new)
What ships (TroncKit @ e30ad2585, `data/source/ios-tokens.json`): the iPad section front uses **two sets of width steps**.

| Set | Code | Steps (pt) | What it decides |
|---|---|---|---|
| Front width | `FrontWidth.swift:26–28` | 668 / 835 / 1113 | Which layout the whole section front uses (x-small, small, medium, large); 1113 = 12.9-inch iPad landscape |
| Item width | `PageItem.swift:85–86` | 668 / 769 / 1025 | How wide each story card is, in twelfths of its row (`PageItem.swift:73`) |

The first step (668) is the same. The medium and large steps differ, so a window 769–834 pt wide (or 1025–1112 pt) falls in one class for the page and the next class up for its cards. The source does not say whether `PageItem` measures the window or the card's container, or whether the difference is intended. Both sets are documented and built as shipped (DEC-12: `breakpoint.ios.front.*`, `breakpoint.ios.item.*`; Figma **Breakpoints · iOS**). If it ever matters, ask the Apps team whether the difference is intended; nothing to decide in the design system.

### TYPE-01 · Retire the legacy Style.json template — `PROPOSED` (DEC-10: the design system no longer builds it; values in docs/LEGACY-TEMPLATE.md)
7 markets (BS, DP, HC, MC, OS, SS, VP) run an older 60–61-key template with different label fonts. Moving them to the standard 51-key template removes a whole set of type styles.

### TYPE-02 · Size-changing font fallbacks — `PROPOSED`
`UIFont(name:size:) ?? .systemFont(ofSize:)` fallbacks sometimes change size (12 → 10, `AppThemeable.swift:630`). Fallbacks should keep the size.

### TYPE-03 · One serif — `REJECTED`
Karl, 2026-10-30: the fonts can't be unified across iOS and Android and stay separate (iOS Spectral, Android PT Serif for headlines and article text).

### TYPE-04 · Shared type scale — `FUTURE`
One set of sizes for both apps, each app keeping its own fonts. Until then (DEC-09) each app keeps its shipped sizes. Only 1 of 19 shared roles matches today (Section-front label, Open Sans Bold 14).

### TYPE-05 · Remove per-market font exceptions — `FUTURE`
Some markets override the standard fonts: iOS NYDN (Open Sans Condensed) and VP (Open Sans), plus single-market values in a few cell and paywall styles; Android DP, SIT, TOD, TTT, VP (Open Sans for headlines and article text), NYDN, CT, MC, HC, OS, SS (byline, settings, search). Every market should use its platform's standard styles. Today they are tracked as notes on each type token (docs/TYPE-STYLES.md source notes).

### TYPE-06 · Android font file names that never load — `PROPOSED` (fix on Android)
What ships (Apps team, Rajal Patel, DREAMT-4719, 2026-11-19; was MISSING-ASSETS 4.5):
- **NYDN** `StreamModule_Font_Time_And_Blurb` → `OpenSansCondensed-Bold.ttff` (double f). The file doesn't load, so the time / blurb line in the notification and stream lists falls back to **Roboto Regular**. Fix: rename to `OpenSansCondensed-Bold.ttf` (then NYDN shows Open Sans Condensed Bold like the other 76 markets).
- **MC** `Article_Byline_Regular` and `Article_Dateline_Regular` → `OpenSans-Semibold.ttf` (lower-case b; the bundled file is `OpenSans-SemiBold.ttf`). The file wouldn't load, but no style references these two strings: MC bylines and datelines use `OpenSans-Bold.ttf`. Fix: delete the two unused strings (no visual change).

Documented as shipped in docs/TYPE-FONT-EXCEPTIONS.md (the export's file names). Nothing changes in the design system until the app does.

### TYPE-07 · Android article text size bugs — `PROPOSED` (fix on Android)
What ships (Android style guide 1795110354-0c21, 2-type-by-market; DREAMT-4719, 2026-11-19): the article's font button opens a 4-option list (Small / Medium, default / Large / Extra Large). Each step adds −2 / 0 / +2 / +4 × 1.6 raw px (not dp) to native article text, so the effect shrinks as screen density rises: about 93 / 100 / 107 / 114 % of 15sp on an xxhdpi phone. iOS has 6 steps (×0.85 to ×1.60, Apps team 4.2), already a per-platform difference (PLAT-08).
- **Bug 1:** the saved choice is not re-applied after a cold start (`FontSizeManager.init()` is never called).
- **Bug 2:** the Settings text-size entry is in no preference XML and its handler is empty, so Settings has no working text-size control.
Possible fix for the Apps team: call `FontSizeManager.init()` at start-up and either wire or remove the Settings entry; scale in sp or a percentage so steps look the same on every screen. Documented as shipped until the app changes.

