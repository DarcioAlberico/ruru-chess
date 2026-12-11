<div align="center">

<img src="public/icon.png" alt="Ruru Chess" width="84" height="84">

# Ruru Chess

**Free, open-source chess database, live shared analysis, PDF/EPUB book study, screen scanner, and offline game review for Windows, macOS, and Linux.**

[![Latest Release](https://img.shields.io/github/v/release/RuruChess/ruru-chess?color=175cd3&label=Release)](https://github.com/RuruChess/ruru-chess/releases/latest)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-1e293b)](https://ruruchess.com/#download)
[![License](https://img.shields.io/badge/License-GPL--3.0%20%2F%20AGPL--3.0-1e7e4a)](LICENSE)
[![Website](https://img.shields.io/badge/Website-ruruchess.com-c97e0f)](https://ruruchess.com/)

[Download (Windows / macOS / Linux)](https://github.com/RuruChess/ruru-chess/releases/latest) · [Website (English)](https://ruruchess.com/) · [Ιστοσελίδα (Ελληνικά)](https://ruruchess.com/el/) · [Shared Live Analysis](https://ruruchess.com/live-chess-analysis/)

[Video Tour, Part 1 (YouTube)](https://youtu.be/YMHT8N0o0So) · [Live Analysis, Play a Friend & Teams, Part 2 (YouTube)](https://youtu.be/x8G3wYcd5SQ) · [Books, PDF Study & EPUB, Part 3 (YouTube)](https://youtu.be/92ygwaQ056g) · [Opponent Prep & OTB Tournaments, Part 4 (YouTube)](https://youtu.be/kjeWCzy4kdY)

</div>

---

<p align="center">
  <img src="site/src/img/analysis-en.webp" alt="Ruru Chess multi-line Stockfish analysis with board arrows, evaluation bar, and figurine notation" width="960">
</p>

**Ruru Chess** is a fast, standalone desktop app for **Windows, macOS, and Linux** that combines a local SQLite chess database (opening **`.pgn`**, **`.cbh`**, **`.cbv`**, and **`.si4`** files read-only, even inside `.7z` or `.zip` archives; you bring your own files, not affiliated with ChessBase GmbH), **Live Shared Analysis** with voice and video, **PDF & DRM-free EPUB book study / Book to Database** with **Global Desktop Screen Snip**, an **Offline Full Game Review Coach** with Stockfish/Lc0/Maia, an **OTB Tournaments Finder with personal filters & Opponent Prep**, and built-in training. Zero ads, zero subscriptions, and zero telemetry.

## What's New in v4.1.0

- **Global Desktop Screen Snip (multi-page):** capture board diagrams (FEN) or move lists from anywhere on screen (YouTube, Kindle, PDF, Lichess, Chess.com, dark or light mode) with a small floating always-on-top toolbar so you can scroll and stitch up to 8 consecutive pages into one game.
- **macOS Vision OCR, German Notation & Linux/Apple Silicon Scan Packs:** built-in Apple Vision OCR and German piece notation (credit: R. L.), optional in-app Scan Packs now available for Linux (`x64` & `arm64`) and Apple Silicon macOS in addition to Windows, plus 17 book and OCR parser fixes from `@DarcioAlberico`.
- **Configurable Position Index Depth:** choose how deep each database position index goes (`12` moves up to whole game) with a live disk-size estimate right from the database or Reference tab.
- **Reorganized Settings & UI Customization:** 9 clear sidebar categories, UI Zoom (`90%` to `150%`), notation styling, customizable top bar tabs, separate database and game window settings, and Linux Wayland/COSMIC fixes.

Full notes: [v4.1.0 release](https://github.com/RuruChess/ruru-chess/releases/tag/v4.1.0).

## Screenshots

| Shared Live Analysis & Video | Opponent Preparation |
| :---: | :---: |
| <img src="site/src/img/share-en.webp" alt="Shared live chess analysis with encrypted WebRTC voice, camera, shared engine, and embedded video" width="460"> | <img src="site/src/img/prep-en.webp" alt="Opponent preparation combining local FIDE/OTB databases with Lichess and Chess.com handles" width="460"> |
| **Opening Reference & Move Stats** | **Library, Friends & Study Teams** |
| <img src="site/src/img/reference-en.webp" alt="Opening reference tab with move frequency, win/draw/loss bars, and Elo performance" width="460"> | <img src="site/src/img/friends-en.webp" alt="Chess database library with Friends and Study Teams sidebar and direct PGN import" width="460"> |

## Download & Install

- **Windows:**
  - **Installer (`Ruru-Chess-Setup.exe`)**: standalone Windows 10/11 (64-bit) installer (bundles Node.js and Electron, no admin rights required). Supports one-click SHA-256 verified updates inside the app.
  - **Portable (`Ruru-Chess-Portable.zip`)**: unzip anywhere and run `Ruru.exe`.
- **macOS (12+):**
  - **Apple Silicon (`Ruru-Chess-macOS-arm64.dmg`)** & **Intel (`Ruru-Chess-macOS-x64.dmg`)**: drag `Ruru Chess` to `/Applications`. Because the app is not notarized by Apple yet, if macOS says it “is damaged” or “cannot be opened”, run once in Terminal:
    ```bash
    xattr -cr "/Applications/Ruru Chess.app"
    ```
- **Linux (x64 & arm64):**
  - **AppImage (`Ruru-Chess-Linux-x64.AppImage` / `arm64.AppImage`)**: mark executable (`chmod +x`) and run.
  - **Debian / Ubuntu (`.deb`)**: install with `sudo apt install ./Ruru-Chess-Linux-x64.deb`.
- **Checksums (`SHA256SUMS.txt`)**: SHA-256 verification hashes are published on every GitHub Release.

## Features & Guides

- **[Local Chess Database & `.cbh` / `.cbv` / `.si4` / `.pgn` Reader](https://ruruchess.com/open-cbh-cbv-files/):** Fast local SQLite indexes with configurable position index depth (`12` moves up to whole game), search by player, Elo, ECO, exact position, pawn structure, material, or maneuvers, read-only `.pgn`, `.cbh`, `.cbv`, and `.si4` support (even inside `.7z`/`.zip`, originals untouched; you bring your own files), Stockfish/Lc0/Maia analysis, 7-piece Syzygy tablebases, manual Lichess/Chess.com sync, and clean PGN export. ([Mac & Linux guide](https://ruruchess.com/chessbase-alternative-mac-linux/))
- **[Live Shared Analysis & Video](https://ruruchess.com/live-chess-analysis/):** Host a live analysis room at `play.ruruchess.com` where guests join in any browser with no account. Includes real-time moves, variations, arrows, shared host engine, end-to-end encrypted WebRTC voice and camera, synced YouTube/Twitch/Kick video inside Ruru, plus optional Friends & Study Teams (16+) with direct PGN sharing.
- **[Books: PDF/EPUB Study, Book to Database & Global Screen Snip](https://ruruchess.com/pdf-chess-book-to-pgn/):** Read digital PDF and DRM-free EPUB chess books you own beside the board, convert books locally into playable databases (with variations, commentary, exercise mode, Greek & German notation, native macOS Vision OCR, and optional Scan Packs for Windows, Linux, and Apple Silicon), or use **[Global Desktop Screen Snip](https://ruruchess.com/chess-screen-scanner-fen-pgn/)** to scan boards (FEN) and multi-page move lists from YouTube, Kindle, PDF, Lichess, or Chess.com, 100% locally.
- **[Offline Full Game Review Coach & Bots](https://ruruchess.com/free-chess-game-review/):** Two-pass parallel Stockfish review with a deterministic board-verified Ruru Coach (no LLM), Game Story, accuracy per phase, quality badges (including `□` only-move), one-click “Practise my mistakes”, and 10 human-like bots plus Maia.
- **[OTB Tournaments Finder (with Custom Filters) & Opponent Prep](https://ruruchess.com/otb-chess-tournaments/):** Browse European OTB tournaments with personalized filters (your exact entry fee by Elo/title/age, early-bird deadlines, “Offers for me” for hotel/free-stay/women’s prizes, 79 currencies, `.ics` export; always verify details in the official brochure), load Chess-Results `.xlsx` lists locally for 1-click **[Opponent Prep](https://ruruchess.com/chess-opponent-preparation/)** across FIDE/OTB, Lichess, and Chess.com.
- **Training, Watch Live & Themes:** Adaptive Glicko-2 tactics trainer with spaced repetition, 50 interactive strategy lessons, 36 endgame lessons & engine drills, Watch Live tournament broadcasts, English and Greek UI, UI Zoom, customizable top tabs, classic pattern themes, and a textured wood board.

## Run from Source

Requires **Node.js 24+** (https://nodejs.org).

```bash
npm install
npm run build
npm start
```

Or double-click `Ruru.cmd` on Windows.

- Local server listens only on `http://127.0.0.1:4747`.
- Development mode with hot reload: `npm run dev` (`http://127.0.0.1:5317`).
- Run tests: `npm test` (`npm run typecheck`, `npm run smoke`, `npm run e2e`).

## Packaging & Website

- **Windows release:** `node scripts/make-release.mjs` builds `Ruru-Chess-Setup.exe`, `Ruru-Chess-Portable.zip`, and `SHA256SUMS.txt` into `release/ruru`.
- **macOS release (on macOS):** `node scripts/make-release-mac.mjs` builds `Ruru-Chess-macOS-<arch>.dmg` and `SHA256SUMS.txt` into `release/ruru-mac`.
- **Linux release (on Linux):** `node scripts/make-release-linux.mjs` builds `Ruru-Chess-Linux-<arch>.AppImage`, `Ruru-Chess-Linux-<arch>.deb`, and `SHA256SUMS.txt` into `release/ruru-linux`.
- **Static website:** `node scripts/build-site.mjs --check` builds the English (`/`) and Greek (`/el/`) site (including feature guides, `sitemap.xml`, `robots.txt`, `_headers`, and `llms.txt`) into `site/dist`.

## Data Storage

- Databases are stored locally in `Documents\Ruru\*.kbdb` (SQLite) alongside position/opening indexes (`*.pos`, `*.tree`).
- Settings and catalog metadata live in a hidden subfolder inside your databases folder.
- Your original PGN / ChessBase / Scid files are never modified; use **Export PGN** anytime.

## Privacy, Terms & Licenses

- **Privacy Policy:** [PRIVACY.md](PRIVACY.md) (English & Greek)
- **Terms of Use:** [TERMS.md](TERMS.md) (English & Greek)
- **Third-Party Credits & Notices:** [CREDITS.md](CREDITS.md) · [licenses/NOTICES.txt](licenses/NOTICES.txt)

## Code Signing Policy

- **Status:** Windows release binaries are currently unsigned while applying for free open-source code signing through [SignPath Foundation](https://signpath.org/). Once approved, official Windows releases will be signed via [SignPath.io](https://signpath.io/) with a certificate issued by SignPath Foundation.
- **Build & Origin:** Starting with the next release (after `v3.0.0`, which was built locally before CI was added), official release artifacts are built cleanly from this public repository via GitHub Actions on GitHub-hosted `windows-latest` runners ([`.github/workflows/release.yml`](.github/workflows/release.yml)).
- **Scope:** Only our packaged application binaries (`Ruru.exe` and `Ruru-Chess-Setup.exe`) will be signed. Bundled third-party CLI tools (`node.exe`, `7za.exe`) are not re-signed.
- **Team & Approval:** Repository maintainer and signing approver is `@bapoliss` (with 2FA enabled on GitHub and SignPath). Every release signing request requires manual approval.
- **Privacy & Behavior:** Ruru Chess has no ads, no analytics, and no telemetry. Databases stay local; all network connections (including default features such as update checks and tablebase queries, and how to disable them) are documented in [PRIVACY.md](PRIVACY.md).

---

Ruru Chess is licensed under **[GPL-3.0-or-later](LICENSE)**, with components under **[AGPL-3.0](licenses/AGPL-3.0.txt)** from Lichess, provided with no warranty. Ruru Chess is not affiliated with ChessBase GmbH, Lichess, Chess.com, FIDE, YouTube, Twitch, Kick, Stockfish, GitHub, or any other mentioned service; all trademarks belong to their respective owners.
