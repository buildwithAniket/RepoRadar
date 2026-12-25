# RepoRadar web archive

An interactive 3D archive of every Edition, inspired by [a24.raviklaassens.com](https://a24.raviklaassens.com/). Terms such as Disc, Docket and Filmstrip are defined in [GLOSSARY.md](../GLOSSARY.md).

## 🎨 The film metaphor

Each judged Repo is a Disc. Its real data is shown in film terms:

| Film term | What it shows | Source |
| :--- | :--- | :--- |
| **Festival laurel** | Verdict: `OFFICIAL SELECTION` is fit; the others are maybe and not fit | `VERDICTS` in `js/specs.js` |
| **ISO** | Star count, in six bands from `ISO 25` to `ISO 1600` | `isoFromStars` |
| **Film gauge** | Language, guessed by `src/build_ui_data.py` from a curated list and the judgment text; often `Unknown` | `gaugeFromLanguage` |
| **Exposure** | Derived from the Verdict; the judge does not report a confidence | `exposureFromConfidence` |

Stars and Last Activity come from the latest state in `seen-repos.json`, so an older Edition can show newer values. Last Activity is the latest release date or, without one, the date last judged.

## 🎛 Interaction

- Click or tap a neighbouring Disc, or drag past a threshold, to move between Repos.
- `←` / `→`, `A` / `D`, the scroll wheel, and the arrow buttons and dots also move between Repos.
- The Filmstrip or `[` / `]` switches Editions.
- `T` opens or closes the Tracklist, which searches and filters the active Edition. `Esc` closes it.
- The Docket shows the judgment, the use-case suggestions (labelled Director's Notes), a GitHub link and a button that copies the clone command.
- An Edition with nothing to judge shows a broken Disc.
- The theme toggle switches between light and dark.

## 🚀 How to View

The UI is native ES modules with no build step ([ADR 0001](../docs/adr/0001-ui-native-es-modules-no-build.md)). Browsers block module imports on `file://`, so **double-clicking `ui/index.html` no longer works** — serve the folder over HTTP:

```bash
python3 -m http.server 8000 --directory ui
# or
npx serve ui
```

Then open <http://localhost:8000>. All asset paths are relative, so the folder can be served from any subpath (GitHub Pages serves it at `/RepoRadar/`).

## 🗂 Layout

```
ui/
  index.html        markup and script/style tags only
  css/              tokens, base, header, stage, filmstrip, docket, tracklist
  js/
    app.js          wiring: owns app state and connects the modules
    editions.js     Digest loading and the active Edition
    scene.js        Three.js turntable scene (Discs)
    disc-textures.js, broken-disc.js
    docket.js       Docket rendering
    filmstrip.js    Filmstrip (Edition timeline)
    tracklist.js    Tracklist drawer, search and filters
    input.js, theme.js, a11y.js, clipboard.js
    specs.js, fallback-repos.js
  assets/           vinyl and broken-Disc images as data URIs
  lib/              vendored Three.js and GSAP
  data/digests.js   generated Digest (see src/build_ui_data.py)
  tests/            Node unit tests
```

## 🧪 Tests

```bash
node --test 'ui/tests/*.test.mjs'                      # unit tests (pure seams)
cd e2e && npm ci && npx playwright install chromium    # first time only
npx playwright test                                    # Playwright baseline
```

Playwright serves `ui/` itself on port 8123 (reusing one if already running).
