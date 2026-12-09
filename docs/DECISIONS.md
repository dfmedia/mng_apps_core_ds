# Decisions

Design-system decisions with the rule, the date, who made it and what changed. Proposed decisions still under discussion are in `docs/PLATFORM-OWNERSHIP.md` (PLAT-) and `docs/IMPROVEMENTS.md`. Fixes the apps need are in `docs/DISCREPANCIES.md`.

| ID | Decision | Date | By |
|---|---|---|---|
| DEC-01 | Brand colors: the migration sheet wins when it matches an app; otherwise Android, because iOS rounds each color channel to 2 decimals | 2026-10-21 | Karl |
| DEC-02 | Brand colors: where the Cluster Audit web color is close to our value (ΔE < 0.05), use the web color. Where it's far, keep our earlier choice. Where neither settles it, the brand stays open | 2026-10-21 | Karl |
| DEC-03 | Brand colors: any color still unresolved after DEC-01 and DEC-02 takes the iOS value | 2026-10-21 | Karl |
| DEC-04 | Colors are managed as design tokens: one DTCG source in Core, Style Dictionary generates Swift and Kotlin; every color is documented as hex and RGB | 2026-10-21 | Karl |
| DEC-05 | One breaking-news red for every market and both apps: `#cf000e` with white text (5.74:1, WCAG AA). Fix on iOS ASAP | 2026-10-21 | Karl |
| DEC-06 | Figma color variables: a **Brand colors** collection with every market as plain variables (no modes), plus a **Brand theme** collection with 20 modes (the plan limit) for the required markets, one per cluster and the most different ones. Daily Herald added as a provisional market | 2026-10-21 | Karl |
| DEC-13 | App shell: build waits for the Apps team's production sizes; colors are each platform's production values (new roles for section tabs and Android tab labels; navicon = navtext); icons are swappable slots until the icon set exists | 2026-11-03 | Karl |
| DEC-12 | Everything is linked to tokens: breakpoints as shipped per platform, every component metric as a platform token, and every component property in Figma bound to a variable | 2026-11-03 | Karl |
| DEC-11 | Layout spacing: the values both apps ship the same become Core tokens (cell margin 16, cell gap 8, article side 16, 12-column grid); platform-only layout values and touch targets become platform tokens; component-specific radii and sizes stay raw production values (DEC-09) | 2026-11-03 | Claude, under DEC-09 (Karl to confirm) |
| DEC-10 | The iOS legacy theme template (BS, DP, HC, MC, OS, SS, VP) is acknowledged only: documented, but not built in Figma, tokens or code | 2026-11-03 | Karl |
| DEC-09 | Typography and components match production: each app keeps its own fonts (permanently) and sizes; every shipped style is built, one-app styles and the iOS legacy template included; raw production values where no token exists yet | 2026-10-30 | Karl |
| DEC-08 | Brand colors: iOS is the default for every iOS/Android mismatch that no source confirms, including close ones (the drift rule no longer picks Android on its own). DEC-03 is final: no Apps team confirmation needed | 2026-10-26 | Karl |
| DEC-07 | Button pilot: one Core Button component that keeps each app's shipped values. Colors, radius and height stay as shipped (as per-platform tokens); the label font stays per platform. Contrast failures are required app fixes; height and label font are future changes | 2026-10-26 | Karl |

## DEC-01 · Migration sheet + iOS drift rule

- **Source:** "Tribpub-MNG App Migrations" → Production → Primary / Secondary color (`data/source/migration-sheet-brand-colors.json`; project reference `references/migration-sheet-brand-colors.md`).
- **Rule:** 1) If the sheet's color matches either app, it is the value. 2) If iOS equals Android after rounding each channel to 2 decimals (`0x22` → 0.13 → `0x21`), Android holds the authored value. 3) Otherwise open.
- **Amended by DEC-08 (2026-10-26):** step 2 now applies only where the sheet confirms the value. Without the sheet, the iOS value is used.
- **Why:** the sheet matched Android in every near-identical pair it covered; the rounding explains 32 of the 34 pairs it could check.
- **Applied by:** `scripts/resolve_brand_colors.py` → `data/brand-color-resolution.json`. Replaces proposal PLAT-02.

## DEC-02 · Align with Cluster Audit web colors when close

- **Source:** "_Adabel's Cluster Audit - MAIN" → colors → `{{PropertyColor}}` (WordPress / ARC web colors), read once on 2026-10-21 (`data/source/cluster-audit-web-colors.json`). Not a live source; don't re-read it without a new decision.
- **Rule:** applied to each brand's main color (bar, or the button for the legacy Tribune markets whose bar is white/black). The button follows the bar where the app already uses the same color for both.
  - Close (OKLab ΔE < 0.05, same color family, slightly different shade) → use the web color.
  - Far (ΔE ≥ 0.05) → keep the DEC-01 value.
  - Brand still open and web color far from both apps → stays open.
- **Why:** moves the apps toward the shared web theme colors (fewer palettes to manage) without changing any brand to a visibly different color.
- **Applied by:** `scripts/apply_web_alignment.py` (run after `resolve_brand_colors.py`). Each changed role keeps the earlier value under `previous`.

### Changed to the web color (27)

| Code | Brand | Role | Was | Now | ΔE | Was open? |
|---|---|---|---|---|---|---|
| TBH | Boston Herald | navbar | — (open) | #00538a | 0.015 | yes |
| TCCDR | Canon City Daily Record | navbar | #353f8a | #32408f | 0.009 |  |
| TCE | Chico Enterprise Record | navbar | — (open) | #32408f | 0.046 | yes |
| TETS | Eureka Times Standard | navbar | #353f8a | #32408f | 0.009 |  |
| TGT | Greeley Tribune | navbar | #536e7f | #44687f | 0.028 |  |
| TJA | Journal Advocate | navbar | #353f8a | #32408f | 0.009 |  |
| TLBPT | Long Beach Press-Telegram | navbar | — (open) | #32408f | 0.032 | yes |
| TLADN | Los Angeles Daily News | navbar | #ab4022 | #b93611 | 0.029 |  |
| TLS | Lowell Sun News for Mobile | navbar | #ab4022 | #b93611 | 0.029 |  |
| TMD | Macomb Daily | navbar | #3f5177 | #3a527a | 0.008 |  |
| TMI | Marin Independent Journal News | navbar | — (open) | #32408f | 0.046 | yes |
| NYDN | New York Daily News | action | #4591e0 | #4492e0 | 0.003 |  |
| TOD | Oneida Daily Dispatch | navbar | #b92111 | #b93611 | 0.028 |  |
| OS | Orlando Sentinel | action | — (open) | #15919d | 0.0 | yes |
| PSN | Pasadena Star News | navbar | — (open) | #b93611 | 0.038 | yes |
| TRDF | Redlands Daily Facts | navbar | — (open) | #32408f | 0.032 | yes |
| TSCS | Santa Cruz Sentinel | navbar | #353f8a | #32408f | 0.009 |  |
| TSEB | Sentinel and Enterprise | navbar | #bc3b10 | #b93611 | 0.011 |  |
| TMJ | The Morning Journal | navbar | #bc3b10 | #b93611 | 0.011 |  |
| TMS | The Morning Sun | navbar | #3f5177 | #3a527a | 0.008 |  |
| TNH | The News Herald | navbar | #ab4022 | #b93611 | 0.029 |  |
| TPM | The Pottstown Mercury | navbar | #bc3b10 | #b93611 | 0.011 |  |
| TPE | The Press-Enterprise | navbar | — (open) | #b93611 | 0.038 | yes |
| TSBS | The San Bernardino Sun | navbar | — (open) | #b93611 | 0.038 | yes |
| TTH | The Times Herald | navbar | #bc3b10 | #b93611 | 0.011 |  |
| TRR | The Troy Record | navbar | #bc3b10 | #b93611 | 0.011 |  |
| TWDN | Whittier Daily News | navbar | — (open) | #b93611 | 0.038 | yes |

### Already identical (10)

BS, CT, DP, TEPTG, TFMT, HC, MC, SS, TUDJ, VP

### Kept: web color too far (15)

| Code | Brand | Kept | Web | ΔE |
|---|---|---|---|---|
| TIVDB | Inland Valley Daily Bulletin | #004e87 | #32408f | 0.052 |
| TLTC | Longmont Times-Call for Mobile | #007cba | #32408f | 0.169 |
| TLR | Loveland Reporter Herald | #4e5dca | #32408f | 0.126 |
| TMCH | Monterey County Herald | #3c6292 | #32408f | 0.099 |
| TRE | Reading Eagle | #004e87 | #b93611 | 0.298 |
| TROT | Royal Oak Tribune | #013a67 | #3a527a | 0.099 |
| SGVT | San Gabriel Valley Tribune | #b11e35 | #b93611 | 0.058 |
| TSAR | Saratogian | #f5f5f5 | #b93611 | 0.477 |
| TDC | The Daily Camera | #007639 | #32408f | 0.244 |
| TEBT | The East Bay Times | #557fba | #006394 | 0.119 |
| TMN | The Mercury News | #004e87 | #006394 | 0.064 |
| TR | The Reporter for Mobile | #007cba | #b93611 | 0.299 |
| TVR | Vacaville Reporter | #408fcb | #32408f | 0.229 |
| TVTH | Vallejo Times Herald News | #8d092d | #32408f | 0.229 |
| TWDD | Woodland Daily Democrat | #007639 | #32408f | 0.244 |

### Still open: web color far from both apps (9)

| Code | Brand | iOS | Android | Web | ΔE to nearest |
|---|---|---|---|---|---|
| TDB | Daily Breeze | #004e87 | #2e6c90 | #0a5962 | 0.079 |
| TDF | Daily Freeman | #004e87 | #1b6bad | #b93611 | 0.289 |
| TDLW | Daily Local Weschester | #1591b7 | #1591b5 | #b93611 | 0.296 |
| TDCD | Delaware County Daily Times | #5b9bc8 | #4891b3 | #b93611 | 0.278 |
| OCR | Orange County Register | #b04f0f | #ac4e0f | #0a5962 | 0.235 |
| TSPPP | St. Paul Pioneer Press | #004e87 | #557fba | #0065a8 | 0.08 |
| TDP | The Denver Post | #f7a430 | #daa520 | #7d161e | 0.393 |
| TOP | The Oakland Press | #0b151e | #0b151d | #3a527a | 0.252 |
| TT | The Trentonian | #004e87 | #357dad | #b93611 | 0.273 |

## DEC-03 · Defer to iOS when nothing else settles it

- **Rule:** after DEC-01 (migration sheet, iOS rounding) and DEC-02 (Cluster Audit when close), any brand color where the apps still differ takes the **iOS** value. Android gets the fix.
- **Also covers** the shared roles not checked by DEC-01/02: bar text, unselected tab, tab bar (the tab bar follows the bar color wherever both apps already do that) and the breaking-news red.
- **Applied by:** `scripts/apply_ios_default.py` (after `apply_web_alignment.py`). Each changed role keeps the earlier state under `previous`.
- **Result:** every one of the 77 markets now has a value for all 7 Core roles.

### Brand roles set to iOS (56)

