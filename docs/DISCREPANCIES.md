# Discrepancies — iOS vs Android things that should match

Everything that differs between the two apps but **should be the same**. Each row says what the right value is, how we know, and which app needs the fix, so the Apps team can work through it later. Differences that are intentional platform conventions (SF Symbols vs Material, 44 pt vs 48 dp) are not listed here; they live in the registry as "Core + variant".

- Sources: iOS TroncKit @ `f79fe3339` (was `e30ad2585`; brand colors unchanged) · Android android-tribpub @ `1cfb069a6` · migration sheet "Tribpub-MNG App Migrations" (tab Production, Primary / Secondary color)
- Data: `data/brand-color-resolution.json` (`scripts/resolve_brand_colors.py`), `data/color-platform-comparison.json`
- Figma (Core file): Color · Market Palettes → **06 · Brand color source of truth**

Status: `IN BUG REPORT` (right value known; the fix is an item in docs/BUG-REPORT.md, so it is done here) · `ACCEPTED AS PLATFORM DIFFERENCE` · `DECIDED` · `FIXED`

**Log closed 2026-12-08 (Karl).** Every row is in the bug report, accepted as a platform difference or decided. Nothing is open. A new iOS/Android difference goes straight into the bug report (`scripts/build_bug_report.py`).
Fix on: `iOS` · `Android` · `both` · `?`

## 🔴 Fix ASAP (parked)

Karl, 2026-10-26: not raised with the Apps team yet. Both are ADA items in the bug report (iOS), 2026-12-08.

| ID | Why | Fix on |
|----|-----|--------|
| **DSC-15** | Breaking-news banner fails WCAG AA on iOS: white on `#ff0000` = 4.0:1 in 71 markets. Core value `#cf000e` = 5.74:1 (DEC-05). | iOS (all 77 markets) |
| **DSC-19** | iOS TIVDB banner text is black on red (3.66:1 on `#cf000e`, fails AA). Use white. | iOS |

## How we decide the right value

1. **Migration sheet wins.** If the sheet's Primary / Secondary color matches either app, that is the source of truth.
2. **iOS 2-decimal drift.** TroncKit stores each color channel as a 2-decimal fraction, so `0x22` (0.133) becomes 0.13 and comes back as `0x21`. When iOS = Android after that rounding, Android holds the authored value. This explains 32 of the 34 pairs the sheet could check.
3. **Web alignment (DEC-02).** Where the Cluster Audit web color is close (ΔE < 0.05) to our value, the web color becomes the value. Far → keep the earlier choice. See `docs/DECISIONS.md`.
4. **iOS default (DEC-03, DEC-08).** Anything still different that no source confirms takes the iOS value, including close (off-by-1) mismatches; Android gets the fix. Final (Karl, 2026-10-26).

All brand colors are now decided; the values are in `docs/BRAND-COLORS.md` (hex and RGB) and `tokens/core/brand.tokens.json`.

## Brand colors

