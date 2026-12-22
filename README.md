# Herdr Pane Focus

An optional layout and two standalone themes for Herdr Desktop 0.1.21. The layout keeps the stock sidebar, tabs, and pane headers while thickening the equal resting and focused pane border to 2 px (zero resize on focus switch) and increasing the inactive-pane dimming veil to `0.35`. Ink uses graphite and lavender. Paper uses warm off-white and plum.

![Ink theme with an 8 px gap, a highlighted Build pane, and two dimmed panes](screenshots/gap-8.png)

[View all screenshots inline](SCREENSHOTS.md).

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

## Adjusting styling options

You can customize layout spacing, themes, pane focus borders, and typography directly in Herdr Desktop or by editing the installed JSON files inside `~/.config/herdr-app/` (or your `$HERDR_APP_HOME`).

### 1. Layout controls

Open **Settings → Look → Layout** while `herdr-pane-focus` is active to toggle the built-in layout options, or set them under `"layouts"` in `~/.config/herdr-app/settings.json`:

| Option | Values | Default | Effect |
| --- | --- | --- | --- |
| `pane_gaps` | `off`, `4`, `8`, `12` | `off` | Adds gap spacing (px), `11px` rounded corners, and visible borders between split panes |
| `sidebar_button` | `rail`, `hide` | `rail` | Makes the sidebar button collapse the sidebar to a slim rail or hide the sidebar entirely |
| `space_marks` | `color`, `letter` | `color` | Chooses color dots or letters for spaces in the sidebar |
| `helpers` | `show`, `folded` | `show` | Shows or folds helper sub-agent rows |
| `inactive_fade` | `layout`, `0`, `15`, `35`, `55`, `75` | `layout` | Inactive pane fade in percent. The pack starts at 35%. |
| `pane_outline` | `layout`, `thin`, `thick`, `high_contrast`, `focus_only`, `off` | `layout` | Choose an outline preset. Thin and Thick draw equal 1 or 4 px outlines. High contrast uses the theme's foreground for focus. Focus only keeps the resting outline transparent. |
| `pane_frame_background` | `layout`, `chrome`, `raised` | `layout` | Background of the pane frame. The theme provides a separate terminal background. |
| `square_panes` | `false`, `true` | `false` | Removes pane rounding when enabled. |
| `highlight_single_pane` | `false`, `true` | `false` | Highlights the border of a single or zoomed pane when enabled. |
| `pane_header_height` | `layout`, `compact`, `tall` | `layout` | Choose the layout height (32 px), compact (24 px), or tall (44 px). |
| `plain_pane_header` | `false`, `true` | `false` | Uses the theme background for headers when enabled. |
| `pane_terminal_padding` | `layout`, `compact`, `roomy` | `layout` | Controls space around terminal text. |

Choose **Layout** to use the value in the layout JSON. The three switches for pane corners, single-pane focus, and header background also fall back to the layout JSON when off. Settings presets override their corresponding JSON values while selected.

Example `~/.config/herdr-app/settings.json` snippet:

```json
{
  "appearance": "dark",
  "zoom": 1.0,
  "layouts": {
    "herdr-pane-focus": {
      "pane_gaps": "8",
      "sidebar_button": "rail",
      "space_marks": "color",
      "helpers": "show",
      "inactive_fade": "55",
      "pane_outline": "thick",
      "pane_frame_background": "raised",
      "pane_terminal_padding": "roomy"
    }
  }
}
```

You can also adjust global zoom, appearance (`"system"`, `"dark"`, or `"light"`), font family/size, `terminal_line_height`, `terminal_padding`, or `minimum_contrast` in **Settings** or `settings.json`, or run `herdr-app do app.zoom_in`, `app.zoom_out`, or `app.zoom_reset`. For exact terminal insets, use the layout’s root `terminal_padding` value as `[horizontal, vertical]` in logical pixels and set `pane_terminal_padding` to `layout`.

### 2. Customizing theme colors (`themes/herdr-pane-ink.json` & `themes/herdr-pane-paper.json`)

