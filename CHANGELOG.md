# Changelog

All notable changes to DramatisPersonae are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.3.1] - 2027-01-02

Makes the code simpler, adds tests, and fixes a few problems on the way.

### Changed

- A book's placement can no longer be negative. A book that already has a negative one keeps it until the book is next edited, when it has to be changed or cleared.

### Fixed

- Saving an item that was deleted in a second copy of the app no longer brings it back. The form now says that it was deleted.
- Choosing a series or book that was deleted in a second copy of the app now shows a clear message on saving.
- Deleting works on computers that aren't set to English.

## [0.3.0] - 2027-01-01

Keeps everything in a database, so it is still there after the app closes.

### Added

- Series, books and characters are saved in `dramatispersonae.db`, a SQLite file in the new `data` folder.
- Duplicates are refused, with a message below the field: two series with the same name, two books with the same name and author, or two books with the same placement in a series.

### Changed

- Deleting a series also clears the placement of its books.
- The settings page is now called Preferences.
- `settings.json` is now `preferences.json`, in the `data` folder. Move and rename yours to keep your choice of mode.

## [0.2.0] - 2027-01-01

Makes books easier to pick for a character, gives the app more depth and a new font for titles, and adds a dark mode.

### Added

- Characters can be linked to books from several series.
- A settings page, opened from the cog on the landing page.
- A dark mode, which the app remembers.

### Changed

- A character's books are picked from a dropdown, and each one shows below it with a button to remove it.
- A book's placement is now a number with at most one decimal, and needs a series.
- Each page shows its content on a card with a soft shadow, over a pale green page.
- Titles are larger, green and in Palatino Linotype.
- Buttons are flat and roomier, and the ones at the top of a page have icons.
- Labels and column headers are bolder.
- Column headers line up with the text below them.
- Scrollbars are slimmer, and hidden when everything fits.

## [0.1.0] - 2026-12-30

Adds series, books and characters. They are kept in memory for now, so they are gone when the app closes.

### Added

- Pages for series, books and characters, opened from buttons on the landing page. Each lists its items in a table, where they can be added, viewed, edited and deleted.
- Books can belong to a series, with a placement in it.
- Characters can be linked to the books they are in: any number from one series, or a single book without a series.
- Forms mark required fields, explain each field on hover, and show what is wrong below it.
- Text that is cut off in a table shows in full on hover.
- A right-click menu to cut, copy, paste and select text.
- A confirmation before anything is deleted.

### Changed

- The app has a new look, built with ttkbootstrap.

## [0.0.1] - 2026-12-29

First preliminary release.

### Added

- A desktop app that opens to a landing page with the logo, name and tagline.
- The logo as the window icon.

[0.3.1]: https://github.com/k-z-m-r/DramatisPersonae/releases/tag/v0.3.1
[0.3.0]: https://github.com/k-z-m-r/DramatisPersonae/releases/tag/v0.3.0
[0.2.0]: https://github.com/k-z-m-r/DramatisPersonae/releases/tag/v0.2.0
[0.1.0]: https://github.com/k-z-m-r/DramatisPersonae/releases/tag/v0.1.0
[0.0.1]: https://github.com/k-z-m-r/DramatisPersonae/releases/tag/v0.0.1