| ID | What differs | Should be | Fix on | Evidence | Status |
|----|--------------|-----------|--------|----------|--------|
| DSC-01 | iOS brand color off by 1 in a channel (2-decimal drift) in 36 markets: SGVT\*, SIT, TB, TBCP, TCCDR, TCHW, TCV, TDC, TDPS\*, TEBT\*, TETS, TFMT, TGT, TJA, TLADN, TLS, TLTC, TMCH, TMD, TMJ, TMS, TNH, TOD, TPM, TR, TRH, TROT, TRR, TSCS, TSEB, TSS, TTH, TTT, TVR, TVTH, TWDD | Android / sheet hex (e.g. `#ab4022`, not `#ab4021`) | iOS | Sheet matches Android in all sheet-covered markets; the rest follow the drift rule. TWDD is 1 unit off without fitting the rule; sheet confirms Android. \*SGVT bar, TDPS and TEBT bar have no sheet value, so DEC-08 (2026-10-26) uses the iOS value there and Android gets the 1-unit fix. Invisible on screen. Fix: store hex strings instead of 2-decimal floats. Where DEC-02 moved a brand to its web color, the target is now that color (DSC-18). | IN BUG REPORT 2026-12-08 |
| DSC-02 | **TLR** Loveland: iOS uses red `#ab4021` | `#4e5dca` | iOS | Sheet = Android. iOS value is TLS Lowell Sun's red (the next market alphabetically). | IN BUG REPORT 2026-12-08 |
| DSC-03 | **TUDJ** Ukiah: iOS uses `#408fcc` | `#32408f` | iOS | Sheet = Android. iOS value is TVR Vacaville's blue (the next market alphabetically). | IN BUG REPORT 2026-12-08 |
| DSC-04 | **TBE** Broomfield: iOS uses `#0070b8` | `#4351af` | iOS | Sheet = Android. | IN BUG REPORT 2026-12-08 |
| DSC-05 | **TEPTG** Estes Park: Android uses green `#3e8e75`; iOS `#33408f` | `#32408f` | both | Sheet `#32408f`; iOS is that value with 2-decimal drift. | IN BUG REPORT 2026-12-08 |
| DSC-06 | **TSAR** Saratogian: iOS bar `#ffffff`, button and selected tab template blue `#004e87` | Bar `#f5f5f5`, secondary `#00919e` | iOS | Sheet = Android (sheet note: secondary matches the logo). Button color (`action`): iOS value (DEC-03). | IN BUG REPORT 2026-12-08 |
| DSC-07 | **MC** Morning Call: Android button `#4fa8d1` | `#539cc4` | Android | Sheet = iOS. Android value is HC Hartford's blue. Selected-tab color: iOS value (DEC-03). | IN BUG REPORT 2026-12-08 |
| DSC-08 | **SIT** Sonoma Index-Tribune: selected tab Android `#149ce5`, iOS `#ffeb00` | `#ffea00` | both | Sheet secondary `#ffea00`; iOS is it with drift. | IN BUG REPORT 2026-12-08 |
| DSC-09 | Template blue on iOS: TBAN, TDB, TDF, TSPPP, TT show `#004e87` where Android shows each market's own color | iOS value (DEC-03) | Android | Not in the migration sheet; web color far from both apps. (TBH, TCE, TMI, TLBPT, TRDF were settled by DEC-02, see DSC-18.) | IN BUG REPORT 2026-12-08 |
| DSC-10 | SCNG group: bar settled to web `#b93611` for PSN, TPE, TSBS, TWDN (DSC-18). Settled by DEC-03: SGVT button (iOS orange `#ff6900` vs Android `#b11e35`) and the selected tab in all five (iOS orange vs Android black) | iOS value (DEC-03) | Android | Web color only covers the bar. | IN BUG REPORT 2026-12-08 |
| DSC-11 | Smaller open differences: TBHS bar `#b01f36` vs `#c00030`; TDCD `#5b9bc8` vs `#4891b3` (web rust `#b93611`); OCR `#b04f0f` vs `#ac4e0f` (web teal `#0a5962`); TSV bar black vs `#557fba`; TOP bar and button (web `#3a527a`); TEBT button `#6bd1e6` vs `#557fba`; TDP button `#f7a430` vs `#daa520` (web maroon `#7d161e`); TDLW bar off by 2 units (web rust) | iOS value (DEC-03) | Android | Not in the migration sheet, or the web color is far from both apps. | IN BUG REPORT 2026-12-08 |
| DSC-12 | Selected tab only: DP `#005f7e` vs `#4fa8d1`; TIVDB `#000000` vs `#807c7c`; TMN `#000000` vs `#6bd1e6`; OS `#15919d` vs `#00919e`; MC `#539cc4` vs `#4fa8d1`; TBH, TLBPT, TRDF (iOS black or `#9dd1f5` vs Android light blues) | iOS value (DEC-03) | Android | No secondary color in either sheet. | IN BUG REPORT 2026-12-08 |
| DSC-18 | 27 brand colors moved to the web color by DEC-02: TBH, TCE, TMI, TLBPT, TRDF, PSN, TPE, TSBS, TWDN (were open); OS button `#15919d` (iOS already); TCCDR, TETS, TJA, TSCS → `#32408f`; TLADN, TLS, TNH, TOD, TSEB, TMJ, TPM, TTH, TRR → `#b93611`; TMD, TMS → `#3a527a`; TGT → `#44687f`; NYDN → `#4492e0` | Web color (list in DECISIONS.md) | both (OS: Android) | Visually close to what ships (ΔE < 0.05); aligns apps with web themes. | IN BUG REPORT 2026-12-08 |
| DSC-13 | **TPD** Press Democrat: sheet says `#9e0b0f` / `#ffea00`; both apps use black bar and gray `#999999` | iOS value (DEC-03) | Android | Sheet row is marked WIP; only the iOS section header uses `#9e0b0f`. | IN BUG REPORT 2026-12-08 |
| DSC-14 | Legacy markets OS, SS, NYDN: the sheet's Primary (`#004e87`, `#000000`, `#ec2127`) appears in neither app | iOS value (DEC-03) | Android | Sheet column may mean something else for the legacy template. | IN BUG REPORT 2026-12-08 |
| DSC-15 | **🔴 ASAP · contrast.** Breaking-news red: iOS `#ff0000` (71) / `#d80000` (6), Android `#cf000e`. White on `#ff0000` = 4.0:1, fails WCAG AA | `#cf000e` (rgb 207, 0, 14) with white text, 5.74:1 AA (DEC-05) | iOS | Android already ships `#cf000e`. | IN BUG REPORT 2026-12-08 |
| DSC-19 | **🔴 ASAP · contrast.** iOS TIVDB breaking-news text is black (3.66:1 on `#cf000e`) | White `#ffffff` (`alerttext`) | iOS | Confirm Android banner text is white (not in the export). | IN BUG REPORT 2026-12-08 |
| DSC-16 | BS tab bar: iOS white with black unselected icons, Android black with white | iOS value (DEC-03) | Android | BS is decommissioned Nov 1 2026; may not need a fix. | IN BUG REPORT 2026-12-08 |
| DSC-17 | Bar text: TIVDB iOS `#cccccc` vs `#ffffff`; OS iOS `#333333` vs `#000000`; TDP unselected tab iOS `#999999` vs `#ffffff` | iOS value (DEC-03) | Android | | IN BUG REPORT 2026-12-08 |

