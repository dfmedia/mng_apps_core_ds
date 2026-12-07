The Android apps are one codebase (`android-tribpub`) shipped as 77 market apps, one Gradle product flavor each. Each market sets its own colors, logos and a few fonts in `lat-app/src/<flavor>/res`; layout, components and most type are shared. Values here are the resolved resources at commit `1cfb069a6` (dev, Oct 15 2026): flavor over `lat-app/src/main` over the corekit libraries. Market code `DP` is Daily Press; The Denver Post is `TDP`.

## Color

- Each market has seven brand tokens named `<flavor>-<role>`: `bar`, `bartext`, `navactive`, `accent`, `action`, `buy`, `continue`. Example: `tdp-navactive` is The Denver Post's selected bottom-nav gold.
- The top app bar and the bottom navigation use the same color (`<m>-bar`) in every market. Put `<m>-bartext` on it; the selected bottom-nav icon is `<m>-navactive`.
- Fill the paywall Subscribe button with `<m>-action` and set the label in white. Subscription options use `<m>-buy`.
- Many shipped pairs miss contrast: the selected bottom-nav icon is below 3:1 on the bar in 25 markets, white on the Subscribe button is below 4.5:1 in 19 markets, and the bar title is below 4.5:1 in 9. Each token's note gives its ratio. Values are kept as shipped.
- The full set (136 themed colors and each market's own named colors) is in the **Market palette** component and `assets/Data/markets.json`.
- Most screens are light only. Settings, web views, login/paywall and Your News topics use a DayNight theme with nothing forcing light, so they follow the device's dark setting for theme defaults. See **Dark mode**.

## Type

- Fonts are loaded from `assets/` by file name (Calligraphy / `TypefaceCache`). Shared families: Open Sans, Open Sans Condensed, PT Serif, Spectral, Roboto; Playfair Display on one paywall heading.
- `OpenSans-Regular-Condensed.ttf` is Open Sans Condensed **Light** (300), despite its name.
- 66 markets share one font map. DP, SIT, TOD, TTT and VP set headlines and article text in Open Sans; NYDN uses Open Sans Condensed for headlines; CT, HC, MC, OS and SS differ in a few minor styles. See **Type by market**.
- Article headings: h1 21sp to h6 16sp in 1sp steps, body 15sp. Section-front headline sizes come from PageBuilder (13 sizes).

## Iconography

- No icon font. Icons are PNG drawables (about 140 unique bitmaps) plus 23 vector drawables, mostly white and tinted in code.
- 77 markets ship their own Home tab icon (`mc_tab_icon_latestnews`); 69 ship their own alert bell and 27 their own filter icon. **Icons** maps each icon to Karl's set.

## Layout

- Phones are portrait only (locked in code, not the manifest). Tablets rotate.
- App shell: top bar `size-toolbar` 56dp (64 on tablets), section tabs 48dp, bottom nav `size-bottom-nav` 56dp, the same in every market. See **Layout**.
- Section fronts use a 12-column grid (`grid-columns`) and pick a width class from the physical screen width in inches (`bp-xsmall` … `bp-large`).
- Cells use `space-cell-padding` and `space-cell-spacing`. Articles use `space-article-side` (16), 30 in landscape, 75 on tablets.
- No foldable support.

## Controls

- No shared button component or variant system. The closest thing to a primary button is the paywall Subscribe button: `<m>-action` fill, white uppercase label, 60dp tall, square corners (`radius-paywall`).
- Native login / register buttons exist but are not shown: every market uses Auth0's hosted login page.
- Touch targets are not held to `size-touch-min` (48dp).
- No payment buttons. Subscriptions use Google Play Billing.
