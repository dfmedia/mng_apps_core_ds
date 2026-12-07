# Buttons

Shows the paywall Subscribe button, subscription options, Your News Continue and What's New Continue for any market.

- **Subscribe:** `Paywall_PurchaseButton_Background` fill, white uppercase label, 60dp tall, square corners.
- **Subscription options:** `Paywall_BuyButton_Background` fill, white 16sp, square corners.
- **Your News Continue:** `btn_continue` fill, disabled `#c1c8cb`, radius 9.
- **What's New Continue:** `whats_new_button_color`, or the CT / NYDN / VP drawable override, radius 6.
- **Labels:** Material defaults, `button-label` Roboto Medium 14sp. The account bottom-sheet buttons use the device default style instead (application-context inflation). Subscription options Roboto Bold 16sp; What's New Open Sans Bold 14sp.
- **Pressed:** Material ripple only; no designed pressed colors.
- **Alerts Enable:** `Alerts_Enable_Button_Background`, per market (usually `<m>-action`; `#ff6859` only in OS and TSAR).
- **Paywall Log In link:** `link` color, underlined, on white (`#56a1dd` in most markets). `Paywall_LoginButton_Text` is unused.
- Not shown in the app: native Log In / Register (Auth0 hosted login is used). No Secondary, Text or Loading variants; no Google Pay or PayPal.
