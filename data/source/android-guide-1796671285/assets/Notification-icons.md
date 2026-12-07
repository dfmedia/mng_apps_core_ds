# Notification icon by market

`notification_icon` from each `lat-app/src/<flavor>/res`, named by market code, highest density in each flavor (xxxhdpi; most are 72 px, some 45–99 px). White ink on transparent: Android tints it and shows it in the status bar and notification header. `NotificationService.getSmallIcon()` loads it for every push.

- 77 markets ship one. PAC, SGVT, TDP and TPD use the same file.
- SDUT has none, so it falls back to the full-color launcher icon (`@mipmap/ic_launcher`), which shows as a solid white shape.

# Notification icon vectors

SVG versions of each market's `notification_icon`, named by market code. They are traced from the xxxhdpi PNGs in *Notification icon by market*, because the repo has no vector masters. Each is one white path (`fill="#FFFFFF"`, even-odd) on the PNG's own canvas (`viewBox` 0 0 72 72 for most).

- **Traced, not drawn.** Outlines follow the 72 px source, so small text (S&E, Lowell Sun, Macomb Daily) is only as sharp as that PNG. Treat these as references for redrawing, not as final masters.
- **Reconstructed marks.** PSN, SIT, SS, TIVDB and TSS ship a full-color, fully opaque PNG. Android uses only the alpha channel, so those show as a solid white square on a device. Their SVGs trace the visible mark instead: the white letters (PSN, SIT, TIVDB), the S and arc (SS), and the black letters (TSS).
- **TOD** uses a lower cutoff so the hairline stroke of its D survives.
- PAC, SGVT, TDP and TPD share one icon. SDUT has none.