| Code | Brand | Role | iOS (chosen) | Android (needs fix) |
|---|---|---|---|---|
| BS | Baltimore Sun | tabbar | #ffffff | #000000 |
| BS | Baltimore Sun | tabinactive | #000000 | #ffffff |
| TBAN | Bay Area News | navbar | #004e87 | #152c4f |
| TBAN | Bay Area News | action | #004e87 | #152c4f |
| TBAN | Bay Area News | tabactive | #000000 | #9fbfef |
| TBH | Boston Herald | tabactive | #9dd1f5 | #000000 |
| TBHS | Boston Herald Sports | navbar | #b01f36 | #c00030 |
| TBHS | Boston Herald Sports | action | #b01e35 | #c00030 |
| TBHS | Boston Herald Sports | tabactive | #004e87 | #000000 |
| TDB | Daily Breeze | navbar | #004e87 | #2e6c90 |
| TDB | Daily Breeze | action | #9dd1f5 | #2e6c90 |
| TDB | Daily Breeze | tabactive | #9dd1f5 | #6bd1e6 |
| TDF | Daily Freeman | navbar | #004e87 | #1b6bad |
| TDF | Daily Freeman | action | #9dd1f5 | #1b6bad |
| TDF | Daily Freeman | tabactive | #9dd1f5 | #000000 |
| TDLW | Daily Local Weschester | navbar | #1591b7 | #1591b5 |
| TDLW | Daily Local Weschester | action | #1591b7 | #1591b5 |
| DP | Daily Press | tabactive | #005f7e | #4fa8d1 |
| TDCD | Delaware County Daily Times | navbar | #5b9bc8 | #4891b3 |
| TDCD | Delaware County Daily Times | action | #5b9bc8 | #4891b3 |
| TIVDB | Inland Valley Daily Bulletin | tabactive | #000000 | #807c7c |
| TIVDB | Inland Valley Daily Bulletin | navtext | #cccccc | #ffffff |
| TIVDB | Inland Valley Daily Bulletin | tabinactive | #cccccc | #ffffff |
| TLBPT | Long Beach Press-Telegram | tabactive | #000000 | #97b8ed |
| MC | Morning Call | tabactive | #539cc4 | #4fa8d1 |
| OCR | Orange County Register | navbar | #b04f0f | #ac4e0f |
| OCR | Orange County Register | action | #b04f0f | #ac4e0f |
| OS | Orlando Sentinel | tabactive | #15919d | #00919e |
| OS | Orlando Sentinel | navtext | #333333 | #000000 |
| OS | Orlando Sentinel | tabinactive | #333333 | #000000 |
| PSN | Pasadena Star News | tabactive | #ff6900 | #000000 |
| TRDF | Redlands Daily Facts | tabactive | #9dd1f5 | #97b8ed |
| SGVT | San Gabriel Valley Tribune | action | #ff6900 | #b11e35 |
| SGVT | San Gabriel Valley Tribune | tabactive | #ff6900 | #daa520 |
| TSAR | Saratogian | action | #004e87 | #00919e |
| TSV | Silicon Valley | navbar | #000000 | #557fba |
| TSV | Silicon Valley | action | #004e87 | #557fba |
| TSV | Silicon Valley | tabactive | #004e87 | #6bd1e6 |
| TSPPP | St. Paul Pioneer Press | navbar | #004e87 | #557fba |
| TSPPP | St. Paul Pioneer Press | action | #004e87 | #557fba |
| TSPPP | St. Paul Pioneer Press | tabactive | #000000 | #6bd1e6 |
| TDP | The Denver Post | action | #f7a430 | #daa520 |
| TDP | The Denver Post | tabactive | #f7a430 | #daa520 |
| TDP | The Denver Post | tabinactive | #999999 | #ffffff |
| TEBT | The East Bay Times | action | #6bd1e6 | #557fba |
| TMN | The Mercury News | tabactive | #000000 | #6bd1e6 |
| TOP | The Oakland Press | navbar | #0b151e | #0b151d |
| TOP | The Oakland Press | action | #004e87 | #5ab1c3 |
| TOP | The Oakland Press | tabactive | #004e87 | #5ab1c3 |
| TPD | The Press Democrat | action | #000000 | #999999 |
| TPE | The Press-Enterprise | tabactive | #ff6900 | #000000 |
| TSBS | The San Bernardino Sun | tabactive | #ff6900 | #000000 |
| TT | The Trentonian | navbar | #004e87 | #357dad |
| TT | The Trentonian | action | #004e87 | #357dad |
| TT | The Trentonian | tabactive | #000000 | #0d0d0e |
| TWDN | Whittier Daily News | tabactive | #ff6900 | #040404 |

### Breaking-news red

All 77 markets differ (Android `#cf000e` everywhere). By DEC-03 the Core value is the iOS one: `#d80000` in 6, `#ff0000` in 71. **Flag:** `#ff0000` fails 4.5:1 with white text (4.0:1). **Superseded by DEC-05:** all 77 markets now use `#cf000e`.

## DEC-04 · Design tokens for Swift and Kotlin

- **Source of truth:** DTCG (W3C Design Tokens) JSON in `tokens/`: `tokens/core/brand.tokens.json` (`color.brand.<market>.<role>`, 7 Core roles + `buy`/`continue` aliases), `tokens/ios/` (iOS-only `header`), `tokens/android/` (Android-only `statusbar`). Generated from `data/brand-color-resolution.json` by `scripts/build_tokens.py`; never edited by hand.
- **Hex and RGB:** every token stores hex as `$value` and RGB (0–255) in `$extensions.mng.rgb`, plus how it was chosen and what each app ships today. `docs/BRAND-COLORS.md` lists every color as hex · R, G, B.
- **Build:** Style Dictionary 4.4.0 (`npm run tokens && npm run build`) writes:
  - iOS: `mng_apps_ios_ds/Tokens/MNGBrandColors.swift`: `MNGBrandPalette` (UIKit `UIColor`, SwiftUI via `color(\.navbar)`), `MNGBrandPalettes.<code>`, `forMarket("TDP")`.
  - Android: `mng_apps_android_ds/tokens/MngBrandColors.kt` (Jetpack Compose `Color`, `MngBrandPalettes.<CODE>`, `forMarket("tdp")`) and `tokens/flavors/<flavor>/res/values/mng_brand_colors.xml` (one per Gradle flavor, `@color/mng_brand_navbar` …).
- **Exact colors:** platform code is written from the hex bytes (`0xRRGGBB`), never from rounded decimals, which removes the cause of the iOS drift (DSC-01).
- **Kotlin package:** `com.mng.designsystem.tokens`, confirmed by Karl 2026-10-29. Generated code is not compiled in an app yet. Figma variables will be built from the same tokens (ARCHITECTURE §3).

## DEC-05 · One breaking-news red (`#cf000e`), WCAG AA

- **Rule:** every market on both apps uses `#cf000e` (rgb 207, 0, 14) for the breaking-news banner, with white `#ffffff` text. The build checks the pair and fails if it drops below WCAG AA for normal text (4.5:1).
- **Contrast:** white on `#cf000e` = **5.74:1** (AA pass; AAA needs 7:1). iOS today: white on `#ff0000` = 4.0:1 (fails AA) in 71 markets; `#d80000` = 5.36:1 in 6. Black text on `#cf000e` would be 3.66:1 (fails), so the text must be white.
- **New Core token:** `alerttext` (white) so the text color is defined, not left to each app.
- **Fix:** iOS, all 77 markets, **ASAP** because of contrast (DSC-15). iOS TIVDB also uses black banner text; change to white (DSC-19). Android already ships `#cf000e`; confirm its banner text is white.
- **Applied by:** `scripts/apply_core_alert.py` (after `apply_ios_default.py`). Replaces proposal PLAT-03 and covers CLR-01.

## DEC-06 · Figma variables: Brand colors + Brand theme (20 modes)