## Components and controls

| ID | What differs | Should be | Fix on | Evidence | Status |
|----|--------------|-----------|--------|----------|--------|
| DSC-20 | Primary button: iOS radius 8 with a 0.7 pt border, 45 pt, Open Sans Bold 14 (the meter paywall purchase button, DEC-22); Android square corners, Roboto Medium 14sp, 60 dp tall | One Core spec | both | Same component on both paywalls. DEC-07 (2026-10-26): kept per platform as tokens for now; height and label font are future changes (IMPROVEMENTS BTN-01, BTN-02). Spec: docs/components/BUTTON.md | IN BUG REPORT 2026-12-08 |
| DSC-21 | Subscription option: iOS radius 8, Open Sans Bold 16; Android square, system 16sp | One Core spec | both | | ACCEPTED AS PLATFORM DIFFERENCE 2026-12-08 (each app keeps its own, DEC-21) |
| DSC-22 | Article text size: iOS 6 steps (slider), Android 4 steps (list) | Same number of steps | ? | The control can differ per platform; the scale should not. | ACCEPTED AS PLATFORM DIFFERENCE 2026-12-08 (each app keeps its own, DEC-21) |
| DSC-23 | Your News checkbox: iOS uses 8 per-market image sets; Android tints one control | One tinted checkbox | iOS | | IN BUG REPORT 2026-12-08 |
| DSC-24 | Continue button: iOS uses pre-colored PNGs (10 copies); Android a tinted button with radius 9 | Core primary button | iOS | | IN BUG REPORT 2026-12-08 |
| DSC-32 | Sections menu section name: iOS `#333333` · 51, 51, 51, Android `#000000` · 0, 0, 0 | One value (suggest `#333333`, used for most iOS list text) | Android | Same text on both apps (`sectionListCellTitleColor` / `SectionsMenu_Text`), all 77 markets. Core token `sections-menu/section-name` keeps a value per platform (DEC-16) | IN BUG REPORT 2026-12-08 |
| DSC-33 | Sections menu divider: iOS not set (UIKit default separator), Android `#f1f1f1` · 241, 241, 241 | One value | ? | Same line on both apps (`sectionListSectionSeparatorColor` / `SectionMenu_Item_Divider`). Core token `sections-menu/divider` keeps a value per platform (DEC-16) | IN BUG REPORT 2026-12-08 |
| DSC-34 | Manage subscription button: iOS fills it with the nav bar color and white text, so it is white on white in the 7 markets with a white nav bar (DP, MC, NYDN, OS, SS, TSAR, VP); Android fills it with `App_Primary` or draws it outlined | A fill that contrasts with white text (4.5:1) in every market | iOS | Apps team, DREAMT-4718 (2026-11-18, TroncKit `f79fe3339`): from the code, not checked on a device. Modal button 44 pt, radius 8; Cancel is white with a 1 pt black border. data/source/apps-team-answers/2026-11-18-DREAMT-4718-ios.md | IN BUG REPORT 2026-12-08 |

## Icons

