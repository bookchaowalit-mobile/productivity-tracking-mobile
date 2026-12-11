# Tracking — Mobile

NativeScript mobile app for **Tracking**.

Part of [Chaowalit Greepoke](https://bookchaowalit.com)'s 101 Portfolio Projects.

## Canonical NativeScript template

This repository **is the canonical NativeScript template** for `bookchaowalit-mobile` and the only NativeScript
repo there with an implemented app. The other NativeScript repos are unimplemented name-substituted scaffolds of
the same template (`bookchaowalit-mobile/devtools-tools-mobile`, `bookchaowalit-mobile/productivity-todo-board-mobile`).
Each repo owns its code (no shared package). Consolidating or archiving the copies is pending owner decision D5
(BD-033), see `repository-catalog/portfolio/MOBILE-CONSOLIDATION-2026-10.md` in solo-empire.

The Android debug build produces a TrackIt APK. See `PRODUCT.md` for the scope of verification.

## Tech Stack

- **Framework:** NativeScript 8.8
- **Language:** TypeScript
- **UI:** NativeScript core components (native rendering)
- **Platform:** Android debug APK. iOS is a target for future native verification.

## Features ("TrackIt")

- Track anime, manga, movies, books, games and podcasts with unit-aware
  progress (episodes, chapters, pages, hours…); unknown lengths are fine.
- **Library** tab: search, filter by status, tap an item for +1 / +5 / -1,
  mark completed / dropped / planned, rate 1–5 stars or delete. Progress
  auto-starts planned items and completes them at the last unit.
- **Stats** tab: totals by status and category, average rating and how many
  finished items were completed rather than dropped.
- Data is stored on-device (`ApplicationSettings`); nothing leaves the phone.

## Getting Started

```bash
npm ci
npm ci --prefix tools/android
npm run build:android:debug
```

Use Node 22, JDK 17 and the Android SDK with API 34 and 35, Build Tools 34.0.0, Platform Tools and the
emulator package. Set `JAVA_HOME` and `ANDROID_HOME`. The NativeScript CLI uses its own lockfile under
`tools/android` and checks the emulator executable
even for a build. The command writes `platforms/android/TrackIt-debug.apk` without starting a device.

The app lockfile uses the maintained `@adobe/css-tools` parser through the NativeScript webpack loader's
`css` dependency. The Android tooling lockfile uses patched versions of the CLI's transitive packages.
Recheck the webpack bundle, native APK and CLI image processing before removing these overrides.

## Validation

```bash
npm run validate          # eslint + tsc --noEmit + vitest
npm run bundle:android    # JavaScript bundle under dist/ (no SDK needed)
```

Core logic lives in `app/lib/tracker.ts`; the view model in `app/tracker-view-model.ts` is tested with
`@nativescript/core` replaced by an in-memory fake (tests in `tests/`). CI (`.github/workflows/ci.yml`) calls the
shared `bookchaowalit/platform-ci-workflows` v1.1.1 (`ci-node.yml` + `security.yml`, pinned by SHA): `npm ci`, lint,
typecheck, Vitest with a 94% line-coverage gate, `npm run bundle:android`, and the gitleaks / Semgrep / OSV-Scanner /
Trivy scans. The Android debug job checks the package ID, app label, debug flag and backup policy.
It verifies the packaged APK checksum, installs the APK on a fresh Android API 34 x86-64 emulator,
and checks that a book added through the Library remains visible after reopening the app. The
`trackit-debug-apk-NOT-FOR-STORE` artifact includes the tested APK and its SHA-256 checksum.
The Android CI build uses Google's Maven Central mirror for builds on shared runners.

To run the emulator check locally, install SDK image `system-images;android-34;google_apis;x86_64`
and put `avdmanager` on `PATH`. The script starts its own emulator on port 5554.

```bash
python3 tools/android/smoke_apk.py platforms/android/TrackIt-debug.apk
```

`osv-scanner.toml` ignores one dev-only advisory (GHSA-vcc3-ghjq-m6fr in `decode-uri-component`, pulled in by
`@nativescript/webpack` through `css`), with the reason and an expiry date written next to it.

## Related

- **Frontend:** [bookchaowalit-website/tracking-frontend](https://github.com/bookchaowalit-website/tracking-frontend)
- **Portfolio:** [bookchaowalit.com](https://bookchaowalit.com)

## License

MIT
