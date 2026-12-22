# Herdr Pane Focus

An optional layout and two standalone themes for Herdr Desktop 0.1.21. The layout keeps the stock sidebar, tabs, pane headers, and equal 1 px resting and focused borders. Ink uses graphite and lavender. Paper uses warm off-white and plum.

## Install in Herdr Desktop

1. Copy [herdr-pane-focus.json](layouts/herdr-pane-focus.json) into `~/.config/herdr-app/layouts/`.
2. Copy [herdr-pane-ink.json](themes/herdr-pane-ink.json) and [herdr-pane-paper.json](themes/herdr-pane-paper.json) into `~/.config/herdr-app/themes/`. For a custom App home, use its corresponding folders. Choose unused filenames if any destination is already taken.
3. Switch to `herdr-pane-focus`. Pick Ink and Paper with the Desktop theme picker, or run the following from a shell with the Desktop CLI on its path.

```sh
herdr-app do layout.switch '{"name":"herdr-pane-focus"}'
herdr-app do app.theme '{"name":"herdr-pane-ink"}'
herdr-app do app.theme '{"name":"herdr-pane-paper"}'
```

The picker saves each theme to its matching light or dark slot on the active layout. The layout can also inherit your current theme. The themes work independently on other layouts.

To remove the pack, switch back to your prior layout. If another layout references either theme, choose an available replacement there before moving the three pack files out of the App home.

## Compatibility and license

The files were checked against the v0.1.21 layout and theme parsers. GUI and terminal resize behavior across display scales still need fixture verification.

The layout is [Herdr Desktop's Main layout at v0.1.21](https://github.com/herdrdev/herdr-app/blob/4e6c8b3b3a146925aeae9069d4c06d328c2c44a1/defaults/layouts/main.json), distributed under a new filename without edits to its JSON. It relies on Herdr Desktop's bundled UI components. This pack is licensed under [Apache 2.0](LICENSE).