| ID | What differs | Should be | Fix on | Evidence | Status |
|----|--------------|-----------|--------|----------|--------|
| DSC-30 | Saved in special sections: Android uses a star, iOS a bookmark | Keep both for now: platform-specific glyphs, one icon name (Karl, DEC-17) | — | PLAT-09 | ACCEPTED AS PLATFORM DIFFERENCE 2026-11-10 |
| DSC-31 | Text size: iOS smaller/larger glyphs, Android one glyph | One Core glyph + iOS variant (DEC-17) | — | PLAT-08 | DECIDED 2026-11-10 |
| DSC-35 | Audio skip buttons: iOS skips 15 s (SF `gobackward.15` / `goforward.15`), Android 10 s (Media3 `skip_back_10` / `skip_forward_10`, `SEEK_INCREMENT_MS = 10_000`). The shared icon names `skip-back-15` / `skip-forward-15` say 15 s, so they don't describe Android | One skip interval on both apps (15 or 10 s: product decision). Names stay as they are (Karl, 2026-11-19: don't rename). Icons are now per platform: `skip-back-15` / `skip-forward-15` iOS only, `skip-back-10` / `skip-forward-10` Android only (DEC-21) | ? | Apps team: DREAMT-4718 (iOS 1.5, 2026-11-18), DREAMT-4719 (Android 1.10, 2026-11-19). docs/ICON-NAMES.md | ACCEPTED AS PLATFORM DIFFERENCE 2026-12-08 (each app keeps its own, DEC-21) |
| DSC-36 | Expand / collapse chevrons: iOS draws Font Awesome `chevronUp` / `chevronDown` (all markets) and also ships a "Chevron - Up" image that is drawn pointing right; Android ships `icon_uparrow` / `icon_downarrow` images | Platform symbols that point the right way: iOS SF `chevron.up` / `chevron.down` (Regular), Android Material `keyboard_arrow_up` / `keyboard_arrow_down` (Karl, 2026-11-30) | both | iOS style guide (Font Awesome list, General image set); Android style guide (Close and arrows); docs/ICON-REPLACEMENTS.md | DECIDED 2026-11-30 |

Production bugs (things that look wrong in one app, matching or not) are collected for the Apps team in docs/BUG-REPORT.md (generated).

## Log

- **2026-12-08** — Log closed (Karl). DSC-21, DSC-22 and DSC-35 accepted as platform differences (each app already has its own version since DEC-21). DSC-34 and every KNOWN row moved into the bug report; their status is now IN BUG REPORT. Bug report: 32 items, plus a per-market list of every brand color change.

- **2026-11-19** — DSC-35 logged (Karl): skip interval differs (iOS 15 s, Android 10 s); icon names `skip-back-15` / `skip-forward-15` kept, not renamed.

- **2026-11-18** — DSC-34 logged (Karl): iOS Manage subscription button is white on white in 7 markets, from the Apps team's iOS answers. Not yet checked on a device.

- **2026-11-10** — DEC-16 system colors: DSC-32 and DSC-33 (sections menu text and divider) logged; both kept as Core tokens with a value per platform until fixed.

- **2026-10-26** — DEC-08: iOS is the default for unconfirmed mismatches, including close ones (SGVT, TDPS, TEBT now iOS). DSC-15 and DSC-19 parked: not raised with the Apps team yet.

- **2026-10-26** — DEC-07 button pilot: DSC-20 kept per platform as tokens; contrast failures listed as required changes in IMPROVEMENTS CLR-04.

- **2026-10-21** — DEC-05: one Core breaking-news red `#cf000e` with white text (5.74:1 AA). DSC-15 and DSC-19 flagged ASAP.

- **2026-10-21** — DEC-03: every remaining brand-color difference takes the iOS value (Android to fix). DEC-04: colors now ship as tokens (Swift + Kotlin); all values documented as hex and RGB in docs/BRAND-COLORS.md.

- **2026-10-21** — DEC-02 applied: 27 brand colors moved to the Cluster Audit web color (DSC-18). 28 brands still have an open color (16 bar/button, 12 selected tab only).

- **2026-10-21** — Started. Brand colors checked against the migration sheet: 47 of 77 markets fully resolved, 30 have at least one open role.
- **2026-11-30** — DSC-36 logged (Karl): Font Awesome chevrons (iOS) and the "Chevron - Up" image drawn pointing right are replaced by SF chevron.up / chevron.down; Android chevrons by Material keyboard_arrow_up / keyboard_arrow_down.
