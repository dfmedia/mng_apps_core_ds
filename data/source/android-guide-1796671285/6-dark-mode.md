# Dark mode

We don't support dark mode; PageSuite does. This is what the code does today.

## Our app

- `AppTheme` is `Theme.Material3.DayNight`, but the main screen (`HomePage`), articles (`Article`), gallery and onboarding inherit `MaterialComponents.Light`, so they stay light.
- Settings, Newsletters, web views, Login, Blocking (paywall), Thank You, social web login and Your News topics use a DayNight theme and nothing forces light, so their theme defaults follow the device's dark setting. Their layouts set explicit colors (Settings white with black text, the paywall screen white, Your News topics white), so their own content mostly stays light. What can change in dark mode (from the code, not checked on a device):
  - Settings dialogs without their own style (`BaseSettingsFragment.kt:305, 529`) use Material 3 dark dialog colors.
  - Web views set no background (`activity_web_view.xml`), so the dark window background shows while a page loads, and pages that support `prefers-color-scheme: dark` should render dark (target SDK 36; the app does not turn this off).
  - Login is Auth0's hosted page in the browser, so it follows the browser's dark setting.
  - Settings in CT, DP, HC, MC, NYDN, TOD and VP: these markets don't set a white window background, so any area the white list doesn't cover could show dark.
- Splash and Your News onboarding force light (`localNightMode = MODE_NIGHT_NO`).
- No user toggle. `prefToggleNightMode` is declared but unused.
- The `nightmode` module can swap article and section-front colors (`#202020` background, `#dddddd` text), but nothing turns it on outside tests.
- `values-night` changes only the home-screen widget colors. All 77 flavors ship a night `ic_logo`; it shows on the widget. SDUT also ships night bookmark, search, settings and share icons.

| Widget color | Day | Night |
| --- | --- | --- |
| `widget_bg` | `#ffffff` | `#000000` |
| `widget_text_main` | `#000000` | `#ffffff` |
| `widget_divider1` | `#000000` | `#ffffff` |
| `widget_divider2` | `#b8b8b8` | `#b8b8b8` |

No market overrides them.

## PageSuite (eEdition)

- SDK `psReaderSDKContainer` 26.7.0.
- We pass fixed colors, the same for every market: tab container `#ffffff`, tab text `#ffffff`, inactive tab text `#999999`, brand `10,22,51` (`#0a1633`).
- We never set the SDK's light / dark mode.