- **Why not modes per market:** the Figma plan allows 20 modes per collection. Splitting 78 markets across four collections breaks component binding (a layer bound to one collection can't switch to a market in another).
- **Brand colors** (Core file): one collection, one mode ("Value"), a folder per market: `TDP/navbar` … 78 markets × 8 roles = 624 variables. Names and code syntax match the tokens: iOS `MNGBrandPalettes.tdp.navbar`, Android `MngBrandPalettes.TDP.navbar`, Web `color.brand.tdp.navbar`. Each description has hex and RGB.
- **Brand theme** (Core file): 10 role variables (`navbar`, `navtext`, `tabbar`, `tabactive`, `tabinactive`, `action`, `alert`, `alerttext`, `buy`, `continue`) with 20 modes. Each mode aliases one market's Brand colors. Components bind to Brand theme; switching a frame's mode recolors the design. Markets without a mode use their Brand colors variables directly, or get swapped into a mode.
- **Picking the 20** (`scripts/select_theme_modes.py` → `data/figma-theme-modes.json`): Karl's required list (OCR, TDP, TCCDR, SS, MC, CT, TMN, TDH, TBH), then the most visually different market from each cluster not yet covered, then the most different overall. Skipped: BS, TB (decommissioned), TBCP, TROT (not using).

| Code | Market | Cluster | Why |
|---|---|---|---|
| OCR | Orange County Register | SCNG | required |
| TDP | The Denver Post | Denver | required |
| TCCDR | Canon City Daily Record | PMP - Weeklies | required |
| SS | Sun Sentinel | Tribune | required |
| MC | Morning Call | Tribune | required |
| CT | Chicago Tribune | Tribune | required |
| TMN | The Mercury News | BANG | required |
| TDH | Daily Herald | Tribune | required |
| TBH | Boston Herald | Boston | required |
| TOP | The Oakland Press | 21C / Mich | covers cluster 21C / Mich |
| TSAR | Saratogian | 21C / New York | covers cluster 21C / New York |
| TDCD | Delaware County Daily Times | 21C / Philly | covers cluster 21C / Philly |
| TTT | Times-Tribune | NEPA | covers cluster NEPA |
| TWDD | Woodland Daily Democrat | Norcal | covers cluster Norcal |
| TGT | Greeley Tribune | PMP | covers cluster PMP |
| TPD | The Press Democrat | Sonoma | covers cluster Sonoma |
| SGVT | San Gabriel Valley Tribune | SCNG | most different remaining |
| HC | Hartford Courant | Tribune | most different remaining |
| OS | Orlando Sentinel | Tribune | most different remaining |
| PAC | Petaluma Argus-Courier | Sonoma | most different remaining |

- **Duplicates skipped (Karl, 2026-10-21):** a cluster whose best pick would nearly duplicate a market already chosen (mean ΔE < 0.03) is skipped: 21C / Ohio (TNH ≈ OCR) and St. Paul (TSPPP = TMN). Their slots went to SGVT and OS. Brands with no cluster in either sheet (TBAN, TBE, TB, TBCP, TBHS, TCHW, TDPS) weren't treated as a cluster.
- **Daily Herald (TDH):** no app build yet, so it's added as a **provisional** market (`data/source/new-markets.json`): migration-sheet primary `#0072b4` plus standard-template defaults. White on `#0072b4` = 5.16:1 (AA); black selected tab on it = 4.07:1 (passes 3:1). Replace when the app ships.
- **Figma page:** Core file → **Color · Brand Theme** shows all 20 modes as mini app chrome bound to the theme variables.

## DEC-07 · Button pilot: Core component, shipped values kept

- **Colors:** keep the shipped colors: fill = Brand theme `action`, white label (`button.primary.label`). White fails 4.5:1 in 15 markets, and the iOS text link fails on white in 9. Both lists are **required changes** for the apps in `docs/IMPROVEMENTS.md` → CLR-04 (regenerated by the build).
- **Radius:** keep each app's shipped radius, as tokens: iOS `button.ios.primary.radius` 4 pt, or 5 pt + 1 pt border in the legacy-template markets (BS, DP, HC, MC, OS, SS, VP); Android `button.android.primary.radius` 0 (square). DSC-20 stays open.
- **Height:** keep each app's height, as tokens: iOS `button.ios.primary.height` 44 pt (**provisional**: not in the source), Android `button.android.primary.height` 60 dp. Future change: one height (IMPROVEMENTS BTN-01).
- **Label font:** the Button is a Core component, but the label stays per platform: iOS Open Sans Bold 14 uppercase, Android system font uppercase (Roboto Medium 14sp, **provisional**). Future change: one label style (IMPROVEMENTS BTN-02).
- **Android code** targets the View-based UI: XML resources and styles, not Compose.
- **Scope of the pilot:** Primary (enabled, pressed, disabled) and Text link. Disabled uses Android's shipped `#c1c8cb` / `#767676` on both apps (new on iOS). **Karl, 2026-11-10: Secondary and in-button Loading are not designed (CTRL-02 not pursued; neither app ships them).** Folding Continue into Primary is later (CTRL-02, DSC-24).
- **Provisional values** (iOS height, Android label weight and size, iOS link font, pressed state) are asked for in `docs/MISSING-ASSETS.md` 5.5.
- **Applied by:** `scripts/build_button_tokens.py` (after `build_tokens.py`) → `tokens/{core,ios,android}/button.tokens.json`, `data/button-spec.json`, `docs/components/BUTTON.md`; then `npm run build` → `MNGButtonTokens.swift` (iOS repo) and `tokens/res/values/mng_button.xml` (Android repo).

## DEC-08 · iOS is the default for unconfirmed mismatches

- **Rule (Karl, 2026-10-26):** wherever iOS and Android ship different brand colors and no source confirms one of them (migration sheet, Cluster Audit within ΔE 0.05), use the **iOS** value. This includes close mismatches (off by 1 in a channel). DEC-03 is final; the Apps team is not asked to confirm it (MISSING-ASSETS 3.3 closed).
- **What changed:** the 4 roles DEC-01's drift rule had set to Android without sheet confirmation now take iOS (`scripts/resolve_brand_colors.py`, evidence `ios-close`). Tab bars that follow the bar color follow along.

| Code | Market | Role | Was (Android) | Now (iOS) |
|---|---|---|---|---|
| SGVT | San Gabriel Valley Tribune | navbar, tabbar | `#b11e35` · 177, 30, 53 | `#b01f36` · 176, 31, 54 |
| TDPS | Denver Post Sports | navbar, tabbar, action | `#c75d14` · 199, 93, 20 | `#c75c14` · 199, 92, 20 |
| TEBT | The East Bay Times | navbar, tabbar | `#557fba` · 85, 127, 186 | `#5480ba` · 84, 128, 186 |

- **Unchanged:** values the migration sheet confirms (DEC-01 steps 1–2 with the sheet), values moved to the web color (DEC-02), and the Core breaking-news red (DEC-05).
- **Applied in:** tokens, Swift, Kotlin, the 3 flavor XML files, docs/BRAND-COLORS.md and the Figma Brand colors variables.

## DEC-09 · Typography (and components) match production

- **Rule (Karl, 2026-10-30):** what we build in Figma, and so what Claude builds from, must match what is in production. If that means rebuilding something exactly as it ships (for example a kicker label or a section-front cell), we rebuild it. Where there is no spacing, size or other token for a value yet, use the raw production value.
- **Fonts stay per platform, permanently** (Karl, 2026-10-30): iOS Spectral, Android PT Serif for headlines and article text, and each app's other fonts. Not a future change (TYPE-03 rejected).
- **Sizes:** each app keeps its shipped sizes (pt / sp) for now. One shared type scale is a future change (TYPE-04).
- **All styles:** all 63 iOS and 26 Android styles become tokens, code and Figma text styles, including the 56 that only one app has.
- **iOS legacy template** (BS, DP, HC, MC, OS, SS, VP): **superseded by DEC-10**: documented only, not built.
- **Naming:** Core owns the role names (`Article/Headline`, `Section front/Blurb` …). The same name exists in the iOS and Android files wherever both apps have the role, so mockups can swap libraries.
- **Not yet covered:** per-market font exceptions (e.g. NYDN, VP on iOS; the Open Sans group DP, SIT, TOD, TTT, VP on Android). They are kept as notes on each token (backlog item foundation/type-markets) and should be removed in the future (IMPROVEMENTS TYPE-05).
- **Applied by:** `scripts/build_type_tokens.py` → `tokens/ios/type.tokens.json`, `tokens/android/type.tokens.json`, `data/type-styles.json`, `docs/TYPE-STYLES.md`; `npm run build` → `MNGTypeStyles.swift` (iOS repo), `MngTypeStyles.kt` (Android repo).

## DEC-10 · iOS legacy template: acknowledged, not built

- **Rule (Karl, 2026-11-03):** the 7 iOS markets on TroncKit's older theme template (BS, DP, HC, MC, OS, SS, VP) are recorded in the design system, but nothing is built for them: no Figma styles, variants or variables, no tokens, no code. The template should go away (IMPROVEMENTS TYPE-01).
- **Where the values live:** `docs/LEGACY-TEMPLATE.md` (generated by `scripts/build_legacy_doc.py` from `data/legacy-template-type.json` and `data/source/button-shipped.json`): 19 text styles with different values, 7 legacy-only styles, and the button's radius 5 + 1 pt border.
- **Removed:** iOS type tokens and Swift `legacySpec` / `font(legacyTemplate:)`; button tokens `radius-legacy` / `border-legacy` and Swift `cornerRadius(forMarket:)` / `borderWidth(forMarket:)`; `MNGButton.swift` legacy border. Figma: iOS `Button/Primary` Template=Legacy variants and the legacy radius/border variables (pending: Figma files were not connected on 2026-11-03).
- **Replaces** the legacy parts of DEC-07 and DEC-09.

## DEC-11 · Layout spacing and touch targets

- **Signed off by Karl, 2026-11-10.**

- **Comparison:** `docs/SCALES-COMPARISON.md` (`scripts/compare_scales.py`): 34 roles; 4 the same on both apps, 1 close, 5 differ, 10 iOS only, 14 Android only. Neither app has a shared spacing scale in code.
- **Core tokens** (same on both apps): `space.cell.margin` 16, `space.cell.gap` 8, `space.article.side` 16, `grid.columns` 12. Figma Core collection **Spacing**.
- **Platform tokens:** iOS `space.ios.article.top` 20 / `top-tablet` 40, `size.ios.touch-min` 44 (collection **Spacing · iOS**); Android `space.android.article.side-landscape` 30 / `side-tablet` 75, `size.android.touch-min` 48 (collection **Spacing · Android**).
- **Not tokens:** radii and sizes that belong to one component (Continue 9, savings label 15, player controls 20, overlay close 40 …). Per DEC-09 they are used as raw production values when that component is built; they stay listed in the comparison.
- **Breakpoints:** not built yet. iOS has two disagreeing sets (LAY-01) and Android picks width classes by physical inches.
- **Code:** `MNGScaleTokens.swift` (`MNGScale`, iOS repo), `tokens/res/values/mng_scale.xml` (Android repo). Applied by `scripts/build_scale_tokens.py`.

## DEC-12 · Everything linked to tokens

- **Rule (Karl, 2026-11-03):** build breakpoints and tokens for each design system and its components, so that everything is linked to tokens. Replaces the "component values stay raw" part of DEC-11.
- **Breakpoints, as shipped** (`breakpoint.ios.*`, `breakpoint.android.*`; Figma collections **Breakpoints · iOS** / **Breakpoints · Android**): iOS front 668 / 835 / 1113 pt and item 769 / 1025 pt (both sets kept as shipped; **Karl, 2026-11-10: LAY-01 not pursued, document what exists**); Android width classes 4.1 / 6.1 / 7.8 / 10.4 inches (physical screen) and sw500dp / sw600dp.
- **Component metrics** (`component.ios.*`, `component.android.*`; Figma **Components · iOS** / **Components · Android**): every component-specific radius, size and inset from the style guides, e.g. Continue radius 9, savings label 15, checkbox 30, tab icons 26 × 23 / 24.
- **Core Button** now has an **iOS** and an **Android** mode in the Button collection (height 44 / 60, radius 4 / 0, label Open Sans Bold / Roboto Medium 14, tracking 0 / 1.25 px); every property of the component is bound. The invented 16 px side padding was removed (no production value).
- **Text links** in both platform files are bound to the platform touch target; code uses `MNGScale.sizeTouchMin` / `@dimen/mng_size_touch_min`.
- **Not tokens:** the iOS legacy template (DEC-10).

## DEC-13 · App shell (top bar, section tabs, bottom tab bar, banner, header band, status bar)

"App shell" is this project's name for what the registry and older docs call "App chrome" (Karl, 2026-11-03).

- **Sizes:** the style guides say bar heights, paddings and fonts in their previews are illustrative, so production sizes are not in the exports. Karl: **wait for the Apps team** (MISSING-ASSETS 5.6) before building the app shell components. Known already: top bar title (iOS Open Sans Bold 16), tab labels (iOS Open Sans Bold 10, Android Roboto 10), Android section tabs (Open Sans SemiBold 12), tab icon sizes (DEC-12).
- **Colors: each platform's production values** (exceptions superseded by DEC-14: majority values only) (`scripts/build_shell_colors.py` → `tokens/*/shell.tokens.json`, `data/shell-colors.json`):
  - **Core `navicon`** (top bar icon tint) = alias of `navtext`: both apps ship them equal in all 77 markets.
  - **iOS section bar** (`sectiontabbar`, `sectiontabtext`, `sectiontabselected`, `sectiontabindicator`): white bar, #333333 text and underline in 74 markets; BS, DP, NYDN use #2c2d2d / #000000. Figma iOS file: **Shell colors · iOS** (per market) + **Shell theme · iOS** (20 modes).
  - **Android section tabs and tab labels** (`sectiontab*`, `tablabelactive`, `tablabelinactive`): Android ships the section tabs in the top-bar colors and the tab labels in the tab-icon colors, so these roles **follow the Core roles** (navbar, navtext, tabactive, tabinactive) and inherit every Core color decision. Where production breaks that pattern the shipped value is kept: CT section tabs (white bar, #2c2d2d text, #004e87 selected); tab labels in DP, MC, NYDN, OS, TSAR. Figma Android file: **Shell colors · Android** (aliases of the Core library's Brand colors) + **Shell theme · Android** (20 modes).
  - Already Core: top bar navbar/navtext, tab bar tabbar/tabactive/tabinactive, banner alert/alerttext, iOS header band `header`, Android `statusbar` (both aliases of navbar since DEC-15).
- **Icons:** swappable icon slots, sized with the icon tokens, until the icon set exists (MISSING-ASSETS §1).


## DEC-14 · Remaining buttons and controls: majority values, native look

- **Majority rule (Karl, 2026-11-03):** build each color for the majority of markets and only note the markets that are exceptions. **Exceptions are not built.** Listed in `docs/CONTROL-EXCEPTIONS.md` (`scripts/build_control_tokens.py` → `tokens/*/controls.tokens.json`, `data/control-colors.json`).
- **Tints follow Core `action`** in most markets, so they need no new per-market tokens: iOS subscription option 74/77, notification Yes 74, settings switch 77, alert switch 77, offline switch 71, slider thumb 75, enable notifications 68; Android Buy 74/77, Continue 70, alerts enable 58, `MainStyle_Accent` 52 (closes PLAT-10 for the majority). **Karl, 2026-11-10: PLAT-04 (`buy`/`continue` = aliases of `action`) and PLAT-10 (`accent` = `action`) are settled by what is built under this decision** (docs/PLATFORM-OWNERSHIP.md).
- **Fixed colors become platform tokens** (hex · RGB): iOS unselected option #f1f1f1 · 241, 241, 241; labels #ffffff · 255, 255, 255; notification No #333333 · 51, 51, 51; slider track and ticks #999999 · 153, 153, 153; system switch off-track #e9e9ea · 233, 233, 234 and thumb #ffffff. Android switch off thumb #e5e5e5 · 229, 229, 229 and track #b9b9b9 · 185, 185, 185; unchecked checkbox #757575 · 117, 117, 117; savings label text #004e87 · 0, 78, 135.
- **Built now (fully specified):** Subscription option (Core component, iOS/Android modes in the **Subscription option** collection: radius 8/0, inset 16/14, Open Sans Bold 16 / Roboto 16 with a bold first line); Android Switch and Checkbox (Components · Controls); iOS Switch and Text size slider (pending in Figma, tokens done).
- **Native controls** are drawn to the system look and tinted by tokens (Karl), not redesigned.
- **Asked of the Apps team (MISSING-ASSETS 5.7):** fonts and heights for the notification prompt, account buttons, savings label, social sign-in, Android alerts enable and What's New buttons; colors of the segmented control and loading indicator.
- **Continue button (Karl, 2026-11-04): as shipped on each platform.** iOS: image button 159 x 55 pt (`component.ios.continue.*`), drawn in Figma as the image (action fill, chevron slot). Android: 152 x 54 dp, radius 9 (`component.android.continue.*`), Open Sans SemiBold 15 (`continue-label`), fill = action. Not a Core component. Future: IMPROVEMENTS BTN-03.
- **Code:** `MNGControlTokens.swift` (iOS repo), `tokens/res/values/mng_controls.xml` (Android repo).
- **App shell too (Karl, 2026-11-04):** the DEC-13 exceptions are no longer built. iOS section bar uses the majority values in every market; Android section tabs and tab labels follow the Core roles in every market. The 14 shipped exceptions (iOS BS, DP, NYDN; Android CT, DP, NYDN, TSAR) are in `docs/SHELL-EXCEPTIONS.md`. Future: IMPROVEMENTS CLR-08.


## DEC-15 · Header band (iOS) and status bar (Android) follow the top bar

- **Rule (Karl, 2026-11-05):** iOS `header` (section-front header band) and Android `statusbar` are **aliases of Core `navbar`** in every market (DEC-14 majority rule). Closes PLAT-05.
- **Why:** each app ships them equal to its own top bar in most markets: iOS header = nav bar in 69 of 77 (66 exact + TCHW, SIT, TEBT near-identical), Android status bar = top bar in 70 of 77. The tokens used to hold the raw shipped hex, which no longer matched the decided Core `navbar` in 54 iOS and 47 Android markets.
- **Exceptions (documented, not built):** markets whose app ships them different from its own top bar, mostly white-top-bar markets. iOS: DP, MC, NYDN, OS, SS, TSAR, TPD, VP. Android: DP, MC, NYDN, OS, SS, TSAR, VP. Each has a **suggested override** (the shipped color, which passes contrast) in `docs/SHELL-EXCEPTIONS.md`, and is drawn majority vs override side by side in Figma (iOS: Components · App shell › 01 · Header band exceptions; Android: › 01 · Status bar exceptions) so they read as open items, not just notes. On the majority build, 14 of the 15 fail contrast (white header text or light status-bar icons on a white bar). Future: IMPROVEMENTS CLR-08.
- **Changed:** `scripts/build_tokens.py` (alias tokens, shipped value kept in `$extensions.mng.shipped`), `scripts/build_shell_colors.py` (exceptions, `data/shell-colors.json` `role_exceptions`), Style Dictionary: `MNGBrandPalette.header` is now `navbar` (mng_apps_ios_ds), `MngBrandPalette.statusbar` and `@color/mng_brand_statusbar` → `navbar` (mng_apps_android_ds). Figma Android: `<M>/statusbar` (78, aliases of Core `<M>/navbar`) in Shell colors · Android and `statusbar` in Shell theme · Android. Figma iOS: `<M>/header` (78, aliases of Core `<M>/navbar`) in Shell colors · iOS and `header` in Shell theme · iOS (2026-11-05, once the iOS file was in front).
- **Overrides accepted (Karl, 2026-11-05: "accept everything"):** all 15 markets keep the color their app ships, as market override tokens (`data/shell-overrides.json` → `color.ios.<m>.header` / `color.android.<m>.statusbar` hex instead of the navbar alias). iOS header: DP #4050b6, MC #5c5b59, NYDN #4050b6, OS #1875be, SS #136283, TPD #9e0b0f, TSAR #5d5b59, VP #3f50b6. Android status bar: DP, MC, OS, SS, TSAR, VP #000000; NYDN #333333. Code: `MNGBrandPalette.headerOverride` (nil = navbar) in mng_apps_ios_ds; `MngBrandPalette.statusbarOverride` and the flavor XML in mng_apps_android_ds. Figma: those variables hold the hex; the samples show the majority (Core navbar) next to the accepted override, both live. Every other market still follows navbar, so a future navbar change does not reach these 15.
- **Android status-bar icons (Apps team, Ameer M., 2026-11-05 from code; confirmed on device 2026-11-10):** Android 14 and below: white icons (the main theme never sets `windowLightStatusBar`), so the accepted black/#333333 overrides are what those phones show. Android 15+: white status bar with dark icons in these 7 markets, i.e. the majority (navbar). The tokens describe Android 14 and below for now. **Karl (2026-11-06): build both versions once the Apps team confirms on a device**: keep the dark overrides for Android 14 and below, add a per-market status-bar icon style (light/dark) so Android 15+ uses navbar with dark icons, and add an Android 15+ mock-up to the samples. **Device check done (2026-11-10). Built 2026-11-10:** data/shell-overrides.json `statusbar_icons` → tokens `statusbar.android.<m>.icons` (Android 14 and below: light in all markets) and `icons15` (Android 15+: dark in DP, MC, NYDN, OS, SS, TSAR, VP; light elsewhere, inferred, MISSING-ASSETS 5.6). On Android 15+ the status bar color is navbar in every market. Code (mng_apps_android_ds): `MngBrandPalette.statusbar15`, `statusbarFor(sdkInt)`, `statusbarDarkIconsFor(sdkInt)`; flavor XML `@bool/mng_brand_statusbar_dark_icons` plus `res/values-v35/mng_brand_statusbar.xml` in the 7 markets (Android picks it on API 35+). Figma Android: Components · App shell › 01 now compares Android 14 and below (override variable, white icons) with Android 15+ (Core navbar, dark icons); builder `scripts/figma_role_exceptions.py` + `scripts/figma/build_role_exceptions.js`.
- **Android 15+ icon rule (Ameer M., 2026-11-10, `EdgeToEdgeUtil.java:30`):** dark icons only when the market's `NavigationBar_Background` is exactly `#FFFFFF`; every other market keeps white icons (confirmed on the Android 16 emulator, Denver Post). `icons15` is now computed from the Android export with that rule (`android15_dark()` in scripts/build_tokens.py and scripts/build_shell_colors.py), not from a hand list. Changed: **TSAR** `icons15` dark → light (its bar is `#F5F5F5`, 1.09:1, IMPROVEMENTS CLR-09); `MngBrandPalettes.TSAR` loses `statusbarDarkIcons15`, `flavors/tsar/res/values-v35` now sets `mng_brand_statusbar_dark_icons` false; other 70 markets: unchanged values, now confirmed.
- **TSAR production correction (Karl, 2026-11-10):** Saratogian gets a **white status bar (`#FFFFFF`) with dark icons on Android 15+**; assume the correction is in production (the 1cfb069a6 export and the EdgeToEdgeUtil rule give white icons on `#F5F5F5`, 1.09:1). Built from `data/shell-overrides.json` `production_corrections` (wins over the rule): `color.android.tsar.statusbar15` = #ffffff, `statusbar.android.tsar.icons15` = dark; Kotlin `MngBrandPalette.statusbar15Override` (new, null = navbar), `flavors/tsar/res/values-v35`; Figma Android variable `TSAR/statusbar15` (new, Shell colors · Android) bound in App shell › 01. TSAR top bar unchanged (`#F5F5F5`). Closes IMPROVEMENTS CLR-09; Ameer to confirm production.


## DEC-16 · System colors: majority tokens, every market documented

- **Rule (Karl, 2026-11-10):** system colors follow the DEC-14 majority rule. One set of tokens holds the majority values: Core where iOS and Android match (the 16 proposed pairs), per-platform otherwise; colors that follow a brand role are aliases of it. **Every market's palette is documented** (majority palette + that market's differences, grouped into palettes I01–I19 / A01–A29) in data, `docs/SYSTEM-COLORS.md` and Figma, but **not built as tokens**. An exception becomes a token only if Karl accepts it as a market override (as in DEC-15). Palette-group tokens were considered and dropped: apart from the majority group, almost every group is a single market.
- **Scale of the exceptions (data/system-color-comparison.json):** iOS 223 market/color exceptions in 36 of 96 system colors (3%), 59 of 77 markets have none, 71% come from the 7 legacy-template markets (BS, DP, HC, MC, OS, SS, VP). Android 228 in 40 of 114 colors (3%), 43 markets have none, 63% from NYDN, TSAR, CT, DP, OS, MC, SS, VP.
- **Android launcher icon background** (`ic_launcher_background`, 23 values) is a **market brand asset**, not a system color: documented per market in `docs/BRAND-COLORS.md`, no token.
- **Pairs (Karl, 2026-11-10):** 11 approved iOS/Android pairs become Core tokens (5 same value, 6 with a value per platform: the 4 settings colors and the sections menu name and divider, the last two logged as DSC-32/33). The alert topic rows (×4) and the offline header are different designs on the two apps: platform-only. MISSING-ASSETS 3.4 closed.
- **Built (step 2):** `scripts/build_system_tokens.py` → `tokens/core/system.tokens.json` (11), `tokens/ios/system.tokens.json` (77 + 8 that follow a brand role), `tokens/android/system.tokens.json` (84 + 19 that follow), `docs/SYSTEM-TOKENS.md`. Brand-following colors are not tokens of their own: the code reads the market palette (Android `accent` is built as `action`, DEC-14). iOS colors the app leaves unset use the UIKit default (`UIColor.separator`, `.systemGreen`). Code: `MNGSystemColors.swift` (mng_apps_ios_ds); `MngSystemColors.kt` and `res/values/mng_system_colors.xml` (mng_apps_android_ds). Figma: Core **System colors** collection (iOS/Android modes), **System colors · iOS** / **· Android** in the platform files (scripts/figma/build_system_variables.js).


## DEC-17 · Ownership buckets and icon names (PLAT-01, PLAT-08, PLAT-09)

- **PLAT-01 approved (Karl, 2026-11-10):** the ownership rule is the five buckets in CLAUDE.md: Core, Core per-platform value, Core alias, iOS only, Android only. The "Core + platform variant" rows in docs/PLATFORM-OWNERSHIP.md mean Core per-platform value.
- **Icon principle (Karl):** ideally one set of icons, or at least **one set of icon names** across both apps; where a glyph differs by platform, the name stays the same.
- **PLAT-08 approved:** one Core "text size" icon; iOS keeps its smaller/larger glyphs as a platform variant (DSC-31). Built with the icons, once the Apps team answers MISSING-ASSETS §1.
- **PLAT-09 rejected:** the Android special-section save star and the iOS bookmark are platform-specific for now, so neither is dropped. Both stay under one icon name (Saved). DSC-30 is accepted as a platform difference, not an app fix.
- **Changed:** docs/PLATFORM-OWNERSHIP.md (PLAT-01/08/09), docs/DISCREPANCIES.md (DSC-30/31), scripts/icon_platform_map.py notes → data/icon-platform-map.json, docs/REGISTRY.md.
- **Combined name list (2026-11-10, Karl: document what each app does today):** `scripts/build_icon_names.py` → `data/icon-names.json`, `docs/ICON-NAMES.md`; Figma Core **Icons · System Comparison › 05 · Icon names**. 61 purposes → 60 names (lowercase, hyphens, named for the job; prefixes `tab-`, `enews-`, `brand-`); only `saved` is shared (bookmark + Android special-section star). Glyphs as shipped; native-equivalent suggestions left out. Names are proposals for Karl to review.
- **Names approved (Karl, 2026-11-11):** all 60 names in docs/ICON-NAMES.md are final as proposed, including the shared `saved` and the `tab-`, `enews-` and `brand-` prefixes. Glyphs and the Icon component still wait on the Apps team (MISSING-ASSETS §1). Changed: scripts/build_icon_names.py and scripts/figma_icon_names.py (status text), data/icon-names.json, docs/ICON-NAMES.md, Figma Icons · System Comparison › 05 intro, backlog.
- **One combined list (Karl, 2026-11-10: "combine as much information as possible into one list"):** Figma **05 · Icon list** replaces the names-only 05 and carries everything from 02 (Comparison grid) and 04 (Platform ownership): name, purpose, bucket, what each app ships, notes and Apps team questions, plus reference columns (nearest SF Symbol / Material Symbol / Font Awesome glyph, copied from 02, and the October recommendation, labeled not decided). `data/icon-names.json` has a `reference` block per icon; docs/ICON-NAMES.md has the same columns. **02 and 04 moved to a new page Icons · Archive** (Karl, 2026-11-10: go ahead), kept as the source of the glyph previews; 05 now sits where 02 was.


## DEC-18 · Style-guide extras: tracked and documented as shipped

- **Rule (Karl, 2026-11-10):** the items in the Apps team style guides that were not tracked go into the registry and are documented as shipped, as long as the Apps team is not needed. Nothing new is designed; majority values only, exceptions documented (DEC-14/16); everything drawn is bound to tokens (DEC-12).
- **Built:** `data/source/style-guide-extras.json` (copied from both guides) → `scripts/build_guide_extras.py` → `data/guide-extras.json`, `docs/GUIDE-EXTRAS.md`, `tokens/android/guide-extras.tokens.json`. New tokens: Android ad slot sizes `component.android.ad.banner-phone` 320 × 50, `banner-tablet` 728 × 90, `box` 300 × 250 (dp); PageSuite eEdition colors `color.android-system.eedition.tab-container` #ffffff, `tab-text` #ffffff, `tab-text-inactive` #999999, `brand` #0a1633 (fixed in all 77 markets). Code (mng_apps_android_ds): `mng_scale.xml`, `MngSystemColors.kt`, `mng_system_colors.xml`.
- **Registry** (`scripts/component_platform_map.py`): What's New Continue button (Android), Ad slots (Core, per-platform value), Home-screen widget (Android), eEdition colors (Android), Non-icon images (Core + variant, tracked, not drawn). The Alerts enable button was already the Android side of Notification prompt buttons.
- **Figma:** Core Layout · iOS vs Android › 02 · Ad slots; Android Components · Button › 04 · What's New Continue (as shipped); Android page Layout · Ads, widget, eEdition › 02 widget colors, 03 eEdition colors, 01 ad slots (drawn from the size variables; waits on the Core ad/background import in the Android file). Android variables: Components · Android `ad/*` (6), System colors · Android `eedition-*` (4).
- **Asked of the Apps team:** iOS ad sizes (MISSING-ASSETS 5.9), widget night colors and layout (5.10); What's New height and label size stay in 5.7.


## DEC-19 · Request list: open questions only, numbered with no gaps

- **Rule (Karl, 2026-11-11):** docs/MISSING-ASSETS.md lists only open questions. Numbers stay consistent, not stable: when items are answered or dropped they are removed and the rest renumbered, and every reference follows.
- **Removed:** old 1.7 (Android icon set: exports in the Android style guide; masters are in 1.1), 3.3 (iOS-default brand colors, DEC-08), 3.4 (system-color pairs, DEC-16), 5.1 (button states, CTRL-02 not pursued), 6.1 (Android source received), and the answered part of old 5.6 (Android status-bar icons, DEC-15).
- **Old → new:** 1.8 → 1.7 · 1.9 → 1.8 · 1.10 → 1.9 · 1.11 → 1.10 · 1.12 → 1.11 · 3.5 → 3.3 · 5.2 → 5.1 · 5.3 → 5.2 · 5.4 → 5.3 · 5.5 → 5.4 · 5.6 → 5.5 · 5.7 → 5.6 · 5.8 → 5.7 · 5.9 → 5.8 · 5.10 → 5.9 · 6.2 → 6.1. Unchanged: 1.1–1.6, 2.1–2.2, 3.1–3.2, 4.1–4.5. Dated entries above this one and PROGRESS log lines before 2026-11-11 use the old numbers.
- **Changed:** references in scripts, data, generated docs, tokens and generated / component code in all three repos (scripts renumbered, outputs regenerated); Figma text that cites the list; CLAUDE.md rule 7.


## DEC-20 · Question numbers kept with gaps; first iOS answers recorded

- **Rule (Karl, 2026-11-18):** when a question in docs/MISSING-ASSETS.md is answered, remove it but do not renumber the rest, so the questions still being clarified keep the numbers the Apps team already quoted. This is an exception for this question list only, until every question on it is done; then it is renumbered once. CLAUDE.md rule 7 stays as written (Karl: don't change the rule).
- **Source:** Ameer Moukadam's answers on DREAMT-4718 (2026-11-18, TroncKit `f79fe3339`, iOS style guide v21), copied to data/source/apps-team-answers/2026-11-18-DREAMT-4718-ios.md.
- **Removed (answered, accepted by Karl):** 1.2 (ManageSubscriptionIcon is the blank 100 pt logo on the Manage Subscription modal → IMPROVEMENTS ICON-04), 1.5 (no separate designs; platform symbols are fine → ICON-NAMES notes), 3.1 (unset iOS colors are the system defaults → SYSTEM-COLORS), 4.2 (6 article sizes ×0.85–×1.60, or the iOS text size), 4.3 (Light used in 3 places; ExtraBold only measured, never drawn; italics unused).
- **Narrowed to Android (iOS half answered):** 1.1, 4.4, 5.1, 5.2, 5.3, 5.4, 5.5, 5.6.
- **Follow-ups asked:** 1.3 (which Saved tab icon was intended), 1.4 (which 2 markets override Font Awesome tab icons, image set names, files), 2.1 (all logo files).
- **Second pass (Karl, 2026-11-18):** closed 1.6 (one tinted icon per set works on iOS → IMPROVEMENTS ICON-02 note), 1.9 (tournament symbols → ICON-NAMES), 2.2 (shared `mng-top-image-view` onboarding image → component map), 3.2 (no dark mode plans → backlog), 5.7 (checkbox images centered at natural size, `Uncheck-Grey` unused → docs/components/CHECKBOX-IOS.md), 5.8 (iOS ad sizes same as Android, no sticky banner → docs/GUIDE-EXTRAS.md, component map; backlog unblocked). Structured copy for the scripts: data/source/apps-team-answers/2026-11-18-DREAMT-4718-ios.json.
- **Follow-ups (second pass):** 1.7 asks the Apps team to get Patrick Carr's For You icon and where it lives; 6.1 now asks for the iOS export at `f79fe3339`.
- **Third pass (Karl, 2026-11-18):** closed 1.7 (no For You master exists; the icon Patrick has is the newspaper icon, so that request moved into 1.8). 4.1 now asks for NYDN's three Open Sans Condensed files (Figma already has Bold, Light and Light Italic from Google Fonts); 6.1 also asks for the bundled font files.
- **Fourth pass (Karl, 2026-11-18):** closed 1.11. Brand marks are documented as they ship (bundled PNGs; 4 iOS Author Profile SVGs); missing vectors are marked in docs/ICON-NAMES.md and are not sourced from the vendors. Android vectors stay with 1.1. Android subhead applied: PT Serif Regular 14sp, NYDN Open Sans Regular.
- **Still with Karl:** 1.8 (asked again 2026-11-18: which e-edition tab name and icon ship at `f79fe3339`, and whether it is in the export), 1.11 (revisit before acting), 4.1 (compare the NYDN Open Sans Condensed files with Google Fonts in Figma; Karl loads the files). The iOS primary button is under review: iOS Figma file, Components · Button › 03 · iOS buttons as shipped and 04 · Primary button: our spec vs what ships (data/button-ios-review.json, scripts/build_button_ios_review.py, scripts/figma_button_ios_review.py); no rebuild yet.
- **Also recorded:** DSC-34 (iOS Manage subscription button white on white in 7 markets); login is the Auth0 Universal Login page on both apps, so the native Log In / Register and social sign-in buttons are not shown in production (component map; the iOS primary-button spec from DEC-07 came from that unshown button); iOS 26 tab bar titles NEWS / YOU (component map).
- **Not changed yet (Karl):** Figma, the style guides, tokens and type styles. The iOS answers for 4.4, 5.4, 5.5 and 5.6 are recorded but not built; they come from `f79fe3339`, newer than our iOS export.
- **Fifth pass (Karl, 2026-11-19, Android answers on DREAMT-4719, Rajal Patel; source copy data/source/apps-team-answers/2026-11-19-DREAMT-4719-android.md and .json):** closed 1.10 (Android skips 10 s with Media3 icons → skip icons are Core, per-platform value: iOS 15 s, Android 10 s), 3.3 (`Settings_Background` is never seen: the screen is white in every market → SYSTEM-COLORS note), 4.5 (NYDN `.ttff` falls back to Roboto Regular, MC strings unused → IMPROVEMENTS TYPE-06), 5.1 (elevation) and 5.2 (motion) → component map, 5.9 (widget night colors, size, layout → tokens `color.android-system.widget-night.*`, GUIDE-EXTRAS). Applied: Android top bar title text style (Roboto Medium 16sp caps, token `type.android.top-bar-title`, Kotlin `TOP_BAR_TITLE`; added from the answers by scripts/android_answered_type.py), shell sizes, button and control values, segmented and loading colors (component map). **TSAR status bar:** production shows white icons on #F5F5F5 on Android 15+, so Karl's 2026-11-10 production correction is removed (tokens, Kotlin, values-v35 XML, Figma); CLR-09 back to PROPOSED.
- **Mixed signals asked again (Karl: the Apps team may only see part of the picture), same numbers:** 4.4 ("20dp" title on two screens: unit), 5.4 (paywall is a Material3 screen with sentence case, but Subscribe is all caps; all subscription options bold vs the guide's "Monthly bold"), 5.5 (banner height not given; 14sp section tabs on notifications in the export), 5.6 (Alerts Enable #FF6859 "in every market" vs per-market `Alerts_Enable_Button_Background` in the export; What's New `whats_new_button_color` vs the CT, NYDN and VP drawable colors; account bottom-sheet buttons and savings label not covered). Open Android: 1.1, 4.4, 5.3 (screenshots to come), 5.4, 5.5, 5.6.
- **Skip icon names (Karl, 2026-11-19):** `skip-back-15` / `skip-forward-15` are not renamed. The 15 s vs 10 s difference is logged as DISCREPANCIES DSC-35.
- **Seventh pass (Karl, 2026-11-19: "update everything everywhere"):** the Android style guide's data (version 1795110354-0c21, still `1cfb069a6`) re-copied into data/source: android-type.json App group (+6 styles: toolbar-title, breaking-news, button-label, subscription-option, whatsnew-label, segmented-label; nav-label and section-tab notes) and android-scales.json (+7 size tokens, new elevation group). `android-markets.json` is byte-identical to the guide's markets.json. New tokens: type.android.* (32 styles), component.android.top-bar / section-tabs / bottom-nav / widget / elevation.*; Kotlin MngTypeStyles + mng_scale.xml regenerated (mng_apps_android_ds). The temporary scripts/android_answered_type.py is removed. Figma: Android text styles (32) and specimen rows, Components · Android variables (11 new), System colors · Android widget-night-* (4), widget table swatches bound; Core Type · iOS vs Android 02 (+4 rows) and 03 (+1 row), summary counts.
- **Sixth pass (2026-11-19, Android style guide 1795110354-0c21, updated by Rajal Patel with the answers; DREAMT-4719 comment 276747):** the guide settles three of the fifth-pass follow-ups, so they are closed: 4.4 (the 20dp AppCompat title on two screens is fixed dp on purpose), 5.5 (breaking-news banner: 10dp padding, close 40dp, 2dp white line, height follows the content; section tabs confirmed 12sp, no 14sp variant), and the What's New part of 5.6 (CT, NYDN and VP drawable overrides confirmed). Still mixed, kept: 5.4 (paywall text case; Monthly-only bold vs all bold), 5.6 (Alerts Enable #FF6859 "in every market" vs per-market values in the export; account and savings label sizes). New: **3.4** (Android dark mode: the guide says Settings, web views, login/paywall and Your News topics follow the device's dark setting, while the iOS answer says all apps are light only; new number in the current list, unrelated to the 3.4 closed on 2026-11-10 before the 2026-11-11 renumbering). Also recorded: TSAR redefines `@color/white` as #F5F5F5 (why its status bar stays off-white), `BreakingNews_Banner_Background` is never used, Android NYDN uses Google's legacy static Open Sans Condensed (added to 4.1), only the Home tab icon is per market on Android (added to 1.4), Android article text-size bugs (IMPROVEMENTS TYPE-07). No ticket comments posted yet (Karl: finish everything here first).
- **Eighth pass (Karl approved the plan, 2026-11-19; Ameer Moukadam, DREAMT-4718 comment 276765, source copy data/source/apps-team-answers/2026-11-19-DREAMT-4718-ios.md and .json):** closed every iOS question:
  - 1.3: there is no Saved tab (Saved is a segment of the YOU tab); the `"saved"` call is dead code → IMPROVEMENTS ICON-03 withdrawn.
  - 1.4: no market overrides the Font Awesome tab icons; the 9 Home and 11 For You PNGs were sent (README in data/source/ios-guide-f79fe3339/tab-icons-README.md) → ICON-NAMES notes.
  - 1.8: NEWSPAPER is the fifth tab in all 78 markets, image set `tab-enews`, opens the PageSuite reader. Patrick Carr's newspaper icon: Karl asks Patrick directly (not an Apps team question).
  - 2.1: logo files for all 78 markets (81 vectors, otherwise the largest PNG).
  - 4.1: NYDN's Open Sans Condensed is Bold v1.11, Light v1.10 (same as Android) plus Light Italic v1.10; all bundled fonts sent.
  - 5.10: answered → DEC-22.
  - 6.1: the export at `f79fe3339` → data/source (markets.json, ios-tokens.json, ios-type.json, ios-scales.json), scripts re-run.
  - 5.3 (Android): Rajal Patel emailed the screenshots (2026-11-19, `5_3_screenshots.zip`, too large for the mail tool; Karl adds them to downloads/).
- **Corrections in the same answer:** iOS spinner colors (TDP #F7A430 orange; 11 colors in all, docs/SHIPPED-SPECS.md); the meter paywall reads "TRY ONE MONTH FREE" and "Already a Subscriber? Log in to your <market> account" (whole sentence underlined) in all 78 markets.
- **What the export changed:** TDH (Daily Herald) ships on iOS, so its brand roles take the iOS values as shipped (action #000000, was the provisional #0072b4); Android has no TDH build yet. New optional `tabBarDarkSelectedTintColor` (TDC, TWDD #C3EED8) is documented only (docs/SHELL-EXCEPTIONS.md), since unset markets get an accent iOS 26 derives. 11 new iOS text styles and 23 new iOS sizes are tokens now (type.ios.*, component.ios.*). Every other value for the original 77 markets is unchanged (checked).
- **Still open:** 1.1, 1.12, 3.4, 5.4, 5.6.
- **Ninth pass (Karl, 2026-11-19, Android screenshots for 5.3, source note data/source/apps-team-answers/2026-11-19-DREAMT-4719-screenshots.md):** closed 5.4 (the meter paywall purchase button is all caps; subscription options are sentence case and every option is bold, TDP and VP). 5.6 narrowed to the Alerts Enable fill and the account bottom-sheet buttons; the savings label is documented from the VP screenshot (text and outline in the market color), and the ticket says the style guide's #004E87 is wrong. New 5.11: the Android log-in link color is white in OS, SS and TSAR (`Paywall_LoginButton_Text`), so is it visible there? The newspaper icon stays with Patrick (Karl asks on Slack).
- **Newspaper icon (Karl, 2026-11-19):** Patrick Carr's NewspaperFinal.png is the shipped iOS `tab-enews` (same drawing, same #999999; Core Icons › 06). No question for Patrick; no vector exists on iOS (1.1).

## DEC-21 · Ownership review, 2026-11-19 (one page at a time)

- **Rule (Karl, 2026-11-19):** a role or item stays in Core only if it exists in both apps. If only one app has it, it goes to that app's platform file.
- **Colors (Core Color · Market Palettes › 05), approved with one change:**
  - Core: navbar, navtext, tabbar, tabactive, tabinactive, action, alert.
  - `buy`: stays a Core alias of `action`. Both apps have it (iOS `paywallViewPurchaseButtonColor`, Android `Paywall_BuyButton_Background`).
  - `continue`: moves to **Android only**, as an alias of `action` inside the Android file. iOS has no continue color (its Continue button is pre-colored `Continue-*` PNGs); Android ships `btn_continue`.
  - iOS only: `header`. Android only: `statusbar`, `accent`.
- **Not moved yet.** The moves (Core tokens, Swift `continueButton`, Kotlin, Figma Core Brand theme and platform variables) are done together after all ownership pages are reviewed, with a plan for Karl first (rule 3).
- **Second rule (Karl, 2026-11-19):** if the two apps do different things for the same purpose, each app's item goes to its own platform file, even when both have one.
- **Icons (Core Icons · System Comparison › 05), approved with these changes:** 32 Core, 26 iOS only, 5 Android only (was 32 / 23 / 2 plus 4 Core per-platform).
  - Digital tab dropped: it no longer ships (Apps team, 2026-11-18).
  - Text size: `text-size` is Android only (one icon, 4-step list); `text-size-smaller` / `text-size-larger` are iOS only. Supersedes PLAT-08.
  - Skip: `skip-back-15` / `skip-forward-15` are iOS only (names unchanged); new names `skip-back-10` / `skip-forward-10` for Android's Media3 icons, Android only. DSC-35 (interval) stays open.
  - Amazon sign-in icon: stays Core for now; asked the Apps team whether it shows anywhere (new MISSING-ASSETS 1.12).
  - Every iOS-only and Android-only icon now names its equivalent on the other app (or "none") in its note.
- **Components (Core Components · Platform Ownership › 02), split per platform (Karl, 2026-11-19):** text size setting (iOS 6-step slider / Android 4-option list), Manage subscription buttons (iOS modal / Android bottom sheets), breakpoints (iOS window width / Android physical inches), elevation (iOS shadows / Android elevation) and motion. Each now has an iOS-only row and an Android-only row naming the other as its equivalent (data/component-platform-map.json; backlog ids `*-ios` / `*-android`). Savings label (the paywall discount label, e.g. "70% savings"): stays Core, per-platform value (Karl, 2026-11-19).
- **All three ownership pages approved (Karl, 2026-11-19).** Moves to the platform files follow the plan in PROGRESS (batch), after Karl's OK (rule 3).
- **Moved (2026-11-19, PROGRESS log):** color roles are done: Core keeps navbar, navtext, tabbar, tabactive, tabinactive, action, alert (+ alerttext) and the `buy` alias; `continue` and `statusbar` are in tokens/android, `header` in tokens/ios; Swift `continueButton` removed; Figma Android `continue` variables and theme, Core Brand theme `continue` deleted. Icons and the split components have no built assets yet: they are created directly in their owner's file when built.

## DEC-22 · iOS primary button = the meter paywall purchase button

- **Rule (Karl approved the plan, 2026-11-19):** the iOS primary button matches the purchase button every market shows (Apps team, MISSING-ASSETS 5.10): 45 pt (constraint is at least 45; always 45 in practice), radius 8, a 0.7 pt border in the fill color, Open Sans Bold 14, always uppercase, white label, fill `paywallPrimaryActionColor` (= Core `action`). No legacy-template difference. Text link: `paywallLinkColor`, Open Sans Regular 14, the whole sentence underlined (11 pt in BS, DP, HC, MC, OS, SS; 12 pt in NYDN, VP: documented only).
- **Replaces:** DEC-07's iOS values (radius 4; legacy 5 + 1 pt border; 44 pt provisional; link without underline), which came from the native Log In / Register buttons that production never shows.
- **Changed:** data/source/button-shipped.json (previous values kept under `previous`), data/button-decisions.json, tokens/ios/button.tokens.json (`border-width` added), Swift `MNGButtonTokens` + `MNGPrimaryButton` / `MNGTextLinkButton` / `MNGPrimaryButtonStyle` (iOS repo), docs/components/BUTTON.md, docs/LEGACY-TEMPLATE.md, IMPROVEMENTS BTN-01, the iOS Figma Button component. scripts/build_button_ios_review.py is frozen (its data file is the record of the 2026-11-18 review).

## DEC-23 · Android text link color per market (superseded by DEC-24)

- **Rule (Karl, 2026-11-19):** the Android paywall log-in link takes each market's `Paywall_LoginButton_Text` (70 of 77 #56A1DD; DP and MC #4FA8D1, NYDN #4591E0, VP #005F7E; OS and SS #FFFFFF, TSAR #F5F5F5, asked in MISSING-ASSETS 5.11). TDH has no Android build: it follows its iOS link (provisional).
- **Why:** the Android screenshots (TDP #56A1DD, NYDN #4591E0) show this key. Our token was #000000 (`Paywall_Text` / `underline_paywall_login`, from the style guide's Buttons table), which was wrong.
- **Changed:** data/source/button-shipped.json (previous value kept), `button.android.link.color.<market>` (tokens/android/button.tokens.json), Android XML (`mng_button_link` default = majority in values/mng_button.xml, per market in each flavor's mng_brand_colors.xml; mng_apps_android_ds), docs/components/BUTTON.md, IMPROVEMENTS CLR-04 (76 of 78 Android links fail 4.5:1 on white; #56A1DD is 2.67:1), the Android Figma Text link (one variable per market mode).

## DEC-24 · Android text link color = the `link` color resource (replaces DEC-23)

- **Rule (Karl approved, 2026-11-24):** the Android paywall log-in link takes each market's `link` color: #56A1DD in 73 of 77, DP and VP #004E87, MC #000000, NYDN #4591E0. It is underlined and always on the white paywall screen. TDH has no Android build: it follows its iOS link (provisional, unchanged).
- **Why:** the Apps team (Rajal Patel, DREAMT-4719 comment 276938, 2026-11-23, MISSING-ASSETS 5.11) says the link is drawn in `link` (PaywallManagerImpl.java:165) and `Paywall_LoginButton_Text` is not used by any code. DEC-23 had inferred `Paywall_LoginButton_Text` from the TDP and NYDN screenshots, where the two keys happen to match. Our export at `1cfb069a6` agrees with the answer; the Android style guide (version `1795459789-4808`) now says the same.
- **Changed:** data/source/button-shipped.json (DEC-23 value kept under `previous`), scripts/build_button_tokens.py (reads `link`), `button.android.link.color.<market>` for DP, VP, MC, OS, SS and TSAR, Android XML (6 flavors' mng_brand_colors.xml; default comment 73 of 78; mng_apps_android_ds), the Text link style comment (mng_button_styles.xml), style-dictionary.config.mjs comments, docs/components/BUTTON.md, IMPROVEMENTS CLR-04 (74 Android markets fail 4.5:1 on white: #56A1DD 2.79:1, NYDN #4591E0 3.29:1; DP, VP and MC pass), the Android Figma Text link · Android variables. The "invisible link in OS, SS and TSAR" bug report item is withdrawn.
- **Still documented as shipped:** `Paywall_LoginButton_Text` stays in the system colors (DEC-16) as an exported value, noted as unused by code.

## DEC-25 · Android savings label as shipped; the question list is closed

- **Rule (Karl approved, 2026-11-24):** the Android savings label is built as shipped (Rajal Patel, DREAMT-4719 comment 277025, 2026-11-24; MISSING-ASSETS 5.6): "<n>% savings", Roboto Bold 14sp (system default size and family), hidden when there is no saving, the same in every market; the pill wraps the text with 15dp / 5dp padding (about 29dp tall), white fill, a 2dp border in the market buy color, radius 15, 50dp from the right edge, overlapping the top edge of the Yearly option. The text color is `btn_blue`, which equals buy in 72 of 77 markets; BS #779DCF, DP #4FA8D1, TDP #000000, TPD #000000 and TSAR #000000 differ (checked against the `1cfb069a6` export).
- **Replaces:** the 2026-11-19 reading from the VP screenshot (text = buy everywhere). The Android style guide's #004E87 is corrected (version `1795544871-b15c`).
- **Changed:** data/source/apps-team-answers/2026-11-24-DREAMT-4719-android.*; tokens/android/controls.tokens.json (`savings-label-text` follows buy by default with `android-control-override` values for the 5 markets, `savings-label-border`, type `savings-label`), tokens/android/scale.tokens.json (`component.android.savings-label.padding-horizontal`, `padding-vertical`, `border-width`, `end-margin`), Android XML (mng_controls.xml, mng_scale.xml, 5 flavors' mng_brand_colors.xml; mng_apps_android_ds), style-dictionary.config.mjs, SHIPPED-SPECS, SCALES-COMPARISON, TYPE-COMPARISON, the component map, backlog (savings label unblocked), IMPROVEMENTS CLR-10 (text contrast), the bug report.
- **Question list closed (DEC-20 ends):** every question in docs/MISSING-ASSETS.md is answered, so there is nothing left to renumber. References such as "MISSING-ASSETS 5.10" in docs and code keep pointing to the question as numbered on 2026-11-19 and quoted in the two tickets (the old-to-new key is: each old number → answered, see the dated answer files in data/source/apps-team-answers/). New questions restart at 1 in each section (rule 7).

## DEC-26 · Icons: vectors only, no Font Awesome, one set where the apps agree

- **Rule (Karl, 2026-11-25):**
  1. Every icon and graphic in the design system is a vector. Shipped PNGs are replaced with vectors traced from them and checked against the shipped image (overlay at shipped size); anything that does not match closely goes to Karl, not hand-tweaked.
  2. **No Font Awesome.** The 7 glyphs iOS draws from Font Awesome 5.15.1 (`search`, `bookmark`, `home`, `bars`, `bell`, `chevronUp`, `chevronDown`) are replaced with SF Symbols, the iOS platform set. None is an exact match (comparison 2026-11-25: Font Awesome is solid and heavier), so Karl picks the SF Symbol, fill and weight for each. Font Awesome is also dropped as a reference column (ICON-NAMES, Figma Core Icons › 05).
  3. One icon set where both apps draw the same shape; a platform set only where they really differ (DEC-17 names stay).
  4. What ships today stays documented as shipped (rule 1): "iOS today: FA home" etc. remain in ICON-NAMES.
- **Approves:** IMPROVEMENTS ICON-01 step 4 (retire Font Awesome on iOS).
- **SF Symbols:** the earlier export (assets/sf-symbols) is raster only; true vectors come from scripts/sf_symbols_vectors.swift, run by Karl on his Mac. Apple's licence allows SF Symbols in mockups of Apple-platform apps; they stay out of the repos while the repos are public (all three were public on 2026-11-25; Karl wants them private or org-only).
- **Changed:** scripts/build_icon_names.py, scripts/figma_icon_names.py (Font Awesome reference removed), docs/ICON-NAMES.md, data/icon-names.json, Figma Core Icons › 05 (column removed), IMPROVEMENTS ICON-01.

## DEC-27 · Behavior specs are written as Gherkin

- **Rule (Karl, 2026-11-24 pilot, 2026-11-25 rollout):** component behavior (states, platform differences, per-market rules, contrast targets) is written as Gherkin scenarios, generated from the same data as the specs (rule 6). Anatomy, tokens and per-market value tables stay as tables. Markets that miss a target today are tagged `@known-issue` with their IMPROVEMENTS or DSC ID, beside the target, never instead of it (rule 1).
- **Files:** docs/components/button.feature (scripts/gherkin_button.py, embedded in BUTTON.md › Behavior), docs/components/app-shell.feature and controls.feature (scripts/gherkin_specs.py, embedded in SHIPPED-SPECS.md › Behavior). All parse with the official Gherkin parser (gherkin-official): 120 + 13 + 60 test cases.
- **Next specs to convert as they are built:** checkbox (iOS), What's New, icons (once the Icon component exists).

## DEC-28 · Icon inventory follow-ups: mis-filed PostKit and eNewspaper files, an SVG for every icon name

- **Rule (Karl, 2026-11-25), after the inventory (docs/ICON-SOURCES.md):**
  1. `button-rewind` / `button-fastforward` (PostKit player) show a 15-second skip, not rewind / fast forward. They are `skip-back-15` / `skip-forward-15`, **iOS only**, as SVG (traced), not PNG. The names `rewind` and `fast-forward` are gone.
  2. `video-fullscreen-close` (two inward arrows) is right as drawn: its own name `exit-full-screen` (iOS only, was under `close`), traced to SVG.
  3. `gif-play` (a "GIF" badge, not a play button) is not carried into the DS: reported as a bug to delete (BUG-REPORT), and the Apps team is asked where it shows (MISSING-ASSETS 1.1).
  4. `menu-line` (a dotted curved arrow, was under `menu`) is `enews-coach-arrow` (iOS only), used as the traced SVG, not the PNG. Where and how the app applies it is asked (MISSING-ASSETS 1.2).
  5. `player-error-image` and `player-offline-image` are the same drawing: one SVG, `player-error` (iOS only), for both states.
  6. Every icon name gets an SVG in the DS, in Core or the platform that uses it, whether or not the code builds it. Where the platforms draw different versions, each platform gets its own. Names with no shipped file: iOS ones use the SF Symbol SVGs from Karl's Mac (git-ignored while the repos are public); Android `skip-back-10` / `skip-forward-10` use Material Symbols `replay_10` / `forward_10` (Apache-2.0, so they can live in the public Android repo); the Android notification icons are asked of the Apps team (MISSING-ASSETS 1.3).
- **Trace check (DEC-26 rule 1, made concrete):** scripts/trace_icons.py renders each SVG at the PNG's size and compares coverage. Pass: soft IoU (per-pixel coverage overlap) ≥ 0.90, and for two-tone icons the light glyph ≥ 0.90. The first rule tried (IoU of 50 % masks ≥ 0.93 and mean coverage difference ≤ 0.06) failed `exit-full-screen` and `enews-coach-arrow` only because their stroke edges sit on half pixels; both match by eye (overlay sheet sent to Karl). First 5 traces: skip-back-15 0.993, skip-forward-15 0.993, player-error 0.999 (glyph 0.998), exit-full-screen 0.915, enews-coach-arrow 0.916.
- **Where the SVGs live:** iOS-only traces in mng_apps_ios_ds/icons/traced/, Android Material symbols in mng_apps_android_ds/icons/material/ (with the licence), Core traces in this repo's icons/traced/ (none yet).
- **Changed:** scripts/icon_comparison.py (Close, Play, Sections / menu no longer list those files; 3 new purposes), scripts/icon_platform_map.py, scripts/build_icon_names.py (62 names: −rewind, −fast-forward, +exit-full-screen, +player-error, +enews-coach-arrow), scripts/build_icon_sources.py, new scripts/trace_icons.py and scripts/material_icons.py, data/icon-traces.json, docs/ICON-NAMES.md, docs/ICON-SOURCES.md, docs/BUG-REPORT.md, docs/MISSING-ASSETS.md (1.1–1.3). Figma Core Icons › 05 · Icon list still shows the old rows until it is rebuilt.

## DEC-29 · Icon vectors come from the platform symbol sets, never from traces (amends DEC-26 rule 1 and DEC-28)

- **Rule (Karl, 2026-11-25):** the 5 traced SVGs from DEC-28 were not professional quality (the shipped PNGs are 45–144 px, so a trace inherits wobbly edges). Instead:
  1. Every shipped UI icon is replaced by the closest professionally drawn symbol: **Material Symbols** (Google, Apache-2.0) for Android and Core, **SF Symbols** (Apple) for iOS. Where the platforms draw different shapes, each platform gets its own symbol.
  2. Shapes with no stock symbol (market home marks, logos, simple artwork such as the eNewspaper coach arrow) are **redrawn cleanly** in vector; the PNG is only a guide.
  3. Nothing is traced. The traces, scripts/trace_icons.py and data/icon-traces.json are removed.
  4. What ships stays documented as shipped (rule 1): ICON-NAMES and ICON-SOURCES still list every PNG.
- **How the picks were made:** scripts/match_material_icons.py ranks all 7,890 Material Symbols (outlined and filled, weight 400) against each of the 134 shipped icon drawings by shape; the picks in scripts/build_icon_replacements.py were chosen by eye from that ranking and the reference symbol. 52 icon names (brand marks excluded): 40 stock symbol matches, 10 rough matches for Karl to confirm (tab-for-you, follow-topic, unfollow-topic, filter, text-size, text-size-larger, text-size-smaller, tab-enewspaper, embed-3d, repost), 1 redraw (enews-coach-arrow), 1 asked (notification).
- **Where the SVGs live:** Material SVGs for Core names in icons/material/ (33), Android-only names in mng_apps_android_ds/icons/material/ (3), each with the Apache licence and a manifest. iOS uses SF Symbols: the 58 needed are in scripts/sf_symbols_vectors.swift (run on Karl's Mac; output git-ignored while the repos are public).
- **DEC-28 changes:** items 1, 2, 4, 5 keep their names; their vectors are now SF gobackward.15 / goforward.15, Material close_fullscreen / SF arrow.down.right.and.arrow.up.left, a clean redraw of the coach arrow, and Material error-fill / SF exclamationmark.circle.fill. mng_apps_ios_ds/icons/traced/ is removed.
- **Changed:** scripts/build_icon_sources.py (vector plans: symbol / redraw / keep-raster / component), new scripts/match_material_icons.py and scripts/build_icon_replacements.py, data/icon-material-matches.json, data/icon-replacements.json, docs/ICON-REPLACEMENTS.md, docs/ICON-SOURCES.md, scripts/sf_symbols_vectors.swift (+13 symbols).
- **Karl's review of the picks (2026-11-25, same day):** good as picked: follow-topic (list and circle), repost, the circle unfollow-topic (Minus-CT), and on iOS text-size-larger / text-size-smaller (SF; iOS only, so Android needs neither: it has text-size). **Redraw:** filter, tab-for-you, text-size (Android), the list unfollow-topic (as the pair of follow-topic; the iOS SF pair text.badge.plus / text.badge.minus may make it unnecessary), and tab-enewspaper from Patrick Carr's newspaper icon (= shipped iOS tab-enews and Android mc_tab_icon_newspaper; no vector exists). iOS `tab-newspaper` (never shown, Apps team 2026-11-19) is not carried into the DS. **Open:** embed-3d (PostKit; where it shows is not known). Result: 43 stock symbols, 6 redraws, tab-home partly (market marks redrawn, generic home is a symbol), embed-3d open, notification asked.
- **Android text-size (Karl, 2026-11-25):** use Material `format_size` (T T) instead of redrawing the shipped serif A A. Redraws now 5 (filter, tab-for-you, list unfollow-topic, tab-enewspaper, enews-coach-arrow) plus the market home marks.
- **Redraws (Karl, 2026-11-25):** approved: filter (icons/redrawn/filter.svg) and enews-coach-arrow (mng_apps_ios_ds icons/redrawn/). Karl redraws tab-for-you, tab-enewspaper and the list unfollow-topic himself in Illustrator; my drafts of those are removed.
- **SF Symbols exported (2026-11-25):** all 67 symbols the export lists (55 used by ICON-REPLACEMENTS) are true vectors from the SF Pro font on Karl's Mac, each checked by eye against Apple's rendering (no wrong matches; no two symbols share a glyph). assets/sf-symbols/vector/, git-ignored while the repos are public. iOS text.badge.minus is the shipped list-unfollow drawing, so iOS may need no redraw for it (Karl to confirm).
- **SF weights (2026-11-30):** every SF Symbol is exported in all 9 weights; scripts/pick_sf_weights.py picks, per shipped iOS file, the weight closest to the shipped drawing. Of 117 iOS files: 97 match once the weight is right, 14 are the same idea in a different style, 6 are a different drawing (overlay-close with baked-in text, embed-3d, Chevron---Up which is drawn pointing right, black_menu / menu line spacing, tab-games puzzle piece); 4 wait for the next export (the eNewspaper expand / fit arrows run along the other diagonal: arrow.up.right.and.arrow.down.left, arrow.down.left.and.arrow.up.right). Pick fixes: button-play-dark, button-play-small-dark, button-pause-dark are circle symbols; tab-saved is the outline bookmark; button-miniplayer-close is an X without a circle.
- **eNewspaper expand / fit arrows (2026-11-30):** exported; the shape match swapped the two (same outline, arrows in vs out), fixed by hand on Karl's Mac and pinned in scripts/sf_symbols_vectors.swift (U+10211D arrow.up.right.and.arrow.down.left, U+102127 arrow.down.left.and.arrow.up.right). Both are 'same idea, different style' (Apple's arrows are heavier and longer than the thin shipped ones). iOS totals: 97 close, 18 differ in style, 6 different.
- **SF weights chosen (Karl, 2026-11-30):** Regular for every iOS icon, except the two eNewspaper menu image sets (black_menu, menu: the same drawing for dark and light toolbars), which take the closest weight (light). Pending until Karl sees them in context: embed-3d (asked, MISSING-ASSETS 1.4) and Chevron - Up (drawn pointing right). Recorded in scripts/pick_sf_weights.py (chosen), shown in docs/ICON-REPLACEMENTS.md.
- **Karl, 2026-11-30:** follow / unfollow topic (iOS) use SF text.badge.plus / text.badge.minus (and plus.circle / minus.circle for the circle versions); For You and eNewspaper tabs use the shipped iOS and Android artwork as is (no redraw; PNG only, no vector master); expand / collapse use SF chevron.up / chevron.down on iOS and Material keyboard_arrow_up / keyboard_arrow_down on Android, replacing the Font Awesome chevrons and the "Chevron - Up" image that points right (DSC-36, bug report); embed-3d waits for the Apps team (MISSING-ASSETS 1.4). Redraws left: none for Karl; enews-coach-arrow and filter are done.
- **eNewspaper tab vector (2026-11-30):** Karl: the shipped artwork still needs a vector. Redrawn to the shipped geometry (scripts/redraw_icons.py newspaper_v2, measured on Android mc_tab_icon_newspaper 150 x 116; rectangles, rounded corners and lines placed on the measured edges, not traced): icons/redrawn/tab-enewspaper.svg, viewBox = the shipped canvas. Coverage overlap with the shipped PNGs: Android 0.954, iOS 0.949.
- **eNewspaper tab vector (Karl, 2026-11-30):** Karl drew his own version in Illustrator; it is the vector (icons/drawn/tab-enewspaper.svg, converted unchanged from the .ai's PDF content: one filled path, 96 x 84; master icons/drawn/tab-enewspaper.ai). My redraw is removed. icons/drawn/ holds Karl's own vectors and no script writes there.

## DEC-30 · Android notification icons received (MISSING-ASSETS 1.3); two production bugs; numbering kept

- **Answer (Rajal Patel, DREAMT-4753, 2026-12-07; Android style guide 1796671285-cfd0):** two new asset groups: *Notification icon by market* (77 shipped `notification_icon` PNGs, xxxhdpi, mostly 72 px) and *Notification icon vectors* (77 SVGs traced from those PNGs; the guide itself calls them references for redrawing, not masters). No vector masters exist in the repo. PAC, SGVT, TDP and TPD share one icon; the guide also has TDH, which is not in our Android export. Recorded in data/source/android-notification-icons.json (asset ids, sizes, facts) and data/source/android-guide-1796671285/ (text snapshot of the guide, so later versions can be diffed).
- **Bugs added to docs/BUG-REPORT.md (Android, High):** PSN, SIT, SS, TIVDB and TSS ship full-color opaque PNGs, which Android shows as a white square; SDUT has no notification icon and falls back to the launcher icon (also a white shape).
- **Vectors:** the traces conflict with DEC-29 (nothing traced). Not adopted; how to get clean vectors is open for Karl (icon status `decide` in data/icon-replacements.json; backlog item unblocked from the Apps team).
- **Numbering:** 1.3 is removed from docs/MISSING-ASSETS.md and the open questions keep their numbers (1.1, 1.2, 1.4) because DREAMT-4753 quotes them; same exception as DEC-20 (2026-11-18). Renumber once the list is done. Old-to-new key: 1.3 → answered; 1.1, 1.2, 1.4 unchanged.
- **iOS style guide 1796230926-c79f (about 2026-12-02):** no text change against data/source/ios-guide-f79fe3339/ and markets.json is byte-identical; nothing on 1.1, 1.2 or 1.4.

## DEC-31 · Android notification icons: ship the PNGs; DP is the only vector (2026-12-07)

- **Rule (Karl, 2026-12-07):** the shipped `notification_icon` PNGs are documented and shipped as they are, one per market. The only vector adopted is DP, the Apps team SVG ("good enough"). The other 76 SVGs traced by the Apps team are not used: Karl reviewed a sample (DP, TMD, TLS) and rejected them. For DEC-29 icons in general, the vectors built in Figma stay the source; the Apps team's icon files are ignored, though their PNGs may be documented and shipped.
- **What changed:** the 77 PNGs and DP.svg are in `data/source/android-notification-icons/` (byte-identical to the Android guide 1796671285-cfd0; DP.svg sha256 ece0aeb1…). `scripts/build_notification_icons.py` measures each PNG's alpha channel (Android draws a small icon from alpha only), writes `data/notification-icons.json` and `docs/NOTIFICATION-ICONS.md`, and ships the files to `mng_apps_android_ds/icons/notification/` (png/, vector/DP.svg, vector/notification_icon_dp.xml). Icon name `notification` moves from `decide` to `shipped` in `data/icon-replacements.json`.
- **Found while measuring (for the bug report review, not yet in docs/BUG-REPORT.md):** besides the 5 solid squares already reported (PSN, SIT, SS, TIVDB, TSS), 8 icons show as a white tile with the letters knocked out (TBHS, TETS, TMI, TSCS, TUDJ, TVR, TVTH, TWDD) and 4 have a tinted background, so the whole square shows faintly (TCE, TFMT, TJA, TLTC).
- **Also 2026-12-07:** a DREAMT-4753 comment asks the Apps team to remove the iOS style guide line saying market logos live in a "Newspaper Logos" file of Karl's. No such file exists for the apps.
- **Follow-up (Karl, 2026-12-08):** the 8 white-tile and 4 tinted-background notification icons ship as they are (documented as shipped) and are reported as Android bugs (docs/BUG-REPORT.md, Medium).

## DEC-32 · Market home-tab marks and logos: ship the PNGs as the apps ship them (2026-12-08)

- **Rule (Karl, 2026-12-08):** "use the PNGs for market logos". The market home-tab marks and logos are documented and shipped exactly as the apps ship them. Nothing is redrawn, and the Illustrator logo masters in Karl's Downloads (Completed Market Logos) are not used. Where an iOS image set ships only a vector (main logo and lettermark in 31 markets, a few black / white logos), the delivered SVG is that set's shipped file and is kept as delivered.
- **What changed:** `scripts/build_market_artwork.py --import <downloads>` copied the delivered files into the platform repos, byte-identical: `mng_apps_ios_ds/assets/markets/<MARKET>/` (476 image sets for 78 markets from the DREAMT-4718 logo delivery, Contents.json kept), `mng_apps_ios_ds/icons/home-tab/` (8 market home-tab icons + the generic tab-home, iOS guide Tab Bar) and `mng_apps_android_ds/icons/home-tab/` (77 marks, Android guide Home tab by market). The script writes `data/market-artwork.json` and `docs/MARKET-ARTWORK.md` (format and size per image set). Figma: Core page Brand · Market marks and logos › 01 (`scripts/figma_market_artwork.py`; previews in Karl's git-ignored downloads/market-previews).
- **Notification icons (follow-up to DEC-31):** the 12 white-tile and tinted icons ship as they are and are in the bug report.
- **Follow-up (Karl, 2026-12-08):** "I'd prefer SVGs if we have them … if we don't already have an SVG made, keep the PNGs." So: the delivered iOS SVGs stay (main logo + lettermark in 31 markets, checked: clean vector drawings, not traces); every other market keeps its shipped PNG. The Illustrator masters in Downloads are not converted. Possible bug for the review: the TRR lettermark R sits small in the lower left of its frame.
- **TRR lettermark (Karl, 2026-12-08):** fine as it ships (the small R in the lower left of its frame); not a bug.

## DEC-33 · Bug report: ADA items first; a Google Doc linked in the design systems (2026-12-08)

- **Rule:** every item in the bug report stays. Accessibility (ADA) failures (WCAG 2.1 AA 1.4.3 text contrast, 1.4.11 graphics contrast, marks that can't be seen, 1.4.4 text size) get their own top priority, **ADA**, above High, and come first in each section (iOS, Android, Both apps).
- **Changed:** `scripts/build_bug_report.py` (ADA tier and sort), `docs/BUG-REPORT.md` (11 ADA: iOS 5, Android 4, both 2; 26 items in all).
- **Shared:** a Google Doc snapshot made from `docs/BUG-REPORT.md`: https://docs.google.com/document/d/1Pl-U1vZNHfCaq6mc-qQ9DHUowqq86FEeT13ix_FmSf8/edit . The repo file stays the source; when items change, regenerate and refresh the doc. Linked at the top of all three Figma files (a banner above the first page's content: Core Cover, iOS and Android Components · Button), in the Claude project (references/links.md) and in the three repo READMEs.
- **Not sent:** the report is not sent to the Apps team and the link is not added to DREAMT-4718 or DREAMT-4719 (Karl, 2026-12-08). Refresh the doc when the Apps team answers change it.

## DEC-34 · Brand marks and the For You tab: shipped vector where there is one, else the shipped PNG (2026-12-08)

- **Rule (Karl):** a brand mark that ships as a vector ships as that vector; one with no vector ships as the PNG the app ships, as is. The For You tab ships as its shipped PNGs (it is not the eNewspaper vector; Karl corrected this, 2026-12-08).
- **Vectors:** Facebook, X, Bluesky, Instagram (the author-contact SVGs both apps ship): iOS `mng_apps_ios_ds/icons/brand/AuthorContact*.svg`, Android `@drawable/mng_brand_*` (vector drawables, black, tint in the app; linked by the compile check). Figma: Core Icons · Components (built 2026-12-07).
- **PNGs (only iOS ships them):** Apple `AppleIcon.png`, Google `GoogleIcon.png`, YouTube `youtube-logo.png`, Vimeo `vimeo-logo.png`, 1Password `paywall-1password.png`, Outbrain `outbrainLogo.png` → `mng_apps_ios_ds/icons/brand/`. Figma: iOS Icons · Components › Shipped PNG icons (shown at a third of the pixel size, @3x).
- **For You:** iOS 14 PNGs (tab-foryou, For-You, For-You-2 and the per-market YourNews-* colors) → `mng_apps_ios_ds/icons/tab-for-you/`; Android `mc_tab_icon_for_you.png` → `mng_apps_android_ds/icons/tab-for-you/`. Figma: iOS and Android Icons · Components › Shipped PNG icons (iOS 22×20 pt; Android 24 dp tall).
- **Not included:** Android's Apple, Google, Facebook and X button images: they are whole buttons (the social sign-in component, DEC-26), not marks.
- **Files:** `scripts/build_brand_marks.py` → `data/brand-marks.json`, `docs/BRAND-MARKS.md`; `scripts/figma_brand_marks.py ios|android`.

## DEC-35 · Apps team icon answers: gif-play, menu-line and embed-3d are not used; dropped (2026-12-08)

Answers from Ameer Moukadam in DREAMT-4753 (2026-12-08); these were MISSING-ASSETS 1.1, 1.2 and 1.4, the last open questions. MISSING-ASSETS has no open questions now; no renumbering was needed (section 1 is empty).

- **1.1 gif-play:** not used. Its only reference is WPDownloadableItemAnimatedVideoView.xib (a 44×44 pt badge, bottom-right, 8 pt inset, on an animated-video article embed, hidden while the video autoplays). The code that makes those embeds (RainbowItemFactory) has been off since April 2025 (DREAMT-3695b). GIFs in articles use the normal image view. Two copies to delete: TroncKit/Resources/Assets.xcassets/PostKit/ and PostKit/Core/Render/PostKit.xcassets/. Already not in the DS; bug report item updated.
- **1.2 menu-line:** legacy, no longer shown. It was the arrow in the first-launch tutorial overlay of the old in-house eNewspaper reader (97×111 pt, 10 pt below the 40×40 menu button, caption "Access past editions, jump to pages and more", misspelled "additions" in the file). The reader and its overlay code were deleted in December 2023 (DREAMT-2884, move to PageSuite). The whole overlay set is unused: `menu-line` and `overlay-close` in TroncKit, and `ENewspaper/Overlay` (circle, expand, expand-line, left-line, menu-line, overlay-menu, right-line, tap-articles-to-read, zoom-in-out) in the CT, NYDN, SS, BS, MC, OS, VP, DP and HC catalogs (iOS style guide 1796768639-5abe, "Unused images"). `overlay-close.png` is no longer counted as a shipped `close` file. **Dropped:** the icon name `enews-coach-arrow` and its redraw (`mng_apps_ios_ds/icons/redrawn/enews-coach-arrow.svg`, approved 2026-11-25) are removed; the iOS Figma component Icon/enews-coach-arrow is removed from Icons · Components.
- **1.4 embed-3d:** not used. Its only reference is WPDownloadableItem3DModelView.xib (a centered 115×120 tap target on a "view in 3D" embed); the view and embed type were deleted in December 2019 (commit 3549604a9). Same two image-set copies as gif-play. **Dropped:** the icon name `embed-3d` (was open, Material deployed_code / SF cube).
- **iOS style guide 1796768639-5abe:** the Apps team added these answers (Icons › Unused images) and removed the sentence about a "Newspaper Logos" file of Karl's (asked 2026-12-07).
- **Changed:** `scripts/icon_platform_map.py` (both purposes in DROPPED), `build_icon_names.py`, `build_icon_sources.py` (notes, DROP), `redraw_icons.py`, `build_icon_replacements.py` (dropped names skipped), `build_backlog.py`, `pick_sf_weights.py`, `figma_icon_components.py`, `build_bug_report.py` (iOS items 11 and 12). Regenerated icon data, registry and backlog: 121 items, all built or done.
- **Note (corrected by DEC-36):** an earlier version of this note said Karl's local style-guide download was newer than the inventory. That was wrong: all 356 files match. The real cause is in DEC-36.

## DEC-36 · Icon inventory rebuilt: the same-drawing groups were lost on 2026-12-07 (2026-12-08)

- **What happened:** on 2026-12-07 (commit 4c3d1c6, DEC-30) `scripts/build_icon_sources.py` was re-run in a cloud session that did not have the style-guide images. Its same-drawing step skipped every missing file without an error, so the per-market recolored sets (Saved-*, Checkmark-*, Uncheck-*, YourNews-*, Continue-*, TopicSelection-* and others) stopped being grouped: 287 drawings became 355. `data/icon-replacements.json` then lost the shape rank for 25 recolored files, because it looks them up by their group's master file.
- **Karl's files were fine:** all 356 files in Karl's `downloads/style-guides/` match the inventory checksums (`data/source/style-guide-assets.json`, downloaded 2026-11-25).
- **Fix:** the inventory was rebuilt from Karl's files. `data/icon-sources.json` and `data/icon-replacements.json` now equal the 2026-11-30 baseline (77775b0) except the DEC-35 changes (embed-3d, menu-line and overlay-close dropped; four notes). `docs/ICON-SOURCES.md` and `docs/ICON-REPLACEMENTS.md` regenerated. Nothing in Figma, tokens, platform code or the bug report used the broken groups.
- **Guard:** `build_icon_sources.py` now stops with an error when any style-guide PNG is missing, instead of writing an empty grouping. `build_brand_marks.py` reads each file by its own path, not its group's master. Before running either in a cloud session, stage Karl's `downloads/style-guides/` (zip it on his Mac, stage the zip, unzip into the clone).

## DEC-37 · Near-duplicate brand colors and palettes: invisible differences take the source of truth; nothing else merged (2026-12-08)

- **Rule (Karl):** where two brand hexes differ invisibly (OKLab ΔE < 0.012) and there is a source of truth (migration sheet or Cluster Audit web color) for one of them, the unsourced value takes the sourced hex. A market's own sourced value is never changed. Close but visible differences (ΔE < 0.05) are intentional and stay: OCR vs the TLADN group (`#b04f0f` / `#b93611`), TDLW vs TVR (`#1591b7` / `#408fcb`), TGT vs TMCH (`#44687f` / `#3c6292`).
- **Changed (2 markets):** Delaware County Daily Times (TDCD) navbar, tabbar and action `#5b9bc8` (91, 155, 200) → `#539cc4` (83, 156, 196), Morning Call's migration-sheet value, ΔE 0.011, now shared by MC and TDCD. NYDN tabactive `#4591e0` (69, 145, 224) → `#4492e0` (68, 146, 224), NYDN's own Cluster Audit web color (already its action), ΔE 0.003.
- **Kept:** TCHW `#353f8a` (its sheet) next to the 10-market `#32408f` (web); TSAR `#00919e` (sheet) and OS `#15919d` (web); TBCP `#3f51b5` and TB / TBE `#4351af` (each its own sheet; TBCP and TB not in use); TBHS `#b01e35` and SGVT / TBHS nav `#b01f36` (no source on either side).
- **Closed:** CLR-06 and CLR-07 in docs/IMPROVEMENTS.md are DONE: pursued, and nothing beyond the two changes above was done. PROGRESS step 1.2 (merges) is closed.
- **Files:** `scripts/apply_invisible_merges.py` (new step after apply_new_markets.py), `scripts/find_palette_merges.py` → `docs/PALETTE-MERGES.md`; regenerated brand tokens, Swift, Kotlin, the NYDN and TDCD flavor XML, button and shell data. Figma: Core Brand colors variables TDCD/navbar, TDCD/tabbar, TDCD/action, NYDN/tabactive.


## DEC-38 · Discrepancy log closed; its known fixes are in the bug report (2026-12-08)

- **Rule (Karl):** a difference that is already addressed is closed. DSC-21 (subscription option), DSC-22 (article text size steps) and DSC-35 (skip 15 s vs 10 s) are accepted as platform differences: each app has had its own version in its own file since DEC-21. DSC-34 (white-on-white Manage subscription button, iOS) is a bug and done here.
- **Combined:** every KNOWN row (DSC-01 to DSC-20, DSC-23, DSC-24, DSC-32, DSC-33) and DSC-34 are bug report items, status IN BUG REPORT. New items: iOS "Brand colors that differ from the migration sheet" (adds TSAR, DSC-06), "Checkbox and Continue button are pre-colored images" (DSC-23, DSC-24); Android "Brand colors that differ from iOS" (DSC-09 to 14, 16, 17), "Sections menu section name is black" (DSC-32); both apps "Brand colors to change to the web theme color" (DSC-18, DEC-37), "Sections menu divider differs" (DSC-33), "Primary button built differently on each app" (DSC-20). New section "Brand color changes by market": every brand color either app ships that differs from the design-system value, computed from data/brand-color-resolution.json.
- **Result:** docs/DISCREPANCIES.md has no open rows and is closed; new iOS/Android differences go straight into the bug report. Bug report 26 → 32 items (11 ADA). Google Doc refreshed.
