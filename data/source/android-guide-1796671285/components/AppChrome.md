# App chrome

Draws a market's status bar, top app bar, section tabs, breaking-news overlay and bottom navigation with that market's real colors and Home tab icon, and lists each color with its contrast ratio.

- Colors come from `MainStyle_Primary_Dark`, `Toolbar_*`, `Toolbar_Tabs_*`, `NavigationBar_*` and `bottom_nav_*_text_color`.
- Ratios below 4.5:1 for text and 3:1 for icons are shown in red. The colors are kept as shipped.
- Sizes: top bar 56dp (`size-toolbar`), section tabs 48dp with a 3dp indicator, bottom nav 56dp with 24dp icons. Type: `toolbar-title`, `section-tab`, `nav-label`, `breaking-news`.
- Status bar on Android 15+: dark icons only when the bar is exactly `#ffffff`. TSAR (`#f5f5f5`) gets white icons.
- The top bar and bottom nav share one color in all 77 markets. The breaking-news overlay is `br_news_red` `#cf000e` everywhere.
