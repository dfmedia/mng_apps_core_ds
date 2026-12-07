# Layout & breakpoints

## Phone

- Portrait only. `Utils.disablePhoneLandscape()` locks small and normal screens to portrait from code (MainActivity, articles, settings, gallery, paywall, web view). The manifest sets no orientation.
- Section-front cells: `space-cell-padding` (16) and `space-cell-spacing` (8).
- Articles: `space-article-side` (16) side padding, 80dp bottom padding; body 15sp.
- Edge-to-edge: on API 35+ `EdgeToEdgeUtil` pads the content by the status bar and navigation bar insets (top and bottom only) in Main, Articles, Settings and Your News topics, and paints the root `NavigationBar_Background`, which shows behind the status bar.
  - Status bar icons turn dark only when `NavigationBar_Background` is exactly `#ffffff` (`EdgeToEdgeUtil.java:30`, an equality test, not a luminance check). Otherwise the theme default, white icons, stays.
  - TSAR (Saratogian): its bar is `@color/white`, which TSAR redefines as `#f5f5f5`, so on Android 15+ it shows an off-white status bar with **white** icons. On Android 14 and below its status bar is black with white icons. A bug, not a design.

## App shell

No market overrides these sizes.

| Part | Size | Type |
| --- | --- | --- |
| Top app bar | `size-toolbar` 56dp (64dp sw600dp), inset 0, elevation 0 at rest; logo centered | Text title `toolbar-title`: Roboto Medium 16sp, all caps |
| Top bar icons | Settings: 48dp wide, 12dp padding. Filter / refresh / alert: 18dp padding, 5dp end | — |
| Section tabs | `size-section-tab` 48dp (TabLayout default), 12dp side padding, scrollable; indicator `size-tab-indicator` 3dp | `section-tab`: Open Sans SemiBold 12sp |
| Bottom navigation | `size-bottom-nav` 56dp, phone and tablet (custom `NavigationPanelView`); icon `size-nav-icon` 24dp; label 2dp below | `nav-label`: Roboto Regular 10sp, always shown |
| Breaking-news banner | Section-front list item; padding 10dp (24dp sides at sw600dp); text 60dp right margin; close 40dp | `breaking-news`: Open Sans Bold 14sp white on `#cf000e`, 2dp white line under it |

## Elevation and motion

- Elevation (`elevation-*` tokens): top bar 4dp when scrolled, 0 at rest; Settings / web / login toolbars 1dp; section tabs 2dp; cards 3dp (special-section cards 4dp). No elevation scale.
- Motion: no specs. Hardcoded: footer ad slide 200ms; list item animator 300ms decelerate; section layout transition 300ms; `slide_up` / `slide_down` system medium duration, accelerate; `pulse` 280ms scale 1.1; shimmer 1000–1200ms linear loop.

## Tablet

- All orientations.
- `values-sw500dp` loads the tablet remote config (`config.lat.tablet.json` / `raw-sw500dp/config.json`) and sets `is_phone=false`.
- `values-sw600dp`: article side padding `space-article-side-tablet` (75), larger section-module type.
- Section fronts still render in phone mode: `BaseMainActivity.isPhone()` returns `true`, so the tablet region order (main beside the right rail) is never used, and all 77 tablet configs request the `/feed/phone` section feed.

## Grid

Each section-front item takes a width out of 12 (`grid-columns`) for each width class, set by PageBuilder. The width class comes from the physical screen width in inches (`widthPixels / xdpi`), compared with `screenSizeConfigs` in the config:

| Width class | Below | Token |
| --- | --- | --- |
| XSMALL | 4.1 in | `bp-xsmall` |
| SMALL | 6.1 in | `bp-small` |
| MEDIUM | 7.8 in | `bp-medium` |
| LARGE | 10.4 in | `bp-large` |
| XLARGE | 1000 in | — |

## Ads

- Sizes are set in code (`AdsUtil.getAdSizesListOfAdPos`): the first slot is 320×50 on phone and 728×90 on tablet (`is_phone`); other slots are 300×250.
- The sticky footer banner on section fronts uses the same rule: 320×50 phone, 728×90 tablet.
- `ads.sectionFrontsAdSizes` / `articlesAdSizes` in the config JSON are not read by any code.
- No adaptive, fluid or 300×600 sizes anywhere.
- An ad is hidden when its parent is narrower than the ad.

## Home-screen widget

- `MediumAppWidget`: `size-widget-min-width` 300dp × `size-widget-min-height` 170dp, target 2×1 cells, not resizable, refreshes every 30 min. Same in every market.
- Layout: 16dp rounded card, 16dp padding. Date 12sp top-right; logo 145×25dp; 2dp `widget_divider1`. Lead row: 66dp-wide thumbnail (7dp corners) and a bold 15sp headline, max 3 lines. 2px `widget_divider2`, 12dp above. Second headline bold 16sp, max 2 lines.
- Colors: see **Dark mode**.

## Foldable

No foldable support: no `androidx.window`, `WindowSizeClass` or fold handling. MainActivity does not handle `smallestScreenSize` changes, so folding or unfolding recreates it. See the DREAMT-4649 spike.
