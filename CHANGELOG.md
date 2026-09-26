# Zmail 9.4.0 — Readability and faithful email rendering

- Changed the Windows package to a true standalone one-file executable that can be shared without the `_internal` directory or a Python installation.
- Added a built-in HTML email viewer with safe CSS/table rendering, automatic remote images, inline CID images, and an optional external-browser fallback.
- Added attachment extraction and a dedicated manager for previewing safe formats and saving one or all files.
- Added true IMAP server-side advanced search by text, sender, subject, date range, and unread state with pagination.
- Added an account connection test before saving and a visible timestamp for the last successful sync.
- Capped the message-detail cache by both item count and total bytes to prevent large attachments consuming excessive memory.
- Increased typography by two points throughout the full interface, including every button, table, card, dialog, account row, status line, preview, and Help Center section.
- Enlarged controls, rows, cards, and dialog layouts so Arabic and English labels stay comfortable and uncut.
- Removed hidden preheader characters and collapsed repeated table spacing in the in-app message preview.
- Rebuilt the full-email viewer around an isolated responsive frame that preserves safe email CSS, tables, colors, widths, and alignment.
- Removed the extra image-loading toolbar and now loads all external email images together as soon as the full viewer opens.
- Kept scripts and active content blocked, removed the image-request referrer, and added rendering regressions for the automatic image flow.
- Made copy, paste, cut, select-all, undo/redo, search, and add-account shortcuts follow physical Ctrl keys in both Arabic and English keyboard layouts.

# Zmail 9.3.0 — Help Center and expanded provider support

- Added a complete bilingual Help Center covering setup, workflow, features, security, and troubleshooting.
- Added provider-specific app-password instructions for Google, Yahoo, AOL, Apple, Microsoft, GMX, WEB.DE, and mail.com.
- Added an email-provider detector that shows the selected IMAP server and opens the matching guide.
- Expanded automatic IMAP configuration to 130+ global and regional email domains.
- Added bounded discovery for custom domains using `imap.domain` and `mail.domain`, with manual override retained.
- Removed the unknown-domain restriction from single and bulk account import.
- Improved gold action-button contrast with dark labels and increased button font sizes.
- Applied dark title-bar styling to every application window and dialog.

# Zmail 9.2.0 — Modern gold bilingual interface

- Rebuilt the UI with rounded CustomTkinter components and a dark gold visual system.
- Removed bright workspace surfaces and enabled dark Windows title bars for the main window and dialogs.
- Added instant English/Arabic switching with persisted language choice.
- Forced account and sender email addresses to remain left-to-right in Arabic mode.
- Corrected Windows DPI scaling so all cards, controls, and table columns remain visible.
- Hid the account scrollbar until enough accounts require scrolling.
- Removed the executable's default graphic icon and kept the product branding text-only.

# Zmail 9.1.0 — Interface rebuild

- Renamed the product to **Zmail** and introduced a new navy/black/gold dashboard identity.
- Replaced the previous full-message inbox scan with batched header-only IMAP fetching.
- Added true page-based **Load More** behavior.
- Serialized network work and added stale-result cancellation.
- Added a 40-message LRU cache and debounced search/selection.
- Added Windows DPAPI credential protection and atomic storage.
- Added safe rich-message preview with remote tracking content blocked.
- Added version metadata, keyboard shortcuts, metrics, and status feedback.
- Rebuilt the interface with readable typography and correct Windows DPI scaling; removed the graphic logo entirely.
- Kept the legacy build and its data unchanged.
