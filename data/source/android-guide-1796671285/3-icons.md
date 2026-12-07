# Icons

## What Android uses

| Source | Count | Notes |
| --- | --- | --- |
| PNG drawables | ~143 unique names | lat-app 44, maincontroller 41, articles 20, sections 15, wapoviews 13, widgets 6, others 4. Most are white and tinted in code. |
| Vector drawables | 23 | lat-app 9 (author contact icons, `go_arrow`…), maincontroller 9 (player, web nav, search clear), articles 5 (audio; none referenced). |
| Android framework | 3 | `ic_media_play`, `ic_media_pause` (playback notification), `stat_notify_error`. |
| Per-market drawables | 77 apps | Home tab icon (77), alert bell (69), filter (27), settings (10), share and bookmark (9), search (8), plus logos, splash and notification icons. |
| Icon font | none | No Font Awesome, IcoMoon or Material icon font. |

Android does not use the MNG IcoMoon icon font from Karl's web style guide. The **Assets** groups hold every icon below at its highest density.

## Mapped to Karl's icon set

Matches are by purpose, using the Karl icon names the iOS spike matched. Design should confirm each one.

| Android use | Android drawable today | Karl's icon (category) |
| --- | --- | --- |
| Search | `mc_ic_search` | `search` (User Interface) |
| Settings | `mc_ic_settings` | `cog` (Account Management) |
| Share | `ic_share` | Karl's set has `ios-share`; confirm an Android share glyph (Engagement) |
| Saved / unsaved | `ic_bookmark` / `ic_bookmark_outline`, `ic_btn_save` / `ic_btn_unsave` | `bookmark2` / `bookmark3` (Account Management) |
| Home tab | `mc_tab_icon_latestnews` (per market) | `home` (Decoration) |
| Sections tab | `mc_tab_icon_sections` | `menu7` (User Interface) |
| Alerts | `mc_tab_icon_alerts`, `mc_alert_bell` | `notification` (User Interface) |
| Expand / collapse | `icon_downarrow` / `icon_uparrow` | `arrow-down` / `arrow-up` (User Interface) |
| Close | `ic_close_white_36dp`, `xbutton`, `ic_ad_close`, `close_player_button`, `ic_persistent_player_close` | `close` (User Interface) |
| Play / pause | `play_player_button` / `pause_player_button`, `ic_persistent_player_play` / `_pause`, `ic_play_btn`, `btn_play_large` | `play-arrow` / `pause2` (Multimedia) |
| Ratings / favorite | `card_star_default`, `star_on_card_saved_state` (special sections) | `star-empty` / `star-full` (Account Management) |
| Checkmarks | `ic_check`, `ic_topic_selected`; `radio_button_on` / `_off` (text size dialog) | `checkmark3`, `checkmark-circle`, `radio-unchecked` |
| Social login | `google_button`, `fb_button`, `ic_fb`, `ic_twitter` | `google`, `facebook`, `x-twitter` (Social Media / Brands) |
| Author links | `author_contact_x`, `_facebook`, `_instagram`, `_bluesky` | `x-twitter`, `facebook`, `instagram`, `bluesky` |
| Email | `ic_email` | `email` (Engagement) |
| eNewspaper | `mc_tab_icon_newspaper`, `ic_newspaper` | `newspaper` (Decoration) |

## Pending updates (Karl's format)

- **Add (source or make):** text size (`ic_font_size`, `ic_textsize_change`), Games (`mc_tab_icon_games`, `ic_games`), Your News tab (`mc_tab_icon_for_you`), filter (`ic_filter`), refresh (`ic_wc_refresh`), web back / forward. No confirmed match in Karl's set.
- **Change:** every matched row above. Replace the PNG with Karl's vector, tinted in code.
- **Remove:**
  - Per-market copies of one icon: the 77 Home tab icons, 69 alert bells, 27 filter icons, and the settings / share / bookmark / search copies.
  - Unreferenced files: `apple_button`, `twitter_button`, `ic_follow_topic`, `ic_unfollow_topic`, `ic_add_topic*`, `ic_remove_topic*`, `ic_unfollow_article_detail`, the 4 `ic_audio_*` vectors, `seek_bar_thumb`.
  - `ic_amazon`: only used in the native registration screen's Amazon row, which is `visibility="gone"` and never shown by `RegistrationFragment`; that screen is only reached when Auth0 is off, and Auth0 is on in every market.
- **Vector masters:** none in the repo. No SVG, PDF, AI, Sketch, PSD or EPS sources; only PNG drawables and Android vector XML (`<vector>`), which can be converted to SVG but are build files, not masters.
- **Skip interval:** audio skip back / forward is 10 s (`AppPlaybackService.SEEK_INCREMENT_MS`, hardcoded) with Media3's `skip_back_10` / `skip_forward_10` icons. Material Symbols' 10 s icons fit; no 15 s icon is needed on Android.
- **Tab icon overrides:** only the Home tab icon is per market (all 77; TBH and TBHS share one). Sections, Alerts, For You and Saved come from main / corekit. All tab, bell and filter icons are PNG; no vector masters are in the repo.
- **Note:** `ic_arrow_back_black_24dp` (Your News topics back button) is not in our repo; it resolves from the third-party PDFViewCtrlTools 12.0.0 library at build time.
