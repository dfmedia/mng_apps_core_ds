# Controls

Shows the switch, the Your News checkbox and the article text size list for any market, against Android's 48dp touch target.

- **Switches:** SwitchCompat tinted with `?attr/colorAccent`. On the main screen (alert topics) that is `MainStyle_Accent`; the Settings theme does not set it, so settings switches use the Material 3 default.
- **Checkbox:** `checkbox_tint`, `btn_continue` when checked and `#757575` otherwise.
- **Text size:** a 4-option list dialog (Small, Medium, Large, Extra Large) with radio images.
- **Below 48dp:** persistent player controls (20dp), author contact icons (22dp), overlay close buttons (40dp).
- **Segmented (For You / Saved / Alerts):** `#eeeeee` track, selected segment white with black text, unselected `#696969` text, 17sp bold.
- **Loading:** section-front spinner `#d5d5d5`; other spinners vary by screen (see **Buttons, controls & touch targets**).
- **Not used:** radio buttons as form controls, sliders.
