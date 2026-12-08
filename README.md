# Scrambled Net Webapp

A web-based version of the classic Scrambled Net puzzle game, packaged for Android using Capacitor.

## Features
- Classic puzzle gameplay
- Multiple difficulty levels: Novice, Normal, Expert, Master, Insane
- Retro and Modern themes
- Sound effects

## Build Instructions (Android)

1.  **Install Dependencies**:
    ```bash
    npm install
    ```

2.  **Build Web App**:
    ```bash
    npm run build
    ```

3.  **Sync Android Project**:
    ```bash
    npx cap sync android
    ```

4.  **Run**:
    Open the `android/` folder in Android Studio and run the app.

## F-Droid Publication

The build recipe for F-Droid is `metadata/com.jsearra.scramblednet.yml`. It is a copy of the file that goes into [fdroiddata](https://gitlab.com/fdroid/fdroiddata), and it passes `fdroid lint` and `fdroid rewritemeta`. The store listing (title, summary, description, icon, screenshots and changelogs) is read from `fastlane/metadata/android/en-US/` in this repo, so it is not duplicated in fdroiddata.

Automatic updates are enabled (`UpdateCheckMode: Tags`, `AutoUpdateMode: Version`). F-Droid picks up a new version when a tag like `v1.3.0` points at a commit where `android/app/build.gradle` has the new `versionCode` and `versionName`.

### Releasing a new version
1. Bump `versionCode` and `versionName` in `android/app/build.gradle`, and `version` in `package.json`.
2. Add `fastlane/metadata/android/en-US/changelogs/<versionCode>.txt` (500 characters max).
3. Commit, then tag and push: `git tag v1.3.0 && git push origin v1.3.0`.

### Submitting to fdroiddata
1. In your fork ([JSearra/scrambled-net](https://gitlab.com/JSearra/scrambled-net)), put the recipe at `metadata/com.jsearra.scramblednet.yml`. That file is the only change.
2. Reopen merge request [!33313](https://gitlab.com/fdroid/fdroiddata/-/merge_requests/33313), or open a new one against `fdroid/fdroiddata` `master` using the "App inclusion" template.
3. Wait for the pipeline, then answer reviewer comments promptly. Merge requests with no activity for a few weeks are closed.

The F-Droid build server runs Debian trixie, whose Node.js (20.19) is too old for the Capacitor CLI (Node 22 or newer). The recipe therefore downloads the official Node.js 22 tarball and checks its SHA-256.

## Translations

The game ships in 39 languages: the 24 official EU languages plus Afrikaans, Arabic, Catalan, Chinese (Simplified and Traditional), Indonesian, Japanese, Korean, Malay, Norwegian Bokmål, Persian, Russian, Turkish, Ukrainian and Vietnamese. Arabic and Persian switch the page to right-to-left (see `isRtl` in `src/i18n.ts`); the game board itself is not mirrored. It follows the device language when a matching translation exists and otherwise uses English. Players can override it with the globe button at the bottom of the main menu.

Each language is one file in `src/locales/<code>.json`. To add or fix one, copy `en.json`, translate the values (keep the keys and the HTML tags in `instructions.intro` and `privacy.text`) and run `npm test`. The tests check that every file has exactly the same keys as English. A new file appears in the language picker automatically.

## Microsoft Store (Windows) Publication

The Windows version is a small [Tauri](https://tauri.app) app (`src-tauri/`) that shows the web build (`dist/`) in a WebView2 window. The game files are embedded in the executable, so it works offline from the first start. Store users get changes only through a new submission.

The GitHub Actions workflow `.github/workflows/windows-msix.yml` builds the Store package on every `v*` tag, on manual runs (**Actions → Windows MSIX → Run workflow**), and on branch pushes that change the Windows build:
1. builds the web app and generates the package images and app icon from `public/assets/logo.png` (`windows/make_assets.py`),
2. builds `scrambled-net.exe` for x64, x86 (32-bit Windows 10) and arm64,
3. packs them with the manifest `windows/AppxManifest.xml` into an unsigned `ScrambledNet_<version>.0.msixbundle` (`windows/package.ps1`); the Store signs it,
4. installs a test-signed copy on the runner, starts it and saves a screenshot.

Download the bundle from the run's **ScrambledNet-msixbundle** artifact. The package version comes from `package.json`: game version X.Y.Z becomes X.Y.(Z×100).0, e.g. 1.3.2 → 1.3.200.0. The Store never accepts the same version twice, so to resubmit the same game version with a changed package, run the workflow manually with a higher **revision** (1.3.201.0, …).

### Prerequisites
- **Partner Center**: a product with the reserved name "Scrambled Net". Its *Package/Identity Name*, *Publisher ID* (`CN=...`) and *Publisher display name* (Product management → Product identity) are in `windows/AppxManifest.xml`.
- The privacy policy is served at `<site>/privacy.html` (source: `public/privacy.html`) and linked from the in-game Instructions screen.
- Windows 10 1809 or later with the WebView2 runtime (built into Windows 11 and installed with Edge on Windows 10).

### Submitting
1. Run the workflow (or push the version tag) and download the `.msixbundle` artifact.
2. In Partner Center, create a new submission:
   - **Category**: Games → Puzzle & trivia
   - **Age ratings**: Complete the IARC questionnaire (no violence, no user interaction, no data collection)
   - **Privacy policy URL**: `<site>/privacy.html`
   - **Store listing**: Description from `fastlane/metadata/android/en-US/`, screenshots from `public/screenshots/wide-*.png` (1366×768)
   - **Packages**: Upload the `.msixbundle`. Partner Center asks why the app needs the `runFullTrust` capability: it is a desktop (Win32) app that shows the game in a WebView2 window.
3. Submit for certification (usually a few hours to a few days).

### Building locally
On Windows with Node, Rust, Python (with Pillow) and the Windows SDK, run the commands at the top of `windows/package.ps1`, then the script. On macOS or Linux, `python windows/make_assets.py public/assets/logo.png build/windows/Assets src-tauri/icons/icon.ico` followed by `npx @tauri-apps/cli build --no-bundle` builds a desktop app for testing.

### Regenerating screenshots
Run `npm run build && npx vite preview`, set the browser viewport to 1366×768 (or 720×1280 for the narrow one), and capture the start screen and a game in progress into `public/screenshots/` with the same file names.

## Credits
- Original Game Idea: KNetWalk / Ian Cameron Smith
- Modern Assets: [jimnastic89/ModernScrambledNet](https://github.com/jimnastic89/ModernScrambledNet)
- Webapp Conversion: Jonathan Searra

### Asset licenses
- **Retro theme graphics, sounds and the app icon** come from the original Scrambled Net by Ian Cameron Smith. Its source files say GPL version 2, and its About screen grants "version 2 of the License, or (at your option) any later version", which allows their use in this GPL-3.0 project.
- **Modern theme graphics** come from [jimnastic89/ModernScrambledNet](https://github.com/jimnastic89/ModernScrambledNet), a fork of the original. Its About text uses the same "version 2 or any later version" grant. The repository has no separate license file.
- **Title logo** is an inline SVG in `index.html`, made for this project. It uses the Modern theme's server and terminal icons, and its lettering is [Russo One](https://fonts.google.com/specimen/Russo+One) by Jovanny Lemonad (SIL Open Font License 1.1) converted to outlines, so no font file is shipped.
