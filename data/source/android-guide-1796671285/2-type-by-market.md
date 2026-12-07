# Type by market

Fonts are set per market as file names in `res/values/fonts.xml` and loaded from `assets/`. There are 8 distinct font maps across the 77 markets.

## Font maps

| Group | Markets | Differences from the standard map |
| --- | --- | --- |
| Standard | 66 markets, including BS | — |
| Open Sans | DP, SIT, TOD, TTT | Headlines, article headline and article text in Open Sans; section menu Open Sans Regular; search headline Open Sans Condensed Bold |
| VP | VP | Same as the Open Sans group, but search headline Open Sans Condensed Light and section menu unchanged |
| NYDN | NYDN | Headlines Open Sans Condensed Bold; article headline Open Sans Condensed Light; deck, kicker, subhead, footer, intro and links Open Sans; article body stays PT Serif; settings in Open Sans; paywall text Open Sans |
| CT | CT | Byline and dateline Open Sans SemiBold; settings in Open Sans / Open Sans Condensed Bold |
| MC | MC | Stream modules in Spectral. `Article_Byline_Regular` / `Article_Dateline_Regular` name `OpenSans-Semibold.ttf`, which does not exist (case), but no style uses those two strings: bylines and datelines use the Bold strings (`OpenSans-Bold.ttf`) |
| HC, OS | HC, OS | Byline/dateline regular weight Open Sans Regular; search blurb PT Serif |
| SS | SS | Byline/dateline regular weight Open Sans Regular; settings category Roboto Bold |

## Key styles

| Style | Standard | Exceptions |
| --- | --- | --- |
| Section-front headline | PT Serif Bold, base 16sp × PageBuilder size | Open Sans Bold: DP, SIT, TOD, TTT, VP. Open Sans Condensed Bold: NYDN |
| Section-front blurb | PT Serif Regular 15sp | — |
| Section-front byline | Open Sans Condensed Bold 13sp, all caps | — |
| Article headline | PT Serif 21sp | Open Sans: DP, SIT, TOD, TTT, VP. Open Sans Condensed Light: NYDN |
| Article h1 / h2 / h3 | PT Serif Bold 21 / 20 / 19sp | Open Sans Bold: DP, SIT, TOD, TTT, VP |
| Article body | PT Serif Regular 15sp, ×1.2 line spacing | Open Sans: DP, SIT, TOD, TTT, VP |
| Caption | Open Sans Regular 14sp, #787878 | — |
| Settings row | Roboto Regular 14sp | Open Sans: CT, NYDN |
| Top bar title | Roboto Medium 16sp, all caps | — |
| Section tab | Open Sans SemiBold 12sp | — |
| Bottom-nav label | Roboto Regular 10sp | — |
| Breaking news | Open Sans Bold 14sp, white | — |
| Button label | Roboto Medium 14sp (Material default) | — |

Each style's note under Typography gives its source.

## Bundled files

- `lat-app/src/main/assets`: Open Sans (Regular, Italic, Light, SemiBold, Bold, BoldItalic), Open Sans Condensed Bold, Open Sans Condensed Light (`OpenSans-Regular-Condensed.ttf`), PT Serif (4), Roboto (Regular, Bold), Spectral (5).
- 71 flavors add all 14 Spectral files, and 66 of them also carry a duplicate copy of the 4 PT Serif files.
- Open Sans Condensed is Google's legacy static release: `OpenSansCondensed-Bold.ttf` (Bold 700, v1.11) and `OpenSans-Regular-Condensed.ttf`, which is `OpenSansCondensed-Light` (Light 300, v1.10) renamed. No Light Italic. NYDN uses these shared copies; the current Google Fonts Open Sans is variable with a width axis and may not match exactly.
- `res/font`: Playfair Display (paywall heading), Open Sans, Roboto; Barlow Condensed in maincontroller (World Cup tabs).

## Fallbacks and sizing

- If a font file is missing, the loader (Calligraphy for `fontPath` styles, `TypefaceCache.getTypeface` for article spans) logs a warning and returns null, so the view keeps the system font (Roboto Regular). No crash. One live case: NYDN's `StreamModule_Font_Time_And_Blurb` = `OpenSansCondensed-Bold.ttff` (time / blurb line in notification and stream lists). MC's `OpenSans-Semibold.ttf` is misspelled too, but unused.
- Article text size: a 4-option list from the article's font button, Small / Medium (default) / Large / Extra Large. Each step adds −2 / 0 / +2 / +4 × 1.6 raw px (not dp) to native article text (`FontSizeDialog`, `GlobalFontAdjustmentSpan`), so the effect shrinks as density rises: about 93 / 100 / 107 / 114 % of 15sp on an xxhdpi phone. No WebView `textZoom`.
  - Known bugs: the saved choice is not re-applied after a cold start (`FontSizeManager.init()` is never called), and the Settings text-size entry is not in any preference XML and its handler is empty.
- All other text is in sp and follows the system font size; nothing is fixed except dp-sized AppCompat toolbar titles (20dp).
- Section-front headlines: base size × one of 13 PageBuilder multipliers, `xx-small` to `xx-gargantuan` (1.0 to 2.55 on phones, up to 5.14 at sw500dp).
- `SectionFront_Headline_Text_Size_*`, `SectionFront_Story_*_Text_Size` and `Button_Corner_Radius` are defined in flavors but never used.
