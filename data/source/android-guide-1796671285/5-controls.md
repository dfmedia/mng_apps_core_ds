# Buttons, controls & touch targets

## Buttons

| Button | Fill | Label | Shape |
| --- | --- | --- | --- |
| Paywall Subscribe (`purchase_button`) | `<m>-action` (`Paywall_PurchaseButton_Background`) | White, uppercase, system font | 60dp tall, square corners |
| Paywall Log In link ("Already a Subscriber? …") | none | `PaywallText`, system sans 16sp, underlined, in `link`: `#56a1dd` in 73 markets, NYDN `#4591e0`, DP and VP `#004e87`, MC `#000000`. On the paywall's white background in every market | Text link, not a button. `Paywall_LoginButton_Text` is not used by any code; it only matches `link` by default |
| Subscription option (Monthly / Yearly) | `<m>-buy` (`Paywall_BuyButton_Background`) | White 16sp; Monthly bold | Square corners, 14dp padding |
| Savings label ("<n>% savings", `savings_price_text`) | White, 2dp stroke in `<m>-buy` | Roboto Bold 14sp (system default, no font or size set). Color is per market (`btn_blue`): same as the `<m>-buy` stroke in 72 of 77 markets. Exceptions: BS `#779dcf` (stroke `#daa520`), DP `#4fa8d1` (stroke `#005f7e`), TDP `#000000` (stroke `#daa520`), TPD `#000000` (stroke `#999999`), TSAR `#000000` (stroke `#15919d`). BS is about 2.9:1 on white | `radius-discount` (15), fully rounded. Padding 15dp sides, 5dp top and bottom (about 29dp tall). Right-aligned 50dp from the edge, overlapping the top of the Yearly option, `translationZ` 5dp. Hidden when there is no saving |
| Your News Continue | `<m>-continue` (`btn_continue`); disabled `#c1c8cb` | White Open Sans SemiBold 15sp | 152×54dp, `radius-continue` (9) |
| What's New Continue ("EXPLORE THE FEATURES") | `whats_new_button_color` (per market); CT `#9dd1f5`, NYDN `#4591e0`, VP `#005f7e` override the drawable | White, all caps, `whatsnew-label` (Open Sans Bold 14sp) | `radius-whatsnew` (6), 15dp padding (about 50dp tall) |
| Manage subscription / delete account (bottom sheets) | Open Play Store: `App_Primary`. Cancel and Delete account: outlined, 1dp black stroke (Delete account's Cancel is filled `cancel_btn_color` `#014e85`) | Device default button style, not Material: Roboto Medium 14sp on stock Android (OEM fonts may differ), sentence case. Open Play Store text `Toolbar_Text_Primary`, outlined text black, Cancel white | Open Play Store `radius-sheet-button` (10); the other buttons 6dp, because `app:cornerRadius` is ignored. Delete account buttons 52dp tall; Manage subscription buttons at least 48dp |
| Alerts enable ("CUSTOMIZE") | `Alerts_Enable_Button_Background`, set per market: `<m>-action` in 58 markets; `#daa520` in 15 (OCR, PSN, SGVT, TBAN, TDB, TDF, TEBT, TLBPT, TMN, TRDF, TSBS, TSPPP, TSV, TT, TWDN); DP `#4fa8d1`; TPD `#000000`; OS and TSAR keep the default `#ff6859` | `#ffffff`, `button-label` (Roboto Medium 14sp, all caps) | Square, full width, 10dp padding (about 40dp tall). "NO, THANKS" is transparent with black text |
| Native Log In / Register | `Paywall_LoginButton_Background` | White | Not shown: Auth0 is on in every market |

Label type: no app-wide button style, so most buttons use Material defaults (`button-label`): Roboto Medium 14sp, all caps on the main screen (MaterialComponents) and sentence case in Settings, web views and the paywall (Material3). The Subscribe button sets no size or font, so it is Roboto Medium 14sp. Subscription options are Roboto Bold 16sp. Exception: the two account bottom sheets inflate their layouts with the application context (`SettingsFragment.java:608, 651`), which drops the app theme, so their buttons are plain framework buttons in the device default style (no Material shape, ripple color or corner radius).

States:
- **Pressed:** none designed. Material buttons ripple; some views use `?selectableItemBackground`. The Monthly subscription option has no pressed state. Legacy selectors: What's New close `#ff6859` pressed; update-app dialog `#076c9c`, `#6e8d9b` pressed.
- **Disabled:** `button_color` text selector (`#767676` when disabled) and the Your News Continue background.
- **Loading:** a full-screen progress dialog (`openProgressDialogFragment`). No in-button spinner.
- **Secondary / Text variants:** none as a system. One Material3 `TextButton` group (For You / Saved / Alerts toggle) and outlined drawables on two bottom sheets.

## Social sign-in

Login and registration open Auth0's hosted page (`WebAuthProvider`). Any social buttons are on that web page, not in the app. The native Google and Facebook buttons in `fragment_login.xml` are only reached when Auth0 is off.

## Controls

| Control | Where | Color |
| --- | --- | --- |
| Switch (SwitchCompat) | Settings, offline settings | On: `?attr/colorAccent`. The Settings theme does not set it, so these use the Material 3 default, not a market color. Off: thumb `#e5e5e5`, track `#b9b9b9`. |
| Switch | Alert topics (in MainActivity) | `<m>-accent` (`MainStyle_Accent`) |
| Checkbox | Your News topics | `checkbox_tint`: `<m>-continue` when checked, `#757575` otherwise |
| Image check | Onboarding topic chips | `ic_check` |
| Text size | The article's font button: a 4-option list dialog (the Settings entry is not shown) | `radio_button_on` / `_off` images. A SeekBar layout exists but both callers pass `isPhone=true`, so it is never shown |
| Segmented | For You / Saved / Alerts | `MaterialButtonToggleGroup`: track `#eeeeee`, radius 24. Selected `@color/white` (`#ffffff`; `#f5f5f5` in TSAR) with black text; unselected transparent with `#696969` text; `segmented-label` 17sp bold |
| Loading | Section fronts, paywall, web views | Section-front spinner `#d5d5d5` (55dp); section-front top bar `#49b0d6`→`#35b5e4` (2dp); `busy` spinner `#e0e6ec`→`#2a5381`; paywall `#2a2a2a`; web view bar `#1e88e5` on `#e3f2fd`; other ProgressBars `MainStyle_Control_Activated` (per market) |
| Radio button | — | Not used |

## Touch targets

- No 48dp minimum is enforced. Only the settings button uses 48dp (`action_button_min_width`).
- Below 48dp: persistent audio player play/pause and close (20dp), special-section save star (20dp, with a 50px TouchDelegate), author contact icons (22dp), breaking-news and live-video close (40dp), update-app dialog buttons (30dp tall).
- Bottom-nav icons are 24dp; the tab cell fills its share of the bar.

## Payments

- Google Play Billing (`billing` 9.1.0) for subscriptions. No Google Pay, PayPal or Apple Pay buttons.
- Karl's Payment Options badges (card brands, wallets) are web-only.