Edit the installed theme JSON files to tune terminal or UI colors:

- **Terminal palette (top-level):** `background`, `foreground`, `selection`, `cursor`, and `ansi` (16 ANSI colors).
- **Focus & chrome roles (`colors`):**
  - `accent` / `accent_foreground` — focused pane outline and active highlight (`#C6B6FF` in Ink, `#523C8B` in Paper).
  - `border` — unfocused pane borders and dividers (`#596780` in Ink, `#798399` in Paper).
  - `foreground`, `muted`, `dim` — chrome text hierarchy.
  - `working`, `blocked`, `done`, `idle`, `unknown` — agent status colors.

### 3. Setting exact pane colors and geometry

For exact values, edit the installed `layouts/herdr-pane-focus.json`. Find the `"id": "main"` block and edit `content.pane`. Color fields accept theme roles such as `accent` and hex colors such as `#C6B6FF`.

- `focus`: `{ "width": 2, "color": "accent" }` — focused pane border thickness (logical px) and color role. Keep `border.width` equal to `focus.width` so switching focus does not resize terminal grids.
- `border`: `{ "width": 2, "color": "background" }` — unfocused pane border. With gaps enabled, edit `options.pane_gaps.set.<gap>.main.content.pane.border` too if you want the same exact width and color in that gap preset.
- `background`: frame fill. For the terminal’s default cell background, edit the theme’s top-level `background`. The veil controls inactive-pane opacity.
- `focus_lone`: `false` by default; set `true` to highlight the pane border even when only a single unsplit pane is open.
- `veil`: `0.35` — dimming overlay (`0.0`–`1.0`) on unfocused panes; increase for stronger focus contrast or set `0` to disable dimming.
- `header`: `{ "height": 32, "program_background": true }` — pane header bar height and background tinting.

Desktop 0.1.21 draws a single solid outline per pane. Double and dashed pane borders would require support in the Desktop renderer. This pack uses the renderer’s width and color controls.

## Screenshot gallery

[View the full inline gallery](SCREENSHOTS.md).

Captured in Herdr Desktop 0.1.21 on macOS with Core 0.1.23. The fixture uses synthetic spaces, pane names, terminal output, and helper status.

| What to change | Screenshots |
| --- | --- |
| **Settings → Look → Layout** | [Layout controls](screenshots/layout-settings.png) |
| Pane gaps | [Off](screenshots/gap-off.png) · [4 px](screenshots/gap-4.png) · [8 px](screenshots/gap-8.png) · [12 px](screenshots/gap-12.png) |
| Sidebar button | [Fold to rail](screenshots/sidebar-rail.png) · [Hide sidebar](screenshots/sidebar-hide.png) |
| Space marks | [Color dots](screenshots/gap-8.png) · [Letters](screenshots/space-letters.png) |
| Helpers | [Shown under Build](screenshots/gap-8.png) · [Folded into a count](screenshots/helpers-folded.png) |
| Themes | [Ink dark palette](screenshots/gap-8.png) · [Paper light palette](screenshots/paper.png) |
| Typography | [Default](screenshots/gap-8.png) · [Larger text, looser line height, and 1.2× zoom](screenshots/typography.png) |
| Appearance presets | [Thick outlines, 55% fade, square corners, and roomier padding](screenshots/visual-presets.png) |
| Pane borders, veil, padding, and header | [Pack defaults](screenshots/gap-off.png) · [4 px borders, veil off, extra padding, and a 50 px header](screenshots/custom-pane.png) |
| Single visible pane focus | [`focus_lone: true` on a zoomed pane](screenshots/focus-lone.png) |

## License

The layout is adapted from [Herdr Desktop's Main layout at v0.1.21](https://github.com/herdrdev/herdr-app/blob/4e6c8b3b3a146925aeae9069d4c06d328c2c44a1/defaults/layouts/main.json) with equal 2 px resting/focused pane borders (`border.width` and `focus.width`) and stronger inactive-pane dimming (`veil: 0.35`). It relies on Herdr Desktop's bundled UI components. This pack is licensed under [Apache 2.0](LICENSE).
