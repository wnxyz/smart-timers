# Development

`python -m unittest discover -s tests -v` (pure engine, no HA installation needed). `python -m compileall -q custom_components`; `node --check custom_components/smart_timers/frontend/smart-timers.js`.

Repository checks include pure Python tests, JavaScript syntax, hassfest and HACS validation. The GitHub checks must run successfully before catalog submission. A dedicated management sidebar, presets, import/export, and full HA runtime tests remain future milestones.

References: https://contributors.home-assistant.io/core/integrations/config-entries/ ; https://contributors.home-assistant.io/core/integrations/options-flow/ ; https://contributors.home-assistant.io/frontend/custom-ui/ ; https://contributors.home-assistant.io/frontend/custom-ui/resources/

## Frontend tests

`node --check smart-timers-cards.js`; `python test_cards.py` after installing Playwright and Chromium. Tests simulate HA state and service calls; they do not substitute for live HA tests.

## Release workflow

Keep backend and cards versions independent. Review changes, run tests and store validation, create a full versioned GitHub release, then test managed installation on a non-critical timer before updating other installations.

## Project direction

Future ideas include import/export, presets, a management panel, visual schedules and expanded conditions. These are not implemented features or promised release dates.

[Backend source](https://github.com/wnxyz/smart-timers) · [Dashboard source](https://github.com/wnxyz/smart-timers-cards)

## Documentation

The documentation is built with [Zensical](https://zensical.org/docs/) using the classic theme. Pages are Markdown, with configuration in `zensical.toml` at the repository root. Python 3.11 or later is required.

```bash
python -m pip install -r requirements-docs.txt
zensical serve
zensical build --clean --strict
```

Pull requests build documentation without deploying it. GitHub Pages deployment runs from main after the build succeeds. Keep website paths and existing documentation links stable. See the [release roadmap](roadmap.md) and [release readiness checklist](release-readiness.md).
